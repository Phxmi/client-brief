import hashlib
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from . import config, prompts, usage
from .llm import call_structured
from .schemas import (
    ArticleAnalysis,
    ClusterAssessment,
    ClusterPlan,
    DraftStatement,
)

RISK_WEIGHT = {"none": 0, "low": 1, "medium": 2, "high": 3}
TRAJECTORY_WEIGHT = {"fading": 0, "stable": 1, "escalating": 2}


def load_docs() -> list[dict]:
    """Load articles and collapse exact duplicate wire copies into one doc that remembers every source."""
    articles = json.loads(config.ARTICLES_PATH.read_text())
    groups: dict[str, list[dict]] = defaultdict(list)
    for a in articles:
        groups[hashlib.sha256(a["body"].strip().lower().encode()).hexdigest()].append(a)
    docs = []
    for group in groups.values():
        group.sort(key=lambda a: (a["published_at"], a["id"]))
        first = group[0]
        docs.append(
            {
                **first,
                "article_ids": [a["id"] for a in group],
                "sources": list(dict.fromkeys(a["source"] for a in group)),
            }
        )
    return sorted(docs, key=lambda d: d["published_at"])


def article_block(d: dict) -> str:
    return (
        f"[doc {d['id']}] {d['published_at']} | {', '.join(d['sources'])}\n"
        f"<article>\nHeadline: {d['headline']}\n{d['body']}\n</article>"
    )


def analyse_doc(d: dict) -> ArticleAnalysis:
    return call_structured(prompts.ANALYSE_SYSTEM, article_block(d), ArticleAnalysis)


def cluster_docs(docs: list[dict], analyses: dict[int, ArticleAnalysis]) -> list[dict]:
    lines = [
        f"[doc {d['id']}] {d['published_at']} | {', '.join(d['sources'])} | {d['headline']} | {analyses[d['id']].summary}"
        for d in docs
    ]
    plan = call_structured(prompts.CLUSTER_SYSTEM, "\n".join(lines), ClusterPlan, max_tokens=4000)

    valid = {d["id"] for d in docs}
    seen: set[int] = set()
    clusters = []
    for c in plan.clusters:
        ids = [i for i in c.doc_ids if i in valid and i not in seen]
        seen.update(ids)
        if ids:
            clusters.append({"label": c.label, "doc_ids": ids})
    for d in docs:
        if d["id"] not in seen:
            clusters.append({"label": analyses[d["id"]].topic, "doc_ids": [d["id"]]})
    return clusters


def _norm(s: str) -> str:
    return " ".join(s.replace("“", '"').replace("”", '"').split())


def trigger_quote(lead: dict, cdocs: list[dict], analyses: dict) -> dict:
    """Pick a short quote that really appears in an article of the storyline: the lead article's evidence first, then the highest-risk article's."""
    ranked = sorted(cdocs, key=lambda d: RISK_WEIGHT[analyses[d["id"]].risk], reverse=True)
    for d in [lead, *ranked]:
        quote = _norm(analyses[d["id"]].evidence_quote).strip(" \"'.…")
        if quote and quote in _norm(d["body"]):
            return {"quote": quote, "source": d["sources"][0], "article_id": d["id"]}
    first_sentence = _norm(lead["body"]).split(". ")[0].rstrip(".")
    return {"quote": first_sentence, "source": lead["sources"][0], "article_id": lead["id"]}


def build_item(cluster: dict, docs_by_id: dict, analyses: dict) -> dict:
    cdocs = sorted((docs_by_id[i] for i in cluster["doc_ids"]), key=lambda d: d["published_at"])
    all_sources = list(dict.fromkeys(s for d in cdocs for s in d["sources"]))
    article_ids = [a for d in cdocs for a in d["article_ids"]]

    if len(cdocs) == 1:
        d, a = cdocs[0], analyses[cdocs[0]["id"]]
        assessment = {
            "headline": d["headline"],
            "summary": a.summary,
            "risk": a.risk,
            "risk_rationale": a.relevance_reason if a.risk == "none" else a.evidence_quote,
            "sentiment": a.sentiment,
            "trajectory": "stable",
            "lead_doc_id": d["id"],
            "confirmed_facts": [],
            "unverified_claims": [],
            "company_position": a.company_response,
            "contradictions": [],
            "recommended_action": "",
            "needs_human_review": False,
        }
    else:
        block = "\n\n".join(article_block(d) for d in cdocs)
        assessment = call_structured(
            prompts.ASSESS_SYSTEM, f"Storyline: {cluster['label']}\n\n{block}", ClusterAssessment, max_tokens=3000
        ).model_dump()

    lead = docs_by_id.get(assessment["lead_doc_id"], cdocs[-1])
    others = [s for s in all_sources if s not in lead["sources"]]
    return {
        "cluster_label": cluster["label"],
        **assessment,
        "lead_source": lead["sources"][0],
        "lead_time": lead["published_at"],
        "more_sources": len(others),
        "sources": all_sources,
        "article_ids": article_ids,
        "trigger": trigger_quote(lead, cdocs, analyses),
    }


def rank_key(item: dict) -> tuple:
    return (
        RISK_WEIGHT[item["risk"]],
        TRAJECTORY_WEIGHT[item["trajectory"]],
        len(item["sources"]),
        item["lead_time"],
    )


def draft_statement(item: dict, docs_by_id: dict) -> DraftStatement:
    cdocs = sorted((docs_by_id[i] for i in item["doc_ids"]), key=lambda d: d["published_at"])
    facts = json.dumps(
        {
            "headline": item["headline"],
            "confirmed_facts": item["confirmed_facts"],
            "unverified_claims": item["unverified_claims"],
            "company_position": item["company_position"],
            "contradictions": item["contradictions"],
        },
        ensure_ascii=False,
        indent=2,
    )
    block = "\n\n".join(article_block(d) for d in cdocs)
    return call_structured(
        prompts.DRAFT_SYSTEM, f"Assessment:\n{facts}\n\nSource articles:\n{block}", DraftStatement
    )


def run() -> dict:
    usage.reset()
    docs = load_docs()
    docs_by_id = {d["id"]: d for d in docs}
    as_of = max(datetime.fromisoformat(d["published_at"]) for d in docs)

    with ThreadPoolExecutor(config.MAX_WORKERS) as pool:
        results = list(pool.map(analyse_doc, docs))
    analyses = {d["id"]: r for d, r in zip(docs, results)}

    relevant = [d for d in docs if analyses[d["id"]].relevance != "none"]
    filtered_out = [
        {
            "article_ids": d["article_ids"],
            "headline": d["headline"],
            "source": d["sources"][0],
            "reason": analyses[d["id"]].relevance_reason,
        }
        for d in docs
        if analyses[d["id"]].relevance == "none"
    ]

    clusters = cluster_docs(relevant, analyses)
    with ThreadPoolExecutor(config.MAX_WORKERS) as pool:
        items = list(pool.map(lambda c: build_item(c, docs_by_id, analyses), clusters))
    for item, c in zip(items, clusters):
        item["doc_ids"] = c["doc_ids"]
    items.sort(key=rank_key, reverse=True)
    for n, item in enumerate(items, 1):
        item["id"] = f"story-{n}"

    top = items[0] if items and items[0]["risk"] in ("medium", "high") else None
    if top and top["risk"] == "high":
        top["draft"] = draft_statement(top, docs_by_id).model_dump()
    others = [i for i in items if i is not top]

    article_rows = []
    cluster_of = {a: i["id"] for i in items for a in i["article_ids"]}
    raw_by_id = {a["id"]: a for a in json.loads(config.ARTICLES_PATH.read_text())}
    for d in docs:
        a = analyses[d["id"]]
        for aid in d["article_ids"]:
            src = raw_by_id[aid]
            article_rows.append(
                {
                    "id": aid,
                    "published_at": src["published_at"],
                    "source": src["source"],
                    "headline": src["headline"],
                    "body": src["body"],
                    "duplicate_of": d["id"] if aid != d["id"] else None,
                    "story_id": cluster_of.get(aid),
                    **a.model_dump(),
                }
            )
    article_rows.sort(key=lambda r: r["id"])

    return {
        "client": config.CLIENT_NAME,
        "as_of": as_of.isoformat(),
        "model": config.MODEL,
        "stats": {
            "articles": len(article_rows),
            "unique_texts": len(docs),
            "relevant_stories": len(items),
            "filtered_out": sum(len(f["article_ids"]) for f in filtered_out),
        },
        "top_alert": top,
        "other_news": others,
        "filtered_out": filtered_out,
        "usage": usage.summary(config.MODEL),
        "articles": article_rows,
    }
