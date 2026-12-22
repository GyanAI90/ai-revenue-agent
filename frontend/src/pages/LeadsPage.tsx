
import { useEffect, useMemo, useState } from 'react'
import {
  Search,
  RefreshCw,
  Users,
  Eye,
  X,
  Phone,
  Mail,
  MapPin,
  CalendarDays,
  Bot,
  Target,
} from 'lucide-react'

import { leadService } from '../services/leadService'
import type { Lead } from '../types/lead'

function LeadsPage() {
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [search, setSearch] = useState('')
  const [industry, setIndustry] = useState('all')
  const [classification, setClassification] = useState('all')
  const [status, setStatus] = useState('all')
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')

  const [page, setPage] = useState(1)
  const pageSize = 8

  const loadLeads = async () => {
    try {
      setLoading(true)
      setError('')

      const result = await leadService.getLeads()

      setLeads(result)
    } catch (err) {
      console.error('Lead API error:', err)
      setError('Unable to load leads. Please check backend connection.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadLeads()
  }, [])

  const filteredLeads = useMemo(() => {
    return leads.filter(lead => {
      const searchText = search.toLowerCase()

      const matchesSearch =
        lead.name.toLowerCase().includes(searchText) ||
        lead.phone.toLowerCase().includes(searchText) ||
        (lead.email ?? '').toLowerCase().includes(searchText) ||
        (lead.requirement ?? '').toLowerCase().includes(searchText)

      const matchesIndustry =
        industry === 'all' || lead.industry === industry

      const matchesClassification =
        classification === 'all' ||
        lead.classification === classification

      const matchesStatus =
        status === 'all' || lead.status === status

      return (
        matchesSearch &&
        matchesIndustry &&
        matchesClassification &&
        matchesStatus
      )
    })
  }, [leads, search, industry, classification, status])

  const totalPages = Math.max(
    1,
    Math.ceil(filteredLeads.length / pageSize)
  )

  const currentPage = Math.min(page, totalPages)

  const paginatedLeads = filteredLeads.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  )

  const classificationStyle = (value: string) => {
    switch (value.toLowerCase()) {
      case 'hot':
        return 'bg-red-50 text-red-700'
      case 'warm':
        return 'bg-orange-50 text-orange-700'
      case 'nurture':
        return 'bg-blue-50 text-blue-700'
      default:
        return 'bg-slate-100 text-slate-600'
    }
  }

  const statusStyle = (value: string) => {
    switch (value.toLowerCase()) {
      case 'converted':
        return 'bg-emerald-50 text-emerald-700'
      case 'contacted':
        return 'bg-blue-50 text-blue-700'
      case 'follow_up':
        return 'bg-amber-50 text-amber-700'
      case 'lost':
        return 'bg-red-50 text-red-700'
      default:
        return 'bg-slate-100 text-slate-600'
    }
  }

  const openLeadDetails = async (id: number) => {
  try {
    setDetailLoading(true)
    setDetailError('')
    setSelectedLead(null)

    const result = await leadService.getLeadById(id)

    setSelectedLead(result)
  } catch (err) {
    console.error('Lead details error:', err)
    setDetailError('Unable to load lead details.')
  } finally {
    setDetailLoading(false)
  }
}


  return (
    <div className="space-y-6">

      {/* Page heading */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold">Lead Management</h2>
          <p className="mt-1 text-sm text-slate-500">
            Manage, search and monitor your customer leads.
          </p>
        </div>

        <button
          onClick={() => void loadLeads()}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border
            border-slate-200 bg-white px-4 py-2 text-sm
            font-medium hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Summary */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Users className="text-indigo-600" size={22} />
          <p className="mt-3 text-sm text-slate-500">Total Leads</p>
          <h3 className="mt-1 text-2xl font-bold">
            {loading ? '...' : leads.length}
          </h3>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Hot Leads</p>
          <h3 className="mt-1 text-2xl font-bold text-red-600">
            {loading
              ? '...'
              : leads.filter(l => l.classification === 'hot').length}
          </h3>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-sm text-slate-500">Converted Leads</p>
          <h3 className="mt-1 text-2xl font-bold text-emerald-600">
            {loading
              ? '...'
              : leads.filter(l => l.status === 'converted').length}
          </h3>
        </div>
      </div>

      {/* Filters */}
      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">

          <div className="relative">
            <Search
              size={17}
              className="absolute left-3 top-3 text-slate-400"
            />

            <input
              value={search}
              onChange={e => {
                setSearch(e.target.value)
                setPage(1)
              }}
              placeholder="Search leads..."
              className="w-full rounded-lg border border-slate-200
                py-2.5 pl-10 pr-3 text-sm outline-none
                focus:border-indigo-500"
            />
          </div>

          <select
            value={industry}
            onChange={e => {
              setIndustry(e.target.value)
              setPage(1)
            }}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm"
          >
            <option value="all">All Industries</option>
            <option value="real_estate">Real Estate</option>
            <option value="medical">Medical</option>
          </select>

          <select
            value={classification}
            onChange={e => {
              setClassification(e.target.value)
              setPage(1)
            }}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm"
          >
            <option value="all">All Classifications</option>
            <option value="hot">Hot</option>
            <option value="warm">Warm</option>
            <option value="nurture">Nurture</option>
            <option value="low">Low</option>
          </select>

          <select
            value={status}
            onChange={e => {
              setStatus(e.target.value)
              setPage(1)
            }}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm"
          >
            <option value="all">All Statuses</option>
            <option value="new">New</option>
            <option value="contacted">Contacted</option>
            <option value="follow_up">Follow-up</option>
            <option value="converted">Converted</option>
            <option value="lost">Lost</option>
          </select>

        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="rounded-lg border border-red-200
          bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Lead table */}
      <div className="overflow-hidden rounded-xl border
        border-slate-200 bg-white shadow-sm">

        <div className="border-b border-slate-200 px-5 py-4">
          <h3 className="font-semibold">All Leads</h3>
          <p className="mt-1 text-xs text-slate-500">
            {filteredLeads.length} matching leads
          </p>
        </div>

        <div className="overflow-x-auto">

          <table className="w-full min-w-[850px] text-left text-sm">

            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-4">Lead</th>
                <th className="px-5 py-4">Industry</th>
                <th className="px-5 py-4">Source</th>
                <th className="px-5 py-4">Score</th>
                <th className="px-5 py-4">Classification</th>
                <th className="px-5 py-4">Status</th>
                <th className="px-5 py-4">Action</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">

              {loading ? (
                <tr>
                  <td colSpan={7} className="px-5 py-12 text-center text-slate-400">
                    Loading leads...
                  </td>
                </tr>
              ) : paginatedLeads.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-5 py-12 text-center text-slate-400">
                    No leads found.
                  </td>
                </tr>
              ) : (
                paginatedLeads.map(lead => (
                  <tr key={lead.id} className="hover:bg-slate-50">

                    <td className="px-5 py-4">
                      <p className="font-semibold text-slate-800">
                        {lead.name}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        {lead.phone}
                      </p>
                    </td>

                    <td className="px-5 py-4 capitalize">
                      {lead.industry.replaceAll('_', ' ')}
                    </td>

                    <td className="px-5 py-4 capitalize">
                      {lead.source}
                    </td>

                    <td className="px-5 py-4">
                      <span className="font-bold">
                        {lead.score}
                      </span>
                      <span className="text-slate-400"> / 100</span>
                    </td>

                    <td className="px-5 py-4">
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${classificationStyle(lead.classification)}`}>
                        {lead.classification}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${statusStyle(lead.status)}`}>
                        {lead.status.replaceAll('_', ' ')}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <button
                        onClick={() => void openLeadDetails(lead.id)}
                        className="rounded-lg border border-slate-200 p-2
                            text-slate-500 hover:bg-indigo-50 hover:text-indigo-600"
                        aria-label={`View ${lead.name}`}
                        >
                        <Eye size={17} />
                     </button>
                    </td>

                  </tr>
                ))
              )}

            </tbody>

          </table>
        </div>

        {/* Pagination */}
        {!loading && filteredLeads.length > 0 && (
          <div className="flex items-center justify-between border-t
            border-slate-200 px-5 py-4">

            <p className="text-xs text-slate-500">
              Page {currentPage} of {totalPages}
            </p>

            <div className="flex gap-2">

              <button
                disabled={currentPage === 1}
                onClick={() => setPage(p => p - 1)}
                className="rounded-lg border px-3 py-2 text-xs
                  disabled:opacity-40"
              >
                Previous
              </button>

              <button
                disabled={currentPage === totalPages}
                onClick={() => setPage(p => p + 1)}
                className="rounded-lg border px-3 py-2 text-xs
                  disabled:opacity-40"
              >
                Next
              </button>

            </div>
          </div>
        )}

      </div>

      {/* Lead details modal */}
      {(detailLoading || detailError || selectedLead) && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/50 p-4"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              setSelectedLead(null)
              setDetailError('')
            }
          }}
        >
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="lead-details-title"
            className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl bg-white shadow-2xl"
          >
            <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-200 bg-white px-6 py-5">
              <div>
                <h2 id="lead-details-title" className="text-xl font-bold text-slate-900">
                  Lead Details
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Customer profile and AI qualification information
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setSelectedLead(null)
                  setDetailError('')
                }}
                className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
                aria-label="Close lead details"
              >
                <X size={20} />
              </button>
            </div>

            {detailLoading && (
              <div className="p-16 text-center text-sm text-slate-500">
                Loading customer details...
              </div>
            )}

            {!detailLoading && detailError && (
              <div className="m-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
                {detailError}
              </div>
            )}

            {!detailLoading && selectedLead && (
              <div className="space-y-6 p-6">
                {/* Customer profile */}
                <section className="rounded-xl border border-slate-200 p-5">
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div>
                      <h3 className="text-xl font-bold text-slate-900">
                        {selectedLead.name}
                      </h3>
                      <p className="mt-1 text-sm capitalize text-slate-500">
                        {selectedLead.industry.replaceAll('_', ' ')} customer
                      </p>
                      <p className="mt-2 text-xs text-slate-400">
                        Lead ID: #{selectedLead.id}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${classificationStyle(selectedLead.classification)}`}>
                        {selectedLead.classification}
                      </span>
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${statusStyle(selectedLead.status)}`}>
                        {selectedLead.status.replaceAll('_', ' ')}
                      </span>
                    </div>
                  </div>

                  <div className="mt-5 grid gap-4 sm:grid-cols-2">
                    <div className="flex items-center gap-3 text-sm">
                      <Phone size={17} className="shrink-0 text-indigo-600" />
                      <span>{selectedLead.phone || 'Phone not provided'}</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm">
                      <Mail size={17} className="shrink-0 text-indigo-600" />
                      <span>{selectedLead.email || 'Email not provided'}</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm">
                      <MapPin size={17} className="shrink-0 text-indigo-600" />
                      <span>{selectedLead.location || 'Location not provided'}</span>
                    </div>
                    <div className="flex items-center gap-3 text-sm">
                      <CalendarDays size={17} className="shrink-0 text-indigo-600" />
                      <span>{selectedLead.timeline || 'Timeline not provided'}</span>
                    </div>
                  </div>
                </section>

                {/* AI lead intelligence */}
                <section className="rounded-xl border border-indigo-100 bg-indigo-50/50 p-5">
                  <div className="flex items-center gap-2">
                    <Bot size={20} className="text-indigo-600" />
                    <h3 className="font-semibold">AI Lead Intelligence</h3>
                  </div>

                  <div className="mt-5 grid grid-cols-2 gap-4">
                    <div className="rounded-lg bg-white p-4">
                      <p className="text-xs text-slate-500">Lead Score</p>
                      <p className="mt-2 text-3xl font-bold text-indigo-700">
                        {selectedLead.score}
                        <span className="text-sm text-slate-400"> / 100</span>
                      </p>
                    </div>
                    <div className="rounded-lg bg-white p-4">
                      <p className="text-xs text-slate-500">Customer Intent</p>
                      <p className="mt-2 text-lg font-semibold capitalize">
                        {selectedLead.intent || 'Not identified'}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 rounded-lg bg-white p-4">
                    <p className="text-sm font-semibold">AI Scoring Explanation</p>
                    <p className="mt-2 text-sm leading-6 text-slate-600">
                      {selectedLead.score_reasons || 'No scoring explanation available.'}
                    </p>
                  </div>
                </section>

                {/* Qualification information */}
                <section className="rounded-xl border border-slate-200 p-5">
                  <div className="flex items-center gap-2">
                    <Target size={19} className="text-indigo-600" />
                    <h3 className="font-semibold">Customer Qualification</h3>
                  </div>

                  <div className="mt-4 grid gap-4 sm:grid-cols-2">
                    <div>
                      <p className="text-xs text-slate-500">Budget</p>
                      <p className="mt-1 text-sm font-medium">{selectedLead.budget || 'Not provided'}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500">Location</p>
                      <p className="mt-1 text-sm font-medium">{selectedLead.location || 'Not provided'}</p>
                    </div>
                    <div className="sm:col-span-2">
                      <p className="text-xs text-slate-500">Requirement</p>
                      <p className="mt-1 text-sm font-medium">{selectedLead.requirement || 'Not provided'}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500">Timeline</p>
                      <p className="mt-1 text-sm font-medium">{selectedLead.timeline || 'Not provided'}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500">Lead Source</p>
                      <p className="mt-1 text-sm font-medium capitalize">{selectedLead.source}</p>
                    </div>
                  </div>

                  {selectedLead.qualification_data &&
                    Object.keys(selectedLead.qualification_data).length > 0 && (
                      <div className="mt-5 border-t border-slate-100 pt-4">
                        <h4 className="mb-3 text-sm font-semibold">
                          Additional Qualification Details
                        </h4>
                        <div className="grid gap-3 sm:grid-cols-2">
                          {Object.entries(selectedLead.qualification_data)
                            .filter(([, value]) => value !== null && value !== undefined)
                            .map(([key, value]) => (
                              <div key={key} className="rounded-lg bg-slate-50 p-3">
                                <p className="text-xs capitalize text-slate-500">
                                  {key.replaceAll('_', ' ')}
                                </p>
                                <p className="mt-1 break-words text-sm font-medium">
                                  {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                                </p>
                              </div>
                            ))}
                        </div>
                      </div>
                    )}
                </section>

                {/* Campaign attribution */}
                <section className="rounded-xl border border-slate-200 p-5">
                  <h3 className="font-semibold">Campaign Attribution</h3>
                  <div className="mt-4 grid gap-3 sm:grid-cols-2">
                    <div>
                      <p className="text-xs text-slate-500">Campaign</p>
                      <p className="mt-1 text-sm font-medium">
                        {selectedLead.campaign || 'No campaign linked'}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500">Created At</p>
                      <p className="mt-1 text-sm font-medium">
                        {selectedLead.created_at
                          ? new Date(selectedLead.created_at).toLocaleString()
                          : 'Not available'}
                      </p>
                    </div>
                  </div>
                </section>
              </div>
            )}
          </section>
        </div>
      )}

    </div>
  )
}

export default LeadsPage
