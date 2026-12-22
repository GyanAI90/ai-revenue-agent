
import api from './api'
import type { Lead } from '../types/lead'

export const leadService = {
  async getLeads(): Promise<Lead[]> {
    const response = await api.get<Lead[]>('/api/leads/')
    return response.data
  },

  async getLeadById(id: number): Promise<Lead> {
    const response = await api.get<Lead>(`/api/leads/${id}`)
    return response.data
  },
}
