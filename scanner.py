import json
import os
import shutil
import sys
import stat
import time
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

try:
    from google import genai
except ImportError:
    genai = None

try:
    from git import Repo
    from git.exc import GitCommandError
except ImportError:
    Repo = None
    GitCommandError = Exception

TARGET_EXTENSIONS = (".py", ".java", ".js", ".php")
SKIP_DIRS = [".git", "node_modules", "venv", "tests", "templates"]

# Gemini free tier: ~15 RPM. Set delay to 5s to stay safely under limit.
REQUEST_DELAY = 5  # seconds between each file scan
MAX_RETRIES = 4
BASE_BACKOFF = 15  # seconds, doubles on each retry


def handle_remove_readonly(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def require_environment():
    if not Repo:
        print("Error: GitPython is not installed. Install it to use scanner.py.")
        return False
    if not api_key:
        print("Error: GEMINI_API_KEY is not set. Set it in the environment or .env.")
        return False
    if not genai:
        print("Error: google-genai package is not installed. Install it to use scanner.py.")
        return False
    return True


def audit_code(file_name, content):
    if not genai:
        return []
    for attempt in range(MAX_RETRIES):
        try:
            prompt = (
                f"Audit this code for security flaws. "
                f"Return ONLY a JSON array with this structure: "
                f"[{{\"file\": \"{file_name}\", \"type\": \"bug_type\", \"severity\": \"High\", \"description\": \"brief explanation\"}}]. "
                f"If no issues found, return an empty array []. "
                f"Code:\n{content[:3000]}"
            )
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                wait = BASE_BACKOFF * (2 ** attempt)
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
    if not require_environment():
        return

    if os.path.isdir(repo_url):
        path = repo_url
        print(f"[*] Using local repository path: {repo_url}")
    elif os.path.exists(repo_url):
        print(f"Error: path exists but is not a directory: {repo_url}")
        return
    else:
        path = "./live_target_repo"
        if os.path.exists(path):
            print("[*] Removing old cloned repo...")
            shutil.rmtree(path, onexc=handle_remove_readonly)

        print(f"[*] Cloning {repo_url} ...")
        try:
            Repo.clone_from(repo_url, path)
        except GitCommandError as exc:
            error_text = str(exc)
            print(f"Error cloning repository: {error_text}")
            if "protocol 'https' is not supported" in error_text.lower():
                print(
                    "Your Git installation does not support HTTPS cloning. "
                    "Install a Git distribution with HTTPS support or use a local repository path."
                )
            return
        except Exception as exc:
            print(f"Error cloning repository: {exc}")
            return
        print("[+] Clone successful.\n")

    results = []
    processed = 0

    for root, dirs, files in os.walk(path):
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

            time.sleep(REQUEST_DELAY)

        if processed >= max_files:
            break

    try:
        with open("audit_report.json", "w", encoding="utf-8") as f:
            json.dump({"target_url": repo_url, "vulnerabilities": results}, f, indent=4)
    except OSError as exc:
        print(f"Error writing audit_report.json: {exc}")
        return

    print(f"\n[+] Scan complete. {len(results)} vulnerability/ies found across {processed} file(s).")
    print("[+] Results saved to audit_report.json")


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else input("Enter repo URL: ")
    scan_repo(url)