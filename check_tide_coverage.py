import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
results = []

for file in sorted(folder.glob("*.csv")):
    try:
        df = pd.read_csv(file)

        if "Time(UTC)" not in df.columns or df.empty:
            continue

        dates = pd.to_datetime(
            df["Time(UTC)"],
            dayfirst=True,
            errors="coerce"
        ).dropna()

        if dates.empty:
            continue

        results.append({
            "File": file.name,
            "Rows": len(df),
            "Valid timestamps": len(dates),
            "First date": dates.min(),
            "Last date": dates.max()
        })

    except Exception as error:
        print("ERROR:", file.name, error)

result = pd.DataFrame(results)

print("\nTIDE DATA COVERAGE")
print("=" * 80)

if not result.empty:
    print(result.to_string(index=False))
    print("\nTOTAL FILES:", len(result))
    print("TOTAL ROWS:", result["Rows"].sum())
    print("\nOVERALL DATE RANGE:")
    print(result["First date"].min(), "to", result["Last date"].max())
else:
    print("No valid tide observations found.")

print("\nCOVERAGE CHECK COMPLETED")
