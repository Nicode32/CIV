import streamlit as st
import os, subprocess, json

st.set_page_config(page_title="CIV Framework", layout="wide")
st.title("🧠 Cognitive Infiltration Vector (CIV)")

t1, t2, t3, t4 = st.tabs(["🔍 Auditor", "🎯 ML Profiler", "⚡ Weaponize", "📄 Advisory"])

with t1:
    url = st.text_input("Repo URL", "https://github.com/adeyosemanputra/pygoat")
    if st.button("Start Scan"):
        subprocess.run(["python", "scanner.py", url])
        st.success("Audit Done")
    if os.path.exists("audit_report.json"):
        st.json(json.load(open("audit_report.json")))

with t2:
    if st.button("Predict"):
        subprocess.run(["python", "profiler.py"])
    if os.path.exists("target_profile.json"):
        st.write(json.load(open("target_profile.json")))

with t3:
    if st.button("Weaponize"):
        subprocess.run(["python", "striker.py"])
    if os.path.exists("weaponized_payload.json"):
        w = json.load(open("weaponized_payload.json"))
        st.metric("Score", f"{w['efficacy_score']}%")
        st.code(w['payload'])

with t4:
    if st.button("Generate Report"):
        subprocess.run(["python", "reporter.py"])
    if os.path.exists("FINAL_ADVISORY.md"):
        st.markdown(open("FINAL_ADVISORY.md").read())