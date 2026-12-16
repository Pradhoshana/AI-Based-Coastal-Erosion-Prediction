
# AI-Based Coastal Erosion Prediction and Monitoring System
# Updated Model Training, Temporal Validation and Evaluation

import pandas as pd
import numpy as np
import os
import joblib

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# --------------------------------------------------
# 1. PROJECT FOLDER
# --------------------------------------------------

folder = os.path.dirname(os.path.abspath(__file__))

data_file = os.path.join(
    folder,
    "shoreline_observations.csv"
)

# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(data_file)

required_columns = [
    "segment_id",
    "date",
    "shoreline_position_m"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(
            f"Missing required column: {column}"
        )

df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

df["shoreline_position_m"] = pd.to_numeric(
    df["shoreline_position_m"],
    errors="coerce"
)

df = df.dropna(
    subset=required_columns
)

df["segment_id"] = df["segment_id"].astype(str)

df = df[
    (df["date"].dt.year >= 2020) &
    (df["date"].dt.year <= 2025)
].copy()

df = df.sort_values(
    ["segment_id", "date"]
).reset_index(drop=True)

if len(df) < 6:
    raise ValueError(
        "Not enough observations for model evaluation."
    )

print("\nDATASET INFORMATION")
print("------------------------------")
print("Total observations:", len(df))
print("Coastal locations:", df["segment_id"].nunique())
print("Locations:", sorted(df["segment_id"].unique()))

# --------------------------------------------------
# 3. FEATURE ENGINEERING
# --------------------------------------------------

df["year_num"] = (
    df["date"].dt.year +
    (df["date"].dt.dayofyear - 1) / 365.25
)

df["years_since_start"] = (
    df.groupby("segment_id")["year_num"]
    .transform(lambda x: x - x.min())
)

segment_ids = sorted(
    df["segment_id"].unique()
)

segment_codes = {
    segment: index
    for index, segment in enumerate(segment_ids)
}

df["segment_code"] = df["segment_id"].map(
    segment_codes
)

features = [
    "segment_code",
    "years_since_start"
]

# --------------------------------------------------
# 4. TEMPORAL TRAIN-TEST SPLIT
# --------------------------------------------------

train_parts = []
test_parts = []

for segment, group in df.groupby("segment_id"):

    group = group.sort_values("date")

    if len(group) < 4:

        print(
            f"Skipping {segment}: "
            "insufficient observations."
        )

        continue

    # Latest 2 observations for testing
    train_group = group.iloc[:-2].copy()
    test_group = group.iloc[-2:].copy()

    train_parts.append(train_group)
    test_parts.append(test_group)

if not train_parts or not test_parts:

    raise ValueError(
        "Insufficient data for temporal validation."
    )

train_data = pd.concat(
    train_parts,
    ignore_index=True
)

test_data = pd.concat(
    test_parts,
    ignore_index=True
)

X_train = train_data[features]
y_train = train_data["shoreline_position_m"]

X_test = test_data[features]
y_test = test_data["shoreline_position_m"]

print("\nTEMPORAL VALIDATION")
print("------------------------------")
print("Training records:", len(train_data))
print("Testing records:", len(test_data))

print("\nTesting records by location:")
print(test_data.groupby("segment_id").size())

# --------------------------------------------------
# 5. TRAIN LINEAR REGRESSION
# --------------------------------------------------

linear_model = LinearRegression()

linear_model.fit(
    X_train,
    y_train
)

linear_predictions = linear_model.predict(
    X_test
)

print("\nLinear Regression training completed.")

# --------------------------------------------------
# 6. TRAIN RANDOM FOREST
# --------------------------------------------------

random_forest_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=8,
    random_state=42
)

random_forest_model.fit(
    X_train,
    y_train
)

rf_predictions = random_forest_model.predict(
    X_test
)

print("Random Forest training completed.")

# --------------------------------------------------
# 7. MODEL EVALUATION
# --------------------------------------------------

def calculate_metrics(actual, predicted):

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

    return mae, rmse, r2


lr_mae, lr_rmse, lr_r2 = calculate_metrics(
    y_test,
    linear_predictions
)

rf_mae, rf_rmse, rf_r2 = calculate_metrics(
    y_test,
    rf_predictions
)

print("\nMODEL PERFORMANCE")
print("------------------------------")

print("\nLinear Regression")
print("MAE:", round(lr_mae, 3))
print("RMSE:", round(lr_rmse, 3))
print("R2:", round(lr_r2, 3))

print("\nRandom Forest")
print("MAE:", round(rf_mae, 3))
print("RMSE:", round(rf_rmse, 3))
print("R2:", round(rf_r2, 3))

# --------------------------------------------------
# 8. SAVE MODEL COMPARISON
# --------------------------------------------------

comparison = pd.DataFrame({

    "Model": [
        "Linear Regression",
        "Random Forest"
    ],

    "MAE": [
        lr_mae,
        rf_mae
    ],

    "RMSE": [
        lr_rmse,
        rf_rmse
    ],

    "R2 Score": [
        lr_r2,
        rf_r2
    ]

})

comparison_file = os.path.join(
    folder,
    "improved_model_comparison.csv"
)

comparison.to_csv(
    comparison_file,
    index=False
)

print("\nModel comparison saved:")
print(comparison)

# --------------------------------------------------
# 9. SAVE VALIDATION RESULTS
# --------------------------------------------------

validation_results = test_data[
    [
        "segment_id",
        "date",
        "shoreline_position_m"
    ]
].copy()

validation_results = validation_results.rename(
    columns={
        "shoreline_position_m": "actual_position_m"
    }
)

validation_results[
    "linear_regression_predicted_m"
] = linear_predictions

validation_results[
    "random_forest_predicted_m"
] = rf_predictions

validation_results[
    "linear_regression_error_m"
] = np.abs(
    validation_results["actual_position_m"] -
    validation_results["linear_regression_predicted_m"]
)

validation_results[
    "random_forest_error_m"
] = np.abs(
    validation_results["actual_position_m"] -
    validation_results["random_forest_predicted_m"]
)

validation_file = os.path.join(
    folder,
    "improved_model_validation_results.csv"
)

validation_results.to_csv(
    validation_file,
    index=False
)

print("\nValidation results saved:")
print(validation_results)

# --------------------------------------------------
# 10. SAVE ORIGINAL MODEL EVALUATION RESULTS
# --------------------------------------------------

evaluation_results = test_data[
    [
        "segment_id",
        "date",
        "shoreline_position_m"
    ]
].copy()

evaluation_results[
    "predicted_position_m"
] = rf_predictions

evaluation_results[
    "absolute_error_m"
] = np.abs(
    evaluation_results["shoreline_position_m"] -
    evaluation_results["predicted_position_m"]
)

evaluation_file = os.path.join(
    folder,
    "model_evaluation_results.csv"
)

evaluation_results.to_csv(
    evaluation_file,
    index=False
)

print("\nOriginal evaluation CSV saved.")

# --------------------------------------------------
# 11. SAVE PERFORMANCE METRICS
# --------------------------------------------------

metrics = pd.DataFrame({

    "Metric": [
        "MAE",
        "RMSE",
        "R2 Score"
    ],

    "Value": [
        rf_mae,
        rf_rmse,
        rf_r2
    ]

})

metrics.to_csv(
    os.path.join(
        folder,
        "model_performance_metrics.csv"
    ),
    index=False
)

print("\nPerformance metrics saved.")

# --------------------------------------------------
# 12. TRAIN FINAL RANDOM FOREST MODEL
# --------------------------------------------------

final_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=8,
    random_state=42
)

final_model.fit(
    df[features],
    df["shoreline_position_m"]
)

print("\nFinal Random Forest trained using all observations.")

# --------------------------------------------------
# 13. SAVE FINAL MODEL
# --------------------------------------------------

model_file = os.path.join(
    folder,
    "coastal_erosion_model.joblib"
)

joblib.dump(
    {
        "model": final_model,
        "segment_codes": segment_codes,
        "data": df,
        "features": features,
        "mae": rf_mae,
        "rmse": rf_rmse,
        "r2": rf_r2
    },
    model_file
)

print("\nFinal model saved:")
print(model_file)

# --------------------------------------------------
# 14. FUTURE SHORELINE PREDICTIONS
# --------------------------------------------------

future_years = range(
    2026,
    2031
)

future_rows = []

for segment in segment_ids:

    segment_data = df[
        df["segment_id"] == segment
    ]

    start_year = segment_data[
        "year_num"
    ].min()

    segment_code = segment_codes[
        segment
    ]

    for year in future_years:

        years_since_start = (
            year - start_year
        )

        future_input = pd.DataFrame({

            "segment_code": [
                segment_code
            ],

            "years_since_start": [
                years_since_start
            ]

        })

        # Linear Regression is used here
        # for trend extrapolation.
        # This is not a validated erosion forecast.

        future_prediction = linear_model.predict(
            future_input
        )[0]

        future_rows.append({

            "segment_id": segment,

            "year": year,

            "predicted_shoreline_position_m":
                future_prediction

        })

future_predictions = pd.DataFrame(
    future_rows
)

future_file = os.path.join(
    folder,
    "future_erosion_predictions.csv"
)

future_predictions.to_csv(
    future_file,
    index=False
)

print("\nFuture prediction CSV saved:")
print(future_file)

print("\nFuture prediction preview:")
print(future_predictions.head(10))

# --------------------------------------------------
# 15. FINAL STATUS
# --------------------------------------------------

print("\n====================================")
print("MODEL TRAINING AND EVALUATION DONE")
print("====================================")

print("Dataset:", len(df))
print("Training:", len(train_data))
print("Testing:", len(test_data))

print("\nBest model based on test MAE:")

if lr_mae <= rf_mae:
    print("Linear Regression")
else:
    print("Random Forest")

print("\nAll output files saved successfully!")
