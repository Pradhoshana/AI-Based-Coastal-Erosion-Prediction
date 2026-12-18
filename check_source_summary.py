import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
files = sorted(folder.glob("Chennai_Tide_Data_*.csv"))

all_data = []

for file in files:
    df = pd.read_csv(file)

    if "Time(UTC)" not in df.columns or df.empty:
        continue

    df["Source_File"] = file.name
    df["Parsed_Time"] = pd.to_datetime(
        df["Time(UTC)"], dayfirst=True, errors="coerce"
    )

    df = df.dropna(subset=["Parsed_Time"])
    all_data.append(df[["Source_File", "Parsed_Time"]])

data = pd.concat(all_data, ignore_index=True)

rows = []

for filename, group in data.groupby("Source_File"):
    timestamps = group["Parsed_Time"]

    rows.append({
        "File": filename,
        "Rows": len(group),
        "Unique_Timestamps": timestamps.nunique(),
        "Internal_Duplicates": len(group) - timestamps.nunique(),
        "Overlapping_Timestamps": timestamps[
            timestamps.isin(
                data.loc[
                    data["Source_File"] != filename,
                    "Parsed_Time"
                ]
            )
        ].nunique(),
        "First_Date": timestamps.min(),
        "Last_Date": timestamps.max()
    })

report = pd.DataFrame(rows)

print("\nSOURCE FILE SUMMARY")
print("=" * 100)
print(report.to_string(index=False))

report.to_csv(
    folder / "Tide_Source_File_Summary.csv",
    index=False
)

print("\nSaved: Tide_Data/Tide_Source_File_Summary.csv")
