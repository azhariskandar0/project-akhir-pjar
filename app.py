import streamlit as st
from streamlit_autorefresh import st_autorefresh
import time
from modules import speed_test, diagnostics, data_storage

# Initialize Database
data_storage.init_db()

# Page Config
st.set_page_config(page_title="NetCheck", page_icon="🟢", layout="wide")

# Initialize Session State for Speedtest Results
if 'speed_data' not in st.session_state:
    st.session_state.speed_data = None
if 'is_testing' not in st.session_state:
    st.session_state.is_testing = False
if 'speed_error' not in st.session_state:
    st.session_state.speed_error = None
if 'last_log_time' not in st.session_state:
    st.session_state.last_log_time = 0

# Auto-refresh every 3 seconds for live latency updates
# Pause auto-refresh if a test is currently running to prevent UI from freezing/re-triggering
if not st.session_state.is_testing:
    st_autorefresh(interval=3000, limit=1000, key="latency_refresh")

# --- UI Sidebar ---
with st.sidebar:
    st.title("⚙️ Settings")
    target_host = st.text_input("Ping Target", value="8.8.8.8", help="The IP address to ping for latency tests.")
    
    st.markdown("---")
    st.write("NetCheck v0.1 (Phase 1 MVP)")

# --- Main Layout ---
st.title("Network Diagnostics Dashboard")

# Fetch Real-Time Data
latency = speed_test.measure_latency(host=target_host)
wifi_info = speed_test.get_wifi_info()

# Calculate metrics for the UI
download = st.session_state.speed_data['download'] if st.session_state.speed_data else None
upload = st.session_state.speed_data['upload'] if st.session_state.speed_data else None

# Log Data periodically (every 60 seconds)
current_time = time.time()
if current_time - st.session_state.last_log_time > 60 and latency is not None:
    signal = wifi_info['signal_dbm'] if wifi_info else None
    link = wifi_info['link_speed_mbps'] if wifi_info else None
    data_storage.log_metrics(latency, download, upload, signal, link)
    st.session_state.last_log_time = current_time

health_score = diagnostics.calculate_health_score(latency, download, upload)
issues = diagnostics.get_basic_issues(latency, download, upload)

# --- Tabs ---
tab1, tab2 = st.tabs(["Dashboard", "History"])

with tab1:
    # Top Row: Health Score and Action Button
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Determine color and emoji based on score
        if health_score >= 80:
            health_color = "🟢 GOOD"
        elif health_score >= 50:
            health_color = "🟡 OK"
        else:
            health_color = "🔴 BAD"
            
        st.metric("Overall Health", f"{health_score}/100", delta=health_color, delta_color="off" if health_score < 50 else "normal")
        
    with col2:
        st.write("") # Spacing
        if st.button("🚀 Run Full Speed Test", disabled=st.session_state.is_testing):
            st.session_state.is_testing = True
            st.rerun()

    # Handle Speed Test execution
    if st.session_state.is_testing:
        with st.spinner("Running Speed Test... This takes about 15 seconds."):
            result = speed_test.run_speedtest()
            if "error" in result:
                st.session_state.speed_error = result['error']
                st.session_state.speed_data = None
            else:
                st.session_state.speed_error = None
                st.session_state.speed_data = result
            st.session_state.is_testing = False
            st.rerun()

    if st.session_state.get('speed_error'):
        st.error(f"Speedtest failed: {st.session_state.speed_error}")

    st.markdown("---")

    # Metrics Row
    st.subheader("🌐 Network Metrics")
    m1, m2, m3 = st.columns(3)
    
    # Latency is real-time
    m1.metric("Live Latency (Ping)", f"{latency:.1f} ms" if latency else "Offline")
    
    # Local WiFi Info
    if wifi_info:
        m2.metric("Local WiFi Signal", f"{wifi_info['signal_dbm']} dBm")
        m3.metric("Local Router Link Speed", f"{wifi_info['link_speed_mbps']} Mbps")
    else:
        m2.metric("Local WiFi Signal", "N/A")
        m3.metric("Local Router Link Speed", "N/A")

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("🌍 Internet Speed Test Results")
    m4, m5, m6 = st.columns(3)

    # Speed is on-demand
    if st.session_state.speed_data:
        m4.metric("Download Speed", f"{st.session_state.speed_data['download']} Mbps")
        m5.metric("Upload Speed", f"{st.session_state.speed_data['upload']} Mbps")
        m6.metric("Test Server Ping", f"{st.session_state.speed_data['ping']} ms")
    else:
        m4.metric("Download Speed", "--- Mbps")
        m5.metric("Upload Speed", "--- Mbps")
        m6.metric("Test Server Ping", "--- ms")
        
    if st.session_state.speed_data and "server" in st.session_state.speed_data:
        st.caption(f"Last speed test server: {st.session_state.speed_data['server']}")

    # Issues Section
    st.subheader(f"⚠️ Issues Detected ({len(issues)})")
    
    if len(issues) == 0:
        st.success("Your network looks healthy! No issues detected.")
    else:
        for issue in issues:
            with st.container(border=True):
                # Color code the title based on severity
                color = "red" if issue['severity'] == "critical" else "orange" if issue['severity'] == "warning" else "blue"
                st.markdown(f"**:{color}[{issue['title']}]**")
                st.write(issue['description'])
                with st.expander("Suggested Fix"):
                    st.write(issue['fix'])

with tab2:
    st.subheader("📈 Historical Trends")
    st.write("Your network performance over time.")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        days = st.slider("Select Time Range (Days)", 1, 30, 7)
    
    df = data_storage.get_historical_data(days=days)
    
    if df.empty:
        st.info("No historical data available yet. Keep the dashboard running to collect data.")
    else:
        # Streamlit line_chart expects the index to be the x-axis, or specify x/y
        st.markdown("### Latency History (ms)")
        st.line_chart(df, x='timestamp', y='latency', color="#ffaa00", height=300)
        
        st.markdown("### Local WiFi Signal (dBm)")
        st.line_chart(df, x='timestamp', y='signal_dbm', color="#0055ff", height=300)
        
        st.markdown("### Download Speed History (Mbps)")
        # Filter out NaN download speeds
        df_speed = df.dropna(subset=['download'])
        if not df_speed.empty:
            st.line_chart(df_speed, x='timestamp', y=['download', 'upload'], height=300)
        else:
            st.write("No speed tests run yet.")