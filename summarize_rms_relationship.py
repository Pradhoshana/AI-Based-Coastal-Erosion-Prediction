import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])

high = df[df["RMS (m)"] >= 1].copy()
normal_rms = df[df["RMS (m)"] < 1].copy()

print("\nRMS AND LEVEL 20 RELATIONSHIP")
print("=" * 60)

print("\nHIGH RMS RECORDS:", len(high))
print("LEVEL 20 RECORDS:", int(df["Level_20_Flag"].sum()))

print("\nHIGH RMS vs LEVEL 20:")
print(pd.crosstab(
    high["Level_20_Flag"],
    high["Level (m)"] == 20,
    rownames=["Level_20_Flag"],
    colnames=["Level equals 20"]
))

print("\nHIGH RMS LEVEL SUMMARY:")
print(high["Level (m)"].describe())

print("\nHIGH RMS RECORDS WITHOUT LEVEL 20:")
without_20 = high[high["Level (m)"] != 20].copy()
print("Count:", len(without_20))
print("RMS maximum:", without_20["RMS (m)"].max())

print("\nHIGHEST 20 RMS RECORDS:")
cols = [
    "Parsed_Time", "Level (m)", "RMS (m)",
    "Forecast30 (m)", "Forecast300 (m)",
    "Level_20_Flag", "Source_File"
]
print(
    high.nlargest(20, "RMS (m)")[cols]
    .to_string(index=False)
)

print("\nLONGEST HIGH RMS EPISODE:")
episode_file = folder / "Tide_High_RMS_Episodes.csv"
episodes = pd.read_csv(episode_file)
print(
    episodes.sort_values(
        ["Records", "RMS_Max"],
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nAUDIT COMPLETED")
