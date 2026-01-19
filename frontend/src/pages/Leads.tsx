import React, { useEffect, useState } from 'react'
import { leadsAPI } from '@/services/api'
import { Card, CardContent } from '@/components/ui/Card'
import { CompactTable } from '@/components/CompactTable'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { format } from 'date-fns'
import { Search, Download } from 'lucide-react'

interface Lead {
  id: number
  lead_name: string | null
  email: string | null
  phone: string | null
  platform: string | null
  campaign_name: string | null
  adset_name: string | null
  ad_name: string | null
  utm_source: string | null
  utm_medium: string | null
  utm_campaign: string | null
  created_at: string
}

export const Leads: React.FC = () => {
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [platformFilter, setPlatformFilter] = useState<string>('')

  useEffect(() => {
    loadLeads()
  }, [])

  const loadLeads = async () => {
    try {
      const res = await leadsAPI.getAll({ limit: 100 })
      setLeads(res.data)
    } catch (error) {
      console.error('Failed to load leads:', error)
    } finally {
      setLoading(false)
    }
  }

  const filteredLeads = leads.filter((lead) => {
    const matchesSearch =
      !search ||
      lead.lead_name?.toLowerCase().includes(search.toLowerCase()) ||
      lead.email?.toLowerCase().includes(search.toLowerCase()) ||
      lead.phone?.includes(search)
    const matchesPlatform = !platformFilter || lead.platform === platformFilter
    return matchesSearch && matchesPlatform
  })

  const handleExport = () => {
    const csv = [
      ['Name', 'Email', 'Phone', 'Platform', 'Campaign', 'Date'].join(','),
      ...filteredLeads.map((lead) =>
        [
          lead.lead_name || '',
          lead.email || '',
          lead.phone || '',
          lead.platform || '',
          lead.campaign_name || '',
          format(new Date(lead.created_at), 'yyyy-MM-dd'),
        ].join(',')
      ),
    ].join('\n')

    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `leads-${new Date().toISOString().split('T')[0]}.csv`
    a.click()
  }

  const platforms = Array.from(new Set(leads.map((l) => l.platform).filter((p): p is string => Boolean(p))))

  if (loading) {
    return <div className="p-6">Loading...</div>
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Leads</h1>
          <p className="text-muted-foreground text-sm mt-1">Manage and view all your leads</p>
        </div>
        <Button onClick={handleExport}>
          <Download className="h-4 w-4 mr-2" />
          Export CSV
        </Button>
      </div>

      {/* Filters */}
      <div className="flex gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search leads..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-10"
          />
        </div>
        <select
          value={platformFilter}
          onChange={(e) => setPlatformFilter(e.target.value)}
          className="h-10 rounded-md border border-input bg-background px-3 py-2 text-sm"
        >
          <option value="">All Platforms</option>
          {platforms.map((platform) => (
            <option key={platform} value={platform}>
              {platform.charAt(0).toUpperCase() + platform.slice(1)}
            </option>
          ))}
        </select>
      </div>

      <Card>
        <CardContent className="p-0">
          <CompactTable
            data={filteredLeads}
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
                render: (value) => (value ? value.charAt(0).toUpperCase() + value.slice(1) : '—'),
              },
              {
                key: 'campaign_name',
                label: 'Campaign',
                render: (value) => value || '—',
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



