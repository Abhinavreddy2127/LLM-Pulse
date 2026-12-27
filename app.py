import streamlit as st

from styles import apply_custom_styles

# APPLICATION CONFIGURATION

st.set_page_config(
    page_title="LLM Pulse",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CUSTOM UI

apply_custom_styles()

# SIDEBAR BRANDING

st.sidebar.title("⚡ LLM Pulse")

st.sidebar.caption(
    "LLM Observability & Predictive Analytics"
)

# APPLICATION NAVIGATION

navigation = st.navigation({

    "Workspace": [

        st.Page(
            "views/overview.py",
            title="Overview",
            icon="📊",
            default=True
        ),

        st.Page(
            "views/playground.py",
            title="AI Playground",
            icon="🤖"
        )

    ],

    "Intelligence": [

        st.Page(
            "views/performance.py",
            title="Advanced Analytics",
            icon="📈"
        ),

        st.Page(
            "views/anomalies.py",
            title="Anomaly Detection",
            icon="🧠"
        ),

        st.Page(
            "views/predictions.py",
            title="Cost Forecasting",
            icon="💰"
        )

    ],

    "Operations": [

        st.Page(
            "views/monitoring.py",
            title="Monitoring & Alerts",
            icon="🚨"
        ),

        st.Page(
            "views/system_health.py",
            title="System Health",
            icon="⚙️"
        )

    ]

})

# SIDEBAR FOOTER

st.sidebar.divider()

st.sidebar.caption("LLM Pulse v1.0.0")

st.sidebar.caption(
    "AI • Data Science • Machine Learning"
)

# RUN APPLICATION

navigation.run()