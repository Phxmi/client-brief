import { useEffect, useState } from 'react'
import { AlertCard } from './AlertCard'
import { fetchArticles, fetchBrief } from './api'
import { OtherNews } from './OtherNews'
import { SentimentPill } from './parts'
import { ReviewTable } from './ReviewTable'
import { StoryDetail } from './StoryDetail'
import type { ArticlesPayload, Brief, Story } from './types'

type Tab = 'alerts' | 'clients' | 'saved' | 'me'
type View = 'mobile' | 'web'

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: 'alerts', label: 'Alerts', icon: '🏠' },
  { id: 'clients', label: 'Clients', icon: '👥' },
  { id: 'saved', label: 'Saved', icon: '🔖' },
  { id: 'me', label: 'Me', icon: '👤' },
]

export default function App() {
  const [brief, setBrief] = useState<Brief | null>(null)
  const [articles, setArticles] = useState<ArticlesPayload | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [tab, setTab] = useState<Tab>('alerts')
  const [openId, setOpenId] = useState<string | null>(null)
  const [showReview, setShowReview] = useState(false)
  const [saved, setSaved] = useState<string[]>(() => JSON.parse(localStorage.getItem('saved') ?? '[]'))
  const [view, setView] = useState<View>(() => {
    const stored = localStorage.getItem('view')
    if (stored === 'mobile' || stored === 'web') return stored
    return window.innerWidth >= 900 ? 'web' : 'mobile'
  })

  useEffect(() => {
    Promise.all([fetchBrief(), fetchArticles()])
      .then(([b, a]) => {
        setBrief(b)
        setArticles(a)
      })
      .catch((e) => setError(String(e)))
  }, [])

  useEffect(() => localStorage.setItem('saved', JSON.stringify(saved)), [saved])
  useEffect(() => localStorage.setItem('view', view), [view])

  const stories: Story[] = brief ? [...(brief.top_alert ? [brief.top_alert] : []), ...brief.other_news] : []
  const open = stories.find((s) => s.id === openId)
  const toggleSave = (id: string) =>
    setSaved((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]))

  const goTab = (t: Tab) => {
    setTab(t)
    setOpenId(null)
    setShowReview(false)
  }

  function body() {
    if (error) return <p className="warn">Could not load the brief: {error}</p>
    if (!brief || !articles) return <p className="hint">Loading brief…</p>

    if (open)
      return (
        <StoryDetail
          story={open}
          articles={articles.articles}
          saved={saved.includes(open.id)}
          onToggleSave={() => toggleSave(open.id)}
          onBack={() => setOpenId(null)}
        />
      )

    if (tab === 'alerts')
      return (
        <div className="alerts-grid">
          <div>
            {brief.top_alert ? (
              <AlertCard story={brief.top_alert} onOpen={() => setOpenId(brief.top_alert!.id)} />
            ) : (
              <section className="card">
                <h2>Nothing needs attention today</h2>
                <p className="hint">No medium or high risk stories were found.</p>
              </section>
            )}
          </div>
          <div>
            <OtherNews stories={brief.other_news} onOpen={setOpenId} />
          </div>
        </div>
      )

    if (tab === 'saved')
      return (
        <>
          <h3 className="section">Saved stories</h3>
          {saved.length === 0 && <p className="hint">Open a story and tap Save to keep it here.</p>}
          {stories
            .filter((s) => saved.includes(s.id))
            .map((s) => (
              <button key={s.id} className="card item" onClick={() => setOpenId(s.id)}>
                <span>{s.headline}</span>
                <SentimentPill sentiment={s.sentiment} />
              </button>
            ))}
        </>
      )

    if (tab === 'clients')
      return (
        <>
          <h3 className="section">Clients</h3>
          <div className="card item static">
            <span>{brief.client}</span>
            <span className="pill risk-high">
              <span className="dot" />1 alert
            </span>
          </div>
          <p className="hint">The pilot covers one client. More clients are not part of this demo.</p>
        </>
      )

    if (showReview) return <ReviewTable data={articles} />

    return (
      <>
        <h3 className="section">Me</h3>
        <button className="card item" onClick={() => setShowReview(true)}>
          <span>Review AI output for all {brief.stats.articles} articles</span>
          <span>→</span>
        </button>
        <div className="card">
          <p className="hint">
            All people, companies and articles in this demo are fictional. Brief generated with {brief.model}.
            {' '}{brief.stats.unique_texts} unique texts, {brief.stats.relevant_stories} stories,{' '}
            {brief.stats.filtered_out} articles filtered out as not about the client.
          </p>
        </div>
      </>
    )
  }

  return (
    <>
      <button
        className="view-toggle"
        onClick={() => setView((v) => (v === 'web' ? 'mobile' : 'web'))}
        aria-label={`Switch to ${view === 'web' ? 'mobile' : 'web'} view`}
      >
        <span aria-hidden="true">{view === 'web' ? '📱' : '🖥️'}</span>
        {view === 'web' ? 'Mobile view' : 'Web view'}
      </button>
      <div className={`phone view-${view}`}>
      <header>
        <h1>{brief?.client ?? 'Morning Brief'}</h1>
        <span className="bell" aria-label="Notifications">
          🔔<i />
        </span>
      </header>
      <main>{body()}</main>
      <nav>
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? 'active' : ''} onClick={() => goTab(t.id)}>
            <span className="icon">{t.icon}</span>
            {t.label}
          </button>
        ))}
      </nav>
      </div>
    </>
  )
}
