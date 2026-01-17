import React, { useEffect, useState } from 'react'
import { integrationsAPI, platformsAPI } from '@/services/api'
import { Card, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Dialog, DialogHeader, DialogTitle, DialogContent, DialogClose } from '@/components/ui/Dialog'
import { Plus, Trash2, CheckCircle, XCircle } from 'lucide-react'
import { CompactTable } from '@/components/CompactTable'

interface Platform {
  id: number
  name: string
  display_name: string
  auth_type: string
}

interface Integration {
  id: number
  platform_id: number
  account_name: string | null
  status: string
  created_at: string
}

export const Integrations: React.FC = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([])
  const [platforms, setPlatforms] = useState<Platform[]>([])
  const [loading, setLoading] = useState(true)
  const [showDialog, setShowDialog] = useState(false)
  const [selectedPlatform, setSelectedPlatform] = useState<Platform | null>(null)
  const [credentials, setCredentials] = useState<Record<string, string>>({})
  const [error, setError] = useState<string>('')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [integrationsRes, platformsRes] = await Promise.all([
        integrationsAPI.getAll(),
        platformsAPI.getAll(),
      ])
      setIntegrations(integrationsRes.data || [])
      const platformsData = platformsRes.data || []
      setPlatforms(platformsData)
      console.log('Loaded platforms:', platformsData)
      console.log('Platforms count:', platformsData.length)
      if (platformsData.length === 0) {
        console.warn('No platforms found. Make sure to run: python scripts/seed_platforms.py')
      }
    } catch (error: any) {
      console.error('Failed to load integrations:', error)
      console.error('Error details:', error.response?.data)
      setError(error.response?.data?.detail || 'Failed to load platforms')
      setPlatforms([])
      setIntegrations([])
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this integration?')) return

    try {
      await integrationsAPI.delete(id)
      loadData()
    } catch (error) {
      console.error('Failed to delete integration:', error)
    }
  }

  const handleConnect = (platform: Platform) => {
    console.log('Connecting to platform:', platform)
    setSelectedPlatform(platform)
    setCredentials({})
    setError('')
    // Dialog is already open, just update the selected platform
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedPlatform) return

    setError('')

    try {
      // Build credentials object based on platform auth type
      const creds: Record<string, any> = {}
      
      if (selectedPlatform.auth_type === 'oauth' || selectedPlatform.auth_type === 'api_key') {
        // For OAuth/API key, we need access_token
        if (credentials.access_token) {
          creds.access_token = credentials.access_token
        }
        if (credentials.app_secret) {
          creds.app_secret = credentials.app_secret
        }
        if (credentials.refresh_token) {
          creds.refresh_token = credentials.refresh_token
        }
        if (credentials.customer_id) {
          creds.customer_id = credentials.customer_id
        }
        if (credentials.phone_number_id) {
          creds.phone_number_id = credentials.phone_number_id
        }
      } else if (selectedPlatform.auth_type === 'webhook') {
        // For webhook, we need api_key
        if (credentials.api_key) {
          creds.api_key = credentials.api_key
        }
        if (credentials.website_id) {
          creds.website_id = credentials.website_id
        }
      }

      if (Object.keys(creds).length === 0) {
        setError('Please provide at least one credential')
        return
      }

      await integrationsAPI.create({
        platform_id: selectedPlatform.id,
        credentials: creds,
        account_id: credentials.account_id || null,
        account_name: credentials.account_name || null,
      })

      setShowDialog(false)
      setSelectedPlatform(null)
      setCredentials({})
      loadData()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to connect platform')
    }
  }

  const getPlatformName = (platformId: number) => {
    const platform = platforms.find((p) => p.id === platformId)
    return platform?.display_name || 'Unknown'
  }

  const getCredentialFields = (platform: Platform | null) => {
    if (!platform) return []
    
    const platformName = platform.name.toLowerCase()
    
    if (platform.auth_type === 'oauth') {
      if (platformName === 'facebook' || platformName === 'instagram') {
        return [
          { key: 'access_token', label: 'Access Token', type: 'password', required: true },
          { key: 'app_secret', label: 'App Secret', type: 'password', required: false },
        ]
      } else if (platformName === 'google') {
        return [
          { key: 'access_token', label: 'Access Token', type: 'password', required: true },
          { key: 'refresh_token', label: 'Refresh Token', type: 'password', required: false },
          { key: 'customer_id', label: 'Customer ID', type: 'text', required: false },
        ]
      } else if (platformName === 'linkedin') {
        return [
          { key: 'access_token', label: 'Access Token', type: 'password', required: true },
        ]
      }
      // Default for OAuth
      return [
        { key: 'access_token', label: 'Access Token', type: 'password', required: true },
      ]
    } else if (platform.auth_type === 'api_key') {
      if (platformName === 'whatsapp') {
        return [
          { key: 'access_token', label: 'Access Token', type: 'password', required: true },
          { key: 'phone_number_id', label: 'Phone Number ID', type: 'text', required: true },
        ]
      }
      // Default for API key
      return [
        { key: 'api_key', label: 'API Key', type: 'password', required: true },
      ]
    } else if (platform.auth_type === 'webhook') {
      if (platformName === 'website') {
        return [
          { key: 'api_key', label: 'API Key', type: 'password', required: true },
          { key: 'website_id', label: 'Website ID', type: 'text', required: false },
        ]
      }
      // Default for webhook
      return [
        { key: 'api_key', label: 'API Key', type: 'password', required: true },
      ]
    }
    
    // Fallback - always return at least one field
    return [
      { key: 'access_token', label: 'Access Token', type: 'password', required: true },
    ]
  }

  if (loading) {
    return <div className="p-6">Loading...</div>
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Integrations</h1>
          <p className="text-muted-foreground text-sm mt-1">Manage your lead source integrations</p>
        </div>
        <Button onClick={() => setShowDialog(true)}>
          <Plus className="h-4 w-4 mr-2" />
          Connect Platform
        </Button>
      </div>

      {/* Connect Platform Dialog */}
      <Dialog open={showDialog} onOpenChange={setShowDialog}>
        <DialogHeader>
          <DialogTitle>
            {selectedPlatform ? `Connect ${selectedPlatform.display_name}` : 'Select Platform'}
          </DialogTitle>
          <DialogClose onClick={() => {
            setShowDialog(false)
            setSelectedPlatform(null)
            setCredentials({})
            setError('')
          }} />
        </DialogHeader>
        <DialogContent>
          {!selectedPlatform ? (
            <div>
              <div className="mb-4 text-sm text-muted-foreground">
                Available platforms: {platforms.length}
              </div>
              {platforms.length === 0 ? (
                <div className="text-center py-8 space-y-2">
                  <div className="text-muted-foreground">No platforms available</div>
                  <div className="text-xs text-muted-foreground">
                    Run: <code className="bg-muted px-2 py-1 rounded">python scripts/seed_platforms.py</code>
                  </div>
                  {error && (
                    <div className="text-sm text-destructive mt-2">{error}</div>
                  )}
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-4">
                  {platforms
                    .filter((platform) => {
                      // Optionally filter out already connected platforms
                      // Or show all platforms (user can connect multiple accounts)
                      return true
                    })
                    .map((platform) => {
                      const isConnected = integrations.some(
                        (integration) => integration.platform_id === platform.id && integration.status === 'active'
                      )
                      return (
                        <Card
                          key={platform.id}
                          className={`cursor-pointer hover:bg-accent transition-colors ${
                            isConnected ? 'border-2 border-primary' : ''
                          }`}
                          onClick={(e) => {
                            e.preventDefault()
                            e.stopPropagation()
                            console.log('Platform clicked:', platform)
                            handleConnect(platform)
                          }}
                        >
                          <CardContent className="p-4">
                            <div className="flex items-center justify-between">
                              <h3 className="font-semibold">{platform.display_name}</h3>
                              {isConnected && (
                                <CheckCircle className="h-4 w-4 text-green-500" />
                              )}
                            </div>
                            <p className="text-sm text-muted-foreground mt-1">
                              {platform.auth_type === 'oauth' ? 'OAuth' : 
                               platform.auth_type === 'api_key' ? 'API Key' : 'Webhook'}
                            </p>
                            {isConnected && (
                              <p className="text-xs text-green-600 mt-1">Already connected</p>
                            )}
                          </CardContent>
                        </Card>
                      )
                    })}
                </div>
              )}
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              {error && (
                <div className="p-3 text-sm text-destructive bg-destructive/10 rounded-md">
                  {error}
                </div>
              )}
              
              <div className="text-sm text-muted-foreground mb-4 p-2 bg-muted rounded">
                <strong>Platform:</strong> {selectedPlatform.display_name} | 
                <strong> Type:</strong> {selectedPlatform.auth_type} | 
                <strong> Name:</strong> {selectedPlatform.name}
              </div>
              
              {(() => {
                const fields = getCredentialFields(selectedPlatform)
                console.log('Credential fields for', selectedPlatform.name, ':', fields)
                
                if (fields.length > 0) {
                  return fields.map((field) => (
                    <div key={field.key}>
                      <label className="text-sm font-medium mb-2 block">
                        {field.label} {field.required && <span className="text-destructive">*</span>}
                      </label>
                      <Input
                        type={field.type}
                        value={credentials[field.key] || ''}
                        onChange={(e) =>
                          setCredentials({ ...credentials, [field.key]: e.target.value })
                        }
                        required={field.required}
                        placeholder={`Enter ${field.label.toLowerCase()}`}
                      />
                    </div>
                  ))
                } else {
                  return (
                    <div className="p-4 text-center text-muted-foreground">
                      No credential fields configured for this platform.
                      <div className="mt-2 text-xs">
                        Platform: {selectedPlatform.name}, Auth Type: {selectedPlatform.auth_type}
                      </div>
                    </div>
                  )
                }
              })()}

              <div>
                <label className="text-sm font-medium mb-2 block">Account Name (Optional)</label>
                <Input
                  value={credentials.account_name || ''}
                  onChange={(e) =>
                    setCredentials({ ...credentials, account_name: e.target.value })
                  }
                  placeholder="My Account"
                />
              </div>

              <div className="flex justify-end gap-2 pt-4">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setSelectedPlatform(null)
                    setCredentials({})
                    setError('')
                  }}
                >
                  Back
                </Button>
                <Button type="submit">Connect</Button>
              </div>
            </form>
          )}
        </DialogContent>
      </Dialog>

      <Card>
        <CardContent className="p-0">
          <CompactTable
            data={integrations}
            columns={[
              {
                key: 'platform_id',
                label: 'Platform',
                render: (_, row) => getPlatformName(row.platform_id),
              },
              {
                key: 'account_name',
                label: 'Account',
                render: (value) => value || '—',
              },
              {
                key: 'status',
                label: 'Status',
                render: (value) => (
                  <div className="flex items-center gap-2">
                    {value === 'active' ? (
                      <>
                        <CheckCircle className="h-4 w-4 text-green-500" />
                        <span className="text-sm">Active</span>
                      </>
                    ) : (
                      <>
                        <XCircle className="h-4 w-4 text-red-500" />
                        <span className="text-sm">Inactive</span>
                      </>
                    )}
                  </div>
                ),
              },
              {
                key: 'created_at',
                label: 'Connected',
                render: (value) => new Date(value).toLocaleDateString(),
              },
              {
                key: 'actions',
                label: 'Actions',
                render: (_, row) => (
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => handleDelete(row.id)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                ),
              },
            ]}
          />
        </CardContent>
      </Card>
    </div>
  )
}

