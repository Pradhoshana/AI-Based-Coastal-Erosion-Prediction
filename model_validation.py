
# --------------------------------------------------
# COASTAL EROSION MODEL VALIDATION
# Linear Regression vs Random Forest
# --------------------------------------------------

import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv("shoreline_observations.csv")

df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

df["shoreline_position_m"] = pd.to_numeric(
    df["shoreline_position_m"],
    errors="coerce"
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

print("Dataset Loaded")
print("Total Records:", len(df))

# --------------------------------------------------
# 2. FEATURE ENGINEERING
# --------------------------------------------------

df["year_num"] = (
    df["date"].dt.year
    + (df["date"].dt.dayofyear - 1) / 365.25
)

df["segment_id"] = df["segment_id"].astype(str)

# --------------------------------------------------
# 3. LAST OBSERVATION HOLDOUT
# --------------------------------------------------

train_list = []
test_list = []

for segment, group in df.groupby("segment_id"):

    group = group.sort_values("date")

    if len(group) < 3:
        print("Skipping:", segment)
        continue

    train_list.append(
        group.iloc[:-1]
    )

    test_list.append(
        group.iloc[[-1]]
    )

train_data = pd.concat(
    train_list,
    ignore_index=True
)

test_data = pd.concat(
    test_list,
    ignore_index=True
)

print("\nTraining Records:", len(train_data))
print("Testing Records:", len(test_data))

# --------------------------------------------------
# 4. PREPARE FEATURES
# --------------------------------------------------

X_train = pd.get_dummies(
    train_data[["segment_id", "year_num"]],
    columns=["segment_id"]
)

X_test = pd.get_dummies(
    test_data[["segment_id", "year_num"]],
    columns=["segment_id"]
)

X_test = X_test.reindex(
    columns=X_train.columns,
    fill_value=0
)

y_train = train_data[
    "shoreline_position_m"
]

y_test = test_data[
    "shoreline_position_m"
]

# --------------------------------------------------
# 5. LINEAR REGRESSION
# --------------------------------------------------

linear_model = LinearRegression()

linear_model.fit(
    X_train,
    y_train
)

linear_pred = linear_model.predict(
    X_test
)

# --------------------------------------------------
# 6. RANDOM FOREST
# --------------------------------------------------

rf_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=4,
    min_samples_leaf=2,
    random_state=42
)

rf_model.fit(
    X_train,
    y_train
)

rf_pred = rf_model.predict(
    X_test
)

# --------------------------------------------------
# 7. CALCULATE ERRORS
# --------------------------------------------------

linear_mae = mean_absolute_error(
    y_test,
    linear_pred
)

linear_rmse = np.sqrt(
    mean_squared_error(
        y_test,
        linear_pred
    )
)

rf_mae = mean_absolute_error(
    y_test,
    rf_pred
)

rf_rmse = np.sqrt(
    mean_squared_error(
        y_test,
        rf_pred
    )
)

# --------------------------------------------------
# 8. MODEL COMPARISON
# --------------------------------------------------

comparison = pd.DataFrame({
    "Model": [
        "Linear Regression",
        "Random Forest"
    ],
    "MAE": [
        linear_mae,
        rf_mae
    ],
    "RMSE": [
        linear_rmse,
        rf_rmse
    ]
})

print("\nMODEL COMPARISON")
print(comparison)

comparison.to_csv(
    "improved_model_comparison.csv",
    index=False
)

# --------------------------------------------------
# 9. SAVE TEST PREDICTIONS
# --------------------------------------------------

results = test_data[
    [
        "segment_id",
        "date",
        "shoreline_position_m"
    ]
].copy()

results["Linear_Regression_Prediction"] = linear_pred

results["Random_Forest_Prediction"] = rf_pred

results["Linear_Absolute_Error"] = abs(
    results["shoreline_position_m"]
    - results["Linear_Regression_Prediction"]
)

results["RF_Absolute_Error"] = abs(
    results["shoreline_position_m"]
    - results["Random_Forest_Prediction"]
)

results.to_csv(
    "improved_model_validation_results.csv",
    index=False
)

# --------------------------------------------------
# 10. BEST MODEL
# --------------------------------------------------

if linear_mae < rf_mae:

    print("\nBest model by MAE: Linear Regression")

else:

    print("\nBest model by MAE: Random Forest")

print("\nValidation completed successfully!")

print("Saved improved_model_comparison.csv")
print("Saved improved_model_validation_results.csv")
