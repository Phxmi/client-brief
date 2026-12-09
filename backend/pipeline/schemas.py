from typing import Literal

from pydantic import BaseModel, Field

Risk = Literal["none", "low", "medium", "high"]
Sentiment = Literal["positive", "neutral", "negative", "mixed"]
Relevance = Literal["direct", "indirect", "none"]
ClaimStatus = Literal[
    "confirmed_fact",
    "unverified_claim",
    "company_denial",
    "opinion",
    "promotional",
    "not_applicable",
]


class ArticleAnalysis(BaseModel):
    relevance: Relevance = Field(
        description="direct: the article is about the client. indirect: about the industry, a rival or a regulator but names or affects the client. none: a different entity that only shares a name or keyword."
    )
    relevance_reason: str
    language: Literal["EN", "BM", "Mixed"]
    summary: str = Field(description="One plain-English sentence. Translate if the article is not in English.")
    topic: str = Field(description="Short label, e.g. 'app outage', 'job cuts rumour', 'product launch'.")
    sentiment: Sentiment = Field(description="Tone of the article towards the client.")
    risk: Risk = Field(description="Reputational risk this article alone poses to the client.")
    claim_status: ClaimStatus
    company_response: str = Field(description="What the client has said or done in this article, or 'none'.")
    key_facts: list[str] = Field(description="Facts stated in the article, each attributed (who said it).")
    evidence_quote: str = Field(description="Short verbatim quote (max 25 words) supporting the risk rating. Empty if risk is none.")


class ClusterAssignment(BaseModel):
    label: str = Field(description="Neutral label for the storyline.")
    doc_ids: list[int]


class ClusterPlan(BaseModel):
    clusters: list[ClusterAssignment]


class ClusterAssessment(BaseModel):
    headline: str = Field(description="Neutral, factual headline for the storyline (max 14 words).")
    summary: str = Field(description="2-3 sentences: what is happening, who says it, current company position.")
    risk: Risk
    risk_rationale: str = Field(description="Why this risk level: severity, spread, source credibility, whether the client has responded.")
    sentiment: Sentiment
    trajectory: Literal["escalating", "stable", "fading"]
    lead_doc_id: int = Field(description="The single most significant article to cite as the lead source.")
    confirmed_facts: list[str]
    unverified_claims: list[str]
    company_position: str
    contradictions: list[str] = Field(
        description="Places where later reporting conflicts with something the company said earlier. Empty if none."
    )
    recommended_action: str = Field(description="One concrete next step for the account executive.")
    needs_human_review: bool


class DraftClaim(BaseModel):
    text: str
    status: Literal["sourced"]
    source_doc_ids: list[int]


class DraftStatement(BaseModel):
    statement: str = Field(
        description="Plain-text holding statement the client could issue. Contains only supported facts, with no placeholders."
    )
    claims: list[DraftClaim]
    avoid_saying: list[str]
