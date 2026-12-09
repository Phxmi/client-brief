import { fmtDate, fmtTime } from './api'
import { RiskPill, SentimentPill, Trigger } from './parts'
import type { ArticleRow, Story } from './types'

function List({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null
  return (
    <div className="block">
      <h4>{title}</h4>
      <ul>
        {items.map((i) => (
          <li key={i}>{i}</li>
        ))}
      </ul>
    </div>
  )
}

export function StoryDetail({
  story,
  articles,
  saved,
  onToggleSave,
  onBack,
}: {
  story: Story
  articles: ArticleRow[]
  saved: boolean
  onToggleSave: () => void
  onBack: () => void
}) {
  const sources = articles
    .filter((a) => a.story_id === story.id && !a.duplicate_of)
    .sort((a, b) => a.published_at.localeCompare(b.published_at))

  return (
    <div className="detail">
      <div className="toolbar">
        <button className="link" onClick={onBack}>
          ← Back
        </button>
        <button className="link" onClick={onToggleSave}>
          {saved ? '★ Saved' : '☆ Save'}
        </button>
      </div>
      <div className="detail-body">
        <div className="detail-main">
          <div className="pills">
            <RiskPill risk={story.risk} />
            <SentimentPill sentiment={story.sentiment} />
            {story.needs_human_review && <span className="pill neutral-pill">needs review</span>}
          </div>
          <h2>{story.headline}</h2>
          <p>{story.summary}</p>
          <Trigger trigger={story.trigger} />
          {story.risk_rationale && (
            <div className="block">
              <h4>Why this rating</h4>
              <p>{story.risk_rationale}</p>
            </div>
          )}
          <List title="Confirmed" items={story.confirmed_facts} />
          <List title="Unverified" items={story.unverified_claims} />
          <List title="Contradictions" items={story.contradictions} />
          {story.recommended_action && (
            <div className="block">
              <h4>Recommended action</h4>
              <p>{story.recommended_action}</p>
            </div>
          )}
        </div>
        <aside className="detail-sources">
          <div className="block">
            <h4>Source articles ({sources.length})</h4>
            {sources.map((a) => (
              <article key={a.id} className="source">
                <div className="meta">
                  #{a.id} · {a.source} · {fmtDate(a.published_at)}, {fmtTime(a.published_at)} · {a.language}
                </div>
                <strong>{a.headline}</strong>
                <p>{a.body}</p>
              </article>
            ))}
          </div>
        </aside>
      </div>
    </div>
  )
}
