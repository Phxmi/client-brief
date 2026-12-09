import type { ArticlesPayload, Brief } from './types'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(path)
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`)
  return res.json()
}

export const fetchBrief = () => get<Brief>('/api/brief')
export const fetchArticles = () => get<ArticlesPayload>('/api/articles')

export function fmtTime(iso: string): string {
  const h = Number(iso.slice(11, 13))
  const m = iso.slice(14, 16)
  return `${h % 12 || 12}.${m}${h < 12 ? 'am' : 'pm'}`
}

export function fmtDate(iso: string): string {
  const d = new Date(iso.slice(0, 10) + 'T00:00:00')
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })
}
