import streamlit as st


def apply_custom_styles():

    st.markdown("""
    <style>

    /* Main application */

    .stApp {
        background-color: #0F172A;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #334155;
    }

    /* KPI cards */

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            #1E293B,
            #172033
        );
        border: 1px solid #334155;
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC;
        font-size: 28px;
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    /* Buttons */

    .stButton > button {
        background: linear-gradient(
            90deg,
            #4F46E5,
            #7C3AED
        );
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 10px 20px;
    }

    .stButton > button:hover {
        background: #4338CA;
        color: white;
    }

    /* Input fields */

    .stTextArea textarea {
        border-radius: 12px;
    }

    /* Data tables */

    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 12px;
        overflow: hidden;
    }

    /* Charts */

    [data-testid="stPlotlyChart"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 10px;
    }

    /* Headings */

    h1, h2, h3 {
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    </style>
    """, unsafe_allow_html=True)