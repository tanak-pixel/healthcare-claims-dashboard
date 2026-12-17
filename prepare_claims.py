"""Prepare the dated, single-segment CMS inpatient claims cohort."""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

data = Path(__file__).resolve().parent / "data"
source = data / "DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.csv"
groups = defaultdict(list)
with source.open(newline="", encoding="utf-8-sig") as stream:
    for row in csv.DictReader(stream):
        groups[row["DESYNPUF_ID"], row["CLM_ID"]].append(row)

total = Decimal(0)
count = 0
members = set()
with (data / "inpatient_claims_clean.csv").open("w", newline="") as output, (data / "claims_to_review.csv").open("w", newline="") as review:
    clean = csv.writer(output, lineterminator="\n")
    exceptions = csv.writer(review)
    clean.writerow(["member_id", "claim_id", "claim_end_date", "paid_amount"])
    exceptions.writerow(["member_id", "claim_id", "segment", "claim_end_date", "paid_amount"])
    for (member, claim), rows in groups.items():
        if len(rows) != 1 or rows[0]["SEGMENT"] != "1":
            for row in rows:
                exceptions.writerow([member, claim, row["SEGMENT"], row["CLM_THRU_DT"], row["CLM_PMT_AMT"]])
            continue
        row = rows[0]
        day = datetime.strptime(row["CLM_THRU_DT"], "%Y%m%d").date()
        amount = Decimal(row["CLM_PMT_AMT"])
        clean.writerow([member, claim, day, amount])
        total += amount
        members.add(member)
        count += 1
print(f"{count} single-segment claims, {len(members)} members, paid {total}, {len(groups)-count} claims in review.")
