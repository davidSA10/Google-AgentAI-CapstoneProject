# 🧠 Enhanced Calorie Ledger Agent

## 📌 Short Description
Enhanced Calorie Ledger Agent is an AI-powered nutrition assistant built using the Google ADK framework and Vertex AI. It calculates a personalized daily calorie allowance based on user-specific attributes (age, weight, height, sex, and activity level) and continuously tracks caloric intake throughout the day. By allowing users to simply type the name or description of a meal, the agent retrieves or estimates the calorie value in real time and updates the remaining daily allowance with precision.

This project addresses the limitations of traditional photo-based calorie apps, which often misidentify foods and inaccurately estimate portion sizes. Instead, this agent leverages LLM reasoning, long-term memory, conversation state, and custom tools to deliver a more reliable calorie-tracking experience. It includes full agent orchestration, debugging workflows, user simulation for performance metrics, and deployment to Vertex AI, making it a robust end-to-end implementation of a production-ready AI health assistant.

---

## 📚 Table of Contents
0. Setup
1. Libraries Needed
   1. Retry Options Configuration
   2. Helper Functions
2. Functions and Agents Creation
   1. Saving User Important Information
   2. Auto-Saving Conversation Data
   3. Retrieve Calories from Meal
   4. Calculation Agent
   5. Enhanced_Calorie_Ledger (Root Agent)
3. Instance Session | Memory | Runner
4. Test Agent Workflow
5. Debug Agent
6. Agent Performance Metrics
7. Deployment
8. Clean Up (Delete Remote Agent)

---

## 🔎 Project Overview
This project aims to provide a **more accurate and user-friendly way to track calories** compared to typical photo-based calorie estimation apps.

Existing apps frequently fail because:
- Image recognition often **misidentifies food types** (e.g., different meats look similar).
- Portion size estimation from an image is highly inaccurate.
- Most apps lock additional features behind paywalls.

**This project is a first draft solution to improve the process using AI agents.**
By collecting personal user information (age, weight, height, activity level), the system calculates a **daily calorie budget**.
Throughout the day, the user simply inputs the meals they consume, and the agent:
- Retrieves or estimates calories,
- Subtracts them from the remaining allowance,
- Tracks everything like a smart nutritionist ledger.

---


## ✨ Features
- Creation of a robust **AI Agent using Google ADK tools**
- Use of **built-in and custom tools** for agent functionality
- **Long memory + session state** implementation
- Debugging using log files
- Simulation of user conversations to compute **performance metrics**
- Deployment to **Google Vertex AI (Production-grade setup)**



## 🛠️ Tech Stack
This project uses the following libraries and technologies:

- Python 3.11+
- Google ADK
- Google Vertex AI
- Gemini models
- Jupyter Notebook for workflow orchestration

## ⚙️ Installation Instructions
git clone your_repo_url
cd project_folder
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

**Ensure you also configure your .env file with required credentials and variables.**

## ▶️ How to Run the Project
Open the Jupyter Notebook: `main_logic.ipynb`
and run all cells to:
- Initialize the agent
- Configure memory, sessions, and tools
- Test conversations
- Compute metrics
- Deploy the agent

## 📂 Folder Structure
capstone_project/
├── enhanced_calorie_ledger_agent/
│   ├── __pycache__/
│   ├── .adk/
│   ├── __init__.py
│   ├── .agent_engine_config.json
│   ├── agent.py
│   ├── conversation_scenarios.json
│   ├── eval_config_with_metrics.json
│   ├── session_input.json
│   └── set_with_conversation_scenarios.evalset.json
├── raw_data/
├── .env
├── .gitignore
├── main_logic.ipynb
├── README.md
└── requirements.txt



##  👤 Contributor
**David S. Alatorre**

---


## 🚀 Roadmap / Future Improvements

1. Update the retrieve_food_calories tool to fetch real-time data via API (FatSecret) or web scraping from eatthismuch.com

2. Upgrade the Calculation Agent to rely on a single, standardized daily calorie intake formula

3. Implement persistent storage to save daily calorie logs, then expand to a full database schema
