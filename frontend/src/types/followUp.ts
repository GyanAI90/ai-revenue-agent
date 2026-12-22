export type FollowUpStatus =
  | 'generated'
  | 'approved'
  | 'sent'
  | 'replied'
  | 'converted'
  | 'cancelled'

export interface FollowUp {
  id: number
  lead_id: number
  conversation_id: number | null

  message: string
  channel: string
  tone: string

  call_to_action: string
  reason: string
  confidence: number

  status: FollowUpStatus

  created_at: string
  sent_at: string | null
}

export interface FollowUpReplyRequest {
  message: string
}

export interface FollowUpReplyResponse {
  follow_up: FollowUp
  reply_message_id: number
  reply: string
  status: FollowUpStatus
}
