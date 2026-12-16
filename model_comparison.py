
# --------------------------------------------------
# COASTAL EROSION MODEL COMPARISON
# Random Forest vs Linear Regression
# --------------------------------------------------

import pandas as pd
import numpy as np
import os

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

folder = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(
    os.path.join(folder, "shoreline_observations.csv")
)

df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

df["shoreline_position_m"] = pd.to_numeric(
    df["shoreline_position_m"], errors="coerce"
)

df = df.dropna(
    subset=[
        "segment_id",
        "date",
        "shoreline_position_m"
    ]
)

df = df.sort_values(
    ["segment_id", "date"]
)

df["year_num"] = (
    df["date"].dt.year
    + (df["date"].dt.dayofyear - 1) / 365.25
)

print("Dataset loaded successfully!")
print("Total observations:", len(df))

# --------------------------------------------------
# 2. INITIALIZE MODELS
# --------------------------------------------------

models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=4,
        random_state=42
    )
}

all_results = []

# --------------------------------------------------
# 3. TEMPORAL TRAIN-TEST SPLIT
# --------------------------------------------------

for segment, group in df.groupby("segment_id"):

    group = group.sort_values("date").copy()

    if len(group) < 5:

        print(
            f"Skipping {segment}: insufficient observations"
        )

        continue

    split_index = int(len(group) * 0.8)

    train_data = group.iloc[:split_index]
    test_data = group.iloc[split_index:]

    if len(train_data) < 3 or len(test_data) < 1:
        continue

    X_train = train_data[["year_num"]]
    y_train = train_data["shoreline_position_m"]

    X_test = test_data[["year_num"]]
    y_test = test_data["shoreline_position_m"]

    # --------------------------------------------------
    # 4. TRAIN AND TEST BOTH MODELS
    # --------------------------------------------------

    for model_name, model in models.items():

        model.fit(
            X_train,
            y_train
        )

        predictions = model.predict(
            X_test
        )

        for i in range(len(test_data)):

            all_results.append({

                "segment_id": segment,

                "date": test_data.iloc[i]["date"],

                "actual_position_m":
                    y_test.iloc[i],

                "model_name": model_name,

                "predicted_position_m":
                    predictions[i],

                "absolute_error_m":
                    abs(
                        y_test.iloc[i]
                        - predictions[i]
                    )

            })

        print(
            f"{segment} - {model_name} evaluation completed"
        )

# --------------------------------------------------
# 5. SAVE PREDICTIONS
# --------------------------------------------------

results = pd.DataFrame(
    all_results
)

if results.empty:

    raise ValueError(
        "No evaluation results generated. "
        "Check dataset size."
    )

results.to_csv(
    os.path.join(
        folder,
        "model_comparison_predictions.csv"
    ),
    index=False
)

print("\nComparison predictions saved!")

# --------------------------------------------------
# 6. CALCULATE MODEL METRICS
# --------------------------------------------------

comparison_metrics = []

for model_name, group in results.groupby("model_name"):

    actual = group["actual_position_m"]

    predicted = group["predicted_position_m"]

    mae = mean_absolute_error(
        actual,
        predicted
    )

    rmse = np.sqrt(
        mean_squared_error(
            actual,
            predicted
        )
    )

    if len(actual) >= 2:

        r2 = r2_score(
            actual,
            predicted
        )

    else:

        r2 = np.nan

    comparison_metrics.append({

        "Model": model_name,

        "MAE": round(mae, 4),

        "RMSE": round(rmse, 4),

        "R2 Score": round(r2, 4)
        if not np.isnan(r2)
        else "Not Available"

    })

comparison_df = pd.DataFrame(
    comparison_metrics
)

# --------------------------------------------------
# 7. DISPLAY COMPARISON
# --------------------------------------------------

print("\n--------------------------------")
print("MODEL PERFORMANCE COMPARISON")
print("--------------------------------")

print(
    comparison_df.to_string(index=False)
)

# --------------------------------------------------
# 8. SAVE COMPARISON METRICS
# --------------------------------------------------

comparison_df.to_csv(
    os.path.join(
        folder,
        "model_comparison_metrics.csv"
    ),
    index=False
)

print("\nComparison metrics saved!")

# --------------------------------------------------
# 9. SELECT BEST MODEL BY MAE
# --------------------------------------------------

comparison_numeric = comparison_df.copy()

comparison_numeric["MAE"] = pd.to_numeric(
    comparison_numeric["MAE"]
)

best_model = comparison_numeric.loc[
    comparison_numeric["MAE"].idxmin(),
    "Model"
]

print("\n--------------------------------")
print("BEST MODEL BASED ON TEST MAE")
print("--------------------------------")

print("Selected Model:", best_model)

print(
    "Note: Preliminary result based on a small dataset."
)

print("\nMODEL COMPARISON COMPLETED!")
