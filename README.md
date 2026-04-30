Project OverviewCognitive Infiltration Vector (CIV) is a hybrid cybersecurity framework developed to bridge the gap between technical vulnerability discovery and human-centric exploitation. While traditional scanners focus solely on code flaws, CIV uses Generative AI and Ensemble Machine Learning to predict how a human target can be manipulated to exploit those flaws.The project name reflects its core mission:Cognitive: Targeting the human decision-making process via psychological triggers.Infiltration: Achieving unauthorized access by exploiting the "weakest link"—human trust.Vector: The AI-generated pathway (Phishing Lure) used to deliver the attack.🛠️ Technical ArchitectureThe system operates through a modular four-layer pipeline:

1. The Auditor (scanner.py)Performs Semantic Code Auditing using the Gemini-2.0-Flash model. It identifies logical vulnerabilities (IDOR, SSRF, SQLi) by understanding code context rather than just pattern matching.

2. The Profiler (profiler.py)The "Strategist" layer. It utilizes a Random Forest Classifier to map vulnerabilities to organizational roles (e.g., Database Admin) and predicts the most effective psychological trigger (e.g., Urgency, Fear).

3. The Neuro-Striker (striker.py)The weaponization engine. It generates high-efficacy attack lures using Natural Language Processing (NLP). It calculates an Efficacy Score using TextBlob to measure the persuasiveness of the message.

4. The Strategic Reporter (reporter.py)Aggregates technical findings, ML predictions, and generated payloads into a professional Markdown security advisory (FINAL_ADVISORY.md).

🚀 Tech StackComponentTechnologyLanguagePython 3.13Generative AIGoogle Gemini-2.0-FlashMachine LearningScikit-learn (Random Forest), NumPy, PandasNLP AnalysisTextBlob (Subjectivity & Polarity Scoring)UI/DashboardStreamlitAutomationGitPython, Subprocess, Dotenv📈

 Machine Learning LogicThe Profiler uses an ensemble of Decision Trees to ensure robust behavioral predictions. The final trigger is selected via a majority voting mechanism:$$RF(x) = \text{arg max}_{y} \sum_{i=1}^{N} I(T_i(x) = y)$$$N$: Number of trees in the forest.$T_i(x)$: Prediction of an individual tree.$y$: The predicted psychological trigger.📂 Project Structuredashboard.py:
 
  The main Streamlit interface.model_trainer.py: Script to train and serialize the ML model.civ_ml_model.pkl: The pre-trained "Pickle" binary of the Random Forest model.threat_data.csv: Synthetic dataset of historical attack patterns..env: Secure storage for Gemini API keys.live_target_repo/: Temporary directory for cloned GitHub repositories.⚙️ Installation & SetupClone the Repository:Bashgit clone <your-repo-url>
cd COGNITIVE-INFILTRATION-VECTOR
Install Dependencies:Bashpip install -r requirements.txt

3.  **Configure API Keys:**
    Create a `.env` file and add your Gemini API Key:
    ```text
    GOOGLE_API_KEY=your_actual_key_here
    ```
4.  **Run the Dashboard:**
    ```bash
    streamlit run dashboard.py
    
⚠️ Ethical DisclaimerThis tool is developed for educational and authorized Red Teaming purposes only. Unauthorized use of this framework against systems without explicit permission is illegal and unethical. The goal of CIV is to help organizations strengthen their defenses by understanding the intersection of technical and human vulnerabilities.