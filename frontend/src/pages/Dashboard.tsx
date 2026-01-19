import React, { useEffect, useState } from 'react'
import { leadsAPI } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card'
import { CompactTable } from '@/components/CompactTable'
import { format } from 'date-fns'
import { TrendingUp, Users, Calendar } from 'lucide-react'

interface LeadStats {
  total: number
  today: number
  last_7_days: number
  last_30_days: number
  by_platform: Record<string, number>
}

interface Lead {
  id: number
  lead_name: string | null
  email: string | null
  phone: string | null
  platform: string | null
  campaign_name: string | null
  created_at: string
}

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<LeadStats | null>(null)
  const [recentLeads, setRecentLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [statsRes, leadsRes] = await Promise.all([
        leadsAPI.getStats(30),
        leadsAPI.getAll({ limit: 10 }),
      ])
      setStats(statsRes.data)
      setRecentLeads(leadsRes.data)
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>
  }

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">Overview of your leads</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Today</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Calendar className="h-4 w-4 text-muted-foreground" />
              <span className="text-2xl font-bold">{stats?.today || 0}</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Last 7 Days</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
              <span className="text-2xl font-bold">{stats?.last_7_days || 0}</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Last 30 Days</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Users className="h-4 w-4 text-muted-foreground" />
              <span className="text-2xl font-bold">{stats?.last_30_days || 0}</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Total</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Users className="h-4 w-4 text-muted-foreground" />
              <span className="text-2xl font-bold">{stats?.total || 0}</span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Platform Stats */}
      {stats?.by_platform && Object.keys(stats.by_platform).length > 0 && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {Object.entries(stats.by_platform).map(([platform, count]) => (
            <Card key={platform}>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium capitalize">{platform}</CardTitle>
              </CardHeader>
              <CardContent>
                <span className="text-xl font-bold">{count}</span>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Recent Leads */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Leads</CardTitle>
        </CardHeader>
        <CardContent>
          <CompactTable
            data={recentLeads}
            columns={[
              {
                key: 'lead_name',
                label: 'Name',
                render: (value) => value || '—',
              },
              {
                key: 'email',
                label: 'Email',
                render: (value) => value || '—',
              },
              {
                key: 'phone',
                label: 'Phone',
                render: (value) => value || '—',
              },
              {
                key: 'platform',
                label: 'Platform',
                render: (value) => value ? value.charAt(0).toUpperCase() + value.slice(1) : '—',
              },
              {
                key: 'created_at',
                label: 'Date',
                render: (value) => format(new Date(value), 'MMM d, yyyy HH:mm'),
              },
            ]}
          />
        </CardContent>
      </Card>
    </div>
  )
}



