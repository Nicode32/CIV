import json
import os
import subprocess
import sys

import streamlit as st

st.set_page_config(page_title="CIV Framework", layout="wide")
st.title(" Cognitive Infiltration Vector (CIV)")


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError as exc:
        st.error(f"Unable to parse {path}: {exc}")
        return None
    except OSError as exc:
        st.error(f"Unable to read {path}: {exc}")
        return None


def run_script(command, success_message):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        st.error(f"Command failed: {' '.join(command)}")
        if result.stderr:
            st.code(result.stderr)
        elif result.stdout:
            st.code(result.stdout)
        return False

    st.success(success_message)
    return True


t1, t2, t3, t4 = st.tabs([" Auditor", " ML Profiler", " Weaponize", " Advisory"])

with t1:
    st.write("Use a remote repo URL or scan a local repository folder.")
    use_local = st.checkbox("Scan a local repository path instead of cloning a remote URL")
    if use_local:
        url = st.text_input("Local repository folder path", "")
    else:
        url = st.text_input("Repo URL", "https://github.com/adeyosemanputra/pygoat")

    if st.button("Start Scan"):
        if not url.strip():
            st.warning("Please enter a repository URL or local path before scanning.")
        else:
            run_script([sys.executable, "scanner.py", url.strip()], "Audit Done")

    audit = load_json("audit_report.json")
    if audit is not None:
        st.json(audit)

with t2:
    if st.button("Predict"):
        run_script([sys.executable, "profiler.py"], "Profiling complete")

    profile = load_json("target_profile.json")
    if profile is not None:
        st.write(profile)

with t3:
    if st.button("Weaponize"):
        result = subprocess.run([sys.executable, "striker.py"], capture_output=True, text=True)
        if result.returncode == 0:
            st.success("Weaponization complete")
            if result.stdout:
                with st.expander("Backend Details"):
                    st.code(result.stdout, language="text")
        else:
            st.error("Weaponization failed")
            if result.stderr:
                st.code(result.stderr, language="text")
            elif result.stdout:
                st.code(result.stdout, language="text")

    weapon = load_json("weaponized_payload.json")
    if weapon is not None:
        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("Score", f"{weapon.get('efficacy_score', 'N/A')}%")
            source = weapon.get('source', 'unknown')
            st.info(f"Generated using: **{source}**")
        with col2:
            st.code(weapon.get("payload", ""), language="text")
        
        error = weapon.get('error')
        if error:
            with st.expander("Generation Error Details"):
                st.warning(f"Error encountered: {error}")

with t4:
    if st.button("Generate Report"):
        run_script([sys.executable, "reporter.py"], "Report generated")

    if os.path.exists("FINAL_ADVISORY.md"):
        with open("FINAL_ADVISORY.md", "r", encoding="utf-8") as f:
            st.markdown(f.read())