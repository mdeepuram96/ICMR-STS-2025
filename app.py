import streamlit as st
import pandas as pd
import plotly.express as px
import io
from PIL import Image

# PAGE SETTINGS
st.set_page_config(
    page_title="Laboratory Quality Dashboard - DXC 700",
    page_icon="🧪",
    layout="wide"
)

st.write("APP STARTED")
st.set_page_config(
    page_title="Laboratory Quality Dashboard - DXC 700",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 Biochemistry Laboratory Quality Dashboard - DXC 700")
st.markdown("### Measurement Uncertainty - Total Error (MUTE) Decision Support System")

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

# ============================================================
# IQC LEVEL SELECTION
# ============================================================

iqc_level = st.sidebar.selectbox(
    "Select IQC Level",
    ["Level 1", "Level 2"]
)

if iqc_level == "Level 1":
    file_name = "ICMR 2025 MU and TAE (Level 1).xlsx"
    sheet_name = "FINAL DATA L1"
else:
    file_name = "(level 2)ICMR 2025 MU and TAE.xlsx"
    sheet_name = "FINAL DATA L1"

data = pd.read_excel(
    file_name,
    sheet_name=sheet_name,
    header=1
)

# Rename columns
data.columns = [
    "Analytes",
    "MU",
    "Allowable MU",
    "TE",
    "TEa",
    "MU index",
    "TE index",
    "MUTE index",
    "Blank",
    "B1","B2","B3","B4","B5","B6","B7"
]

# Keep only required columns
data = data[
    [
        "Analytes",
        "MU",
        "Allowable MU",
        "TE",
        "TEa",
        "MU index",
        "TE index",
        "MUTE index"
    ]
]

# Remove empty rows
data = data.dropna(subset=["Analytes"])

# -------------------------------------------------
# CREATE STATUS COLUMN
# -------------------------------------------------

def status(m):

    if m < 0.50:
        return "🟢 Excellent"

    elif m < 1.00:
        return "🟡 Acceptable"

    else:
        return "🔴 Needs Improvement"

data["Status"] = data["MUTE index"].apply(status)

# -------------------------------------------------
# LAB SUMMARY
# -------------------------------------------------

good = len(data[data["MUTE index"] < 0.50])
acceptable = len(data[(data["MUTE index"] >= 0.50) &
                      (data["MUTE index"] < 1.00)])
poor = len(data[data["MUTE index"] >= 1.00])

c1, c2, c3, c4 = st.columns(4)

c1.metric("Analytes", len(data))
c2.metric("🟢 Excellent", good)
c3.metric("🟡 Acceptable", acceptable)
c4.metric("🔴 Needs Improvement", poor)

st.divider()

# -------------------------------------------------
# ANALYTE SELECTION
# -------------------------------------------------

analyte = st.selectbox(
    "🔍 Select Analyte",
    sorted(data["Analytes"])
)

selected = data[data["Analytes"] == analyte]

st.subheader(f"📋 Quality Assessment : {analyte}")

# -------------------------------------------------
# KPI CARDS
# -------------------------------------------------

row1 = st.columns(4)

row1[0].metric("Measurement Uncertainity (MU)",
               f"{selected['MU'].values[0]:.2f}%")

row1[1].metric("Allowable MU",
               f"{selected['Allowable MU'].values[0]:.2f}%")

row1[2].metric("Total Error (TE)",
               f"{selected['TE'].values[0]:.2f}%")

row1[3].metric("TE allowable",
               f"{selected['TEa'].values[0]:.2f}%")

row2 = st.columns(3)

row2[0].metric("MU Index",
               f"{selected['MU index'].values[0]:.2f}")

row2[1].metric("TE Index",
               f"{selected['TE index'].values[0]:.2f}")

row2[2].metric("MUTE Index",
               f"{selected['MUTE index'].values[0]:.2f}")

# -------------------------------------------------
# STATUS
# -------------------------------------------------

status_value = selected["Status"].values[0]

if "Excellent" in status_value:
    st.success(status_value)

elif "Acceptable" in status_value:
    st.warning(status_value)

else:
    st.error(status_value)

st.sidebar.markdown("## 🚦 MUTE Classification")

st.sidebar.success("🟢 Excellent\n\nMUTE < 0.75")

st.sidebar.warning("🟡 Acceptable\n\n0.75 ≤ MUTE ≤ 1.00")

st.sidebar.error("🔴 Needs Improvement\n\nMUTE > 1.00")

# -------------------------------------------------
# AI RECOMMENDATION
# -------------------------------------------------

st.subheader("🤖 AI Recommendation")

mu = selected["MU index"].values[0]
te = selected["TE index"].values[0]

if mu > 1 and te < 1:

    st.warning("""
### Primary Issue
**High Measurement Uncertainty**

### Suggested Actions

• Review long-term IQC precision

• Verify instrument maintenance

• Check calibration performance

• Review operator technique

• Continue monitoring after corrective action
""")

elif mu < 1 and te > 1:

    st.warning("""
### Primary Issue
**High Total Error**

### Suggested Actions

• Review calibration

• Review External Quality Assessment (EQA)

• Check reagent lot performance

• Investigate systematic bias
""")

elif mu > 1 and te > 1:

    st.error("""
### Primary Issue
**Critical Analytical Performance**

### Suggested Actions

• Immediate corrective action required

• Review IQC precision

• Verify calibration

• Review EQA performance

• Check reagent lot

• Perform maintenance

• Repeat analytical verification
""")

else:

    st.success("""
### Primary Issue
**Within Analytical Specification**

### Suggested Actions

• Continue routine IQC

• Continue scheduled maintenance

• Maintain present analytical performance
""")

st.divider()

st.divider()

st.subheader("📈 MU Index vs TE Index (Risk Quadrants)")
# Abbreviations for figure labels
abbreviations = {
    "Glucose": "GLU",
    "Urea": "UREA",
    "Creatinine": "CREA",
    "Cholesterol": "CHOL",
    "Trigyceride": "TG",
    "High Denisty Lipoprotrin": "HDL",
    "Total Protein": "TP",
    "Albumin": "ALB",
    "Total Bilirubin": "TBIL",
    "Direct Bilirubin": "DBIL",
    "Aspartate Transaminase": "AST",
    "Alanine Transaminase": "ALT",
    "Gamma Glutamayl Transferase": "GGT",
    "Calcium": "Ca",
    "Phosphorus": "PHOS",
    "Uric acid": "UA",
    "Magnesium": "Mg",
    "Amylase": "AMY",
    "Lipase": "LIP",
    "Creatine phosphokinase": "CPK",
    "Lactate Dehydrogenase": "LDH",
    "Iron": "Fe",
    "Sodium": "Na",
    "Potassium": "K",
    "Chloride": "Cl",
    "Bicarbonate": "HCO3"
}

data["Analyte abbreviation"] = data["Analytes"].map(
    lambda x: abbreviations.get(str(x).strip(), str(x))
)
fig = px.scatter(
    data,
    x="MU index",
    y="TE index",
    text="Analyte abbreviation",
    color="MUTE index",
    hover_name="Analytes",
    hover_data={
        "MU index": ":.2f",
        "TE index": ":.2f",
        "MUTE index": ":.2f",
        "Analyte abbreviation": False
    },
    color_continuous_scale="RdYlGn_r",
    height=750
)

# Default label positioning
fig.update_traces(
    textfont=dict(size=11, color="black"),
    marker=dict(size=10),
    cliponaxis=False
)


# Individual label positioning for each analyte
position_map = {
    "TG": "top left",
    "K": "top right",
    "ALB": "top left",
    "ALT": "top left",
    "UA": "bottom right",
    "CREA": "top right",
    "AST": "bottom left",
    "CPK": "top left",
    "HDL": "top right",
    "GGT": "top left",
    "AMY": "bottom right",
    "TBIL": "middle left",
    "DBIL": "bottom right",
    "Fe": "middle left",
    "Ca": "middle left",
    "Mg": "top right",
    "Cl": "bottom right",
    "GLU": "top left",
    "PHOS": "top right",
    "CHOL": "bottom left",
    "TP": "middle right",
    "Na": "top center",
    "UREA": "top left",
    "LIP": "bottom right"
}

positions = [
    position_map.get(str(analyte).strip(), "top center")
    for analyte in data["Analyte abbreviation"]
]

fig.update_traces(textposition=positions)


# Decision limits
fig.add_vline(
    x=1,
    line_dash="dash",
    line_color="red",
    annotation_text="MU Target",
    annotation_position="top"
)

fig.add_hline(
    y=1,
    line_dash="dash",
    line_color="red",
    annotation_text="TE Target",
    annotation_position="right"
)


fig.update_layout(
    xaxis_title="MU Index",
    yaxis_title="TE Index",
)
    # Dynamic figure heading based on IQC level
figure_title = (
    "Risk Quadrant Analysis – Level 1 IQC"
    if iqc_level == "Level 1"
    else "Risk Quadrant Analysis – Level 2 IQC"
)

fig.update_layout(
    title=dict(
        text=figure_title,
        font=dict(size=20, family="Arial", color="black"),
        x=0.5,
        xanchor="right"
    ),
    template="plotly_white"
)

   

# -------------------------------------------------
# PUBLICATION QUALITY EXPORT
# -------------------------------------------------

import plotly.graph_objects as go

st.subheader("Download publication-quality figure")

try:
    # Create a separate copy for publication export
    export_fig = go.Figure(fig)

    # Enlarge fonts proportionately for 600 DPI export
    export_fig.update_layout(
        width=4016,
        height=3000,

        title=dict(
            font=dict(size=48, family="Arial", color="black")
        ),

        font=dict(
            family="Arial",
            size=32,
            color="black"
        ),

        xaxis=dict(
            title=dict(font=dict(size=42)),
            tickfont=dict(size=30)
        ),

        yaxis=dict(
            title=dict(font=dict(size=42)),
            tickfont=dict(size=30)
        ),

        coloraxis_colorbar=dict(
            title=dict(font=dict(size=30)),
            tickfont=dict(size=26),
            thickness=35,
            len=0.75
        ),

        margin=dict(
            l=180,
            r=200,
            t=160,
            b=160
        )
    )

    # Increase marker and label sizes
    export_fig.update_traces(
        marker=dict(size=20),
        textfont=dict(
            size=30,
            family="Arial",
            color="black"
        )
    )

    # Export PNG
    png_bytes = export_fig.to_image(
        format="png",
        width=4016,
        height=3000,
        scale=1
    )

    png_image = Image.open(io.BytesIO(png_bytes))

    # Save PNG with 600 DPI metadata
    png_buffer = io.BytesIO()
    png_image.save(
        png_buffer,
        format="PNG",
        dpi=(600, 600)
    )

    # Save TIFF with 600 DPI metadata
    tiff_buffer = io.BytesIO()
    png_image.save(
        tiff_buffer,
        format="TIFF",
        dpi=(600, 600),
        compression="tiff_lzw"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "Download PNG – 600 DPI",
            data=png_buffer.getvalue(),
            file_name=f"MUTE_{iqc_level}_600dpi.png",
            mime="image/png"
        )

    with col2:
        st.download_button(
            "Download TIFF – 600 DPI",
            data=tiff_buffer.getvalue(),
            file_name=f"MUTE_{iqc_level}_600dpi.tiff",
            mime="image/tiff"
        )

except Exception as e:
    st.error(f"Export error: {e}")


# Display original interactive figure
st.plotly_chart(fig, use_container_width=True)
# -------------------------------------------------
# MUTE RANKING CHART
# -------------------------------------------------

st.subheader("📊 MUTE Ranking")

chart = data.sort_values("MUTE index")

fig = px.bar(
    chart,
    x="MUTE index",
    y="Analytes",
    orientation="h",
    color="MUTE index",
    title="Ranking of Analytes by MUTE Index",
    text="MUTE index"
)

fig.update_layout(height=700)

st.plotly_chart(fig, use_container_width=True)


