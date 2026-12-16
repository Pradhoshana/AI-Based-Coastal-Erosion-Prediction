
# AI-Based Coastal Erosion Prediction and Monitoring System
# Model Improvement: Linear Regression
# Temporal Holdout Evaluation + Future Prediction

import pandas as pd
import numpy as np
import os
import joblib

from sklearn.linear_model import LinearRegression

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# --------------------------------------------------
# 1. LOAD DATASET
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

df["segment_id"] = df["segment_id"].astype(str)

df = df.sort_values(
    ["segment_id", "date"]
)

print("Dataset loaded successfully!")
print("Total observations:", len(df))
print("Coastal segments:", df["segment_id"].nunique())

# --------------------------------------------------
# 2. TEMPORAL TRAIN-TEST EVALUATION
# --------------------------------------------------

evaluation_results = []

for segment, group in df.groupby("segment_id"):

    group = group.sort_values("date").copy()

    # Convert dates into numerical years
    group["year_num"] = (
        group["date"].dt.year
        + (group["date"].dt.dayofyear - 1) / 365.25
    )

    if len(group) < 5:
        print(
            f"Skipping {segment}: insufficient observations"
        )
        continue

    split_index = int(len(group) * 0.8)

    train_data = group.iloc[:split_index]
    test_data = group.iloc[split_index:]

    if len(train_data) < 3 or len(test_data) < 1:
        print(
            f"Skipping {segment}: insufficient train/test data"
        )
        continue

    X_train = train_data[["year_num"]]
    y_train = train_data["shoreline_position_m"]

    X_test = test_data[["year_num"]]
    y_test = test_data["shoreline_position_m"]

    # Train Linear Regression
    model = LinearRegression()

    model.fit(
        X_train,
        y_train
    )

    # Predict test observations
    y_pred = model.predict(X_test)

    # Save actual vs predicted results
    for i in range(len(test_data)):

        evaluation_results.append({
            "segment_id": segment,
            "date": test_data.iloc[i]["date"],
            "shoreline_position_m": y_test.iloc[i],
            "predicted_position_m": y_pred[i],
            "absolute_error_m": abs(
                y_test.iloc[i] - y_pred[i]
            )
        })

    print(f"\nSegment: {segment}")
    print("Training observations:", len(train_data))
    print("Testing observations:", len(test_data))

# --------------------------------------------------
# 3. SAVE EVALUATION RESULTS
# --------------------------------------------------

evaluation = pd.DataFrame(
    evaluation_results
)

if evaluation.empty:
    raise ValueError(
        "No evaluation results generated. "
        "Check your dataset."
    )

evaluation.to_csv(
    os.path.join(
        folder,
        "model_evaluation_results.csv"
    ),
    index=False
)

print("\nEvaluation results saved!")

# --------------------------------------------------
# 4. CALCULATE PERFORMANCE METRICS
# --------------------------------------------------

actual = evaluation[
    "shoreline_position_m"
]

predicted = evaluation[
    "predicted_position_m"
]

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

r2 = r2_score(
    actual,
    predicted
)

print("\n--------------------------------")
print("LINEAR REGRESSION EVALUATION")
print("--------------------------------")

print("MAE:", round(mae, 3), "meters")
print("RMSE:", round(rmse, 3), "meters")
print("R2 Score:", round(r2, 3))

# --------------------------------------------------
# 5. SAVE METRICS
# --------------------------------------------------

metrics = pd.DataFrame({
    "Metric": [
        "MAE",
        "RMSE",
        "R2 Score"
    ],
    "Value": [
        mae,
        rmse,
        r2
    ]
})

metrics.to_csv(
    os.path.join(
        folder,
        "model_performance_metrics.csv"
    ),
    index=False
)

print("\nPerformance metrics saved!")

# --------------------------------------------------
# 6. TRAIN FINAL MODEL USING ALL OBSERVATIONS
# --------------------------------------------------

final_models = {}

future_results = []

for segment, group in df.groupby("segment_id"):

    group = group.sort_values("date").copy()

    group["year_num"] = (
        group["date"].dt.year
        + (group["date"].dt.dayofyear - 1) / 365.25
    )

    X = group[["year_num"]]

    y = group[
        "shoreline_position_m"
    ]

    final_model = LinearRegression()

    final_model.fit(
        X,
        y
    )

    final_models[segment] = final_model

    # Generate predictions for 2026-2030
    future_years = pd.DataFrame({
        "year_num": [
            2026,
            2027,
            2028,
            2029,
            2030
        ]
    })

    future_predictions = final_model.predict(
        future_years[["year_num"]]
    )

    for i, year in enumerate(
        future_years["year_num"]
    ):

        future_results.append({
            "segment_id": segment,
            "year": int(year),
            "predicted_shoreline_position_m":
                future_predictions[i]
        })

# --------------------------------------------------
# 7. SAVE FUTURE PREDICTIONS
# --------------------------------------------------

future_df = pd.DataFrame(
    future_results
)

future_df.to_csv(
    os.path.join(
        folder,
        "future_erosion_predictions.csv"
    ),
    index=False
)

print("\nFuture predictions saved!")

# --------------------------------------------------
# 8. SAVE FINAL MODEL
# --------------------------------------------------

joblib.dump(
    {
        "models": final_models,
        "mae": mae,
        "rmse": rmse,
        "r2": r2
    },
    os.path.join(
        folder,
        "coastal_erosion_model.joblib"
    )
)

print("\nFinal model saved!")
print("coastal_erosion_model.joblib")

print("\nALL MODEL EVALUATION COMPLETED!")
