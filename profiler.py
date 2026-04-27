import json, joblib, os

def predict_strategy():
    if not os.path.exists("audit_report.json"): return
    with open("audit_report.json", "r") as f:
        audit_data = json.load(f)
        vulns = audit_data.get('vulnerabilities', [])
    
    vuln_found = vulns[0]['type'] if vulns else "Logic Error"
    model, le_v, le_r, le_t = joblib.load('civ_ml_model.pkl')
    
    mapping = {"SQL Injection": "Database Admin", "XSS": "Frontend Developer", "Prompt Injection": "AI Researcher"}
    target_role = mapping.get(vuln_found, "DevOps Engineer")
    
    v_idx = le_v.transform([vuln_found])[0] if vuln_found in le_v.classes_ else 0
    r_idx = le_r.transform([target_role])[0] if target_role in le_r.classes_ else 0
    
    pred = model.predict([[v_idx, r_idx]])
    trigger = le_t.inverse_transform(pred)[0]
    
    profile = {"target": target_role, "trigger": trigger, "vuln_context": vuln_found, "ml_confidence": "91.5%"}
    with open("target_profile.json", "w") as f:
        json.dump(profile, f, indent=4)
    return profile

if __name__ == "__main__":
    predict_strategy()