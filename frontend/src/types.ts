export type Risk = 'none' | 'low' | 'medium' | 'high'
export type Sentiment = 'positive' | 'neutral' | 'negative' | 'mixed'

export interface DraftClaim {
  text: string
  status: 'sourced'
  source_doc_ids: number[]
}

export interface Draft {
  statement: string
  claims: DraftClaim[]
  avoid_saying: string[]
}

export interface Story {
  id: string
  cluster_label: string
  headline: string
  summary: string
  risk: Risk
  risk_rationale: string
  sentiment: Sentiment
  trajectory: 'escalating' | 'stable' | 'fading'
  lead_doc_id: number
  lead_source: string
  lead_time: string
  more_sources: number
  sources: string[]
  article_ids: number[]
  trigger: { quote: string; source: string; article_id: number }
  confirmed_facts: string[]
  unverified_claims: string[]
  company_position: string
  contradictions: string[]
  recommended_action: string
  needs_human_review: boolean
  draft?: Draft
}

export interface Brief {
  client: string
  as_of: string
  model: string
  stats: { articles: number; unique_texts: number; relevant_stories: number; filtered_out: number }
  top_alert: Story | null
  other_news: Story[]
}

export interface ArticleRow {
  id: number
  published_at: string
  source: string
  headline: string
  body: string
  duplicate_of: number | null
  story_id: string | null
  relevance: 'direct' | 'indirect' | 'none'
  relevance_reason: string
  language: string
  summary: string
  topic: string
  sentiment: Sentiment
  risk: Risk
  claim_status: string
  company_response: string
  key_facts: string[]
  evidence_quote: string
}

export interface ArticlesPayload {
  articles: ArticleRow[]
  filtered_out: { article_ids: number[]; headline: string; source: string; reason: string }[]
}
