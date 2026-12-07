# AdCraft AI ✦
**One brief. Multiple channels. A campaign built to be tested.**

Project #002 — an agentic generative AI campaign studio for freelancers, small businesses and marketing teams.

## Features
- Brand brief with approved facts, target audience, voice, goals and channels.
- Strategy agent chooses positioning, A/B hypothesis and budget weights.
- Channel-specific copy agents create two variants and a visual direction for Instagram, LinkedIn, Google Search or Email.
- Brand reviewer routes only flagged channels through a single revision round, then reassesses them. Human review is mandatory.
- Deterministic budget allocation, scenario calculator and rotating campaign calendar.
- Downloadable Markdown, CSV and JSON in a ZIP.

```mermaid
flowchart TD
 A[Brand brief] --> B[Strategist]
 B --> C[Channel creatives]
 C --> D[Brand reviewer]
 D -->|Flags selected channels| E[One targeted revision round]
 E --> F[Final reviewer]
 F --> G[Human approval and export]
 D -->|No flags| G
 B --> H[Budget and calendar tools]
 H --> G
```

## Run on Windows (PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open localhost:8501 in your browser. Start in Offline demo (template samples, no key). For Live AI, obtain your own key at https://console.groq.com/keys and enter it in the sidebar. Live mode sends the brief to Groq; avoid confidential data. Default model: openai/gpt-oss-20b; configurable.

## Tests
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Deployment
Create a GitHub repository, push the files, then select the repo, main branch and app.py in Streamlit Community Cloud. Visitors can run the offline demo or supply their own API key. Do not commit keys or shared secrets.

## Boundaries
This is a bounded LLM workflow, not a fully autonomous ad buyer. It does not publish, generate images, spend money, research live audiences, verify claims independently, or run actual A/B tests. Budget splits and scenario metrics are planning assumptions. Google Search length checks are basic; platform policy compliance requires human review. Demo is a generic template, not an AI output. The agent's review is not a legal or factual guarantee.

## Roadmap
- Brand asset uploads and brand voice profiles
- Creative image generation and poster exports
- Campaign performance import and experiment analytics
- Client-ready PDF proposals and human approval workflow



[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_App-FF4B4B?style=for-the-badge&logo=streamlit)](https://adcraft-ai-lab.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Agentic AI](https://img.shields.io/badge/Agentic_AI-Workflow-8A2BE2?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-AI_Inference-F55036?style=for-the-badge)
![Marketing](https://img.shields.io/badge/Marketing-Automation-FFA500?style=for-the-badge)




## Application Preview

### Campaign Dashboard
![Dashboard](assets/dashboard.png)

### Campaign Strategy
![Strategy](assets/strategy.png)

### Creative Studio
![Creatives](assets/creatives.png)

### Campaign Calendar
![Calendar](assets/calendar.png)

### Budget & A/B Experiment Lab
![Budget](assets/budget.png)

### Brand Guardian
![Review](assets/review.png)