import os
import json
import shutil
import sys
import google.generativeai as genai
from dotenv import load_dotenv
from git import Repo

# Setup
load_dotenv()
genai.configure(api_key=os.getenv("AIzaSyAVh-_XLem_1ONX4bZdlntrg_kO3yVwrk0"))
model = genai.GenerativeModel('gemini-2.5-flash')

def audit_code(file_path, content):
    prompt = f"""
    SYSTEM: You are an OWASP LLM Security Expert.
    TASK: Find Prompt Injection (LLM01) and Data Disclosure (LLM02).
    CODE from {file_path}:
    {content}
    OUTPUT: Valid JSON list only. Format: [{{"file": "{file_path}", "type": "LLM01", "line": int, "severity": "High", "description": "str"}}]
    """
    try:
        response = model.generate_content(prompt)
        clean_json = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(clean_json)
    except Exception:
        return []

def scan_live_repo(repo_url):
    target_dir = "./live_target_repo"

    # 1. Cleanup old target
    if os.path.exists(target_dir):
        print(f"[*] Removing previous target data...")
        shutil.rmtree(target_dir, ignore_errors=True)

    # 2. Clone the live target
    print(f"[*] NEURO-STRIKE: Cloning live target: {repo_url}...")
    try:
        Repo.clone_from(repo_url, target_dir)
        print("[+] Clone successful.")
    except Exception as e:
        print(f"[!] Failed to clone: {e}")
        return

    # 3. Audit the code (Capped at 20 files to save API quota during testing)
    all_findings = []
    file_count = 0
    print("[*] Initiating AI Audit on live codebase...")
    
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.endswith(".py") and file_count < 20:
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        print(f"  -> Scanning: {file}")
                        findings = audit_code(path, f.read())
                        all_findings.extend(findings)
                        file_count += 1
                except Exception as e:
                    pass

    # 4. Save Enhanced Report
    report_data = {
        "target_url": repo_url,
        "vulnerabilities": all_findings
    }
    
    with open("audit_report.json", "w") as f:
        json.dump(report_data, f, indent=4)
    print(f"\n[+] Audit Complete! Found {len(all_findings)} potential vulnerabilities.")

if __name__ == "__main__":
    # Accept URL from command line or prompt
    url = sys.argv[1] if len(sys.argv) > 1 else input("Enter Target GitHub URL: ")
    if url:
        scan_live_repo(url)