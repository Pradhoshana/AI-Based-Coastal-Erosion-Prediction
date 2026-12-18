import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

# RMS >= 1 screening threshold
df["High_RMS"] = df["RMS (m)"] >= 1

# A new episode starts if:
# - previous record was not high RMS, or
# - timestamp gap exceeds 5 minutes.
gap = df["Parsed_Time"].diff().dt.total_seconds() / 60

df["New_Episode"] = (
    df["High_RMS"]
    & (
        (~df["High_RMS"].shift(fill_value=False))
        | (gap > 5)
    )
)

df["Episode_ID"] = df["New_Episode"].cumsum()
high = df[df["High_RMS"]].copy()

episodes = (
    high.groupby("Episode_ID")
    .agg(
        Start=("Parsed_Time", "min"),
        End=("Parsed_Time", "max"),
        Records=("RMS (m)", "size"),
        RMS_Mean=("RMS (m)", "mean"),
        RMS_Max=("RMS (m)", "max"),
        Level_Min=("Level (m)", "min"),
        Level_Max=("Level (m)", "max"),
        Level20_Records=("Level_20_Flag", "sum")
    )
    .reset_index(drop=True)
)

episodes["Duration_Min"] = (
    episodes["End"] - episodes["Start"]
).dt.total_seconds() / 60

episodes = episodes.sort_values(
    ["RMS_Max", "Records"],
    ascending=[False, False]
)

output = folder / "Tide_High_RMS_Episodes.csv"
episodes.to_csv(output, index=False)

print("\nHIGH RMS EPISODE AUDIT")
print("=" * 60)
print("High RMS records:", len(high))
print("Continuous episodes:", len(episodes))

print("\nTOP 25 EPISODES:")
print(episodes.head(25).to_string(index=False))

print("\nEPISODE SIZE SUMMARY:")
print(episodes["Records"].describe())

print("\nSaved:", output)
