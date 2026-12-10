---
name: run-notebook
description: Run topic.ipynb top to bottom in a fresh .venv kernel (the same as "Restart kernel and run all"), save the new outputs into the notebook, and check it - no errors, no warnings, the versions cell printed, and each cell's printed output against the "Expected output" its markdown cell states. Use after changing the notebook, before committing or handing it in, or when asked to rerun, refresh the outputs, or check the notebook runs.
---

# Run the notebook and check it

This reproduces the step repeated after every change to the analysis: restart the kernel, run every cell, and check the results. Its output is the set of printed tables and figures saved in `topic.ipynb`.

## Steps

1. From the repository root, run:

   ```
   uv run python .claude/skills/run-notebook/run_notebook.py topic.ipynb --figures-dir <scratch folder>
   ```

   - `uv run` makes the kernel the project's `.venv` Python; the report's first line names the Python it used, and it should be inside `.venv`. Never `pip install` anything; if a package is missing, the kernel is the wrong one.
   - `--figures-dir` saves each figure as a PNG so it can be looked at. Use a temporary or scratch folder, never a folder in the repository.
   - Add `--no-save` to check without changing the notebook file.
   - The full run takes under a minute.
   - Two notices may print before the report: "Kernel is running over TCP without encryption" and a RuntimeWarning about the "Proactor event loop". They come from Jupyter's kernel machinery on Windows (the kernel talks to the script over this computer's own local network address), not from the notebook, and are not notebook warnings. The report's own "Cells that wrote to stderr" line is the one that counts.

2. Read the report and tell the student, in this order:
   - **Errors.** If a cell failed, the notebook file was left unchanged. Explain what the traceback says and which line it points to before proposing any fix (course rule).
   - **Warnings.** List the cells that wrote to stderr and what each warning says.
   - **Versions cell.** "Last cell printed the Python version: yes" confirms the whole notebook ran.
   - **Expected vs actual.** For each code cell, compare the ACTUAL output with the EXPECTED text from the markdown cell above it. List every place where they disagree: a different count, a value outside a stated range, a region named in the expectation that the output contradicts, or an expectation that does not mention something the output now shows. Quote the number from the output for each one.
   - **Figures.** Look at the saved PNGs for anything the text can't show: overlapping labels, legends covering data, empty panels, points in the ocean on a map.

3. Do not edit anything to make the expectations match. The markdown cells, the interpretations in them, and `judgment-log.md` belong to the student: report the mismatches and let the student decide whether the text or the code should change. Never write in `judgment-log.md`.

4. If the student wants the refreshed outputs committed, `topic.ipynb` is the only file the run changed (the PNGs are outside the repository).

## When a result looks wrong

A cell that runs without error can still be wrong. When an output depends on a scientific choice (a threshold, a window, which points to exclude) or a number is implausible for the measurement, say so and name the check: the residuals, the units, the blank, the raw plot.
