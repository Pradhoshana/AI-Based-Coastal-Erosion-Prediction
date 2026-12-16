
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


# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Coastal Erosion Monitoring System",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM DASHBOARD DESIGN
# =========================================================
st.markdown("""
<style>
    .stApp {
        background-color: #f3f7fc;
    }

    .main-header {
        background: linear-gradient(110deg, #082c55, #1266a8);
        padding: 25px 30px;
        border-radius: 15px;
        margin-bottom: 20px;
        color: white;
    }

    .main-header h1 {
        color: white;
        font-size: 30px;
        margin-bottom: 8px;
    }

    .main-header p {
        color: #e0efff;
        font-size: 15px;
        margin-bottom: 0;
    }

    .section-header {
        background: linear-gradient(90deg, #103d6b, #176ca8);
        color: white;
        padding: 11px 16px;
        border-radius: 9px;
        font-size: 19px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .info-card {
        background: white;
        border: 1px solid #d8e5f3;
        border-radius: 12px;
        padding: 17px;
        min-height: 105px;
        box-shadow: 0 2px 7px rgba(20, 60, 100, 0.06);
    }

    .info-label {
        color: #53677d;
        font-size: 13px;
        font-weight: 600;
    }

    .info-value {
        color: #103d6b;
        font-size: 25px;
        font-weight: 750;
        margin-top: 8px;
    }

    .info-subtitle {
        color: #718096;
        font-size: 12px;
        margin-top: 5px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #d8e5f3;
        padding: 15px;
        border-radius: 10px;
    }

    div[data-testid="stMetricValue"] {
        color: #103d6b;
    }

    section[data-testid="stSidebar"] {
        background-color: #eaf2fb;
    }

    .footer {
        background: #0b3159;
        color: white;
        padding: 18px;
        border-radius: 10px;
        text-align: center;
        margin-top: 25px;
    }

    .small-note {
        color: #63758b;
        font-size: 12px;
    }

    h2, h3 {
        color: #123f6b;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER
# =========================================================
st.markdown("""
<div class="main-header">
    <h1>🌊 AI-Based Coastal Erosion Prediction and Monitoring System</h1>
    <p>Machine Learning Based Shoreline Monitoring, Future Prediction
    and Model Performance Analysis</p>
    <p><b>Tamil Nadu Coastline | AI-Based Shoreline Monitoring</b></p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# FILE PATHS
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HISTORICAL_FILE = os.path.join(
    BASE_DIR, "shoreline_observations.csv"
)

FUTURE_FILE = os.path.join(
    BASE_DIR, "future_erosion_predictions.csv"
)

EVALUATION_FILE = os.path.join(
    BASE_DIR, "model_evaluation_results.csv"
)

METRICS_FILE = os.path.join(
    BASE_DIR, "model_performance_metrics.csv"
)

COMPARISON_FILE = os.path.join(
    BASE_DIR, "improved_model_comparison.csv"
)

VALIDATION_FILE = os.path.join(
    BASE_DIR, "improved_model_validation_results.csv"
)


# =========================================================
# LOAD CSV FILES
# =========================================================
@st.cache_data
def load_csv(file_path):
    if os.path.exists(file_path):
        try:
            return pd.read_csv(file_path)
        except Exception as error:
            return pd.DataFrame()

    return pd.DataFrame()


historical_df = load_csv(HISTORICAL_FILE)
future_df = load_csv(FUTURE_FILE)
evaluation_df = load_csv(EVALUATION_FILE)
metrics_df = load_csv(METRICS_FILE)
comparison_df = load_csv(COMPARISON_FILE)
validation_df = load_csv(VALIDATION_FILE)


# =========================================================
# DATA CLEANING
# =========================================================
if historical_df.empty:
    st.error(
        "Historical data file is missing or empty: "
        "shoreline_observations.csv"
    )
    st.stop()


required_columns = [
    "segment_id",
    "date",
    "shoreline_position_m"
]

for column in required_columns:
    if column not in historical_df.columns:
        st.error(f"Missing historical data column: {column}")
        st.stop()


historical_df["segment_id"] = (
    historical_df["segment_id"].astype(str).str.strip()
)

historical_df["date"] = pd.to_datetime(
    historical_df["date"],
    errors="coerce"
)

historical_df["shoreline_position_m"] = pd.to_numeric(
    historical_df["shoreline_position_m"],
    errors="coerce"
)

historical_df = historical_df.dropna(
    subset=[
        "segment_id",
        "date",
        "shoreline_position_m"
    ]
)

historical_df = historical_df.sort_values("date")


# Future data
if not future_df.empty:

    if "segment_id" in future_df.columns:
        future_df["segment_id"] = (
            future_df["segment_id"].astype(str).str.strip()
        )

    for column in [
        "year",
        "predicted_shoreline_position_m"
    ]:
        if column in future_df.columns:
            future_df[column] = pd.to_numeric(
                future_df[column],
                errors="coerce"
            )


# Validation column aliases
if not validation_df.empty:

    aliases = {
        "actual_position_m": "shoreline_position_m",
        "linear_regression_predicted_m":
            "Linear_Regression_Prediction",
        "random_forest_predicted_m":
            "Random_Forest_Prediction"
    }

    for old_name, new_name in aliases.items():
        if (
            old_name in validation_df.columns
            and new_name not in validation_df.columns
        ):
            validation_df.rename(
                columns={old_name: new_name},
                inplace=True
            )


if not validation_df.empty:

    if "segment_id" in validation_df.columns:
        validation_df["segment_id"] = (
            validation_df["segment_id"].astype(str).str.strip()
        )

    if "date" in validation_df.columns:
        validation_df["date"] = pd.to_datetime(
            validation_df["date"],
            errors="coerce"
        )

    for column in [
        "shoreline_position_m",
        "Linear_Regression_Prediction",
        "Random_Forest_Prediction",
        "linear_regression_error_m",
        "random_forest_error_m"
    ]:
        if column in validation_df.columns:
            validation_df[column] = pd.to_numeric(
                validation_df[column],
                errors="coerce"
            )


# Evaluation data
if not evaluation_df.empty:

    if "segment_id" in evaluation_df.columns:
        evaluation_df["segment_id"] = (
            evaluation_df["segment_id"].astype(str).str.strip()
        )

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


# Comparison data
if not comparison_df.empty:
    for column in [
        "MAE",
        "RMSE",
        "R2 Score",
        "R² Score",
        "R2",
        "R_squared"
    ]:
        if column in comparison_df.columns:
            comparison_df[column] = pd.to_numeric(
                comparison_df[column],
                errors="coerce"
            )


# =========================================================
# HELPER FUNCTIONS
# =========================================================
def section_header(title):
    st.markdown(
        f'<div class="section-header">{title}</div>',
        unsafe_allow_html=True
    )


def make_chart():
    fig, ax = plt.subplots(figsize=(10, 4.5))

    fig.patch.set_facecolor("white")
    ax.set_facecolor("#fbfdff")

    ax.grid(
        True,
        linestyle="--",
        linewidth=0.7,
        alpha=0.35
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.tick_params(
        axis="both",
        labelsize=10
    )

    return fig, ax


def show_dataframe(data):
    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )


def find_column(dataframe, possible_names):
    for name in possible_names:
        if name in dataframe.columns:
            return name

    return None


# =========================================================
# SIDEBAR
# =========================================================
st.sidebar.title("🌍 Dashboard Controls")

segments = sorted(
    historical_df["segment_id"].unique().tolist()
)

selected_segment = st.sidebar.selectbox(
    "Select Coastal Location",
    segments
)

st.sidebar.markdown("---")

st.sidebar.info(
    "AI-Based Coastal Erosion Monitoring\n\n"
    "Historical Analysis\n\n"
    "Future Prediction\n\n"
    "Model Evaluation"
)

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.cache_data.clear()
    st.rerun()


selected_historical = historical_df[
    historical_df["segment_id"] == selected_segment
].copy()

selected_historical = selected_historical.sort_values("date")


# =========================================================
# PREPARE HISTORICAL TREND
# =========================================================
historical_trend = selected_historical.copy()

historical_trend["year"] = (
    historical_trend["date"].dt.year
)

historical_trend = historical_trend.groupby(
    "year",
    as_index=False
)["shoreline_position_m"].mean()

historical_trend = historical_trend.sort_values("year")


# =========================================================
# PREPARE SELECTED FUTURE DATA
# =========================================================
selected_future = pd.DataFrame()

if (
    not future_df.empty
    and "segment_id" in future_df.columns
    and "year" in future_df.columns
    and "predicted_shoreline_position_m" in future_df.columns
):

    selected_future = future_df[
        future_df["segment_id"] == selected_segment
    ].copy()

    selected_future = selected_future.dropna(
        subset=[
            "year",
            "predicted_shoreline_position_m"
        ]
    )

    selected_future = selected_future.sort_values("year")


# =========================================================
# TOP KPI CARDS
# =========================================================
section_header("📌 Coastal Location Overview")

if not selected_historical.empty:

    first_record = selected_historical.iloc[0]
    last_record = selected_historical.iloc[-1]

    initial_position = float(
        first_record["shoreline_position_m"]
    )

    latest_position = float(
        last_record["shoreline_position_m"]
    )

    total_change = latest_position - initial_position

    year_difference = (
        last_record["date"].year
        - first_record["date"].year
    )

    annual_change = (
        total_change / year_difference
        if year_difference > 0
        else None
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="info-card">
                <div class="info-label">Initial Position</div>
                <div class="info-value">{initial_position:.2f} m</div>
                <div class="info-subtitle">First observation</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="info-card">
                <div class="info-label">Latest Position</div>
                <div class="info-value">{latest_position:.2f} m</div>
                <div class="info-subtitle">Latest observation</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="info-card">
                <div class="info-label">Total Position Change</div>
                <div class="info-value">{total_change:+.2f} m</div>
                <div class="info-subtitle">Observation period</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        annual_text = (
            f"{annual_change:+.2f} m/year"
            if annual_change is not None
            else "N/A"
        )

        st.markdown(
            f"""
            <div class="info-card">
                <div class="info-label">Average Annual Change</div>
                <div class="info-value">{annual_text}</div>
                <div class="info-subtitle">Based on available records</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.caption(
        "Position change is not automatically equivalent to erosion. "
        "Its interpretation depends on the shoreline reference direction."
    )


# =========================================================
# 1. HISTORICAL SHORELINE ANALYSIS
# =========================================================
section_header("1. 📊 Historical Shoreline Analysis")

st.subheader(
    f"Historical Shoreline Observations — {selected_segment}"
)

if not historical_trend.empty:

    fig, ax = make_chart()

    ax.plot(
        historical_trend["year"],
        historical_trend["shoreline_position_m"],
        color="#1266cc",
        marker="o",
        markersize=8,
        linewidth=2.8,
        label="Observed Shoreline"
    )

    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Shoreline Position (m)", fontsize=11)
    ax.set_title(
        f"Year-wise Shoreline Trend — {selected_segment}",
        fontsize=13,
        fontweight="bold"
    )

    ax.legend()
    ax.set_xticks(historical_trend["year"].tolist())

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

else:
    st.info("Historical trend data is unavailable.")

with st.expander("View Historical Data Table"):
    show_dataframe(selected_historical)


# =========================================================
# 2. FUTURE SHORELINE PREDICTION
# =========================================================
section_header("2. 🔮 Future Shoreline Predictions")

if not selected_future.empty:

    st.subheader(
        f"Future Prediction — {selected_segment}"
    )

    fig, ax = make_chart()

    ax.plot(
        selected_future["year"],
        selected_future["predicted_shoreline_position_m"],
        color="#e53935",
        marker="s",
        markersize=8,
        linewidth=2.8,
        linestyle="--",
        label="Predicted Shoreline"
    )

    ax.set_xlabel("Prediction Year", fontsize=11)
    ax.set_ylabel("Predicted Shoreline Position (m)", fontsize=11)

    ax.set_title(
        f"Future Shoreline Prediction — {selected_segment}",
        fontsize=13,
        fontweight="bold"
    )

    ax.legend()
    ax.set_xticks(selected_future["year"].tolist())

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    with st.expander("View Future Prediction Data"):
        show_dataframe(selected_future)

else:
    st.warning(
        "No future prediction records available for this location."
    )


# =========================================================
# 3. HISTORICAL + FUTURE COMBINED TREND
# =========================================================
section_header("3. 📈 Historical and Future Combined Trend")

if (
    not historical_trend.empty
    and not selected_future.empty
):

    fig, ax = make_chart()

    ax.plot(
        historical_trend["year"],
        historical_trend["shoreline_position_m"],
        color="#1266cc",
        marker="o",
        markersize=8,
        linewidth=2.8,
        label="Historical Observations"
    )

    ax.plot(
        selected_future["year"],
        selected_future["predicted_shoreline_position_m"],
        color="#e53935",
        marker="s",
        markersize=8,
        linewidth=2.8,
        linestyle="--",
        label="Future Trend Estimates"
    )

    last_historical_year = int(
        historical_trend["year"].max()
    )

    ax.axvline(
        x=last_historical_year,
        color="#555555",
        linestyle=":",
        linewidth=1.8,
        label="Historical / Prediction Boundary"
    )

    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Shoreline Position (m)", fontsize=11)

    ax.set_title(
        f"Historical and Future Trend — {selected_segment}",
        fontsize=13,
        fontweight="bold"
    )

    ax.legend(loc="best")

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.info(
        "Historical values represent available observations. "
        "Future values are model-generated estimates and are not "
        "independently validated satellite observations."
    )

else:
    st.info(
        "Both historical and future data are required "
        "to display the combined trend."
    )


# =========================================================
# 4. SHORELINE CHANGE ANALYSIS
# =========================================================
section_header("4. 📉 Shoreline Change Analysis")

if len(selected_historical) >= 2:

    first_position = float(
        selected_historical.iloc[0]["shoreline_position_m"]
    )

    last_position = float(
        selected_historical.iloc[-1]["shoreline_position_m"]
    )

    total_change = last_position - first_position

    first_year = selected_historical.iloc[0]["date"].year
    last_year = selected_historical.iloc[-1]["date"].year

    year_difference = last_year - first_year

    annual_change = (
        total_change / year_difference
        if year_difference > 0
        else None
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Initial Position",
        f"{first_position:.2f} m"
    )

    col2.metric(
        "Latest Position",
        f"{last_position:.2f} m"
    )

    col3.metric(
        "Total Change",
        f"{total_change:+.2f} m"
    )

    if annual_change is not None:
        st.metric(
            "Average Annual Position Change",
            f"{annual_change:+.2f} m/year"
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

else:
    st.info(
        "At least two historical observations are required "
        "for shoreline change analysis."
    )


# =========================================================
# 5. MODEL PERFORMANCE METRICS
# =========================================================
section_header("5. 📊 Model Performance Metrics")

if not metrics_df.empty:

    show_dataframe(metrics_df)

    metric_name_column = find_column(
        metrics_df,
        ["Metric", "metric", "Metric Name"]
    )

    metric_value_column = find_column(
        metrics_df,
        ["Value", "value", "Score"]
    )

    if metric_name_column and metric_value_column:

        metric_values = {}

        for _, row in metrics_df.iterrows():

            name = str(row[metric_name_column]).strip().upper()

            value = pd.to_numeric(
                row[metric_value_column],
                errors="coerce"
            )

            if pd.notna(value):
                metric_values[name] = float(value)

        col1, col2, col3 = st.columns(3)

        mae = metric_values.get("MAE")
        rmse = metric_values.get("RMSE")
        r2 = metric_values.get("R2 SCORE")

        if r2 is None:
            r2 = metric_values.get("R² SCORE")

        if mae is not None:
            col1.metric("MAE", f"{mae:.4f} m")

        if rmse is not None:
            col2.metric("RMSE", f"{rmse:.4f} m")

        if r2 is not None:
            col3.metric("R² Score", f"{r2:.4f}")

    st.caption(
        "Metrics are displayed from the saved performance file. "
        "Check the associated model and validation procedure before "
        "using them as final performance claims."
    )

else:
    st.info("Model performance metrics file is not available.")


# =========================================================
# 6. IMPROVED MODEL COMPARISON
# =========================================================
section_header("6. 🤖 Improved Model Comparison")

if not comparison_df.empty:

    show_dataframe(comparison_df)

    if (
        "Model" in comparison_df.columns
        and "MAE" in comparison_df.columns
        and "RMSE" in comparison_df.columns
    ):

        plot_comparison = comparison_df.copy()

        plot_comparison["MAE"] = pd.to_numeric(
            plot_comparison["MAE"],
            errors="coerce"
        )

        plot_comparison["RMSE"] = pd.to_numeric(
            plot_comparison["RMSE"],
            errors="coerce"
        )

        plot_comparison = plot_comparison.dropna(
            subset=["MAE", "RMSE"]
        )

        if not plot_comparison.empty:

            best_model = plot_comparison.loc[
                plot_comparison["MAE"].idxmin(),
                "Model"
            ]

            st.success(
                f"Best model based on MAE: {best_model}"
            )

            fig, ax = make_chart()

            x = list(range(len(plot_comparison)))
            width = 0.34

            ax.bar(
                [i - width / 2 for i in x],
                plot_comparison["MAE"],
                width,
                label="MAE",
                color="#1976d2"
            )

            ax.bar(
                [i + width / 2 for i in x],
                plot_comparison["RMSE"],
                width,
                label="RMSE",
                color="#ff9800"
            )

            ax.set_xticks(x)
            ax.set_xticklabels(
                plot_comparison["Model"].astype(str).tolist()
            )

            ax.set_ylabel("Error (m)")
            ax.set_title(
                "Model Comparison — MAE and RMSE",
                fontweight="bold"
            )

            ax.legend()

            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

else:
    st.info("Improved model comparison file is not available.")


# =========================================================
# 7. IMPROVED MODEL VALIDATION
# =========================================================
section_header("7. 🔍 Improved Model Validation")

actual_col = "shoreline_position_m"
linear_col = "Linear_Regression_Prediction"
forest_col = "Random_Forest_Prediction"

required_validation_columns = [
    actual_col,
    linear_col,
    forest_col
]

if (
    not validation_df.empty
    and all(
        column in validation_df.columns
        for column in required_validation_columns
    )
):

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
        validation_segment = validation_segment.dropna(
            subset=["date"]
        ).sort_values("date")

    if not validation_segment.empty:

        st.subheader(
            f"Actual vs Predicted — {selected_segment}"
        )

        fig, ax = make_chart()

        if "date" in validation_segment.columns:
            x_values = validation_segment["date"].dt.strftime(
                "%Y"
            ).tolist()
            x_label = "Validation Year"
        else:
            x_values = list(
                range(1, len(validation_segment) + 1)
            )
            x_label = "Validation Record"

        ax.plot(
            x_values,
            validation_segment[actual_col],
            color="#1565c0",
            marker="o",
            markersize=9,
            linewidth=3,
            linestyle="-",
            label="Actual"
        )

        ax.plot(
            x_values,
            validation_segment[linear_col],
            color="#ef8c00",
            marker="s",
            markersize=8,
            linewidth=2.5,
            linestyle="-",
            label="Linear Regression"
        )

        ax.plot(
            x_values,
            validation_segment[forest_col],
            color="#168447",
            marker="^",
            markersize=8,
            linewidth=2.5,
            linestyle="-",
            label="Random Forest"
        )

        ax.set_xlabel(x_label)
        ax.set_ylabel("Shoreline Position (m)")

        ax.set_title(
            f"Model Validation — {selected_segment}",
            fontweight="bold"
        )

        ax.legend(loc="best")

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

        with st.expander("View Validation Data"):
            show_dataframe(validation_segment)

    else:
        st.info(
            "No validation records are available "
            "for the selected location."
        )

else:
    st.warning(
        "Validation data is unavailable or required prediction "
        "columns are missing."
    )


# =========================================================
# 8. ALL LOCATIONS VALIDATION
# =========================================================
section_header("8. 📍 All Locations — Model Validation")

if (
    not validation_df.empty
    and all(
        column in validation_df.columns
        for column in [
            "segment_id",
            "date",
            actual_col,
            linear_col,
            forest_col
        ]
    )
):

    full_validation = validation_df.copy()

    full_validation = full_validation.dropna(
        subset=[
            "segment_id",
            "date",
            actual_col,
            linear_col,
            forest_col
        ]
    )

    full_validation = full_validation.sort_values(
        ["segment_id", "date"]
    )

    if not full_validation.empty:

        st.subheader(
            "All Locations — Actual vs Predicted"
        )

        fig, ax = make_chart()

        labels = [
            f"{row['segment_id']} - {row['date'].year}"
            for _, row in full_validation.iterrows()
        ]

        positions = list(range(len(full_validation)))
        width = 0.25

        ax.bar(
            [x - width for x in positions],
            full_validation[actual_col],
            width,
            label="Actual",
            color="#1565c0"
        )

        ax.bar(
            positions,
            full_validation[linear_col],
            width,
            label="Linear Regression",
            color="#ef8c00"
        )

        ax.bar(
            [x + width for x in positions],
            full_validation[forest_col],
            width,
            label="Random Forest",
            color="#168447"
        )

        ax.set_xticks(positions)
        ax.set_xticklabels(
            labels,
            rotation=35,
            ha="right"
        )

        ax.set_ylabel("Shoreline Position (m)")
        ax.set_title(
            "All Locations — Validation Comparison",
            fontweight="bold"
        )

        ax.legend()

        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

else:
    st.info(
        "All-location validation data is not available."
    )


# =========================================================
# 9. ORIGINAL ACTUAL VS PREDICTED EVALUATION
# =========================================================
section_header("9. 📌 Original Actual vs Predicted Evaluation")

if not evaluation_df.empty:

    required_eval_columns = [
        "segment_id",
        "date",
        "shoreline_position_m",
        "predicted_position_m"
    ]

    if all(
        column in evaluation_df.columns
        for column in required_eval_columns
    ):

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

        evaluation_segment = evaluation_segment.sort_values(
            "date"
        )

        if not evaluation_segment.empty:

            fig, ax = make_chart()

            ax.plot(
                evaluation_segment["date"],
                evaluation_segment["shoreline_position_m"],
                color="#1565c0",
                marker="o",
                linewidth=2.8,
                markersize=8,
                label="Actual Shoreline"
            )

            ax.plot(
                evaluation_segment["date"],
                evaluation_segment["predicted_position_m"],
                color="#e53935",
                marker="s",
                linestyle="--",
                linewidth=2.8,
                markersize=8,
                label="Predicted Shoreline"
            )

            ax.set_xlabel("Date")
            ax.set_ylabel("Shoreline Position (m)")

            ax.set_title(
                f"Original Actual vs Predicted — {selected_segment}",
                fontweight="bold"
            )

            ax.legend()

            fig.autofmt_xdate()

            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

            with st.expander("View Original Evaluation Data"):
                show_dataframe(evaluation_segment)

        else:
            st.info(
                "No original evaluation records for this location."
            )

    else:
        st.warning(
            "Original evaluation CSV columns do not match "
            "the expected format."
        )

else:
    st.info(
        "Original model evaluation CSV is not available."
    )


# =========================================================
# 10. TAMIL NADU COASTAL MONITORING MAP
# =========================================================
section_header("10. 🗺️ Tamil Nadu Coastal Monitoring Map")

st.write(
    "Interactive map showing the selected coastal monitoring "
    "locations and preliminary shoreline position-change indicators."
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

            year_difference = last_year - first_year

            if year_difference > 0:

                annual_change = (
                    last_position - first_position
                ) / year_difference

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

        annual_text = (
            f"{annual_change:.2f} m/year"
            if annual_change is not None
            else "N/A"
        )

        popup_text = f"""
        <b>Location:</b> {location_name}<br>
        <b>Indicator:</b> {indicator_text}<br>
        <b>Annual Position Change:</b> {annual_text}
        """

        folium.Marker(
            location=[
                coordinates["latitude"],
                coordinates["longitude"]
            ],
            popup=folium.Popup(
                popup_text,
                max_width=300
            ),
            tooltip=location_name,
            icon=folium.Icon(
                color=marker_color,
                icon="info-sign"
            )
        ).add_to(coastal_map)

    st_folium(
        coastal_map,
        width=None,
        height=550,
        returned_objects=[]
    )

    st.markdown("""
    **Map Indicator Legend**

    - 🔴 Red: Higher observed annual position change
    - 🟠 Orange: Moderate observed annual position change
    - 🟢 Green: Lower observed annual position change
    - 🔵 Blue: Insufficient historical observations
    """)

    st.caption(
        "These colors indicate the magnitude of observed position change, "
        "not a scientifically validated erosion-risk classification. "
        "Erosion-risk mapping requires directional shoreline movement, "
        "environmental variables and validation."
    )

else:
    st.warning(
        "Interactive map libraries are not installed. "
        "Run: pip install folium streamlit-folium"
    )


# =========================================================
# 11. COASTAL LOCATION COORDINATES
# =========================================================
section_header("11. 📍 Tamil Nadu Coastal Locations")

location_data = pd.DataFrame({
    "Location": [
        "Chennai",
        "Cuddalore",
        "Nagapattinam"
    ],
    "Latitude": [
        13.0827,
        11.7480,
        10.7672
    ],
    "Longitude": [
        80.2707,
        79.7714,
        79.8449
    ]
})

show_dataframe(location_data)


# =========================================================
# 12. SCIENTIFIC TREND ANALYSIS
# =========================================================
section_header("12. 📉 Scientific Trend Analysis")

if len(historical_trend) >= 2:

    st.subheader(
        f"Year-wise Shoreline Trend — {selected_segment}"
    )

    show_dataframe(historical_trend)

    first_value = float(
        historical_trend.iloc[0]["shoreline_position_m"]
    )

    last_value = float(
        historical_trend.iloc[-1]["shoreline_position_m"]
    )

    first_year = int(
        historical_trend.iloc[0]["year"]
    )

    last_year = int(
        historical_trend.iloc[-1]["year"]
    )

    total_trend_change = last_value - first_value

    average_trend_change = (
        total_trend_change / (last_year - first_year)
        if last_year > first_year
        else None
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Shoreline Position Change",
        f"{total_trend_change:+.2f} m"
    )

    if average_trend_change is not None:
        col2.metric(
            "Average Annual Position Change",
            f"{average_trend_change:+.2f} m/year"
        )

    fig, ax = make_chart()

    ax.plot(
        historical_trend["year"],
        historical_trend["shoreline_position_m"],
        color="#1266cc",
        marker="o",
        markersize=9,
        linewidth=3,
        label="Observed Shoreline Trend"
    )

    ax.set_xlabel("Year")
    ax.set_ylabel("Shoreline Position (m)")

    ax.set_title(
        f"Scientific Trend Analysis — {selected_segment}",
        fontweight="bold"
    )

    ax.legend()

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.download_button(
        "📥 Download Trend Analysis CSV",
        historical_trend.to_csv(index=False),
        f"{selected_segment}_shoreline_trend.csv",
        "text/csv"
    )

else:
    st.info(
        "Trend analysis requires at least two historical years."
    )


# =========================================================
# 13. DOWNLOAD REPORTS
# =========================================================
section_header("13. 📥 Download Reports")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        "📥 Download Historical Data",
        historical_df.to_csv(index=False),
        "historical_shoreline_data.csv",
        "text/csv",
        use_container_width=True
    )

    if not future_df.empty:

        st.download_button(
            "📥 Download Future Predictions",
            future_df.to_csv(index=False),
            "future_shoreline_predictions.csv",
            "text/csv",
            use_container_width=True
        )

    if not evaluation_df.empty:

        st.download_button(
            "📥 Download Original Evaluation",
            evaluation_df.to_csv(index=False),
            "model_evaluation_results.csv",
            "text/csv",
            use_container_width=True
        )

with col2:

    if not metrics_df.empty:

        st.download_button(
            "📥 Download Performance Metrics",
            metrics_df.to_csv(index=False),
            "model_performance_metrics.csv",
            "text/csv",
            use_container_width=True
        )

    if not comparison_df.empty:

        st.download_button(
            "📥 Download Model Comparison",
            comparison_df.to_csv(index=False),
            "improved_model_comparison.csv",
            "text/csv",
            use_container_width=True
        )

    if not validation_df.empty:

        st.download_button(
            "📥 Download Model Validation",
            validation_df.to_csv(index=False),
            "improved_model_validation_results.csv",
            "text/csv",
            use_container_width=True
        )


# =========================================================
# FOOTER
# =========================================================
st.markdown("---")

st.markdown("""
<div class="footer">
    <b>🌊 AI-Based Coastal Erosion Prediction and Monitoring System</b>
    <br><br>
    Tamil Nadu Coastline | Machine Learning Project
    <br><br>
    <span style="font-size:12px;">
    This dashboard presents data-driven shoreline position analysis
    and model-generated trend estimates. Reliable coastal erosion
    assessment requires sufficient real-world shoreline observations,
    validated geospatial reference information and environmental data.
    </span>
</div>
""", unsafe_allow_html=True)
