"""Makes fake CRM data with known errors in it.

Run:  python make_data.py
Creates a data folder with these files:
  companies.csv    the 50 valid companies
  contacts.csv     about 500 messy contacts (your pipeline reads this)
  answer_key.csv   every error that was added (only for check_results.py)
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same data every run. Change the number to get new data.
OUT = Path("data")
OUT.mkdir(exist_ok=True)

REGIONS = ["North", "South", "East", "West", "Midlands"]
FIRST = ["Asha", "Ben", "Chloe", "Dev", "Ella", "Farah", "George", "Hana", "Ivan", "Jade"]
LAST = ["Ahmed", "Brown", "Clarke", "Dunn", "Evans", "Fox", "Green", "Hall", "Iqbal", "Jones"]
FIELDS = ["contact_id", "name", "email", "company_id", "region", "spend", "last_contact", "next_followup"]

companies = [{"company_id": f"C{i:03d}", "company_name": f"Test Company {i}"} for i in range(1, 51)]

contacts = []
for i in range(1, 501):
    first, last = random.choice(FIRST), random.choice(LAST)
    last_contact = date(2026, 1, 1) + timedelta(days=random.randint(0, 200))
    contacts.append({
        "contact_id": f"P{i:04d}",
        "name": f"{first} {last}",
        "email": f"{first}.{last}{i}@example.com".lower(),
        "company_id": random.choice(companies)["company_id"],
        "region": random.choice(REGIONS),
        "spend": str(random.randint(1, 90) * 1000),
        "last_contact": last_contact.isoformat(),
        "next_followup": (last_contact + timedelta(days=random.randint(7, 60))).isoformat(),
    })

# Each messy row gets one error only, so the groups below never overlap.
rows = random.sample(range(500), 150)
groups = {"region": rows[0:40], "company_case": rows[40:60], "company_unknown": rows[60:75],
          "email": rows[75:100], "spend": rows[100:120], "dates": rows[120:140], "duplicate": rows[140:150]}
key = []


def note(row, column, action, correct):
    key.append({"contact_id": row["contact_id"], "column": column, "action": action, "correct_value": correct})


for n in groups["region"]:
    r = contacts[n]
    note(r, "region", "fixed", r["region"])
    r["region"] = random.choice([r["region"].lower(), r["region"].upper(), f" {r['region']} "])
for n in groups["company_case"]:
    r = contacts[n]
    note(r, "company_id", "fixed", r["company_id"])
    r["company_id"] = r["company_id"].lower()
for n in groups["company_unknown"]:
    r = contacts[n]
    note(r, "company_id", "flagged", "")
    r["company_id"] = f"C{random.randint(900, 999)}"
for n in groups["email"]:
    r = contacts[n]
    note(r, "email", "flagged", "")
    r["email"] = ""
for n in groups["spend"]:
    r = contacts[n]
    note(r, "spend", "fixed", r["spend"])
    r["spend"] = f"{int(r['spend']) // 1000}K"
for n in groups["dates"]:
    r = contacts[n]
    note(r, "last_contact", "fixed", r["last_contact"])
    r["last_contact"], r["next_followup"] = r["next_followup"], r["last_contact"]
for n in groups["duplicate"]:
    r = contacts[n]
    note(r, "contact_id", "fixed", r["contact_id"])
    contacts.append(dict(r))
random.shuffle(contacts)


def save(name, fields, data):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


save("companies.csv", ["company_id", "company_name"], companies)
save("contacts.csv", FIELDS, contacts)
save("answer_key.csv", ["contact_id", "column", "action", "correct_value"], key)
print(f"Made {len(companies)} companies, {len(contacts)} contact rows and {len(key)} known errors in the data folder.")
