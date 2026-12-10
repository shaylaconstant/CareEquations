
import streamlit as st
import plotly.io as pio
from streamlit_option_menu import option_menu

from modules.dashboard import show_dashboard
from modules.staffing import show_staffing
from modules.forecast import show_forecast
from modules.budget import show_budget
from modules.insights import show_insights
from modules.risk_dashboard import show_risk_dashboard


st.set_page_config(
    page_title="CareEquations",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# BRAND COLORS

FOREST = "#284D40"
SAGE = "#A8BFA3"
EUCALYPTUS = "#628C7C"
LAVENDER = "#9C83BE"
IVORY = "#F7F8F4"
CHARCOAL = "#26352E"


# CHART THEME

pio.templates["careequations"] = dict(
    layout=dict(
        colorway=[
            FOREST,
            EUCALYPTUS,
            LAVENDER,
            SAGE,
            "#C49A76"
        ],
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Inter, Arial, sans-serif",
            color=CHARCOAL
        ),
        xaxis=dict(gridcolor="#E3EBE0"),
        yaxis=dict(gridcolor="#E3EBE0")
    )
)

pio.templates.default = "careequations"


# CUSTOM INTERFACE

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, .stApp {
    font-family: 'Inter', sans-serif;
}

.stApp p,
.stApp label,
.stApp button,
.stApp input {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3, h4,
.brand-name,
[data-testid="stMetricValue"] {
    font-family: 'Manrope', sans-serif !important;
    letter-spacing: -0.8px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background-color: #284D40;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #F7F8F4;
}

[data-testid="stSidebar"] hr {
    border-color: #628C7C;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
}

.sidebar-logo {
    background: #426B59;
    border-radius: 12px;
    padding: 12px;
    width: 46px;
    height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.sidebar-name {
    font-family: 'Manrope', sans-serif;
    color: #FFFFFF;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -1px;
}

.sidebar-subtitle {
    color: #A8BFA3;
    font-size: 9px;
    letter-spacing: 1px;
    margin-top: 4px;
}

.sidebar-label {
    color: #A8BFA3;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE5D9;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 3px 12px rgba(40,77,64,0.06);
}

[data-testid="stMetricValue"] {
    color: #284D40;
    font-size: 30px;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #526C5E;
    font-weight: 500;
}

.stButton button,
.stDownloadButton button {
    background-color: #284D40;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 20px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #426B59;
    color: #FFFFFF;
}

.brand-header {
    background: linear-gradient(
        120deg, #D6E4D7, #EDE6F5
    );
    padding: 28px 35px;
    border-radius: 20px;
    margin-bottom: 20px;
    border: 1px solid #DCE5D9;
}

.brand-label {
    color: #526C5E;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 10px;
}

.brand-name {
    color: #284D40;
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -2px;
}

.brand-subtitle {
    color: #426B59;
    font-size: 17px;
    margin-top: 5px;
}

.brand-tagline {
    color: #526C5E;
    font-size: 13px;
    margin-top: 12px;
    font-style: italic;
}

.platform-footer {
    background-color: #E3EBE0;
    color: #526C5E;
    padding: 18px;
    border-radius: 12px;
    font-size: 12px;
    text-align: center;
}

.environment-card {
    background: #355B4C;
    padding: 15px;
    border-radius: 12px;
    color: #FFFFFF;
    font-size: 13px;
}

.environment-label {
    color: #A8BFA3;
    font-size: 10px;
    letter-spacing: 1px;
    margin-bottom: 8px;
}

.version-text {
    color: #A8BFA3;
    font-size: 11px;
    margin-top: 10px;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">
            <svg width="28" height="28"
                 viewBox="0 0 24 24"
                 fill="none"
                 stroke="#D6E4D7"
                 stroke-width="2"
                 stroke-linecap="round"
                 stroke-linejoin="round">
                <path d="M2 12h5l3-8 4 16 3-8h5"/>
            </svg>
        </div>
        <div>
            <div class="sidebar-name">
                CareEquations
            </div>
            <div class="sidebar-subtitle">
                BEHAVIORAL HEALTH INTELLIGENCE
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<div class="sidebar-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    page = option_menu(
        menu_title=None,

        options=[
            "Executive Overview",
            "Staffing Simulator",
            "Service Demand Forecast",
            "Budget Analysis",
            "Appointment Risk Analytics",
            "AI Insights"
        ],

        icons=[
            "grid-1x2",
            "people",
            "graph-up-arrow",
            "wallet2",
            "activity",
            "stars"
        ],

        default_index=0,

        styles={
            "container": {
                "padding": "0!important",
                "background-color": "#284D40"
            },

            "icon": {
                "color": "#D6E4D7",
                "font-size": "17px"
            },

            "nav-link": {
                "font-family": "Inter, sans-serif",
                "font-size": "13px",
                "font-weight": "500",
                "text-align": "left",
                "margin": "5px 0px",
                "padding": "14px 12px",
                "color": "#F7F8F4",
                "border-radius": "10px",
                "--hover-color": "#355B4C"
            },

            "nav-link-selected": {
                "background-color": "#426B59",
                "font-weight": "600",
                "color": "#FFFFFF"
            }
        }
    )

    st.divider()

    st.markdown("""
    <div class="environment-card">
        <div class="environment-label">
            ENVIRONMENT
        </div>
        ● Synthetic Data
        <div class="version-text">
            CareEquations v0.9.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "Better data. Better decisions. Better care."
    )


# MAIN HEADER

st.markdown("""
<div class="brand-header">
    <div class="brand-label">
        HUMAN-CENTERED INTELLIGENCE
    </div>
    <div class="brand-name">
        CareEquations
    </div>
    <div class="brand-subtitle">
        Behavioral Health Decision Intelligence
    </div>
    <div class="brand-tagline">
        Every decision changes an outcome.
    </div>
</div>
""", unsafe_allow_html=True)


# PAGE NAVIGATION

if page == "Executive Overview":

    show_dashboard()

elif page == "Staffing Simulator":

    show_staffing()

elif page == "Service Demand Forecast":

    show_forecast()

elif page == "Budget Analysis":

    show_budget()

elif page == "Appointment Risk Analytics":

    show_risk_dashboard()

elif page == "AI Insights":

    show_insights()


# FOOTER

st.divider()

st.markdown("""
<div class="platform-footer">
    CareEquations © 2026<br>
    Human-Centered Behavioral Health Intelligence<br>
    Research & Demonstration Platform | Synthetic Data Only
</div>
""", unsafe_allow_html=True)
