# CRM data checking pipeline

A small Python project that finds errors in a messy list of customer contacts. It fixes the ones that are safe to fix and flags the rest for a person to check.

All the data is fake. A script generates it with known errors added, so the results can be marked against an answer key.

## What it does

`pipeline.py` reads 510 contact rows and a list of 50 valid companies. It runs seven checks and saves two files in the `output` folder.

- `contacts_clean.csv` holds the 500 cleaned contacts.
- `issue_log.csv` lists every error, with the contact ID, the column and whether it was fixed or flagged.

## The seven checks

| Check | Column | Action | Errors |
|---|---|---|---|
| Repeated rows | contact_id | fixed | 10 |
| Messy region names, such as "NORTH" or "north" | region | fixed | 40 |
| Company IDs in lowercase | company_id | fixed | 20 |
| Company ID that doesn't exist | company_id | flagged | 15 |
| Blank email | email | flagged | 25 |
| Spend written like "12K" | spend | fixed | 20 |
| Follow-up date before the last contact date | last_contact | fixed | 20 |

The order matters. Lowercase company IDs are fixed before the check for missing companies. If the order was reversed, 20 real companies would be flagged as missing.

## Why some errors are flagged and not fixed

I only fix an error when there's one clear answer. "NORTH" can only mean "North".

A blank email or a company ID that isn't on the list is different. The right value isn't in the data, so any fix would be a guess. Those rows are logged for a person to look at.

## What went wrong

**Too many zeros.** My spend fix replaced "K" with four zeros, so "12K" became 120000 and not 12000. The pipeline still printed `spend fixed 20`, which looked right, because the count only shows how many rows were found. Claude spotted the mistake when reviewing my code. I then put the bug back on purpose to test the checker. It reported 90 correct fixes out of 110 and showed examples of the wrong rows.

**A check that couldn't fail.** The first version of the checker printed its results but didn't return an error when the results were wrong. An automated test would have passed anyway. It now stops with `CHECKS FAILED`.

**Folder names.** I created a folder called `Output` but saved files to `output`. That works on my Mac and would break on Linux, where capital letters matter.

**Small slips.** I typed `cloumns` for `columns`, and put quote marks inside quote marks. In both cases the error message pointed to the line that was wrong.

## How to run it

You need Python 3 and pandas.

```
python -m pip install pandas
python make_data.py
python pipeline.py
python check_results.py
```

The last command should end with this.

```
Errors found   150 of 150
False alarms   0
Correct fixes  110 of 110
Rows in clean file  500 (should be 500)
ALL CHECKS PASSED
```

To try different data, change the number in `random.seed(42)` in `make_data.py` and run all three scripts again.

## Limits

- The data is made up, and each messy row has only one error. Real data is messier.
- The rules only cover the seven errors above.

## Who did what

I built this to learn Python. I wrote `pipeline.py` with coaching from Claude, which gave me hints, some of the code and corrections. Claude wrote `make_data.py` and `check_results.py`, and drafted this README from what happened while I built the project.

## SQL checks

The `load.sql` file loads the data into MySQL. `queries.sql` has ten queries that
check the raw data and report on spend, using joins, subqueries and grouping.

I first used the region check which found 16 errors, not 40. MySQL ignores capital letters
by default, so it treated NORTH and North as the same. Adding BINARY fixed it.

I wrote `load.sql`, set the questions and  Claude gave me hints for the queries.