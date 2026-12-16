
import pandas as pd
import matplotlib.pyplot as plt

# Load prediction results
df = pd.read_csv("future_erosion_predictions.csv")

print("Coastal Erosion Prediction Results")
print(df)

# Plot shoreline prediction
plt.figure(figsize=(10, 6))

for segment in df["segment_id"].unique():
    segment_data = df[df["segment_id"] == segment]

    plt.plot(
        segment_data["year"],
        segment_data["predicted_shoreline_position_m"],
        marker="o",
        label=f"Coastal Segment {segment}"
    )

plt.title("Coastal Shoreline Prediction (2026-2030)")
plt.xlabel("Year")
plt.ylabel("Predicted Shoreline Position (m)")

plt.grid(True)
plt.legend()
plt.tight_layout()

# Save graph
plt.savefig("coastal_prediction_graph.png")

plt.show()

print("Graph saved successfully!")
