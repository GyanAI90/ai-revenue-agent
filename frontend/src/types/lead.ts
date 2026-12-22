
export interface Lead {
  id: number
  name: string
  phone: string
  email: string | null

  industry: string

  campaign_id: number | null
  campaign: string | null

  source: string

  attribution_data: Record<string, unknown> | null

  budget: string | null
  location: string | null
  requirement: string | null
  timeline: string | null

  qualification_data: Record<string, unknown> | null

  status: string
  classification: string
  score: number

  score_reasons: string | null
  intent: string | null

  created_at: string
  updated_at: string
}
