
import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
files = sorted(folder.glob("*.csv"))

results = []

for file in files:
    try:
        df = pd.read_csv(file)

        if "Time(UTC)" not in df.columns:
            continue

        if df.empty:
            continue

        dates = pd.to_datetime(
            df["Time(UTC)"],
            dayfirst=True,
            errors="coerce"
        )

        valid = dates.dropna()

        if valid.empty:
            continue

        results.append({
            "File": file.name,
            "Rows": len(df),
            "Valid timestamps": len(valid),
            "First date": valid.min(),
            "Last date": valid.max()
        })

    except Exception as error:
        print("ERROR:", file.name, error)

result = pd.DataFrame(results)

print("\nTIDE DATA COVERAGE")
print("=" * 80)

if not result.empty:
    print(result.to_string(index=False))

    print("\nTOTAL FILES WITH DATA:", len(result))
    print("TOTAL ROWS:", result["Rows"].sum())
    print("TOTAL VALID TIMESTAMPS:",
          result["Valid timestamps"].sum())

    print("\nOVERALL DATE RANGE:")
    print(result["First date"].min(), "to",
          result["Last date"].max())
else:
    print("No valid tide observations found.")

print("\nCOVERAGE CHECK COMPLETED")
