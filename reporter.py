import json
import google.generativeai as genai
import os
from dotenv import load_dotenv
from datetime import datetime

# Setup 
load_dotenv()
genai.configure(api_key=os.getenv("AIzaSyAVh-_XLem_1ONX4bZdlntrg_kO3yVwrk0"))
# Using the baseline model for guaranteed stability
model = genai.GenerativeModel('gemini-2.5-flash')

def generate_advisory_report():
    print("[*] NEURO-STRIKE: Compiling Threat Intelligence...")
    
    # 1. Load the Intelligence
    try:
        with open("audit_report.json", "r") as f:
            bugs = json.load(f)
        with open("target_profile.json", "r") as f:
            profile = json.load(f)
    except FileNotFoundError as e:
        print(f"[!] Missing data file. Ensure scanner and profiler have run. Details: {e}")
        return

    # 2. Command the AI to write a Defensive Report
    prompt = f"""
    ROLE: Lead Security Architect.
    
    You are writing an Executive Security Advisory for a client.
    
    TECHNICAL FINDINGS: {json.dumps(bugs)}
    THREAT MODEL (Human Risk): {json.dumps(profile)}
    
    TASK: Write a comprehensive, professional Markdown (.md) report containing:
    1. Executive Summary: Explain the blended risk of the technical bug and the social engineering vector.
    2. Technical Vulnerability Details: Explain the OWASP LLM bug found.
    3. The "ClickFix" Attack Vector: Explain how an attacker could exploit the specific Target Persona using the identified psychological trigger.
    4. Mitigation & Remediation: Provide strict defensive strategies. How do we fix the code? How do we protect the employee?
    
    FORMAT: Use clean Markdown headers, bullet points, and code blocks where necessary. Keep the tone highly professional.
    """
    
    print("[*] Generating Executive Advisory...")
    response = model.generate_content(prompt)
    
    # 3. Save the Report
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"NEURO-STRIKE_Advisory_{date_str}.md"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(response.text)
        
    print(f"\n[+] SUCCESS: Full Security Advisory saved as {filename}")
    print("[+] Open this file in VS Code or GitHub to see the formatted report.")

if __name__ == "__main__":
    generate_advisory_report()