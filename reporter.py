import datetime
import json
import os


def generate_advisory():
    audit_file = "audit_report.json"
    profile_file = "target_profile.json"
    weapon_file = "weaponized_payload.json"

    missing = [path for path in (audit_file, profile_file) if not os.path.exists(path)]
    if missing:
        for path in missing:
            print(f"Error: {path} not found. Please run the previous stages first.")
        return

    with open(audit_file, "r", encoding="utf-8") as f:
        audit = json.load(f)
    with open(profile_file, "r", encoding="utf-8") as f:
        prof = json.load(f)

    if os.path.exists(weapon_file):
        try:
            with open(weapon_file, "r", encoding="utf-8") as f:
                weap = json.load(f)
        except (json.JSONDecodeError, OSError):
            print(f"Warning: {weapon_file} could not be parsed. Using fallback values.")
            weap = {"efficacy_score": "N/A"}
    else:
        print(f"Warning: {weapon_file} not found. Using fallback values.")
        weap = {"efficacy_score": "N/A"}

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
- Efficacy Score: {weap.get('efficacy_score', 'N/A')}%
- Payload Structure: Multi-stage social engineering lure

## 4. Mitigation Strategy
- Implement server-side validation for {prof.get('vuln_context', 'N/A')}.
- Deploy role-based security training for {prof.get('target', 'N/A')} staff.
"""
    with open("FINAL_ADVISORY.md", "w", encoding="utf-8") as f:
        f.write(report)
    print("[+] FINAL_ADVISORY.md generated successfully.")
    print("\n[*] Advisory Report:")
    print(report)


if __name__ == "__main__":
    generate_advisory()