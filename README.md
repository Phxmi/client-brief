# Morning Brief

An AI morning news brief for communications account executives. It reads news articles about a client, groups them into storylines, rates the risk of each one, and drafts a holding statement for the most serious. The pilot client is **Teratai Digital Bank**, a fictional Malaysian bank, with 60 sample articles in English, Bahasa Malaysia and Manglish.

- **Backend:** Python, FastAPI, Anthropic API
- **Front end:** React, Vite, TypeScript
- **Storage:** none. The pipeline writes `data/output/brief.json` and the API serves it.
- **AI model used:** Claude Haiku 5.5 due to its speed, low cost and capabilities in handling high-volume, straightforward tasks.
- **Cost per run estimation:** RM0.16
- **What would I build next with one more week:** I would develop an AI Model Evaluation Matrix to systematically evaluate and compare different LLMs for the article summarization task. The evaluation would focus on three key dimensions: accuracy, response speed, and API cost. This would help identify the most suitable model by balancing summary quality, processing efficiency, and operational costs, ensuring the system uses an LLM that is both effective and cost-efficient.

## Requirements

- Python 3.13
- Node.js 22 and npm
- An Anthropic API key (only needed to generate a new brief, not to view the existing one)

## Setup

```bash
# 1. Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# 2. Front end
cd frontend
npm install
cd ..
```

Create a `.env` file in the project root (it is gitignored):

```
ANTHROPIC_API_KEY=your-key-here
ANTHROPIC_MODEL=claude-haiku-5-5
```

`ANTHROPIC_MODEL` is required to run the pipeline. Optional: `PIPELINE_WORKERS` sets the number of parallel API calls (default 6).

## Run the app

The repo includes a generated brief, so you can view the app without an API key.

**Option A: one server (like production)**

```bash
cd frontend && npm run build && cd ..
uvicorn backend.main:app --port 8000
```

Open http://localhost:8000.

**Option B: development with hot reload**

```bash
# terminal 1
uvicorn backend.main:app --port 8000 --reload

# terminal 2
cd frontend && npm run dev
```

Open the address Vite prints (usually http://localhost:5173). It proxies `/api` to port 8000.

## Generate a new brief

```bash
python -m backend.run_pipeline
```

This reads `data/articles.json`, calls the model, writes `data/output/brief.json`, and prints the brief and a cost table in the terminal. Refresh the page to see the result.


## How the pipeline works

1. Load the articles and merge exact duplicate copies.
2. Analyse each article: relevance, language, summary, sentiment, risk, and what the company said.
3. Drop articles about other things that share the client's name.
4. Group the rest into storylines.
5. Assess each storyline: risk, confirmed facts versus unverified claims, contradictions, recommended action.
6. Rank by risk, then trajectory, then number of sources, then recency.
7. For a high-risk top story, draft a holding statement using only supported facts.

## Estimation cost per run
- Cost depends entirely on AI model chosen, how many article processed and how often brief is created
- Total cost for brief generation in the brief.json file was around RM0.16

All people, companies and articles in the sample data are fictional.
