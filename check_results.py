"""Marks your pipeline against the known errors.

Your pipeline must create these files first:
  output/issue_log.csv       columns contact_id, column, action (fixed or flagged)
  output/contacts_clean.csv  the cleaned contacts, same columns as contacts.csv

Run:  python check_results.py
"""



import csv
import sys
from collections import defaultdict
from pathlib import Path


def read(path):
    if not Path(path).exists():
        sys.exit(f"Can't find {path}. Run make_data.py, then your pipeline, then try again.")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


key = read("data/answer_key.csv")
log = read("output/issue_log.csv")
clean = read("output/contacts_clean.csv")

for col in ("contact_id", "column", "action"):
    if log and col not in log[0]:
        sys.exit(f"issue_log.csv needs a column called {col}.")

expected = {(k["contact_id"], k["column"], k["action"]) for k in key}
found = {(r["contact_id"], r["column"], r["action"]) for r in log}
print(f"Errors found   {len(expected & found)} of {len(expected)}")
print(f"False alarms   {len(found - expected)}")

missed = defaultdict(list)
for cid, col, action in sorted(expected - found):
    missed[(col, action)].append(cid)
for (col, action), ids in missed.items():
    print(f"  Missed {len(ids)} in {col} that should be {action}, for example {ids[0]}")
for item in sorted(found - expected)[:5]:
    print(f"  False alarm, {item}")

rows = defaultdict(list)
for r in clean:
    rows[r["contact_id"]].append(r)
fixes = [k for k in key if k["action"] == "fixed"]
wrong = [k for k in fixes if len(rows[k["contact_id"]]) != 1
         or rows[k["contact_id"]][0][k["column"]] != k["correct_value"]]
print(f"Correct fixes  {len(fixes) - len(wrong)} of {len(fixes)}")
for k in wrong[:5]:
    print(f"  Wrong value for {k['contact_id']} in {k['column']}, it should be {k['correct_value']}")
print(f"Rows in clean file  {len(clean)} (should be 500)")
if expected == found and not wrong and len(clean) == 500:
    print("ALL CHECKS PASSED")


else:
    sys.exit("CHECKS FAILED")