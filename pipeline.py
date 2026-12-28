import pandas as pd
from pathlib import Path

def add_to_log(bad, column, action):
    print(column, action, bad.sum())
    for contact_id in contacts.loc[bad, "contact_id"]:
        log.append([contact_id, column, action])

contacts = pd.read_csv("data/contacts.csv", dtype=str, keep_default_na=False)
companies = pd.read_csv("data/companies.csv", dtype=str)
log = []
print(contacts.shape)

bad = contacts.duplicated()
add_to_log(bad, "contact_id", "fixed")
contacts = contacts[~bad].copy()

tidy = contacts["region"].str.strip().str.capitalize()
bad = contacts["region"] != tidy
add_to_log(bad, "region", "fixed")
contacts["region"] = tidy


tidy = contacts["company_id"].str.strip().str.upper()
bad = contacts["company_id"] != tidy
add_to_log(bad, "company_id", "fixed")
contacts["company_id"] = tidy





bad = ~contacts["company_id"].isin(companies["company_id"])
add_to_log(bad, "company_id", "flagged")


bad = contacts["email"] == ""
add_to_log(bad, "email", "flagged")

bad = contacts["spend"].str.endswith("K")
add_to_log(bad, "spend", "fixed" )
contacts["spend"] = contacts["spend"].str.replace("K", "000")

bad = contacts["next_followup"] < contacts["last_contact"]
add_to_log(bad, "last_contact", "fixed")
contacts.loc[bad,["last_contact", "next_followup"]] = contacts.loc[bad,["next_followup", "last_contact"] ].values


Path("output").mkdir(exist_ok = True)
contacts.to_csv("output/contacts_clean.csv", index = False )

log_table = pd.DataFrame(log, columns=["contact_id", "column","action"])
log_table.to_csv("output/issue_log.csv", index =False)