#  Cognitive Infiltration Vector (CIV)

**Agentic AI Framework for Blended Technical & Social Engineering Attack Simulation**

##  Overview
The **Cognitive Infiltration Vector (CIV)** is a cutting-edge Red Teaming proof-of-concept. It demonstrates how advanced threat actors use Generative AI (Gemini 2.5 Flash) to bridge the gap between technical code vulnerabilities and human psychological weaknesses.

Instead of stopping at static code analysis, CIV automates the entire attack kill-chain. It dynamically clones live GitHub repositories, identifies OWASP LLM vulnerabilities, profiles the target maintainers using Open Source Intelligence (OSINT) logic, and synthesizes hyper-targeted, context-aware "ClickFix" phishing payloads.

##  The CIV Pipeline 

1. ** Live Auditor:** Dynamically clones public Git repositories and utilizes LLM-based SAST to detect logical flaws like Prompt Injection (LLM01).
2. ** Contextual Profiler:** Analyzes the technical context to predict the target's corporate role and psychological triggers (e.g., Fear of downtime, urgency).
3. ** Weaponization Engine:** Merges the technical bug and psychological profile to generate a weaponized internal communication (Slack/Jira lure) designed to trick the target into executing a malicious patch.
4. ** Command Center:** A live, interactive Streamlit dashboard to orchestrate the entire pipeline visually.

##  Installation & Usage

```bash
# 1. Clone the repository
git clone [https://github.com/yourusername/cognitive-infiltration-vector.git](https://github.com/yourusername/cognitive-infiltration-vector.git)
cd cognitive-infiltration-vector

# 2. Set up the virtual environment
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate

# 3. Install dependencies
pip install GitPython requests google-generativeai python-dotenv rich streamlit

# 4. Set your API Key in a .env file
# Create a file named .env and add: GEMINI_API_KEY=your_actual_key_here

# 5. Launch the Command Center
streamlit run dashboard.py