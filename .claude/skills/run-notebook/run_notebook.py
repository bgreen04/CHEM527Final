"""Run a notebook top to bottom in a fresh kernel, save its outputs, and print a check report.

Usage (from the repository root):
    uv run python .claude/skills/run-notebook/run_notebook.py topic.ipynb [--no-save] [--figures-dir DIR]

A fresh kernel is the same as "Restart kernel and run all". It is started from the
Python running this script, so `uv run` makes it the project's .venv kernel, and in
the notebook's own folder, so relative paths such as data/... resolve as they do in
the editor. Only jupyter_client (installed with ipykernel) is used; no extra packages.

The notebook file is overwritten with the new outputs only when every cell ran
without an error (and --no-save is not given). The report goes to stdout.
"""

import argparse
import base64
import json
import queue
import sys
import time
from pathlib import Path

from jupyter_client.manager import KernelManager

CELL_TIMEOUT_S = 900  # longest any single cell may run (seconds) before the run is stopped
REPORT_LINES_PER_CELL = 80  # printed lines of each cell's output shown in the report; the saved notebook keeps everything


def as_lines(text):
    """Notebook files store text as a list of lines, each keeping its newline."""
    return text.splitlines(keepends=True)


def run_cell(client, code):
    """Execute one cell; return (outputs in notebook format, execution_count, error or None)."""
    msg_id = client.execute(code, store_history=True, allow_stdin=False)
    outputs, count, error = [], None, None
    deadline = time.monotonic() + CELL_TIMEOUT_S
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"cell did not finish within {CELL_TIMEOUT_S} s")
        try:
            msg = client.get_iopub_msg(timeout=remaining)
        except queue.Empty:
            continue
        if msg["parent_header"].get("msg_id") != msg_id:
            continue  # a message left over from something else
        kind, content = msg["msg_type"], msg["content"]
        if kind == "status" and content["execution_state"] == "idle":
            break  # the kernel has finished this cell
        if kind == "execute_input":
            count = content["execution_count"]
        elif kind == "stream":
            if outputs and outputs[-1]["output_type"] == "stream" and outputs[-1]["name"] == content["name"]:
                outputs[-1]["_text"] += content["text"]  # join consecutive prints into one block, as Jupyter does
            else:
                outputs.append({"output_type": "stream", "name": content["name"], "_text": content["text"]})
        elif kind in ("display_data", "execute_result"):
            out = {"output_type": kind, "data": content["data"], "metadata": content["metadata"]}
            if kind == "execute_result":
                out["execution_count"] = content["execution_count"]
            outputs.append(out)
        elif kind == "error":
            error = content
            outputs.append({"output_type": "error", "ename": content["ename"],
                            "evalue": content["evalue"], "traceback": content["traceback"]})
        elif kind == "clear_output":
            outputs.clear()
    for out in outputs:  # convert to the on-disk notebook format
        if out["output_type"] == "stream":
            out["text"] = as_lines(out.pop("_text"))
        elif "data" in out:
            out["data"] = {mime: as_lines(value) if mime.startswith("text/") and isinstance(value, str) else value
                           for mime, value in out["data"].items()}
    return outputs, count, error


def expected_output_text(cells, index):
    """The 'Expected output' paragraph of the nearest markdown cell above cells[index], if any."""
    for cell in reversed(cells[:index]):
        if cell["cell_type"] != "markdown":
            continue
        text = "".join(cell["source"])
        start = text.find("Expected output")
        if start == -1:
            return "(the markdown cell above states no expected output)"
        end = text.find("\n\n", start)
        return text[start:end if end != -1 else None].strip()
    return "(no markdown cell above)"


def printed_text(outputs):
    """What a reader sees as text: printed streams, returned values, and a marker for each figure."""
    parts = []
    for out in outputs:
        if out["output_type"] == "stream":
            parts.append(("[stderr] " if out["name"] == "stderr" else "") + "".join(out["text"]))
        elif out["output_type"] in ("display_data", "execute_result"):
            if "image/png" in out["data"]:
                parts.append("[figure]\n")
            elif "text/plain" in out["data"]:
                parts.append("".join(out["data"]["text/plain"]) + "\n")
        elif out["output_type"] == "error":
            parts.append(f"[error] {out['ename']}: {out['evalue']}\n")
    return "".join(parts)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # the notebook prints µ, ∞, ★ and other non-ASCII characters
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--no-save", action="store_true", help="run and report, but leave the notebook file unchanged")
    parser.add_argument("--figures-dir", type=Path, help="also save every figure as a PNG here (for looking at them)")
    args = parser.parse_args()

    path = args.notebook.resolve()
    notebook = json.loads(path.read_text(encoding="utf-8"))
    cells = notebook["cells"]

    manager = KernelManager(kernel_name="python3")
    manager.start_kernel(cwd=str(path.parent))
    client = manager.client()
    client.start_channels()
    results = {}  # cell index -> (outputs, count, error)
    failed_at = None
    started = time.monotonic()
    try:
        client.wait_for_ready(timeout=120)
        probe_lines = []  # which Python the kernel runs, to confirm it is the project's .venv
        client.execute_interactive("import sys; print(sys.executable)", store_history=False,
                                   output_hook=lambda m: probe_lines.append(m["content"]["text"]) if m["msg_type"] == "stream" else None)
        kernel_python = "".join(probe_lines).strip()
        for index, cell in enumerate(cells):
            if cell["cell_type"] != "code":
                continue
            outputs, count, error = run_cell(client, "".join(cell["source"]))
            results[index] = (outputs, count, error)
            if error is not None:
                failed_at = index
                break
    finally:
        client.stop_channels()
        manager.shutdown_kernel(now=True)
    elapsed = time.monotonic() - started

    code_indices = [i for i, c in enumerate(cells) if c["cell_type"] == "code"]
    stderr_cells = [i for i, (outs, _, _) in results.items()
                    if any(o["output_type"] == "stream" and o["name"] == "stderr" for o in outs)]
    last_code = code_indices[-1] if code_indices else None
    last_text = printed_text(results[last_code][0]) if last_code in results else ""
    versions_ok = failed_at is None and "Python 3." in last_text

    saved = False
    if failed_at is None and not args.no_save:
        for index, (outputs, count, _) in results.items():
            cells[index]["outputs"] = outputs
            cells[index]["execution_count"] = count
        text = json.dumps(notebook, indent=1, ensure_ascii=False) + "\n"
        path.write_text(text, encoding="utf-8", newline="\n")
        saved = True

    if args.figures_dir:
        args.figures_dir.mkdir(parents=True, exist_ok=True)
        for index, (outputs, _, _) in results.items():
            figures = [o for o in outputs if "data" in o and "image/png" in o["data"]]
            for n, out in enumerate(figures, start=1):
                png = out["data"]["image/png"]
                png = "".join(png) if isinstance(png, list) else png
                (args.figures_dir / f"cell{index + 1:02d}_fig{n}.png").write_bytes(base64.b64decode(png))

    print("# Notebook run report")
    print(f"Notebook: {path.name}   kernel Python: {kernel_python}   time: {elapsed:.0f} s")
    print(f"Code cells run: {len(results)} of {len(code_indices)}")
    if failed_at is None:
        print("Errors: none")
    else:
        err = results[failed_at][2]
        print(f"ERROR in cell {failed_at + 1}: {err['ename']}: {err['evalue']}")
        print("Traceback:")
        print("\n".join(err["traceback"]))
    print(f"Cells that wrote to stderr (warnings): {[i + 1 for i in stderr_cells] or 'none'}")
    print(f"Last cell printed the Python version: {'yes' if versions_ok else 'NO'}")
    print(f"Notebook file updated with the new outputs: {'yes' if saved else 'no'}"
          + ("" if saved else " (an error occurred)" if failed_at is not None else " (--no-save)"))
    if args.figures_dir:
        print(f"Figures saved to: {args.figures_dir.resolve()}")
    print("\n# Each code cell: stated expectation, then actual printed output")
    print("(Cell numbers count every cell, markdown included, from 1, as the editor shows them.)")
    for index in code_indices:
        if index not in results:
            break
        print(f"\n## Cell {index + 1}")
        print(f"EXPECTED: {expected_output_text(cells, index)}")
        lines = printed_text(results[index][0]).splitlines()
        shown = lines[:REPORT_LINES_PER_CELL]
        print("ACTUAL:" + ("" if shown else " (no printed output)"))
        for line in shown:
            print("  " + line)
        if len(lines) > len(shown):
            print(f"  ... {len(lines) - len(shown)} more lines in the notebook")
    sys.exit(0 if failed_at is None else 1)


if __name__ == "__main__":
    main()
