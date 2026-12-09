# Morning Brief — Project Plan

An AI app that reads the news and gives account executives a morning brief on their client, so they can warn the client early. Pilot client: **Teratai Digital Bank** (fictional, Malaysia). Input: 60 news articles in `data/articles.json` (English, Bahasa Malaysia, Manglish).

## Decisions

| Area | Choice |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Front end | React (Vite), mobile-first, built from the alert-first design |
| LLM | Anthropic, Sonnet (`ANTHROPIC_MODEL`, default `claude-sonnet-4-5`), temperature 0, structured output via forced tool use |
| Deploy | One Docker service (FastAPI serves the built React app) on Render, one public URL |
| Eval | Deferred. Output is checked by hand against the source articles (see "Manual checking") |
| Storage | No database. Cached JSON in `data/output/` |

## Design notes (alert-first mobile design)

- Top card: the single highest-risk storyline, with headline, "lead source, time, and N more sources", a short verbatim quote from the article that triggered the alert (verified against the article text in code), an AI draft statement, and **Send to client** / **Edit**.
- Below: "Other news" with a sentiment pill per item.
- Risks found in the design, handled in the build:
  - The draft must not state unverified facts (e.g. "all funds are safe"). Unverified claims are left out of the draft, which is plain ready-to-send text.
  - **Send to client** needs a review step; for the demo it only copies, it never sends.
  - Malay articles must not fall into "Unknown" sentiment. "Unknown" is not an allowed sentiment.
  - The trigger quote is the model's evidence quote for the lead article. Code checks it appears word for word in an article of the storyline, and falls back to the lead article's first sentence.

## Pipeline (`backend/pipeline/`)

1. **Load and dedupe.** Identical wire copies collapse into one doc that remembers every source.
2. **Analyse each article** (parallel LLM calls): relevance (direct / indirect / none), language, English summary, topic, sentiment, risk, claim status (fact / unverified / denial / opinion / promo), company response, quote.
3. **Filter.** Drop articles about other things named Teratai (festival, restaurant, football club).
4. **Cluster** relevant articles into storylines. Unassigned items become their own storyline.
5. **Assess each storyline** (multi-article only): risk and rationale, trajectory, confirmed facts vs unverified claims, contradictions with earlier company statements, lead article, recommended action, needs-review flag.
6. **Rank** by risk, then trajectory, then number of sources, then recency. The top medium/high item is the top alert.
7. **Draft** a holding statement for a high-risk top alert, built only from confirmed facts (unverified claims are omitted), with every claim listed with its source, plus "avoid saying".
8. **Write** `data/output/brief.json`: top alert, other news, filtered-out articles, and a per-article table for review.

Run: `python -m backend.run_pipeline` (needs `ANTHROPIC_API_KEY` in `.env`). LLM responses are cached in `data/cache/`, so reruns are free unless prompts or inputs change.

## Running the app locally

```
# API (serves data/output/brief.json, and frontend/dist if built)
.venv/bin/uvicorn backend.main:app --port 8000

# Front end with hot reload (proxies /api to :8000)
cd frontend && npm install && npm run dev

# Or build once and open http://localhost:8000
cd frontend && npm run build
```

Endpoints: `GET /api/health`, `GET /api/brief`, `GET /api/articles`, `POST /api/regenerate` (needs the `ADMIN_TOKEN` env var and an `X-Admin-Token` header; one run per 5 minutes; disabled if `ADMIN_TOKEN` is unset), `GET /api/regenerate/status`.

## Manual checking (no automated eval for now)

Compare `brief.json` with the articles:

1. The top alert is the real crisis and nothing serious is missed.
2. Duplicates and syndicated copies are merged; the source count is right.
3. Malay and Manglish articles get a real sentiment and risk.
4. Rumours and denials (e.g. job cuts) are treated as unverified, not fact.
5. Look-alike "Teratai" items are filtered out.
6. The draft contains no invented or over-extended claims (e.g. "no customer data affected" is not "funds are safe").
7. Every claim can be traced to a source article.

## Milestones

1. Backend pipeline and brief output (done, pending first live run).
2. Review and tune prompts from manual checks.
3. FastAPI endpoints: `GET /api/brief`, `GET /api/articles`, optional rate-limited `POST /api/regenerate`.
4. React UI from the design, plus a review table of all articles next to their AI output.
5. Dockerfile, deploy to Render, smoke-test the public URL.

## Public demo safety

- The page loads cached output, so it is fast and costs no API calls.
- Any regenerate action is rate-limited and capped; the API key stays server-side; set a spend limit on the key.
- Show a notice that all data is fictional.
- Free hosting tiers sleep when idle: warm the URL before the interview.
