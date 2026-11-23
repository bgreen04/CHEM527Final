# Judgment log: <your name>

## How I used AI in this project

(Final submission only.)

## Entries

### Month day: description

- **What the assistant suggested:** ...
- **What I did:** accepted, changed, rejected or verified it.
- **Why, from my data:** ...

### Nov 21: data period selection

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
- **Why, from my data:** rainfall weighting prevents positive bias towards samples with low rainfall, as entries with lower rainfall would count the same as entries with much higher rainfall. Additionally, lower precipitation entries are typically more chemically concentrated which would lead to further bias. Weighting raises the average pH by 0.02-0.13 on average with more arid regions increasing by larger amounts.