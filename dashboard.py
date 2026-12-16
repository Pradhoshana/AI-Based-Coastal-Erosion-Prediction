import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# Interactive map libraries
try:
    import folium
    from streamlit_folium import st_folium
    MAP_AVAILABLE = True
except ImportError:
    MAP_AVAILABLE = False


# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="AI-Based Coastal Erosion Monitoring",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 AI-Based Coastal Erosion Prediction and Monitoring System")

st.markdown(
    "Machine Learning based shoreline monitoring, future prediction "
    "and model performance analysis."
)

st.caption("Tamil Nadu Coastline | AI-Based Shoreline Monitoring")


# ==========================================
# FILE PATHS
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HISTORICAL_FILE = os.path.join(BASE_DIR, "shoreline_observations.csv")
FUTURE_FILE = os.path.join(BASE_DIR, "future_erosion_predictions.csv")
EVALUATION_FILE = os.path.join(BASE_DIR, "model_evaluation_results.csv")
METRICS_FILE = os.path.join(BASE_DIR, "model_performance_metrics.csv")
COMPARISON_FILE = os.path.join(BASE_DIR, "improved_model_comparison.csv")
VALIDATION_FILE = os.path.join(BASE_DIR, "improved_model_validation_results.csv")


# ==========================================
# LOAD CSV FILES
# ==========================================
@st.cache_data
def load_csv(file_path):
    if os.path.exists(file_path):
        try:
            return pd.read_csv(file_path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


historical_df = load_csv(HISTORICAL_FILE)
future_df = load_csv(FUTURE_FILE)
evaluation_df = load_csv(EVALUATION_FILE)
metrics_df = load_csv(METRICS_FILE)
comparison_df = load_csv(COMPARISON_FILE)
validation_df = load_csv(VALIDATION_FILE)


# ==========================================
# COLUMN NAME NORMALIZATION
# ==========================================
if not validation_df.empty:

    aliases = {
        "actual_position_m": "shoreline_position_m",
        "linear_regression_predicted_m": "Linear_Regression_Prediction",
        "random_forest_predicted_m": "Random_Forest_Prediction"
    }

    for old, new in aliases.items():
        if old in validation_df.columns and new not in validation_df.columns:
            validation_df.rename(columns={old: new}, inplace=True)


# ==========================================
# CHECK HISTORICAL DATA
# ==========================================
if historical_df.empty:
    st.error("Historical data file not found or empty!")
    st.info("Required file: shoreline_observations.csv")
    st.stop()


required_historical_columns = [
    "segment_id",
    "date",
    "shoreline_position_m"
]

for column in required_historical_columns:
    if column not in historical_df.columns:
        st.error(f"Missing column in historical data: {column}")
        st.stop()


historical_df["segment_id"] = historical_df["segment_id"].astype(str)

historical_df["date"] = pd.to_datetime(
    historical_df["date"],
    errors="coerce"
)

historical_df["shoreline_position_m"] = pd.to_numeric(
    historical_df["shoreline_position_m"],
    errors="coerce"
)

historical_df = historical_df.dropna(
    subset=["segment_id", "date", "shoreline_position_m"]
)

historical_df = historical_df.sort_values("date")


# ==========================================
# CLEAN FUTURE DATA
# ==========================================
if not future_df.empty:

    if "segment_id" in future_df.columns:
        future_df["segment_id"] = future_df["segment_id"].astype(str)

    if "year" in future_df.columns:
        future_df["year"] = pd.to_numeric(
            future_df["year"],
            errors="coerce"
        )

    if "predicted_shoreline_position_m" in future_df.columns:
        future_df["predicted_shoreline_position_m"] = pd.to_numeric(
            future_df["predicted_shoreline_position_m"],
            errors="coerce"
        )

    future_df = future_df.dropna(
        subset=["year", "predicted_shoreline_position_m"]
    )


# ==========================================
# CLEAN VALIDATION DATA
# ==========================================
if not validation_df.empty:

    if "segment_id" in validation_df.columns:
        validation_df["segment_id"] = validation_df["segment_id"].astype(str)

    if "date" in validation_df.columns:
        validation_df["date"] = pd.to_datetime(
            validation_df["date"],
            errors="coerce"
        )

    numeric_validation_columns = [
        "shoreline_position_m",
        "Linear_Regression_Prediction",
        "Random_Forest_Prediction",
        "linear_regression_error_m",
        "random_forest_error_m"
    ]

    for column in numeric_validation_columns:
        if column in validation_df.columns:
            validation_df[column] = pd.to_numeric(
                validation_df[column],
                errors="coerce"
            )


# ==========================================
# CLEAN COMPARISON DATA
# ==========================================
if not comparison_df.empty:

    for column in ["MAE", "RMSE", "R2 Score", "R² Score", "R2"]:
        if column in comparison_df.columns:
            comparison_df[column] = pd.to_numeric(
                comparison_df[column],
                errors="coerce"
            )


# ==========================================
# CLEAN ORIGINAL EVALUATION DATA
# ==========================================
if not evaluation_df.empty:

    if "segment_id" in evaluation_df.columns:
        evaluation_df["segment_id"] = evaluation_df["segment_id"].astype(str)

    if "date" in evaluation_df.columns:
        evaluation_df["date"] = pd.to_datetime(
            evaluation_df["date"],
            errors="coerce"
        )

    for column in [
        "shoreline_position_m",
        "predicted_position_m"
    ]:
        if column in evaluation_df.columns:
            evaluation_df[column] = pd.to_numeric(
                evaluation_df[column],
                errors="coerce"
            )


# ==========================================
# SIDEBAR CONTROLS
# ==========================================
st.sidebar.header("🌍 Dashboard Controls")

segments = sorted(
    historical_df["segment_id"].astype(str).unique()
)

selected_segment = st.sidebar.selectbox(
    "Select Coastal Location",
    segments
)

st.sidebar.markdown("---")

st.sidebar.info(
    "AI-Based Coastal Erosion Monitoring\n\n"
    "Historical Analysis | Future Prediction | ML Evaluation"
)

selected_historical = historical_df[
    historical_df["segment_id"] == selected_segment
].copy()

selected_historical = selected_historical.sort_values("date")


# ==========================================
# 1. HISTORICAL SHORELINE ANALYSIS
# ==========================================
st.header("📊 Historical Shoreline Analysis")

st.subheader(f"Historical Shoreline - {selected_segment}")

st.dataframe(
    selected_historical,
    use_container_width=True,
    hide_index=True
)

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    selected_historical["date"].dt.year,
    selected_historical["shoreline_position_m"],
    marker="o",
    linewidth=2,
    color="blue",
    label="Observed Shoreline"
)

ax.set_xlabel("Year")
ax.set_ylabel("Shoreline Position (m)")
ax.set_title(f"Historical Shoreline - {selected_segment}")
ax.grid(True, alpha=0.3)
ax.legend()

st.pyplot(fig)
plt.close(fig)


# ==========================================
# 2. FUTURE SHORELINE PREDICTIONS
# ==========================================
st.header("🔮 Future Shoreline Predictions")

if not future_df.empty:

    required_future_columns = [
        "segment_id",
        "year",
        "predicted_shoreline_position_m"
    ]

    if all(col in future_df.columns for col in required_future_columns):

        selected_future = future_df[
            future_df["segment_id"] == selected_segment
        ].copy()

        selected_future = selected_future.sort_values("year")

        if not selected_future.empty:

            st.subheader(f"Future Prediction Data - {selected_segment}")

            st.dataframe(
                selected_future,
                use_container_width=True,
                hide_index=True
            )

            fig, ax = plt.subplots(figsize=(12, 5))

            ax.plot(
                selected_future["year"],
                selected_future["predicted_shoreline_position_m"],
                marker="o",
                linestyle="--",
                linewidth=2,
                color="red",
                label="Predicted Shoreline"
            )

            ax.set_xlabel("Year")
            ax.set_ylabel("Predicted Shoreline Position (m)")
            ax.set_title(f"Future Prediction - {selected_segment}")
            ax.grid(True, alpha=0.3)
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

        else:
            st.info("No future predictions available for this location.")

    else:
        st.warning("Future prediction CSV columns are missing.")

else:
    st.warning("Future prediction CSV file is not available.")


# ==========================================
# 3. HISTORICAL + FUTURE COMBINED TREND
# ==========================================
st.header("📈 Historical and Future Combined Trend")

if not future_df.empty:

    selected_future = future_df[
        future_df["segment_id"] == selected_segment
    ].copy()

    if not selected_future.empty:

        historical_plot = selected_historical.copy()

        historical_plot["year"] = historical_plot["date"].dt.year

        historical_plot = historical_plot.groupby(
            "year",
            as_index=False
        )["shoreline_position_m"].mean()

        future_plot = selected_future[
            ["year", "predicted_shoreline_position_m"]
        ].copy()

        fig, ax = plt.subplots(figsize=(12, 5))

        ax.plot(
            historical_plot["year"],
            historical_plot["shoreline_position_m"],
            marker="o",
            linewidth=2,
            color="blue",
            label="Historical Observations"
        )

        ax.plot(
            future_plot["year"],
            future_plot["predicted_shoreline_position_m"],
            marker="s",
            linestyle="--",
            linewidth=2,
            color="red",
            label="Future Trend Estimates"
        )

        ax.axvline(
            x=2025,
            color="gray",
            linestyle=":",
            label="Historical / Prediction Boundary"
        )

        ax.set_xlabel("Year")
        ax.set_ylabel("Shoreline Position (m)")
        ax.set_title(f"Historical and Future Trend - {selected_segment}")
        ax.grid(True, alpha=0.3)
        ax.legend()

        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "Future values are trend-based estimates generated by the "
            "current model workflow. They are not independently validated "
            "satellite-based erosion forecasts."
        )


# ==========================================
# 4. SHORELINE CHANGE ANALYSIS
# ==========================================
st.header("📉 Shoreline Change Analysis")

if len(selected_historical) >= 2:

    first_record = selected_historical.iloc[0]
    last_record = selected_historical.iloc[-1]

    first_position = float(first_record["shoreline_position_m"])
    last_position = float(last_record["shoreline_position_m"])

    first_year = first_record["date"].year
    last_year = last_record["date"].year

    total_change = last_position - first_position
    year_difference = last_year - first_year

    annual_change = (
        total_change / year_difference
        if year_difference > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Initial Shoreline Position",
        f"{first_position:.2f} m"
    )

    col2.metric(
        "Latest Shoreline Position",
        f"{last_position:.2f} m"
    )

    col3.metric(
        "Total Position Change",
        f"{total_change:.2f} m"
    )

    st.metric(
        "Average Annual Position Change",
        f"{annual_change:.2f} m/year"
    )

    if total_change < 0:
        st.warning(
            "Shoreline position decreased during the observation period. "
            "This may indicate erosion depending on the reference direction."
        )

    elif total_change > 0:
        st.success(
            "Shoreline position increased during the observation period. "
            "This may indicate accretion depending on the reference direction."
        )

    else:
        st.info("No net shoreline position change was observed.")

    st.caption(
        "Position change alone cannot confirm erosion or accretion. "
        "Interpretation depends on the shoreline reference direction."
    )

else:
    st.info("At least two historical records are needed for change analysis.")


# ==========================================
# 5. MODEL PERFORMANCE METRICS
# ==========================================
st.header("📊 Model Performance Metrics")

if not metrics_df.empty:

    st.subheader("Saved Model Performance Metrics")

    st.dataframe(
        metrics_df,
        use_container_width=True,
        hide_index=True
    )

    if "Metric" in metrics_df.columns and "Value" in metrics_df.columns:

        metric_values = {}

        for _, row in metrics_df.iterrows():

            metric_name = str(row["Metric"]).strip().upper()

            metric_value = pd.to_numeric(
                row["Value"],
                errors="coerce"
            )

            if pd.notna(metric_value):
                metric_values[metric_name] = float(metric_value)

        col1, col2, col3 = st.columns(3)

        if "MAE" in metric_values:
            col1.metric(
                "Random Forest MAE",
                f"{metric_values['MAE']:.3f} m"
            )

        if "RMSE" in metric_values:
            col2.metric(
                "Random Forest RMSE",
                f"{metric_values['RMSE']:.3f} m"
            )

        if "R2 SCORE" in metric_values:
            col3.metric(
                "Random Forest R² Score",
                f"{metric_values['R2 SCORE']:.4f}"
            )

    st.caption(
        "These metrics are from model_performance_metrics.csv. "
        "Confirm the source model and validation split before presenting "
        "them as final scientific performance results."
    )

else:
    st.info("Model performance metrics CSV is not available.")


# ==========================================
# 6. IMPROVED MODEL COMPARISON
# ==========================================
st.header("🤖 Improved Model Comparison")

if not comparison_df.empty:

    st.subheader("Linear Regression vs Random Forest")

    st.dataframe(
        comparison_df,
        use_container_width=True,
        hide_index=True
    )

    r2_column = next(
        (
            column for column in [
                "R2 Score",
                "R² Score",
                "R2",
                "R_squared"
            ]
            if column in comparison_df.columns
        ),
        None
    )

    if "Model" in comparison_df.columns and "MAE" in comparison_df.columns:

        valid_models = comparison_df.dropna(subset=["MAE"])

        if not valid_models.empty:

            best_model = valid_models.loc[
                valid_models["MAE"].idxmin(),
                "Model"
            ]

            st.success(
                f"Best model based on MAE: {best_model}"
            )

    if all(column in comparison_df.columns for column in ["Model", "MAE", "RMSE"]):

        combined_df = comparison_df.copy()

        combined_df["MAE"] = pd.to_numeric(
            combined_df["MAE"],
            errors="coerce"
        )

        combined_df["RMSE"] = pd.to_numeric(
            combined_df["RMSE"],
            errors="coerce"
        )

        if r2_column:
            combined_df[r2_column] = pd.to_numeric(
                combined_df[r2_column],
                errors="coerce"
            )

        combined_df = combined_df.dropna(
            subset=["MAE", "RMSE"]
        )

        if not combined_df.empty:

            st.subheader("Combined Model Error Comparison")

            fig, ax = plt.subplots(figsize=(12, 5))

            positions = list(range(len(combined_df)))
            bar_width = 0.35

            ax.bar(
                [position - bar_width / 2 for position in positions],
                combined_df["MAE"],
                bar_width,
                label="MAE"
            )

            ax.bar(
                [position + bar_width / 2 for position in positions],
                combined_df["RMSE"],
                bar_width,
                label="RMSE"
            )

            ax.set_xticks(positions)
            ax.set_xticklabels(combined_df["Model"])
            ax.set_ylabel("Error (m)")
            ax.set_title("Model Comparison - MAE and RMSE")
            ax.grid(axis="y", alpha=0.3)
            ax.legend()

            if r2_column:

                for position, (_, row) in enumerate(combined_df.iterrows()):

                    if pd.notna(row[r2_column]):

                        ax.text(
                            position,
                            max(row["MAE"], row["RMSE"]) + 0.15,
                            f"R² = {row[r2_column]:.4f}",
                            ha="center",
                            fontsize=9
                        )

            st.pyplot(fig)
            plt.close(fig)

else:
    st.info("Improved model comparison CSV is not available.")


# ==========================================
# 7. IMPROVED MODEL VALIDATION
# ==========================================
st.header("🔍 Improved Model Validation")

if not validation_df.empty:

    st.subheader("Validation Results")

    st.dataframe(
        validation_df,
        use_container_width=True,
        hide_index=True
    )

    actual_col = "shoreline_position_m"
    linear_col = "Linear_Regression_Prediction"
    forest_col = "Random_Forest_Prediction"

    required_validation_columns = [
        actual_col,
        linear_col,
        forest_col
    ]

    if all(column in validation_df.columns for column in required_validation_columns):

        if "segment_id" in validation_df.columns:

            validation_segment = validation_df[
                validation_df["segment_id"] == selected_segment
            ].copy()

        else:
            validation_segment = validation_df.copy()

        validation_segment = validation_segment.dropna(
            subset=required_validation_columns
        )

        if "date" in validation_segment.columns:
            validation_segment = validation_segment.sort_values("date")

        if not validation_segment.empty:

            st.subheader(f"Actual vs Predicted - {selected_segment}")

            fig, ax = plt.subplots(figsize=(12, 5))

            x = range(len(validation_segment))

            ax.plot(
                x,
                validation_segment[actual_col],
                color="blue",
                marker="o",
                linestyle="-",
                linewidth=2,
                label="Actual"
            )

            ax.plot(
                x,
                validation_segment[linear_col],
                color="orange",
                marker="s",
                linestyle="-",
                linewidth=2,
                label="Linear Regression"
            )

            ax.plot(
                x,
                validation_segment[forest_col],
                color="green",
                marker="^",
                linestyle="-",
                linewidth=2,
                label="Random Forest"
            )

            if "date" in validation_segment.columns:

                labels = validation_segment["date"].dt.year.astype(str).tolist()

                ax.set_xticks(list(x))
                ax.set_xticklabels(labels)

            ax.set_xlabel("Validation Year")
            ax.set_ylabel("Shoreline Position (m)")
            ax.set_title(f"Actual vs Predicted - {selected_segment}")
            ax.grid(True, alpha=0.3)
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

        else:
            st.info("No validation records for the selected location.")

    else:
        st.warning(
            "Validation CSV columns don't match the expected prediction "
            "column names. Check improved_model_validation_results.csv."
        )

    # ALL LOCATIONS VALIDATION
    if all(
        column in validation_df.columns
        for column in [
            "segment_id",
            "date",
            actual_col,
            linear_col,
            forest_col
        ]
    ):

        full_validation = validation_df.copy()

        full_validation = full_validation.dropna(
            subset=[actual_col, linear_col, forest_col, "date"]
        )

        full_validation = full_validation.sort_values(
            ["segment_id", "date"]
        )

        if not full_validation.empty:

            st.subheader("All Locations — Actual vs Predicted Validation")

            labels = [
                f"{row.segment_id}\n{row.date.year}"
                for row in full_validation.itertuples()
            ]

            x_positions = list(range(len(full_validation)))
            bar_width = 0.25

            fig, ax = plt.subplots(figsize=(15, 7))

            ax.bar(
                [x - bar_width for x in x_positions],
                full_validation[actual_col],
                bar_width,
                label="Actual"
            )

            ax.bar(
                x_positions,
                full_validation[linear_col],
                bar_width,
                label="Linear Regression"
            )

            ax.bar(
                [x + bar_width for x in x_positions],
                full_validation[forest_col],
                bar_width,
                label="Random Forest"
            )

            ax.set_xticks(x_positions)
            ax.set_xticklabels(labels)
            ax.set_ylabel("Shoreline Position (m)")
            ax.set_title("Validation — Actual vs Model Predictions")
            ax.grid(axis="y", alpha=0.3)
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

else:
    st.info("Improved model validation CSV is not available.")


# ==========================================
# 8. ORIGINAL ACTUAL VS PREDICTED EVALUATION
# ==========================================
st.header("📌 Original Actual vs Predicted Evaluation")

if not evaluation_df.empty:

    required_eval_columns = [
        "segment_id",
        "date",
        "shoreline_position_m",
        "predicted_position_m"
    ]

    if all(column in evaluation_df.columns for column in required_eval_columns):

        evaluation_segment = evaluation_df[
            evaluation_df["segment_id"] == selected_segment
        ].copy()

        evaluation_segment = evaluation_segment.dropna(
            subset=[
                "date",
                "shoreline_position_m",
                "predicted_position_m"
            ]
        )

        evaluation_segment = evaluation_segment.sort_values("date")

        if not evaluation_segment.empty:

            st.dataframe(
                evaluation_segment,
                use_container_width=True,
                hide_index=True
            )

            fig, ax = plt.subplots(figsize=(12, 5))

            ax.plot(
                evaluation_segment["date"],
                evaluation_segment["shoreline_position_m"],
                marker="o",
                linestyle="-",
                label="Actual Shoreline"
            )

            ax.plot(
                evaluation_segment["date"],
                evaluation_segment["predicted_position_m"],
                marker="s",
                linestyle="--",
                label="Predicted Shoreline"
            )

            ax.set_xlabel("Date")
            ax.set_ylabel("Shoreline Position (m)")
            ax.set_title(f"Original Actual vs Predicted - {selected_segment}")
            ax.grid(True, alpha=0.3)
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

        else:
            st.info("No original evaluation records for the selected location.")

    else:
        st.info(
            "Original evaluation CSV uses a different format. "
            "Improved validation results are displayed above."
        )

else:
    st.info("Original model evaluation CSV is not available.")


# ==========================================
# 9. INTERACTIVE TAMIL NADU COASTAL MAP
# ==========================================
st.header("🗺️ Tamil Nadu Coastal Monitoring Map")

st.markdown(
    "Interactive map showing selected coastal monitoring locations "
    "and a preliminary shoreline position change indicator."
)

map_locations = {
    "Chennai": {
        "latitude": 13.0827,
        "longitude": 80.2707
    },
    "Cuddalore": {
        "latitude": 11.7480,
        "longitude": 79.7714
    },
    "Nagapattinam": {
        "latitude": 10.7672,
        "longitude": 79.8449
    }
}

if MAP_AVAILABLE:

    coastal_map = folium.Map(
        location=[11.7, 80.0],
        zoom_start=6,
        tiles="OpenStreetMap",
        control_scale=True
    )

    for location_name, coordinates in map_locations.items():

        location_history = historical_df[
            historical_df["segment_id"].str.contains(
                location_name,
                case=False,
                na=False
            )
        ].sort_values("date")

        annual_change = None
        indicator_text = "Insufficient observations"
        marker_color = "blue"

        if len(location_history) >= 2:

            first_position = float(
                location_history.iloc[0]["shoreline_position_m"]
            )

            last_position = float(
                location_history.iloc[-1]["shoreline_position_m"]
            )

            first_year = location_history.iloc[0]["date"].year
            last_year = location_history.iloc[-1]["date"].year

            year_diff = last_year - first_year

            if year_diff > 0:

                annual_change = (
                    last_position - first_position
                ) / year_diff

                magnitude = abs(annual_change)

                if magnitude >= 2:
                    marker_color = "red"
                    indicator_text = "Higher position-change indicator"

                elif magnitude >= 1:
                    marker_color = "orange"
                    indicator_text = "Moderate position-change indicator"

                else:
                    marker_color = "green"
                    indicator_text = "Lower position-change indicator"

        popup_text = f"""
        <b>Location:</b> {location_name}<br>
        <b>Indicator:</b> {indicator_text}<br>
        <b>Annual Position Change:</b>
        {f'{annual_change:.2f} m/year' if annual_change is not None else 'N/A'}
        """

        folium.Marker(
            location=[
                coordinates["latitude"],
                coordinates["longitude"]
            ],
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=location_name,
            icon=folium.Icon(
                color=marker_color,
                icon="info-sign"
            )
        ).add_to(coastal_map)

    st_folium(
        coastal_map,
        width=1200,
        height=560,
        returned_objects=[]
    )

    st.markdown(
        """
        **Map Indicator Legend**

        - 🔴 Red: Higher observed annual position change
        - 🟠 Orange: Moderate observed annual position change
        - 🟢 Green: Lower observed annual position change
        - 🔵 Blue: Insufficient historical observations
        """
    )

    st.caption(
        "These colors represent a preliminary shoreline position-change "
        "indicator, not a scientifically validated erosion risk classification. "
        "Reliable erosion risk assessment requires shoreline movement direction, "
        "environmental data and validation."
    )

else:

    st.warning(
        "Interactive map libraries are not installed. "
        "Run: pip install folium streamlit-folium"
    )


# ==========================================
# 10. COASTAL LOCATION COORDINATES
# ==========================================
st.subheader("📍 Tamil Nadu Coastal Locations")

map_data = pd.DataFrame({
    "Location": ["Chennai", "Cuddalore", "Nagapattinam"],
    "Latitude": [13.0827, 11.7480, 10.7672],
    "Longitude": [80.2707, 79.7714, 79.8449]
})

st.dataframe(
    map_data,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 11. DOWNLOAD REPORTS
# ==========================================
st.header("📥 Download Reports")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "Download Historical Data CSV",
        historical_df.to_csv(index=False),
        "historical_shoreline_data.csv",
        "text/csv"
    )

    if not future_df.empty:

        st.download_button(
            "Download Future Predictions CSV",
            future_df.to_csv(index=False),
            "future_shoreline_predictions.csv",
            "text/csv"
        )

    if not evaluation_df.empty:

        st.download_button(
            "Download Original Evaluation CSV",
            evaluation_df.to_csv(index=False),
            "model_evaluation_results.csv",
            "text/csv"
        )

with col2:

    if not metrics_df.empty:

        st.download_button(
            "Download Performance Metrics CSV",
            metrics_df.to_csv(index=False),
            "model_performance_metrics.csv",
            "text/csv"
        )

    if not comparison_df.empty:

        st.download_button(
            "Download Model Comparison CSV",
            comparison_df.to_csv(index=False),
            "improved_model_comparison.csv",
            "text/csv"
        )

    if not validation_df.empty:

        st.download_button(
            "Download Model Validation CSV",
            validation_df.to_csv(index=False),
            "improved_model_validation_results.csv",
            "text/csv"
        )


# ==========================================
# 12. SCIENTIFIC TREND ANALYSIS
# ==========================================
st.header("📉 Scientific Trend Analysis")

trend_df = selected_historical.copy()

trend_df["year"] = trend_df["date"].dt.year

trend_df = trend_df.groupby(
    "year",
    as_index=False
)["shoreline_position_m"].mean()

trend_df = trend_df.sort_values("year")


if len(trend_df) >= 2:

    st.subheader(f"Year-wise Shoreline Trend - {selected_segment}")

    st.dataframe(
        trend_df,
        use_container_width=True,
        hide_index=True
    )

    first_value = trend_df.iloc[0]["shoreline_position_m"]
    last_value = trend_df.iloc[-1]["shoreline_position_m"]

    first_trend_year = trend_df.iloc[0]["year"]
    last_trend_year = trend_df.iloc[-1]["year"]

    total_trend_change = last_value - first_value

    average_trend_change = (
        total_trend_change /
        (last_trend_year - first_trend_year)
        if last_trend_year > first_trend_year
        else 0
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Shoreline Position Change",
        f"{total_trend_change:.2f} m"
    )

    col2.metric(
        "Average Annual Position Change",
        f"{average_trend_change:.2f} m/year"
    )

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(
        trend_df["year"],
        trend_df["shoreline_position_m"],
        marker="o",
        linewidth=2,
        color="blue"
    )

    ax.set_xlabel("Year")
    ax.set_ylabel("Shoreline Position (m)")
    ax.set_title(f"Shoreline Trend Analysis - {selected_segment}")
    ax.grid(True, alpha=0.3)

    st.pyplot(fig)
    plt.close(fig)

    st.download_button(
        "Download Trend Analysis CSV",
        trend_df.to_csv(index=False),
        f"{selected_segment}_shoreline_trend.csv",
        "text/csv"
    )

else:

    st.info("Trend analysis requires at least two historical years.")


# ==========================================
# FOOTER
# ==========================================
st.markdown("---")

st.caption(
    "AI-Based Coastal Erosion Prediction and Monitoring System | "
    "Machine Learning Project"
)

st.caption(
    "This dashboard presents data-driven shoreline position analysis "
    "and trend-based estimates. Reliable coastal erosion assessment "
    "requires sufficient real-world shoreline observations, validated "
    "geospatial reference information and environmental data."
)