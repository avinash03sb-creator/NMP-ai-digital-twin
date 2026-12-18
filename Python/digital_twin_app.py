
import streamlit as st
import pandas as pd
import joblib
import altair as alt
from pathlib import Path

# ==========================================
# 1. PROJECT DIRECTORIES AND MODEL LOADING
# ==========================================

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "ML_MODELS"

heating_model = joblib.load(
    MODEL_DIR / "best_heating_duty_kw.joblib"
)

purity_model = joblib.load(
    MODEL_DIR / "best_nmp_purity.joblib"
)

# ==========================================
# 2. REFERENCE AND OPTIMIZED VALUES
# ==========================================

REFERENCE_HEATING = 147.373154
REFERENCE_PURITY = 98.3767836

MINIMUM_PURITY = 0.983768

# DWSIM-validated Candidate C at 90°C
OPTIMIZED_HEATING = 120.190710
OPTIMIZED_PURITY = 98.4185966

OPTIMIZED_SETTINGS = {
    "rr1": 8.00,
    "rr2": 0.57,
    "pressure1": 0.087,
    "pressure2": 0.080,
    "feed_temp": 90.0
}

ENERGY_SAVED = (
    REFERENCE_HEATING - OPTIMIZED_HEATING
)

OPTIMIZED_ENERGY_REDUCTION = (
    ENERGY_SAVED / REFERENCE_HEATING
) * 100

# ==========================================
# 3. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NMP AI Digital Twin",
    page_icon="⚗️",
    layout="wide"
)

st.title("⚗️ AI-Driven Digital Twin")

st.subheader(
    "Energy-Optimized Recovery of NMP from Wastewater"
)

st.write(
    "Predict distillation performance using trained "
    "machine learning surrogate models."
)

st.divider()

# ==========================================
# 4. OPERATING CONDITIONS
# ==========================================

st.header("1. Enter Operating Conditions")

if st.button("Load Final Optimized Settings"):

    for key, value in OPTIMIZED_SETTINGS.items():
        st.session_state[key] = value

    st.rerun()

col1, col2 = st.columns(2)

with col1:

    rr1 = st.slider(
        "DCOL-1 Reflux Ratio",
        8.0, 12.0, 10.0, 0.01,
        key="rr1"
    )

    rr2 = st.slider(
        "DCOL-2 Reflux Ratio",
        0.4, 0.6, 0.5, 0.005,
        key="rr2"
    )

    pressure1 = st.slider(
        "DCOL-1 Pressure (bar)",
        0.08, 0.12, 0.091, 0.001,
        key="pressure1"
    )

with col2:

    pressure2 = st.slider(
        "DCOL-2 Pressure (bar)",
        0.08, 0.12, 0.10, 0.001,
        key="pressure2"
    )

    feed_temp = st.slider(
        "Feed Temperature (°C)",
        70.0, 90.0, 80.0, 0.001,
        key="feed_temp"
    )

st.divider()

# ==========================================
# 5. PREDICTION
# ==========================================

if st.button(
    "Predict Process Performance",
    type="primary"
):

    input_data = pd.DataFrame([{
        "DCOL1_Reflux_Ratio": rr1,
        "DCOL2_Reflux_Ratio": rr2,
        "DCOL1_Pressure_bar": pressure1,
        "DCOL2_Pressure_bar": pressure2,
        "Feed_Temperature_C": feed_temp
    }])

    # ML model predictions

    heating = float(
        heating_model.predict(input_data)[0]
    )

    purity_fraction = float(
        purity_model.predict(input_data)[0]
    )

    purity_percent = purity_fraction * 100

    # Energy reduction

    energy_reduction = (
        (REFERENCE_HEATING - heating)
        / REFERENCE_HEATING
    ) * 100

    # ======================================
    # 6. PREDICTED PERFORMANCE
    # ======================================

    st.header("2. Predicted Performance")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Heating Duty",
        f"{heating:.3f} kW"
    )

    c2.metric(
        "NMP Purity",
        f"{purity_percent:.4f}%"
    )

    c3.metric(
        "Energy Reduction",
        f"{energy_reduction:.2f}%"
    )

    st.divider()

    # ======================================
    # 7. PURITY CONSTRAINT
    # ======================================

    st.header("3. Purity Constraint")

    if purity_fraction >= MINIMUM_PURITY:

        st.success(
            f"PASS: Predicted purity {purity_percent:.4f}% "
            f"meets the minimum requirement of "
            f"{MINIMUM_PURITY * 100:.4f}%."
        )

    else:

        st.error(
            f"FAIL: Predicted purity {purity_percent:.4f}% "
            f"is below the minimum requirement of "
            f"{MINIMUM_PURITY * 100:.4f}%."
        )

    st.info(
        "These are surrogate-model predictions. "
        "Validate promising operating conditions in DWSIM "
        "before treating them as confirmed results."
    )

    st.divider()

    # ======================================
    # 8. BASELINE VS OPTIMIZED COMPARISON
    # ======================================

    st.header("4. Baseline vs Optimized Performance")

    comparison_data = pd.DataFrame({

        "Performance Metric": [
            "Heating Duty (kW)",
            "NMP Purity (%)",
            "Energy Reduction (%)"
        ],

        "Paper Reference": [
            REFERENCE_HEATING,
            REFERENCE_PURITY,
            0.0
        ],

        "Optimized DWSIM": [
            OPTIMIZED_HEATING,
            OPTIMIZED_PURITY,
            OPTIMIZED_ENERGY_REDUCTION
        ]
    })

    st.dataframe(
        comparison_data.round(4),
        width="stretch",
        hide_index=True
    )

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Heating Energy Saved",
        f"{ENERGY_SAVED:.3f} kW"
    )

    m2.metric(
        "Energy Reduction",
        f"{OPTIMIZED_ENERGY_REDUCTION:.2f}%"
    )

    m3.metric(
        "Optimized NMP Purity",
        f"{OPTIMIZED_PURITY:.4f}%"
    )

    # ======================================
    # 9. HEATING DUTY COMPARISON CHART
    # ======================================

    st.subheader("Heating Duty Comparison")

    heating_data = pd.DataFrame({

        "Configuration": [
            "Paper Reference",
            "Optimized"
        ],

        "Heating Duty (kW)": [
            REFERENCE_HEATING,
            OPTIMIZED_HEATING
        ]
    })

    heating_chart = (
        alt.Chart(heating_data)
        .mark_bar()
        .encode(
            x=alt.X(
                "Configuration:N",
                sort=[
                    "Paper Reference",
                    "Optimized"
                ],
                title="Configuration"
            ),

            y=alt.Y(
                "Heating Duty (kW):Q",
                title="Heating Duty (kW)",
                scale=alt.Scale(domain=[0, 160])
            ),

            tooltip=[
                "Configuration",
                alt.Tooltip(
                    "Heating Duty (kW):Q",
                    format=".3f"
                )
            ]
        )
        .properties(height=400)
    )

    st.altair_chart(
        heating_chart,
        width="stretch"
    )

    # ======================================
    # 10. NMP PURITY COMPARISON CHART
    # ======================================

    st.subheader("NMP Purity Comparison")

    purity_data = pd.DataFrame({

        "Configuration": [
            "Paper Reference",
            "Optimized"
        ],

        "NMP Purity (%)": [
            REFERENCE_PURITY,
            OPTIMIZED_PURITY
        ],

        "Chart Baseline": [
            98.30,
            98.30
        ]
    })

    purity_bars = (
        alt.Chart(purity_data)
        .mark_bar()
        .encode(
            x=alt.X(
                "Configuration:N",
                sort=[
                    "Paper Reference",
                    "Optimized"
                ],
                title="Configuration"
            ),

            y=alt.Y(
                "NMP Purity (%):Q",
                title="NMP Purity (%)",
                scale=alt.Scale(
                    domain=[98.30, 98.45]
                )
            ),

            y2=alt.Y2(
                "Chart Baseline:Q"
            ),

            tooltip=[
                "Configuration",
                alt.Tooltip(
                    "NMP Purity (%):Q",
                    format=".4f"
                )
            ]
        )
    )

    minimum_line_data = pd.DataFrame({
        "Minimum Purity": [
            MINIMUM_PURITY * 100
        ]
    })

    minimum_line = (
        alt.Chart(minimum_line_data)
        .mark_rule(
            color="red",
            strokeDash=[6, 4],
            strokeWidth=2
        )
        .encode(
            y=alt.Y(
                "Minimum Purity:Q",
                title="NMP Purity (%)"
            ),

            tooltip=[
                alt.Tooltip(
                    "Minimum Purity:Q",
                    format=".4f"
                )
            ]
        )
    )

    purity_chart = (
        alt.layer(
            purity_bars,
            minimum_line
        )
        .properties(height=400)
    )

    st.altair_chart(
        purity_chart,
        width="stretch"
    )

    st.caption(
        "The dashed red line represents the minimum "
        "NMP purity requirement of 98.3768%. "
        "The vertical axis is truncated to highlight "
        "the difference between the two configurations."
    )

    st.divider()

    # ======================================
    # 11. FINAL DIGITAL TWIN SUMMARY
    # ======================================

    st.header("6. Digital Twin Summary Dashboard")

    st.write(
        "Summary of the DWSIM-validated optimized operating "
        "condition and its performance against the paper reference."
    )

    st.subheader("Key Performance Indicators")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Energy Reduction",
        f"{OPTIMIZED_ENERGY_REDUCTION:.2f}%"
    )

    k2.metric(
        "Heating Energy Saved",
        f"{ENERGY_SAVED:.3f} kW"
    )

    k3.metric(
        "NMP Purity",
        f"{OPTIMIZED_PURITY:.4f}%"
    )

    k4.metric(
        "Purity Status",
        "PASS"
    )

    st.divider()

    # Optimized operating conditions

    st.subheader("Optimized Operating Conditions")

    optimized_data = pd.DataFrame({

        "Parameter": [
            "DCOL-1 Reflux Ratio",
            "DCOL-2 Reflux Ratio",
            "DCOL-1 Pressure (bar)",
            "DCOL-2 Pressure (bar)",
            "Feed Temperature (°C)"
        ],

        "Optimized Value": [
            OPTIMIZED_SETTINGS["rr1"],
            OPTIMIZED_SETTINGS["rr2"],
            OPTIMIZED_SETTINGS["pressure1"],
            OPTIMIZED_SETTINGS["pressure2"],
            OPTIMIZED_SETTINGS["feed_temp"]
        ]
    })

    st.dataframe(
        optimized_data,
        width="stretch",
        hide_index=True
    )

    st.success(
        "The optimized configuration satisfies the "
        "minimum NMP purity requirement and achieves "
        f"{OPTIMIZED_ENERGY_REDUCTION:.2f}% lower heating "
        "duty than the paper-reference case."
    )

    st.caption(
        "Performance indicators and operating conditions "
        "in this summary are based on DWSIM-validated "
        "Candidate C at 90°C."
    )

    st.divider()

    # ======================================
    # 12. SELECTED OPERATING CONDITIONS
    # ======================================

    st.header("7. Selected Operating Conditions")

    st.dataframe(
        input_data,
        width="stretch"
    )

# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "NMP Recovery Digital Twin | "
    "DWSIM + Python + Machine Learning"
)
