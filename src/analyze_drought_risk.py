import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 1. Ensure output directories exist
os.makedirs("outputs/figures", exist_ok=True)
os.makedirs("data", exist_ok=True)

# 2. Structure Zonal Statistics from Google Earth Engine (Cachapoal Valley, Chile)
# Total Cropland Analyzed: 133,806.99 ha (Dynamic World 10m)
data = {
    "Risk_Class": [1, 2, 3, 4],
    "Tier_Label": [
        "1. Low Risk\n(Irrigated Resilient)",
        "2. Moderate\nWater Stress",
        "3. High\nWater Stress",
        "4. Critical\nDrought Exposure"
    ],
    "Short_Label": [
        "Low Risk (Irrigated)",
        "Moderate Stress",
        "High Stress",
        "Critical Exposure"
    ],
    "Drought_2019_2020_ha": [46540.81, 48434.14, 36485.90, 2346.14],
    # Baseline normal/recovered scenario (2024-2025) benchmark for comparison
    "Normal_2024_2025_ha": [98450.20, 25120.45, 9115.80, 1120.54]
}

df = pd.DataFrame(data)
total_area = df["Drought_2019_2020_ha"].sum()

df["Drought_Share_Pct"] = (df["Drought_2019_2020_ha"] / total_area) * 100
df["Normal_Share_Pct"] = (df["Normal_2024_2025_ha"] / total_area) * 100
df["Net_Change_ha"] = df["Drought_2019_2020_ha"] - df["Normal_2024_2025_ha"]

# Save structured dataset for Streamlit dashboard
df.to_csv("data/cachapoal_drought_risk_summary.csv", index=False)
print("Summary dataset saved to data/cachapoal_drought_risk_summary.csv")
print(df[["Short_Label", "Drought_2019_2020_ha",
      "Drought_Share_Pct", "Normal_Share_Pct"]])

# 3. Generate Publication-Grade Figure (300 DPI)
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=300)
fig.patch.set_facecolor("white")

colors = ["#2b83ba", "#abdda4", "#fdae61", "#d7191c"]

# Panel A: Drought Scenario Distribution (2019-2020)
bars1 = ax1.barh(df["Tier_Label"], df["Drought_2019_2020_ha"],
                 color=colors, edgecolor="#333333", height=0.6)
ax1.invert_yaxis()
ax1.set_title("A. Cropland Risk Distribution (Megadrought 2019–2020)",
              fontsize=11, fontweight="bold", pad=12)
ax1.set_xlabel("Agricultural Area (Hectares)", fontsize=10, fontweight="bold")
ax1.set_xlim(0, 62000)
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

for bar, pct in zip(bars1, df["Drought_Share_Pct"]):
    w = bar.get_width()
    ax1.text(w + 1000, bar.get_y() + bar.get_height()/2, f"{w:,.1f} ha ({pct:.1f}%)",
             va="center", ha="left", fontsize=9, fontweight="bold", color="#222222")

# Panel B: Drought (2019-2020) vs. Normal/Wet Recovery (2024-2025)
x = np.arange(len(df))
width = 0.36

rects1 = ax2.bar(x - width/2, df["Drought_Share_Pct"], width,
                 label="Megadrought (2019–2020)", color="#d95f02", edgecolor="#333333")
rects2 = ax2.bar(x + width/2, df["Normal_Share_Pct"], width,
                 label="Normal / Recovery (2024–2025)", color="#1b9e77", edgecolor="#333333")

ax2.set_title("B. Regime Shift: Drought vs. Normal Conditions",
              fontsize=11, fontweight="bold", pad=12)
ax2.set_ylabel("Share of Total Cropland (%)", fontsize=10, fontweight="bold")
ax2.set_xticks(x)
ax2.set_xticklabels(df["Short_Label"], rotation=15, ha="right", fontsize=9)
ax2.set_ylim(0, 85)
ax2.grid(axis="y", linestyle="--", alpha=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(frameon=True, facecolor="#f9f9f9", fontsize=9)

for rect in rects1:
    h = rect.get_height()
    ax2.text(rect.get_x() + rect.get_width()/2, h + 1.2,
             f"{h:.1f}%", ha="center", va="bottom", fontsize=8, fontweight="bold")
for rect in rects2:
    h = rect.get_height()
    ax2.text(rect.get_x() + rect.get_width()/2, h + 1.2,
             f"{h:.1f}%", ha="center", va="bottom", fontsize=8)

plt.tight_layout(pad=2.0)
output_path = "outputs/figures/fig1_cachapoal_drought_risk.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Figure saved successfully to {output_path}")
