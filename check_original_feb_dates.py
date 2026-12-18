import pandas as pd

f = "Tide_Data/Chennai_Tide_Data_February_01_15_2024.csv"
df = pd.read_csv(f)

print("\nFIRST 15 RAW TIMESTAMPS:")
print(df["Time(UTC)"].head(15).to_string(index=False))

print("\nLAST 15 RAW TIMESTAMPS:")
print(df["Time(UTC)"].tail(15).to_string(index=False))

parsed = pd.to_datetime(
    df["Time(UTC)"],
    dayfirst=True,
    errors="coerce"
)

print("\nPARSED DATE RANGE:")
print("First:", parsed.min())
print("Last :", parsed.max())
print("Invalid timestamps:", parsed.isna().sum())

df["Parsed_Time"] = parsed

start = pd.Timestamp("2024-02-12 00:00:00")
end = pd.Timestamp("2024-02-14 00:00:00")

period = df[
    (df["Parsed_Time"] >= start) &
    (df["Parsed_Time"] < end)
]

print("\nFEB 12-13 RECORD COUNT:", len(period))
print(period.to_string(index=False))
