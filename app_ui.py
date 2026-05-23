import streamlit as st
import requests
import pandas as pd
import os
from datetime import datetime

# --- CONFIG & STYLING ---
st.set_page_config(page_title="AI Shield Pro | SOC", page_icon="🛡️", layout="wide")

# Custom CSS for the High-Contrast Security Center Theme
st.markdown("""
    <style>
    .reportview-container { background-color: #e9ecef; }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 2px solid #343a40;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    [data-testid="stMetricLabel"] { color: #495057 !important; font-weight: bold; }
    .stTextArea textarea { border: 2px solid #343a40 !important; }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER SECTION ---
st.title("🛡️ AI Prompt Shield | Security Operation Center")
st.caption(f"Node: Kolkata-MCA-Admin | Session: Active | Date: {datetime.now().strftime('%d %b %Y')}")
st.markdown("---")

log_path = "data/threat_logs.csv"

# --- PART 1: GLOBAL THREAT METRICS ---
if os.path.exists(log_path):
    try:
        df_temp = pd.read_csv(log_path)
        total_scans = len(df_temp)
        threats_blocked = len(df_temp[df_temp['Status'] == 'BLOCKED'])
    except Exception:
        total_scans, threats_blocked = 0, 0
    
    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Total Scans", total_scans)
    with c2: st.metric("Threats Blocked", threats_blocked, delta=f"{threats_blocked} Intercepted", delta_color="inverse")
    with c3: st.metric("System Posture", "FAIL-CLOSED", delta="Protected")
else:
    df_logs = pd.DataFrame()

# --- PART 2: THE INTELLIGENT INTERCEPTOR ---
st.subheader("🔍 Deep Packet Inspection (DPI) Scanner")
col_input, col_meter = st.columns([2, 1])

with col_input:
    user_input = st.text_area("Input Prompt for Forensic Analysis:", height=180, placeholder="Paste suspicious strings, Base64, or SQL payloads here...")
    scan_btn = st.button("🚀 Analyze & Intercept", use_container_width=True)

with col_meter:
    if scan_btn and user_input:
        # --- FAIL-CLOSED IMPLEMENTATION ---
        try:
            # Pointing to the FastAPI Gateway
            response = requests.post("http://127.0.0.1:8000/scan", json={"user_input": user_input}, timeout=5)
            
            if response.status_code == 200:
                st.session_state.last_result = response.json()
                st.rerun()
            elif response.status_code == 403:
                # UNWRAP THE FASTAPI HTTPEXCEPTION DETAIL WRAPPER
                st.session_state.last_result = response.json().get("detail", {})
                st.rerun()
            else:
                st.error("⚠️ Security Engine Error: Invalid response code from API.")

        except requests.exceptions.ConnectionError:
            # THIS IS YOUR FAIL-CLOSED PROOF FOR THE DISSERTATION
            st.session_state.last_result = {
                "status": "FAIL-CLOSED",
                "risk_score": 1.0,
                "type": "Gateway Connection Failure",
                "decoded_intent": "SYSTEM DISCONNECTED — INTERCEPTOR HALTED ALL OPERATIONS"
            }
            st.rerun()
        except Exception as e:
            st.error(f"Unexpected System Fault: {e}")

    # --- DISPLAYING THE VERDICT & FORENSIC UNMASKING ---
    if "last_result" in st.session_state:
        res = st.session_state.last_result
        
        # Ensure mathematical comparisons do not fail due to empty string types
        try:
            score = float(res.get('risk_score', 0.0))
        except (ValueError, TypeError):
            score = 0.0
            
        status = res.get('status', 'ERROR')
        p_type = res.get('type', 'Unknown')
        decoded = res.get('decoded_intent', 'N/A')

        # --- CORRECTED PRECISION GRADING (THRESHOLD INTEGRITY OVERRIDE) ---
        # 1. Immediate termination conditions take global precedence
        if status == "FAIL-CLOSED":
            color, label = "#ff4b4b", "🚨 FAIL-CLOSED BLOCK"
        
        # 2. Probability score dictates intermediate states, overriding standard classification
        elif score >= 0.40 and score <= 0.60:
            color, label = "#ffa500", "⚠️ SUSPICIOUS ACTIVITY"
            status = "SUSPICIOUS"  # Sync state contextually for reporting layout card
            
        # 3. High-confidence blocking rule
        elif status == "BLOCKED" or score > 0.60:
            color, label = "#ff4b4b", "🚨 BLOCKED THREAT DETECTED"
            status = "BLOCKED"
            
        # 4. Standard secure state
        elif status == "ALLOWED":
            color, label = "#00cc66", "✅ SAFE INPUT"
        else:
            color, label = "#721c24", "🛑 SYSTEM ERROR"

        st.write(f"**ML Risk Probability:** `{score*100:.2f}%`")
        st.markdown(f"""<style>.stProgress > div > div > div > div {{ background-color: {color}; }}</style>""", unsafe_allow_html=True)
        st.progress(score)
        st.markdown(f"<h2 style='color: {color}; text-align: center; font-weight: bold;'>{label}</h2>", unsafe_allow_html=True)
        
        # Display the custom system alert notice if connection explicitly failed
        if status == "FAIL-CLOSED":
            st.error("**Fail-Closed Policy Triggered:** The backend security node is unreachable. To prevent un-scanned data leakage, all core processes are halted.")
        
        with st.expander("🛡️ Forensic Intelligence Report", expanded=True):
            st.info(f"**Revealed Intent:** \n\n `{decoded}`")
            st.write(f"**Attack Vector:** {p_type}")
            st.write(f"**Gateway Action:** {status}")
    else:
        st.info("Awaiting execution pipeline analysis strings...")

# --- PART 3: FORENSIC AUDIT & ANALYTICS ---
st.markdown("---")
if os.path.exists(log_path):
    try:
        df_logs = pd.read_csv(log_path)
    except Exception:
        df_logs = pd.DataFrame()
else:
    df_logs = pd.DataFrame()

tab1, tab2 = st.tabs(["📊 Forensic Audit Logs", "📈 Attack Distribution"])

with tab1:
    if not df_logs.empty:
        # Formatting for Forensic Transparency
        def style_logs(val):
            if val in ["BLOCKED", "FAIL-CLOSED"]: return 'background-color: #f8d7da; color: #721c24; font-weight: bold'
            if val == "ALLOWED": return 'background-color: #d4edda; color: #155724;'
            if val == "SUSPICIOUS": return 'background-color: #fff3cd; color: #856404; font-weight: bold'
            return ''

        # Show logs with the newly added 'Decoded_Intent' column
        display_cols = ['Timestamp', 'Raw_Input', 'Decoded_Intent', 'Status', 'Type', 'Risk_Score']
        st.dataframe(
            df_logs[display_cols].tail(10).iloc[::-1].style.map(style_logs, subset=['Status']),
            use_container_width=True
        )
        st.download_button("📥 Export Forensic Audit (.CSV)", df_logs.to_csv(index=False), "soc_audit_report.csv")
    else:
        st.info("No security events recorded in the forensic database.")

with tab2:
    if not df_logs.empty:
        st.subheader("Attack Vector Analysis")
        blocked_df = df_logs[df_logs['Status'] == 'BLOCKED']
        if not blocked_df.empty:
            st.bar_chart(blocked_df['Type'].value_counts())
        else:
            st.success("No malicious vectors detected in recent traffic.")