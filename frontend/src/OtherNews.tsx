import { useMemo, useState } from 'react'
import { SentimentPill } from './parts'
import type { Risk, Sentiment, Story } from './types'

type SortKey = 'newest' | 'risk' | 'sources'

const SORTS: { id: SortKey; label: string }[] = [
  { id: 'newest', label: 'Newest' },
  { id: 'risk', label: 'Highest risk' },
  { id: 'sources', label: 'Most sources' },
]
const SENTIMENTS: Sentiment[] = ['negative', 'mixed', 'neutral', 'positive']
const RISKS: Risk[] = ['high', 'medium', 'low', 'none']
const RISK_ORDER: Record<Risk, number> = { high: 3, medium: 2, low: 1, none: 0 }

const cap = (s: string) => s[0].toUpperCase() + s.slice(1)

function Chips<T extends string>({
  label,
  options,
  value,
  onChange,
}: {
  label: string
  options: T[]
  value: T | null
  onChange: (v: T | null) => void
}) {
  return (
    <div className="control-group">
      <h4>{label}</h4>
      <div className="chips">
        <button className={`chip ${value === null ? 'on' : ''}`} onClick={() => onChange(null)}>
          All
        </button>
        {options.map((o) => (
          <button key={o} className={`chip ${value === o ? 'on' : ''}`} onClick={() => onChange(value === o ? null : o)}>
            {cap(o)}
          </button>
        ))}
      </div>
    </div>
  )
}

export function OtherNews({ stories, onOpen }: { stories: Story[]; onOpen: (id: string) => void }) {
  const [panel, setPanel] = useState(false)
  const [sort, setSort] = useState<SortKey | null>(null)
  const [sentiment, setSentiment] = useState<Sentiment | null>(null)
  const [risk, setRisk] = useState<Risk | null>(null)

  const active = (sentiment ? 1 : 0) + (risk ? 1 : 0) + (sort ? 1 : 0)

  const shown = useMemo(() => {
    const list = stories.filter((s) => (!sentiment || s.sentiment === sentiment) && (!risk || s.risk === risk))
    if (sort === 'newest') list.sort((a, b) => b.lead_time.localeCompare(a.lead_time))
    if (sort === 'risk') list.sort((a, b) => RISK_ORDER[b.risk] - RISK_ORDER[a.risk])
    if (sort === 'sources') list.sort((a, b) => b.sources.length - a.sources.length)
    return list
  }, [stories, sort, sentiment, risk])

  const reset = () => {
    setSort(null)
    setSentiment(null)
    setRisk(null)
  }

  return (
    <>
      <div className="section-row">
        <h3 className="section">Other news</h3>
        <button className="filter-btn" aria-expanded={panel} onClick={() => setPanel((p) => !p)}>
          <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">
            <path d="M3 5h14M6 10h8M9 15h2" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" fill="none" />
          </svg>
          Filter &amp; sort
          {active > 0 && <span className="badge">{active}</span>}
        </button>
      </div>

      {panel && (
        <div className="card controls">
          <div className="control-group">
            <h4>Sort by</h4>
            <div className="chips">
              {SORTS.map((s) => (
                <button key={s.id} className={`chip ${sort === s.id ? 'on' : ''}`} onClick={() => setSort(sort === s.id ? null : s.id)}>
                  {s.label}
                </button>
              ))}
            </div>
          </div>
          <Chips label="Sentiment" options={SENTIMENTS} value={sentiment} onChange={setSentiment} />
          <Chips label="Risk" options={RISKS} value={risk} onChange={setRisk} />
          <button className="link" onClick={reset} disabled={active === 0}>
            Reset
          </button>
        </div>
      )}

      {shown.map((s) => (
        <button key={s.id} className="card item" onClick={() => onOpen(s.id)}>
          <span>{s.headline}</span>
          <SentimentPill sentiment={s.sentiment} />
        </button>
      ))}
      {shown.length === 0 && <p className="hint">No stories match these filters.</p>}
    </>
  )
}
