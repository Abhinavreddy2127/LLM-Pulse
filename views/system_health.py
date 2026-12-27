import os
import time
import platform
import sys
import psutil
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import text
from database import engine
from google import genai
from importlib.metadata import version

load_dotenv(override=True)

st.title("System Health")

st.caption(
    "Infrastructure, connectivity and resource monitoring"
)

# SERVICE CONNECTIVITY FUNCTIONS

def check_database():

    start = time.perf_counter()

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return "Connected", time.perf_counter() - start

    except Exception:

        return "Disconnected", None


def check_gemini():

    start = time.perf_counter()

    try:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:

            return "Not Configured", None

        client = genai.Client(api_key=api_key)

        model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        client.models.get(model=model)

        return "Model Accessible", time.perf_counter() - start

    except Exception:

        return "Unavailable", None


def check_langfuse():

    start = time.perf_counter()

    try:

        from observability import langfuse

        if langfuse.auth_check():

            return "Connected", time.perf_counter() - start

        return "Authentication Failed", None

    except Exception:

        return "Disconnected", None


# SERVICE HEALTH CHECKS

st.subheader("Service Connectivity")

if st.button(
    "Run Connectivity Tests",
    type="primary"
):

    with st.spinner("Checking services..."):

        services = [
            ("Gemini API", check_gemini),
            ("PostgreSQL", check_database),
            ("Langfuse", check_langfuse)
        ]

        results = []

        for name, check in services:

            status, latency = check()

            results.append({
                "service": name,
                "status": status,
                "latency": latency
            })

        st.session_state["health_results"] = results

        st.session_state["health_checked_at"] = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

if "health_results" in st.session_state:

    cols = st.columns(3)

    for col, result in zip(
        cols,
        st.session_state["health_results"]
    ):

        with col:

            st.metric(
                result["service"],
                result["status"]
            )

            if result["latency"] is not None:

                st.caption(
                    f"Check duration: "
                    f"{result['latency']:.3f} seconds"
                )

            if result["status"] in [
                "Connected",
                "Model Accessible"
            ]:

                st.success("Check passed")

            else:

                st.error("Check failed")

    st.caption(
        "Last checked: "
        + st.session_state["health_checked_at"]
    )

else:

    st.info(
        "Click Run Connectivity Tests to check your services."
    )

st.divider()

# SYSTEM INFORMATION

st.subheader("Hardware Information")

memory = psutil.virtual_memory()
disk = psutil.disk_usage("/")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Operating System",
    platform.system()
)

c2.metric(
    "Architecture",
    platform.machine()
)

c3.metric(
    "CPU Cores",
    psutil.cpu_count(logical=True)
)

c4.metric(
    "Total RAM",
    f"{memory.total / 1024**3:.1f} GB"
)

# RESOURCE UTILIZATION

st.divider()

st.subheader("System Resource Utilization")

cpu_usage = psutil.cpu_percent(interval=0.5)

ram_usage = memory.percent

disk_usage = disk.percent


def create_gauge(title, value):

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": "%"},
            title={"text": title},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#818CF8"},
                "steps": [
                    {
                        "range": [0, 60],
                        "color": "#14532D"
                    },
                    {
                        "range": [60, 85],
                        "color": "#854D0E"
                    },
                    {
                        "range": [85, 100],
                        "color": "#991B1B"
                    }
                ]
            }
        )
    )

    fig.update_layout(
        height=260,
        margin=dict(
            l=25,
            r=25,
            t=50,
            b=20
        )
    )

    return fig


g1, g2, g3 = st.columns(3)

with g1:

    st.plotly_chart(
        create_gauge("CPU Usage", cpu_usage),
        width="stretch"
    )

with g2:

    st.plotly_chart(
        create_gauge("RAM Usage", ram_usage),
        width="stretch"
    )

with g3:

    st.plotly_chart(
        create_gauge("Disk Usage", disk_usage),
        width="stretch"
    )

st.metric(
    "Available Memory",
    f"{memory.available / 1024**3:.2f} GB"
)

st.metric(
    "Available Storage",
    f"{disk.free / 1024**3:.2f} GB"
)

if st.button("Refresh Resource Statistics"):

    st.rerun()

# GPU ACCELERATION

st.divider()

st.subheader("GPU Acceleration")

try:

    import torch

    gpu_available = torch.backends.mps.is_available()

    gpu_built = torch.backends.mps.is_built()

    p1, p2, p3 = st.columns(3)

    p1.metric(
        "PyTorch Version",
        torch.__version__
    )

    p2.metric(
        "MPS Support",
        "Available" if gpu_built else "Unavailable"
    )

    p3.metric(
        "GPU Acceleration",
        "Available" if gpu_available else "Unavailable"
    )

    if gpu_available:

        st.success(
            "Apple Metal GPU acceleration is available."
        )

        if st.button("Test GPU"):

            try:

                device = torch.device("mps")

                tensor = torch.rand(
                    512,
                    512,
                    device=device
                )

                result = tensor.mean().item()

                st.success(
                    f"GPU computation successful: {result:.4f}"
                )

            except Exception:

                st.error("GPU computation failed.")

    else:

        st.warning(
            "Apple MPS acceleration is unavailable."
        )

except ImportError:

    st.warning("PyTorch is not installed.")

# PYTHON ENVIRONMENT

st.divider()

st.subheader("Python Environment")

st.metric(
    "Python Version",
    platform.python_version()
)

st.code(sys.executable)

# DEPENDENCY MONITORING

st.subheader("Application Dependencies")

packages = [
    "streamlit",
    "pandas",
    "numpy",
    "plotly",
    "scikit-learn",
    "google-genai",
    "sqlalchemy",
    "psycopg2-binary",
    "langfuse",
    "python-dotenv",
    "streamlit-autorefresh",
    "torch",
    "diffusers",
    "transformers",
    "psutil",
    "pillow",
    "requests"
]

dependencies = []

for package in packages:

    try:

        dependencies.append({
            "Package": package,
            "Version": version(package),
            "Status": "Installed"
        })

    except Exception:

        dependencies.append({
            "Package": package,
            "Version": "-",
            "Status": "Not Installed"
        })

dependency_df = pd.DataFrame(dependencies)

st.dataframe(
    dependency_df,
    width="stretch",
    hide_index=True
)

st.download_button(
    "Download Dependency Report",
    dependency_df.to_csv(index=False),
    file_name="dependency_report.csv",
    mime="text/csv"
)

st.caption(
    "LLM Pulse | Infrastructure Monitoring"
)