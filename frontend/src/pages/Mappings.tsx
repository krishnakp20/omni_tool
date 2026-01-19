import React, { useEffect, useState } from 'react'
import { fieldMappingsAPI, integrationsAPI } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { FieldMapper } from '@/components/FieldMapper'
import { Plus } from 'lucide-react'

interface FieldMapping {
  id: number
  platform_id: number
  integration_id: number | null
  source_id: string | null
  mapping_json: {
    external_fields: Record<string, string>
  }
  is_active: boolean
}

export const Mappings: React.FC = () => {
  const [mappings, setMappings] = useState<FieldMapping[]>([])
  const [loading, setLoading] = useState(true)
  const [showMapper, setShowMapper] = useState(false)

  useEffect(() => {
    loadMappings()
  }, [])

  const loadMappings = async () => {
    try {
      const res = await fieldMappingsAPI.getAll()
      setMappings(res.data)
    } catch (error) {
      console.error('Failed to load mappings:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async (mapping: Record<string, string>) => {
    try {
      // This would need integration_id and platform_id from context
      // For now, just a placeholder
      await fieldMappingsAPI.create({
        platform_id: 1,
        mapping_json: { external_fields: mapping },
      })
      setShowMapper(false)
      loadMappings()
    } catch (error) {
      console.error('Failed to save mapping:', error)
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Field Mappings</h1>
          <p className="text-muted-foreground text-sm mt-1">Map external fields to global system fields</p>
        </div>
        <Button onClick={() => setShowMapper(true)}>
          <Plus className="h-4 w-4 mr-2" />
          Create Mapping
        </Button>
      </div>

      {showMapper ? (
        <FieldMapper
          externalFields={[
            { name: 'full_name', type: 'string', required: true },
            { name: 'email', type: 'email', required: true },
            { name: 'phone', type: 'phone', required: false },
          ]}
          onSave={handleSave}
          onCancel={() => setShowMapper(false)}
        />
      ) : (
        <div className="grid gap-4">
          {mappings.map((mapping) => (
            <Card key={mapping.id}>
              <CardHeader>
                <CardTitle className="text-lg">
                  Mapping #{mapping.id} {!mapping.is_active && '(Inactive)'}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {Object.entries(mapping.mapping_json.external_fields || {}).map(([external, global]) => (
                    <div key={external} className="flex items-center gap-2 text-sm">
                      <span className="font-medium">{external}</span>
                      <span className="text-muted-foreground">→</span>
                      <span>{global}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}



