import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
master_file = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"

cols = [
    "Level (m)", "RMS (m)", "Alert Level (m)",
    "Alert Value", "Forecast30 (m)", "Forecast300 (m)"
]

master = pd.read_csv(master_file)
master["Parsed_Time"] = pd.to_datetime(master["Parsed_Time"])

files = [
    f for f in folder.glob("Chennai_Tide_Data_*.csv")
    if "Master" not in f.name and "Flagged" not in f.name
]

frames = []

for f in files:
    try:
        d = pd.read_csv(f)
        if "Time(UTC)" not in d.columns:
            continue
        d["Parsed_Time"] = pd.to_datetime(
            d["Time(UTC)"], dayfirst=True, errors="coerce"
        )
        d = d[
            d["Parsed_Time"].notna()
            & (d["Parsed_Time"].dt.year == 2024)
            & (d["Parsed_Time"].dt.month.isin([1, 2, 3]))
        ]
        if len(d):
            frames.append(d[["Parsed_Time"] + cols])
    except Exception as e:
        print("Skipped:", f.name, e)

if not frames:
    raise RuntimeError("No source records found.")

source = pd.concat(frames, ignore_index=True)

conflicts = 0
for _, g in source.groupby("Parsed_Time"):
    if len(g[cols].drop_duplicates()) > 1:
        conflicts += 1

source = source.drop_duplicates("Parsed_Time", keep="first")

results = []
details = []

for month in [1, 2, 3]:
    s = source[source["Parsed_Time"].dt.month == month]
    m = master[
        (master["Parsed_Time"].dt.year == 2024)
        & (master["Parsed_Time"].dt.month == month)
    ]

    c = s.merge(
        m[["Parsed_Time"] + cols],
        on="Parsed_Time",
        how="outer",
        suffixes=("_Source", "_Master"),
        indicator=True
    )

    mismatch = pd.Series(False, index=c.index)
    for col in cols:
        a, b = c[col + "_Source"], c[col + "_Master"]
        mismatch |= a.notna() & b.notna() & ((a - b).abs() > 1e-6)

    left = int((c["_merge"] == "left_only").sum())
    right = int((c["_merge"] == "right_only").sum())
    bad = int(mismatch.sum())
    matched = int((c["_merge"] == "both").sum())

    results.append({
        "Month": f"2024-{month:02d}",
        "Source": len(s),
        "Master": len(m),
        "Matched": matched,
        "Missing": left,
        "Extra": right,
        "Mismatches": bad,
        "Status": "PASS" if left == 0 and right == 0 and bad == 0 and conflicts == 0 else "REVIEW"
    })

    c["Month"] = f"2024-{month:02d}"
    c["Measurement_Mismatch"] = mismatch
    details.append(c)

summary = pd.DataFrame(results)
detail = pd.concat(details, ignore_index=True)

summary.to_csv(folder / "Jan_Mar_Verification_Summary.csv", index=False)
detail.to_csv(folder / "Jan_Mar_Source_Master_Final_Verification.csv", index=False)

print("\nJANUARY-MARCH FINAL VERIFICATION")
print("=" * 75)
print(summary.to_string(index=False))
print("\nConflicting source timestamp groups:", conflicts)
print("Total unique source records:", len(source))
print("Total master records:", len(master[master["Parsed_Time"].dt.month.isin([1, 2, 3])]))
print("\nSummary saved: Tide_Data\\Jan_Mar_Verification_Summary.csv")
print("Details saved: Tide_Data\\Jan_Mar_Source_Master_Final_Verification.csv")

if (summary["Status"] == "PASS").all():
    print("\nFINAL RESULT: ALL THREE MONTHS VERIFIED SUCCESSFULLY")
else:
    print("\nFINAL RESULT: REVIEW REQUIRED")
