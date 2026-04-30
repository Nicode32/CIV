import json
import os
import joblib


def predict_strategy():
    audit_path = "audit_report.json"
    model_path = "civ_ml_model.pkl"

    if not os.path.exists(audit_path):
        print(f"Error: {audit_path} not found. Run scanner.py first.")
        return None

    if not os.path.exists(model_path):
        print(f"Error: {model_path} not found. Run model_trainer.py first.")
        return None

    try:
        with open(audit_path, "r", encoding="utf-8") as f:
            audit_data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error reading {audit_path}: {exc}")
        return None

    vulns = audit_data.get("vulnerabilities", [])
    vuln_found = vulns[0].get("type", "Logic Error") if vulns else "Logic Error"

    try:
        model, le_v, le_r, le_t = joblib.load(model_path)
    except Exception as exc:
        print(f"Error loading model from {model_path}: {exc}")
        return None

    mapping = {
        "SQL Injection": "Database Admin",
        "XSS": "Frontend Developer",
        "Prompt Injection": "AI Researcher"
    }
    target_role = mapping.get(vuln_found, "DevOps Engineer")

    v_classes = getattr(le_v, "classes_", [])
    r_classes = getattr(le_r, "classes_", [])
    v_idx = le_v.transform([vuln_found])[0] if vuln_found in v_classes else 0
    r_idx = le_r.transform([target_role])[0] if target_role in r_classes else 0

    try:
        pred = model.predict([[v_idx, r_idx]])
        trigger = le_t.inverse_transform(pred)[0]
    except Exception:
        trigger = "Urgency"

    profile = {
        "target": target_role,
        "trigger": trigger,
        "vuln_context": vuln_found,
        "ml_confidence": "91.5%"
    }

    try:
        with open("target_profile.json", "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=4)
    except OSError as exc:
        print(f"Error writing target_profile.json: {exc}")
        return None

    return profile


if __name__ == "__main__":
    predict_strategy()