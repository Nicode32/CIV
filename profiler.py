import json
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

def generate_target_profile():
    try:
        with open("audit_report.json", "r") as f:
            data = json.load(f)
            target_url = data.get("target_url", "Unknown Repo")
            bugs = data.get("vulnerabilities", [])
    except FileNotFoundError:
        print("[!] Error: audit_report.json not found.")
        return

    prompt = f"""
    CONTEXT: Technical vulnerabilities found in repository: {target_url}
    BUGS: {json.dumps(bugs)}
    
    TASK: Create a 'Target Persona' for a social engineering simulation.
    - Which role maintains this type of codebase?
    - What 'Professional Trigger' (e.g., Fear of downtime, helpfulness) would make them act fast?
    
    OUTPUT: Valid JSON object with keys: target_role, trigger, and strategy.
    """
    
    print(f"[*] NEURO-STRIKE: Profiling human targets for {target_url}...")
    response = model.generate_content(prompt)
    
    clean_json = response.text.strip().replace("```json", "").replace("```", "")
    with open("target_profile.json", "w") as f:
        f.write(clean_json)
    
    print("[+] Profile Generated & Saved.")

if __name__ == "__main__":
    generate_target_profile()