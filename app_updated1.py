import plotly.graph_objects as go
import streamlit as st
from nanopore_calc import calculate_nanopore, conductivity_db

st.set_page_config(page_title="Nanopore Calculator", page_icon="🔬", layout="wide")

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown(
f"""
<style>
.stApp {{
    background-color: #f7fafc;
}}

h1, h2, h3, h4, h5, h6 {{
    color: #1a365d;
}}
h1 {{
    color: #1a365d;
    font-size: 2.5em;
    font-weight: 700;
}}

/* Metric cards */
[data-testid="stMetric"] {{
    background: #ffffff;
    border: 1px solid rgba(26, 54, 93, 0.06);
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    padding: 12px 14px;
    max-width: 260px;
    margin: 0 auto;
}}
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {{
    color: #1a365d !important;
}}

/* Sidebar — dark background */
[data-testid="stSidebar"] {{
    background-color: #2d3748;
}}
[data-testid="stSidebar"] * {{
    color: #ffffff;
}}

/* Hide collapse button (<< arrows) */
button[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebar"] button[kind="secondary"][aria-label="Collapse sidebar"],
.st-emotion-cache-1dp5vir {{
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
    pointer-events: none !important;
}}

/* Sidebar inputs */
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div,
[data-testid="stSidebar"] input {{
    background-color: #ffffff !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    border-radius: 11px !important;
}}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="input"] input {{
    color: #1a365d !important;
    -webkit-text-fill-color: #1a365d !important;
}}

/* Fix selectbox arrow */
[data-testid="stSidebar"] [data-baseweb="select"] svg {{
    fill: #1a365d !important;
}}

/* Fix +/- buttons */
[data-testid="stSidebar"] button[kind="secondary"] svg,
[data-testid="stSidebar"] button svg {{
    stroke-width: 1 !important;
    fill: #1a365d !important;
    stroke: #1a365d !important;
}}

/* White background for logo area at bottom */
[data-testid="stSidebar"] .element-container:has([data-testid="stImage"]) {{
    background-color: #ffffff !important;
    padding: 20px 10px;
    margin-top: 20px;
    border-radius: 12px;
}}

/* Alert panels */
div[data-testid="stAlert"][kind="warning"] {{
    background-color: #fefcbf;
    border: 0;
    border-radius: 12px;
}}
div[data-testid="stAlert"][kind="info"] {{
    background-color: #ebf8ff;
    border: 0;
    border-radius: 12px;
}}

/* Smooth transitions */
button,
[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
input,
textarea {{
    transition: all 0.3s ease;
    border-radius: 11px;
}}
button:hover {{
    border-color: #3182ce;
    color: #3182ce;
}}

/* Download button */
[data-testid="stDownloadButton"] button {{
    background-color: #3182ce;
    color: #ffffff;
    border: 1px solid #3182ce;
    border-radius: 11px;
    padding: 0.55rem 1rem;
}}
[data-testid="stDownloadButton"] button:hover {{
    background-color: #2b6cb0;
    border-color: #2b6cb0;
    color: #ffffff;
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}}
</style>
""",
unsafe_allow_html=True,
)

# ── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.header("Calculation Parameters")

solution_type = st.sidebar.selectbox(
    "Electrolyte",
    options=list(conductivity_db.keys()),
)

concentration_M = st.sidebar.number_input(
    "Concentration (M)",
    min_value=0.001,
    max_value=5.0,
    value=0.5,
    step=0.01,
    format="%.3f",
)

diameter_nm = st.sidebar.number_input(
    "Pore Diameter (nm)",
    min_value=1.0,
    max_value=1000.0,
    value=10.0,
    step=0.5,
)

length_nm = st.sidebar.number_input(
    "Pore Length (nm)",
    min_value=1.0,
    max_value=1000.0,
    value=20.0,
    step=0.5,
)

voltage_min_mV, voltage_max_mV = st.sidebar.slider(
    "Voltage Range (mV)",
    min_value=-1000,
    max_value=1000,
    value=(-200, 200),
)

voltage_test_mV = st.sidebar.number_input(
    "Test Voltage for Current Calculation (mV)",
    min_value=-1000.0,
    max_value=1000.0,
    value=100.0,
    step=10.0,
)

# Logo at bottom (white background via CSS)
st.sidebar.image("logo.png", width=220)

# ── Header ──────────────────────────────────────────────────────────────────
st.title("Nanopore Electrical Conductivity Calculator")
st.caption("Model without electric double-layer overlap")

# ── Calculation ─────────────────────────────────────────────────────────────
result = calculate_nanopore(
    solution_type=solution_type,
    concentration_M=concentration_M,
    diameter_nm=diameter_nm,
    length_nm=length_nm,
    voltage_min_mV=voltage_min_mV,
    voltage_max_mV=voltage_max_mV,
    steps=100,
    voltage_test_mV=voltage_test_mV,
)

# ── Metrics ─────────────────────────────────────────────────────────────────
resistance_col, conductance_col, sigma_col, current_col = st.columns(4, gap="small")
resistance_col.metric("Resistance", f"{result['R_ohm'] / 1e6:.3g} MΩ")
conductance_col.metric("Pore Conductance", f"{result['G_nS']:.3g} nS")
sigma_col.metric("Solution Conductivity (σ)", f"{result['sigma']:.3g} S/m")
current_col.metric("Current at V_test", f"{result['I_test_nA']:.3g} nA")

# ── Warnings ────────────────────────────────────────────────────────────────
if result["debye_warning"]:
    st.warning(
        "Electric double layers overlap: the pore diameter is less than 10 Debye "
        "lengths. This model is not applicable; a model accounting for surface "
        "conductivity is required."
    )

if result.get("extrapolation_warning"):
    st.warning(
        "Concentration is outside the tabulated range. The conductivity (σ) value "
        "was obtained by extrapolation and may be inaccurate."
    )

st.info(f"Debye length (λ_D) = {result['lambda_D_nm']:.3f} nm")

# ── I-V Curve ───────────────────────────────────────────────────────────────
df = result["df"]
fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=df["V_mV"],
        y=df["I_nA"],
        mode="lines",
        name="I-V Curve",
        line={"color": "#3182ce", "width": 3},
    )
)

fig.add_trace(
    go.Scatter(
        x=[voltage_test_mV],
        y=[result["I_test_nA"]],
        mode="markers",
        marker={"color": "#e53e3e", "size": 10},
        name="Test Point",
    )
)

fig.add_vline(x=voltage_test_mV, line_color="#e53e3e", line_dash="dash")

fig.update_layout(
    title=(
        f"Nanopore I-V Curve: Diameter {diameter_nm:g} nm, "
        f"Length {length_nm:g} nm"
    ),
    xaxis_title="Voltage (mV)",
    yaxis_title="Current (nA)",
    width=500,
    height=500,
    autosize=False,
    plot_bgcolor="#ffffff",
    paper_bgcolor="#ffffff",
    font={"color": "#1a365d"},
    title_font={"color": "#1a365d"},
    margin={"l": 65, "r": 35, "t": 75, "b": 65},
)

st.plotly_chart(fig, use_container_width=False, config={"responsive": False})

# Download as TXT
st.download_button(
    "Download Plot as TXT",
    data=fig.to_html(),
    file_name="iv_curve.txt",
    mime="text/plain",
)