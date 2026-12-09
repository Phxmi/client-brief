import { useState } from 'react'
import { fmtTime } from './api'
import { RiskPill, Trigger } from './parts'
import type { Story } from './types'

export function AlertCard({ story, onOpen }: { story: Story; onOpen: () => void }) {
  const original = story.draft?.statement ?? ''
  const [text, setText] = useState(original)
  const [editing, setEditing] = useState(false)
  const [sending, setSending] = useState(false)
  const [sent, setSent] = useState(false)
  const [expanded, setExpanded] = useState(false)

  return (
    <section className="card alert">
      <RiskPill risk={story.risk} />
      <button className="headline-btn" onClick={onOpen}>
        <h2>{story.headline}</h2>
      </button>
      <p className="meta">
        {story.lead_source}, {fmtTime(story.lead_time)}
        {story.more_sources > 0 && `, and ${story.more_sources} more sources`}
      </p>
      <Trigger trigger={story.trigger} />

      <div className="draft">
        <button
          className="draft-toggle"
          aria-expanded={expanded}
          aria-controls="draft-panel"
          onClick={() => setExpanded((e) => !e)}
        >
          <span className="draft-label">AI draft statement</span>
          <span className="chevron" aria-hidden="true">
            {expanded ? '▲' : '▼'}
          </span>
        </button>
        {expanded && (
          <div id="draft-panel">
            {story.draft &&
              (editing ? (
                <textarea value={text} onChange={(e) => setText(e.target.value)} rows={9} />
              ) : (
                <p className="draft-text">{text}</p>
              ))}
            <div className="actions">
              <button className="btn primary" onClick={() => setSending(true)} disabled={!story.draft || editing}>
                {sent ? 'Sent ✓' : 'Send to client'}
              </button>
              <button className="btn" onClick={() => setEditing((e) => !e)} disabled={!story.draft}>
                {editing ? 'Done' : 'Edit'}
              </button>
            </div>
          </div>
        )}
      </div>

      <button className="link" onClick={onOpen}>
        View evidence and sources →
      </button>

      {sending && (
        <div className="sheet-backdrop" onClick={() => setSending(false)}>
          <div className="sheet" onClick={(e) => e.stopPropagation()}>
            <h3>Review before sending</h3>
            <p className="draft-text">{text}</p>
            {story.draft && story.draft.avoid_saying.length > 0 && (
              <details>
                <summary>Avoid saying</summary>
                <ul>
                  {story.draft.avoid_saying.map((a) => (
                    <li key={a}>{a}</li>
                  ))}
                </ul>
              </details>
            )}
            <p className="hint">Demo only: nothing is actually sent.</p>
            <div className="actions">
              <button
                className="btn primary"
                onClick={() => {
                  setSent(true)
                  setSending(false)
                }}
              >
                Confirm send (demo)
              </button>
              <button className="btn" onClick={() => setSending(false)}>
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}
