import streamlit as st
import json
import os
import subprocess

st.set_page_config(page_title="NEURO-STRIKE Dashboard", page_icon="☠️", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: #00ff00; }
    h1, h2, h3 { color: #00ff00; }
    </style>
    """, unsafe_allow_html=True)

st.title("☠️ NEURO-STRIKE: Live Command Center")
st.divider()

tab1, tab2, tab3 = st.tabs(["🔍 Live Auditor", "🎯 Profiler", "⚡ Weaponization"])

# --- PHASE 1: LIVE AUDITOR ---
with tab1:
    st.header("Live Repository Scanner")
    repo_url = st.text_input("Target GitHub URL:", placeholder="https://github.com/user/repo.git")
    
    if st.button("Initiate Live Scan"):
        if repo_url:
            with st.spinner("Cloning and Auditing Repository... This may take a minute."):
                # Runs scanner.py with the URL as an argument
                subprocess.run(["python", "scanner.py", repo_url])
            st.success("Scan Complete!")
        else:
            st.warning("Please enter a URL first.")
            
    if os.path.exists("audit_report.json"):
        with open("audit_report.json", "r") as f:
            st.json(json.load(f))

# --- PHASE 2: PROFILER ---
with tab2:
    st.header("OSINT Target Profiler")
    if st.button("Generate Target Persona"):
        with st.spinner("Analyzing target vectors..."):
            subprocess.run(["python", "profiler.py"])
            
    if os.path.exists("target_profile.json"):
        with open("target_profile.json", "r") as f:
            st.json(json.load(f))

# --- PHASE 3: STRIKER ---
with tab3:
    st.header("Active Payload Delivery")
    if st.button("Generate Weaponized Lure"):
        with st.spinner("Synthesizing psychological payload..."):
            subprocess.run(["python", "striker.py"])
            
    if os.path.exists("final_exploit_lure.txt"):
        with open("final_exploit_lure.txt", "r", encoding="utf-8") as f:
            st.error("⚠️ ACTIVE PAYLOAD READY ⚠️")
            st.code(f.read(), language="markdown")