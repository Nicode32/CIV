import os, json, shutil, sys, stat, time
from google import genai
from git import Repo
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

TARGET_EXTENSIONS = (".py", ".java", ".js", ".php")
SKIP_DIRS = [".git", "node_modules", "venv", "tests", "templates"]

# Gemini free tier: ~15 RPM. Set delay to 5s to stay safely under limit.
REQUEST_DELAY = 5  # seconds between each file scan
MAX_RETRIES = 4
BASE_BACKOFF = 15  # seconds, doubles on each retry

def handle_remove_readonly(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def audit_code(file_name, content):
    for attempt in range(MAX_RETRIES):
        try:
            prompt = (
                f"Audit this code for security flaws. "
                f"Return ONLY a JSON array with this structure: "
                f"[{{\"file\": \"{file_name}\", \"type\": \"bug_type\", \"severity\": \"High\", \"description\": \"brief explanation\"}}]. "
                f"If no issues found, return an empty array []. "
                f"Code:\n{content[:3000]}"
            )
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                wait = BASE_BACKOFF * (2 ** attempt)  # 15s, 30s, 60s, 120s
                print(f"[!] Rate limit hit on '{file_name}' (attempt {attempt+1}/{MAX_RETRIES}). Waiting {wait}s...")
                time.sleep(wait)
                continue
            elif "503" in error_str or "unavailable" in error_str.lower():
                wait = BASE_BACKOFF
                print(f"[!] Service unavailable for '{file_name}'. Waiting {wait}s...")
                time.sleep(wait)
                continue
            else:
                print(f"[!] Unexpected error on '{file_name}': {e}")
                return []

    print(f"[!] Skipping '{file_name}' after {MAX_RETRIES} failed attempts.")
    return []

def scan_repo(repo_url, max_files=10):
    path = "./live_target_repo"

    # Clone repo
    if os.path.exists(path):
        print("[*] Removing old cloned repo...")
        shutil.rmtree(path, onexc=handle_remove_readonly)

    print(f"[*] Cloning {repo_url} ...")
    Repo.clone_from(repo_url, path)
    print("[+] Clone successful.\n")

    results = []
    processed = 0

    for root, dirs, files in os.walk(path):
        # Skip unwanted directories in-place (faster than string check)
        dirs[:] = [d for d in dirs if d.lower() not in SKIP_DIRS]

        for file in files:
            if not file.endswith(TARGET_EXTENSIONS):
                continue

            file_path = os.path.join(root, file)
            try:
                with open(file_path, "r", errors="ignore") as f:
                    content = f.read()
            except Exception as e:
                print(f"[!] Could not read {file}: {e}")
                continue

            if len(content.strip()) < 50:
                continue

            print(f"[*] Auditing ({processed+1}/{max_files}): {file}")
            findings = audit_code(file, content)

            if findings:
                print(f"    → {len(findings)} issue(s) found.")
            else:
                print(f"    → No issues found.")

            results.extend(findings)
            processed += 1

            if processed >= max_files:
                break

            # Polite delay between requests to stay under rate limit
            time.sleep(REQUEST_DELAY)

        if processed >= max_files:
            break

    with open("audit_report.json", "w") as f:
        json.dump({"target_url": repo_url, "vulnerabilities": results}, f, indent=4)

    print(f"\n[+] Scan complete. {len(results)} vulnerability/ies found across {processed} file(s).")
    print("[+] Results saved to audit_report.json")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else input("Enter repo URL: ")
    scan_repo(url)