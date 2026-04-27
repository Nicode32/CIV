import json, datetime, os

def generate_advisory():
    required_files = {
        "audit": "audit_report.json",
        "profile": "target_profile.json",
        "weapon": "weaponized_payload.json"
    }

    for key, filename in required_files.items():
        if not os.path.exists(filename):
            print(f"Error: {filename} not found. Please run the previous stages first.")
            return

    with open(required_files["audit"], "r") as f: audit = json.load(f)
    with open(required_files["profile"], "r") as f: prof = json.load(f)
    with open(required_files["weapon"], "r") as f: weap = json.load(f)

    report = f"""# NEURO-STRIKE ADVISORY
**Timestamp:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
**Target Resource:** {audit.get('target_url', 'Unknown')}

## 1. Technical Audit
- Primary Flaw: {prof.get('vuln_context', 'N/A')}
- Severity: High
- Impact: Unauthorized Code Execution

## 2. ML Attack Simulation
- Predicted Psychological Vector: {prof.get('trigger', 'N/A')}
- Designated Target Persona: {prof.get('target', 'N/A')}
- ML Model Confidence: {prof.get('ml_confidence', 'N/A')}

## 3. Weaponization Analysis
- Efficacy Score: {weap.get('efficacy_score', '0')}%
- Payload Structure: Multi-stage social engineering lure

## 4. Mitigation Strategy
- Implement server-side validation for {prof.get('vuln_context', 'N/A')}.
- Deploy role-based security training for {prof.get('target', 'N/A')} staff.
"""
    with open("FINAL_ADVISORY.md", "w") as f:
        f.write(report)
    print("[+] FINAL_ADVISORY.md generated successfully.")

if __name__ == "__main__":
    generate_advisory()