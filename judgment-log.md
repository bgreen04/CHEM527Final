# Judgment log: Ben Green

## How I used AI in this project
I used AI in this project in 2 main ways: 1 was to draft and implement code and the corresponding markdown cells and 2 was to verify decision making, potential approaches, and double-checking answers. I asked claude for potential options for data analysis venues with pros and cons for each as well as supplemental information for chemistry or data analysis I was unfamiliar with. I did not claude assistant when finding topics to research, finding the data I would use, nor to write tasks or the AGENTS.md file aside from minor grammatical touch-ups/corrections. The judgement logs were entirely untouched. I checked claude’s code generation through requesting that each line of code has an accompanying in-line comment explaining what it does and rationale behind why an approach is used over another. I also checked the markdown cells using a combination of my own chemical knowledge as well as the inline code comments. When pulling supplemental information or values, I asked claude to provide sources as well as verifying the links it did send. Lastly, for information I was unfamilliar with, I independently verified its comments through internet research.

## Entries

## Nov 21: data period selection

- **What the assistant suggested:** Omit measuring Br as an ion
- **What I did:** accepted
- **Why, from my data:** Every row has Br recordings as -9 meaning the measurement is invalid or missing so including it would be a pointless measurement.

- **What the assistant suggested:** Select data from BulkIonsData.csv not solely based on raw number of data points, but rather on site consistency determined by a threshold of weeks in the year that have consistent coverage
- **What I did:** Accepted with the caveat of also recording sites that met the threshold but had outlying coverage compared to the average.
- **Why, from my data:** Logically speaking, this is a better way of selecting data rather than raw numbers to avoid the pitfall of having a bunch of randomly spaced points spread across multiple years and sites that can't realistically be compared in a year-to-year comparison.

- **What the assistant suggested:** Don't blanket reject -9 results as missing or invalid if the entire week has been verified as a dry week.
- **What I did:** accepted
- **Why, from my data:** accepted because otherwise, omitting -9 results when they were previously verified as a week without rain would bias the results away from dry regions and wouldn't unequally punish arid regions.

- **What the assistant suggested:** Classifying sites based on NOAA climate regions as opposed to latitudinal/longitudinal coordinates.
- **What I did:** accepted
- **Why, from my data:** Having a designated series of regions established makes sorting individual sites and states for later analysis much more concrete than having a more hand-wavy approach based solely on latitude and longitude.

## Nov 22: data period selection cont.
- **What the assistant suggested:** Changing the annual coverage threshold from 0.75 to 0.7 to include a more recent set of data along with increasing data points.
- **What I did:** accepted
- **Why, from my data:** I wanted to include 2020 as the earliest end date for any coverage period but doing so with my old threshold (0.75) wouldve resulted in a massive dropoff of data points. Changing the threshold to 0.7 changed the best period from 2018-2023 (5 years) to 2001-2021 (20 years). Additionally, the amount of data points increased from 18561 to 52033, a 2x+ increase in total workable data.

## Nov 22: initial pH analysis
- **What the assistant suggested:** Weigh pH readings based on rainfall on top of normalizing pH based on site average first.
- **What I did:** accepted
- **Why, from my data:** rainfall weighting prevents positive bias towards samples with low rainfall, as entries with lower rainfall would count the same as entries with much higher rainfall. Additionally, lower precipitation entries are typically more chemically concentrated which would lead to further bias. Weighting raises the average pH by 0.02-0.15 on average with more arid regions increasing by larger amounts.

## Dec 08: Rain pH Heat Map
- **What the assistant suggested:** Use viridis as the color map for the heat map.
- **What I did:** accepted
- **Why, from my data:** We had an entire session about why viridis is a good color map option: it still works as a color map after greyscale conversion and it works for color blindness.

- **What the assistant suggested:** Have the scale run from the smallest change to the largest change rather than 0 to the largest change
- **What I did:** accepted
- **Why, from my data:** I wanted to normalize the comparisons between each region which wouldn't occur if the bottom end was set to 0.

## Dec 08: Acid/Base Ion Analysis
- **What the assistant suggested:** Don't be too concerned with potential ocean water NaCl contamination in rain water samples.
- **What I did:** Verified
- **Why, from my data:** The assistant provided a cited source (https://doi.org/10.1029/JD091iD06p06647) which did legitimize some claims, ultimately concluded that to be 100% sure that NaCl contamination was legitimate, each individual data set (and in this case, site) would need to be verified separately with unique and appropriate validation species. This led me to believe that I wouldn't be able to have a good defense for moving forward with assuming there was NaCl contamination as Na is a weak marine tracer inland and I wouldn't be able to justify it. Additionally the individual analysis is most likely beyond the scope of this project.

- **What the assistant suggested:** Rather than having 10 different data tables summarizing the analysis for each ion and acid/base totals like what was done for the pH analysis, I should use a cluster of scatter plots and forest plots to compact the data and make it easier to read.
- **What I did:** Accepted
- **Why, from my data:** The formatting became much nicer to look at in addition to becoming more compact which made cross-referencing data a lot easier.

## Dec 09: Clean up
- **What the assistant suggested:** Keep the text in cell 41 stating that the gap between eastern sites' acid-base and H+ concentrations is due to unmeasured anions or a measurement bias.
- **What I did:** accepted
- **Why, from my data:** I think the assumption is perfectly reasonable from a chemical standpoint alongside there being no way for me to specifically verify it with my data. It's very possible that there are other ions that weren't recorded which contributed to the discrepancy. Additionally to verify the baised measurement angle, we would need specific testing from those sites which this data set doesn't provide.