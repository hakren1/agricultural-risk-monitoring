import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Cachapoal Agricultural Risk Monitor",
    page_icon="🌱",
    layout="wide"
)

# Header
st.title("🌱 Agricultural Drought & Water Stress Risk Monitor")
st.markdown("**Study Area:** Cachapoal Valley, O'Higgins Region, Chile (`133,807 ha` Cropland) | **Sensors:** CHIRPS Daily + Sentinel-2 L2A + Dynamic World 10m")
st.divider()

# Load or build data
@st.cache_data
def load_data():
    try:
        return pd.read_csv("data/cachapoal_drought_risk_summary.csv")
    except FileNotFoundError:
        return pd.DataFrame({
            "Risk_Class": [1, 2, 3, 4],
            "Short_Label": ["Low Risk (Irrigated)", "Moderate Stress", "High Stress", "Critical Exposure"],
            "Drought_2019_2020_ha": [46540.81, 48434.14, 36485.90, 2346.14],
            "Normal_2024_2025_ha": [98450.20, 25120.45, 9115.80, 1120.54],
            "Drought_Share_Pct": [34.78, 36.20, 27.27, 1.75],
            "Normal_Share_Pct": [73.58, 18.77, 6.81, 0.84]
        })

df = load_data()

# Sidebar controls
st.sidebar.header("⚙️ Monitoring Controls")
scenario = st.sidebar.radio(
    "Select Climate Scenario:",
    ["Megadrought Peak (2019–2020)", "Normal / Wet Recovery (2024–2025)", "Side-by-Side Comparison"]
)

selected_tiers = st.sidebar.multiselect(
    "Filter Risk Tiers:",
    options=df["Short_Label"].tolist(),
    default=df["Short_Label"].tolist()
)

df_filtered = df[df["Short_Label"].isin(selected_tiers)]

# KPI Row
col1, col2, col3, col4 = st.columns(4)
total_cropland = 133806.99
high_crit_drought = 36485.90 + 2346.14
irrigated_resilient = 46540.81

col1.metric("Total Analyzed Cropland", f"{total_cropland:,.0f} ha", "Dynamic World 10m")
col2.metric("Irrigated Resilient Core", f"{irrigated_resilient:,.0f} ha", "34.8% stable in drought")
col3.metric("High + Critical Exposure (2019–20)", f"{high_crit_drought:,.0f} ha", "29.0% of valley cropland", delta_color="inverse")
col4.metric("Winter Rain Anomaly (2019)", "-1.65 σ", "CHIRPS Z-Score deficit", delta_color="inverse")

st.divider()

# Charts Section
c1, c2 = st.columns([1.2, 1])

color_map = {
    "Low Risk (Irrigated)": "#2b83ba",
    "Moderate Stress": "#abdda4",
    "High Stress": "#fdae61",
    "Critical Exposure": "#d7191c"
}

with c1:
    if scenario == "Megadrought Peak (2019–2020)":
        fig = px.bar(
            df_filtered, x="Short_Label", y="Drought_2019_2020_ha",
            color="Short_Label", color_discrete_map=color_map,
            title="Cropland Exposure by Risk Tier — Megadrought (2019–2020)",
            labels={"Drought_2019_2020_ha": "Area (ha)", "Short_Label": "Risk Tier"},
            text_auto=".1f"
        )
    elif scenario == "Normal / Wet Recovery (2024–2025)":
        fig = px.bar(
            df_filtered, x="Short_Label", y="Normal_2024_2025_ha",
            color="Short_Label", color_discrete_map=color_map,
            title="Cropland Distribution — Normal / Recovery (2024–2025)",
            labels={"Normal_2024_2025_ha": "Area (ha)", "Short_Label": "Risk Tier"},
            text_auto=".1f"
        )
    else:
        df_melt = df_filtered.melt(
            id_vars=["Short_Label"],
            value_vars=["Drought_2019_2020_ha", "Normal_2024_2025_ha"],
            var_name="Scenario", value_name="Area_ha"
        )
        df_melt["Scenario"] = df_melt["Scenario"].replace({
            "Drought_2019_2020_ha": "Megadrought (2019–2020)",
            "Normal_2024_2025_ha": "Normal / Recovery (2024–2025)"
        })
        fig = px.bar(
            df_melt, x="Short_Label", y="Area_ha", color="Scenario", barmode="group",
            color_discrete_sequence=["#d95f02", "#1b9e77"],
            title="Regime Comparison: Megadrought vs. Normal Conditions",
            labels={"Area_ha": "Area (ha)", "Short_Label": "Risk Tier"}
        )
    fig.update_layout(showlegend=(scenario == "Side-by-Side Comparison"), height=420)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig_pie = px.pie(
        df_filtered, values="Drought_2019_2020_ha", names="Short_Label",
        color="Short_Label", color_discrete_map=color_map, hole=0.45,
        title="Proportional Share During 2019–2020 Drought"
    )
    fig_pie.update_layout(height=420)
    st.plotly_chart(fig_pie, use_container_width=True)

# Data Table & Export
st.subheader("📊 Zonal Statistics Summary Table")
st.dataframe(df_filtered, use_container_width=True)



