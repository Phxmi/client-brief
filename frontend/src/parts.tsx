import type { Risk, Sentiment } from './types'

const RISK_LABEL: Record<Risk, string> = { high: 'High risk', medium: 'Medium risk', low: 'Low risk', none: 'No risk' }
const SENTIMENT_LABEL: Record<Sentiment, string> = {
  positive: 'Positive',
  neutral: 'Neutral',
  negative: 'Negative',
  mixed: 'Mixed',
}

export function RiskPill({ risk }: { risk: Risk }) {
  return (
    <span className={`pill risk-${risk}`}>
      <span className="dot" />
      {RISK_LABEL[risk]}
    </span>
  )
}

export function SentimentPill({ sentiment }: { sentiment: Sentiment }) {
  return <span className={`pill sent-${sentiment}`}>{SENTIMENT_LABEL[sentiment]}</span>
}

export function Trigger({ trigger }: { trigger: { quote: string; source: string; article_id: number } }) {
  return (
    <blockquote className="trigger">
      “{trigger.quote}”
      <cite>
        {trigger.source}, article #{trigger.article_id}
      </cite>
    </blockquote>
  )
}
