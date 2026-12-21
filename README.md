# FoodDash: MongoDB Basics and Data Preparation

MBA assignment, PGDM BDA Batch 07, FORE School of Management.
Ashutosh Kumar Chaudhary, Roll No. 075069.

## What this is

I made a small food delivery dataset for Delhi NCR and loaded it into MongoDB. Then I checked it for problems, cleaned it, and queried it.

All the data is synthetic. I made it with a Python script (`generate_dataset.py`, seed 2026). The script puts mistakes into the raw data on purpose, such as duplicates, spelling variants, wrong types, bad dates and broken references. That gives the cleaning step real work to do.

One order is one document. It has the items, payment details and delivery times inside it. Customers, restaurants and riders are separate collections, and an order points to them by id.

| Collection | Documents (raw) | Documents (clean) | What one document is |
| --- | --- | --- | --- |
| `customers` | 126 | 120 | One customer |
| `restaurants` | 26 | 24 | One restaurant |
| `riders` | 31 | 30 | One delivery rider |
| `orders` | 615 | 582 | One order, with its items and payment inside |

18 orders were rejected because I could not trust them. They are kept in `orders_rejected` with the reason. The full explanation is in the report.

## Folder

```
generate_dataset.py          makes the raw json files and plants the problems
data/raw/                    raw collections as json
data/generator_manifest.json how many problems the generator planted
scripts/01_load_raw.js       creates the database and loads the raw data
scripts/02_audit_raw.js      counts the problems in the raw data
scripts/03_clean_and_load.js cleans, validates, builds the clean collections and indexes
scripts/04_audit_clean.js    before and after table, validator test
scripts/05_queries.js        insert, update, delete, filters, projections, sorting, counts, $lookup queries
scripts/06_show_database.js  collections with counts, one order document, indexes (the Compass view in mongosh)
scripts/dq_lib.js            helper functions used by scripts 02, 03 and 04
run_all.sh / run_all.bat     runs all six scripts and saves the output
output/                      text output of each script (from a run on MongoDB 9.0.9)
screenshots/                 screenshots of the script output
```

## How to run

You need MongoDB 4.4 or newer and `mongosh`. Run the commands from the main folder of the repo, so the file paths work.

```
mongosh --file scripts/01_load_raw.js
mongosh --file scripts/02_audit_raw.js
mongosh --file scripts/03_clean_and_load.js
mongosh --file scripts/04_audit_clean.js
mongosh --file scripts/05_queries.js
mongosh --file scripts/06_show_database.js
```

Or run all six together and save the output into `output/`:

```
bash run_all.sh        # Mac or Linux
run_all.bat            # Windows
```

For MongoDB Atlas, put your connection string after `mongosh`, for example:

```
mongosh "mongodb+srv://USER:PASSWORD@CLUSTER/" --file scripts/01_load_raw.js
```

Do not save a real password in any file in this repo.

If `require("fs")` does not work in your mongosh, load the raw files with `mongoimport` and then run script 02 onwards:

```
mongoimport --db fooddash --collection customers_raw   --file data/raw/customers_raw.json   --jsonArray --drop
mongoimport --db fooddash --collection restaurants_raw --file data/raw/restaurants_raw.json --jsonArray --drop
mongoimport --db fooddash --collection riders_raw      --file data/raw/riders_raw.json      --jsonArray --drop
mongoimport --db fooddash --collection orders_raw      --file data/raw/orders_raw.json      --jsonArray --drop
```

The raw collections are never changed, so scripts 02 to 05 can be run again at any time. To make the raw files again: `python3 generate_dataset.py data/raw`

## Results

The after column is zero for every problem check. The checks and the numbers are in the report.

The screenshots are images of the terminal output from running the scripts with mongosh against MongoDB 9.0.9. The plain text of every run is in `output/`.

| Step | Screenshot |
| --- | --- |
| Raw data loaded | ![load](screenshots/01_load_raw.png) |
| Problems found in raw data | ![audit](screenshots/02_audit_raw.png) |
| Cleaning and final counts | ![clean](screenshots/03_clean_and_load.png) |
| Before and after counts | ![before after](screenshots/04_before_after.png) |
| Why orders were rejected | ![rejected](screenshots/04_rejected_reasons.png) |
| Validator blocks a bad order | ![validator](screenshots/04_validator_test.png) |
| Insert, update, delete | ![crud](screenshots/05a_insert_update_delete.png) |
| Counts, filter, projection, sort | ![filters](screenshots/05b_counts_filter_projection.png) |
| Sorting on two fields, arrays | ![sort](screenshots/05b2_sort_and_arrays.png) |
| Dates, nulls, distinct | ![dates](screenshots/05c_dates_nulls_distinct.png) |
| Relationship queries with $lookup | ![lookup](screenshots/05d_lookup_queries.png) |
| More relationship queries | ![lookup 2](screenshots/05e_lookup_queries_2.png) |
| Collections in the database | ![collections](screenshots/06_collections.png) |
| One order document | ![order](screenshots/07_sample_order.png) |
| Indexes | ![indexes](screenshots/08_indexes.png) |

## Notes

- The data is made up, so the relationships are neater than in real data. Findings from the queries, like delivery time by vehicle type, are not real findings.
- Some cleaning choices were judgement calls. They are listed in the report.
- The dataset is small, so I did not test speed on large data.

