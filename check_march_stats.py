import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")

files = sorted(folder.glob("Chennai_Tide_Data_2024-03-*.csv"))

cols = [
    "Level (m)",
    "RMS (m)",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

for file in files:
    data = pd.read_csv(file)

    print("\n" + "=" * 55)
    print("FILE:", file.name)
    print("SIZE:", file.stat().st_size, "bytes")
    print("ROWS:", len(data))

    if len(data) == 0:
        print("STATUS: EMPTY DATA FILE")
        continue

    print("\nSTATISTICS:")
    print(
        data[cols]
        .describe()
        .loc[["min", "max", "mean"]]
        .round(3)
        .to_string()
    )

    print("\nMISSING VALUES:")
    print(data[cols].isna().sum().to_dict())

print("\nMARCH STATISTICS CHECK COMPLETED")