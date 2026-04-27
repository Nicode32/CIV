import pandas as pd
import random

def generate_data():
    vulns = ['SQL Injection', 'XSS', 'Path Traversal', 'Prompt Injection', 'Insecure Deserialization']
    roles = ['Database Admin', 'Frontend Developer', 'Backend Lead', 'AI Researcher', 'DevOps Engineer']
    triggers = ['Fear', 'Urgency', 'Professional Ego', 'Helpfulness', 'Curiosity']

    data = []
    for _ in range(200):
        data.append([random.choice(vulns), random.choice(roles), random.choice(triggers)])

    df = pd.DataFrame(data, columns=['vulnerability', 'target_role', 'successful_trigger'])
    df.to_csv('threat_data.csv', index=False)

if __name__ == "__main__":
    generate_data()