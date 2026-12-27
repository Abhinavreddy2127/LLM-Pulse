import streamlit as st
import psutil
import platform

st.title("⚙️ System Health")

st.caption("Cloud Server Resource Monitoring")

cpu = psutil.cpu_percent(interval=0.5)
ram = psutil.virtual_memory().percent
disk = psutil.disk_usage("/").percent

col1, col2, col3 = st.columns(3)

with col1:

    st.metric("CPU Usage", f"{cpu}%")
    st.progress(cpu / 100)

with col2:

    st.metric("RAM Usage", f"{ram}%")
    st.progress(ram / 100)

with col3:

    st.metric("Disk Usage", f"{disk}%")
    st.progress(disk / 100)

st.divider()

st.subheader("System Information")

st.write("Operating System:", platform.system())
st.write("Architecture:", platform.machine())
st.write("Python Version:", platform.python_version())

st.subheader("Service Status")

st.success("Streamlit Application Running")
st.success("Analytics Engine Available")
st.success("Machine Learning Engine Available")

st.info("PostgreSQL: Disabled in public demo")
st.info("Langfuse: Disabled in public demo")
st.info("Gemini API: Disabled in public demo")
st.info("Local GPU: Unavailable in cloud mode")

if st.button("Refresh System Health"):
    st.rerun()