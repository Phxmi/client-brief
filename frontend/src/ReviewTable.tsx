import { useMemo, useState } from 'react'
import { fmtDate, fmtTime } from './api'
import { RiskPill, SentimentPill } from './parts'
import type { ArticlesPayload } from './types'

export function ReviewTable({ data }: { data: ArticlesPayload }) {
  const [query, setQuery] = useState('')
  const [onlyFiltered, setOnlyFiltered] = useState(false)
  const [openId, setOpenId] = useState<number | null>(null)

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    return data.articles.filter(
      (a) =>
        (!onlyFiltered || a.relevance === 'none') &&
        (!q || `${a.headline} ${a.body} ${a.source}`.toLowerCase().includes(q)),
    )
  }, [data, query, onlyFiltered])

  return (
    <div className="review">
      <h2>Review AI output</h2>
      <p className="hint">Compare each article with what the AI said about it. Tap a row for the full text.</p>
      <input
        className="search"
        placeholder="Search articles…"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <label className="check">
        <input type="checkbox" checked={onlyFiltered} onChange={(e) => setOnlyFiltered(e.target.checked)} />
        Only articles filtered out as not about the client
      </label>
      <p className="hint">{rows.length} of {data.articles.length} articles</p>
      {rows.map((a) => (
        <article key={a.id} className="card row" onClick={() => setOpenId(openId === a.id ? null : a.id)}>
          <div className="meta">
            #{a.id} · {a.source} · {fmtDate(a.published_at)} {fmtTime(a.published_at)} · {a.language}
          </div>
          <strong>{a.headline}</strong>
          <div className="pills">
            {a.relevance === 'none' ? (
              <span className="pill neutral-pill">not about client</span>
            ) : (
              <>
                <RiskPill risk={a.risk} />
                <SentimentPill sentiment={a.sentiment} />
                <span className="pill neutral-pill">{a.story_id ?? ''}</span>
              </>
            )}
            {a.duplicate_of && <span className="pill neutral-pill">duplicate of #{a.duplicate_of}</span>}
          </div>
          <p>
            <b>AI summary:</b> {a.summary}
          </p>
          {openId === a.id && (
            <div className="expand">
              <p>{a.body}</p>
              <p>
                <b>Relevance:</b> {a.relevance} — {a.relevance_reason}
              </p>
              <p>
                <b>Claim status:</b> {a.claim_status} · <b>Company response:</b> {a.company_response}
              </p>
              {a.evidence_quote && (
                <p>
                  <b>Evidence:</b> “{a.evidence_quote}”
                </p>
              )}
            </div>
          )}
        </article>
      ))}
    </div>
  )
}
