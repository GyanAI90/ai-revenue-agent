
import { useEffect, useState } from 'react'
import LeadsPage from './pages/LeadsPage'

import {
  LayoutDashboard,
  Users,
  Target,
  MessageSquare,
  Bot,
  BarChart3,
  Settings,
  Bell,
  Search,
  TrendingUp,
  Menu,
  X,
  Activity,
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'


import { dashboardService } from './services/dashboardService'
import type { DashboardSummary } from './types/dashboard'

const navigation = [
  { name: 'Dashboard', icon: LayoutDashboard },
  { name: 'Leads', icon: Users },
  { name: 'Work Queue', icon: Target },
  { name: 'Follow-ups', icon: MessageSquare },
  { name: 'AI Agents', icon: Bot },
  { name: 'Analytics', icon: BarChart3 },
]

const COLORS = ['#4f46e5', '#0ea5e9', '#f59e0b', '#94a3b8']

function App() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const [dashboard, setDashboard] =
    useState<DashboardSummary | null>(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        setLoading(true)
        setError('')

        const result = await dashboardService.getSummary()

        setDashboard(result)
      } catch (err) {
        console.error('Dashboard API error:', err)

        setError(
          'Unable to load dashboard data. Check backend connection.'
        )
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [])

  const metrics = [
    {
      title: 'Total Leads',
      value: dashboard?.total_leads ?? 0,
      icon: Users,
    },
    {
      title: 'Hot Leads',
      value: dashboard?.classifications.hot ?? 0,
      icon: Target,
    },
    {
      title: 'Conversions',
      value: dashboard?.statuses.converted ?? 0,
      icon: TrendingUp,
    },
    {
      title: 'Conversion Rate',
      value: `${dashboard?.conversion_rate ?? 0}%`,
      icon: Activity,
    },
  ]

  const classificationData = dashboard
    ? [
        { name: 'Hot', value: dashboard.classifications.hot },
        { name: 'Warm', value: dashboard.classifications.warm },
        { name: 'Nurture', value: dashboard.classifications.nurture },
        { name: 'Low', value: dashboard.classifications.low },
      ].filter(item => item.value > 0)
    : []

  const industryData = dashboard
    ? Object.entries(dashboard.industries).map(([name, value]) => ({
        name: name.replaceAll('_', ' '),
        value,
      }))
    : []

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">

      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col
        border-r border-slate-200 bg-white transition-transform
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
        lg:translate-x-0`}
      >
        <div className="flex h-20 items-center justify-between border-b px-6">
          <div>
            <h1 className="text-lg font-bold text-indigo-700">
              AI Revenue Agent
            </h1>
            <p className="text-xs text-slate-500">
              Intelligent CRM Platform
            </p>
          </div>

          <button
            className="lg:hidden"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close navigation"
          >
            <X size={20} />
          </button>
        </div>

        <div className="px-4 py-6">
          <p className="mb-3 px-3 text-xs font-semibold uppercase
            tracking-wider text-slate-400">
            Workspace
          </p>

          <nav className="space-y-1">
            {navigation.map(item => {
              const Icon = item.icon
              const active = activePage === item.name

              return (
                <button
                  key={item.name}
                  onClick={() => {
                    setActivePage(item.name)
                    setSidebarOpen(false)
                  }}
                  className={`flex w-full items-center gap-3 rounded-lg
                    px-3 py-3 text-sm font-medium transition
                    ${active
                      ? 'bg-indigo-50 text-indigo-700'
                      : 'text-slate-600 hover:bg-slate-50'
                    }`}
                >
                  <Icon size={19} />
                  {item.name}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="mt-auto border-t p-4">
          <button className="flex w-full items-center gap-3 rounded-lg
            px-3 py-3 text-sm text-slate-600 hover:bg-slate-50">
            <Settings size={19} />
            Settings
          </button>

          <div className="mt-4 rounded-xl bg-indigo-50 p-4">
            <p className="text-sm font-semibold text-indigo-900">
              AI Revenue Agent
            </p>
            <p className="mt-1 text-xs text-indigo-700">
              Intelligent lead management
            </p>
          </div>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-64">

        <header className="sticky top-0 z-30 flex h-20 items-center
          justify-between border-b border-slate-200 bg-white px-4 sm:px-8">

          <div className="flex items-center gap-3">
            <button
              className="lg:hidden"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={22} />
            </button>

            <div>
              <h2 className="text-xl font-bold">{activePage}</h2>
              <p className="hidden text-xs text-slate-500 sm:block">
                AI-powered revenue management
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button className="rounded-lg border border-slate-200 p-2 text-slate-500">
              <Search size={19} />
            </button>

            <button className="rounded-lg border border-slate-200 p-2 text-slate-500">
              <Bell size={19} />
            </button>

            <div className="flex h-9 w-9 items-center justify-center
              rounded-full bg-indigo-100 text-sm font-bold text-indigo-700">
              AR
            </div>
          </div>
        </header>

        <div className={`space-y-8 p-4 sm:p-8 ${
            activePage === 'Dashboard' ? '' : 'hidden'
        }`}>

          <section className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold">
                Revenue Overview
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Monitor leads, conversions and AI agent performance.
              </p>
            </div>

            <span className={`rounded-lg px-4 py-2 text-sm font-medium
              ${error
                ? 'bg-red-50 text-red-700'
                : loading
                  ? 'bg-amber-50 text-amber-700'
                  : 'bg-emerald-50 text-emerald-700'
              }`}>
              {error ? 'API connection failed' :
                loading ? 'Loading data...' : 'Live API connected'}
            </span>
          </section>

          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}

          <section className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
            {metrics.map(metric => {
              const Icon = metric.icon

              return (
                <div
                  key={metric.title}
                  className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
                >
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-slate-500">
                      {metric.title}
                    </p>

                    <div className="rounded-lg bg-indigo-50 p-2 text-indigo-600">
                      <Icon size={20} />
                    </div>
                  </div>

                  <h3 className="mt-4 text-3xl font-bold">
                    {loading ? '...' : metric.value}
                  </h3>

                  <p className="mt-2 text-xs text-slate-400">
                    {loading ? 'Loading...' : 'From PostgreSQL'}
                  </p>
                </div>
              )
            })}
          </section>

          <section className="grid gap-6 xl:grid-cols-2">

            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="font-semibold">Lead Classification</h3>

              {loading ? (
                <p className="py-20 text-center text-sm text-slate-400">
                  Loading classification...
                </p>
              ) : classificationData.length === 0 ? (
                <p className="py-20 text-center text-sm text-slate-400">
                  No classification data available.
                </p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={classificationData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={90}
                        label
                      >
                        {classificationData.map((entry, index) => (
                          <Cell
                            key={entry.name}
                            fill={COLORS[index % COLORS.length]}
                          />
                        ))}
                      </Pie>

                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="font-semibold">Industry Distribution</h3>

              {loading ? (
                <p className="py-20 text-center text-sm text-slate-400">
                  Loading industry data...
                </p>
              ) : (
                <div className="space-y-6 py-6">
                  {industryData.map(industry => {
                    const percentage = dashboard && dashboard.total_leads > 0
                      ? (industry.value / dashboard.total_leads) * 100
                      : 0

                    return (
                      <div key={industry.name}>
                        <div className="mb-2 flex justify-between text-sm">
                          <span className="font-medium capitalize">
                            {industry.name}
                          </span>
                          <span className="text-slate-500">
                            {industry.value} leads
                          </span>
                        </div>

                        <div className="h-3 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className="h-full rounded-full bg-indigo-600"
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>

          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="font-semibold">Lead Status Overview</h3>

            <div className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-5">
              {dashboard && Object.entries(dashboard.statuses).map(([status, count]) => (
                <div key={status} className="rounded-lg bg-slate-50 p-4">
                  <p className="text-xs capitalize text-slate-500">
                    {status.replaceAll('_', ' ')}
                  </p>
                  <p className="mt-2 text-2xl font-bold">{count}</p>
                </div>
              ))}
            </div>
          </section>

        </div>
        <div className={activePage === 'Leads' ? 'p-4 sm:p-8' : 'hidden'}>
          <LeadsPage />
        </div>
      </main>
    </div>
  )
}

export default App
