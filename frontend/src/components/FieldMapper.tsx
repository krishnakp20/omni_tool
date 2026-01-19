import React, { useState, useEffect } from 'react'
import { Button } from './ui/Button'
import { Card, CardContent, CardHeader, CardTitle } from './ui/Card'
import { AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

interface ExternalField {
  name: string
  type: string
  required: boolean
  description?: string
}

interface GlobalField {
  value: string
  label: string
}

const GLOBAL_FIELDS: GlobalField[] = [
  { value: 'lead_name', label: 'Lead Name' },
  { value: 'email', label: 'Email' },
  { value: 'phone', label: 'Phone' },
  { value: 'source', label: 'Source' },
  { value: 'campaign_name', label: 'Campaign Name' },
  { value: 'adset_name', label: 'Adset Name' },
  { value: 'ad_name', label: 'Ad Name' },
  { value: 'utm_source', label: 'UTM Source' },
  { value: 'utm_medium', label: 'UTM Medium' },
  { value: 'utm_campaign', label: 'UTM Campaign' },
]

interface FieldMapperProps {
  externalFields: ExternalField[]
  initialMapping?: Record<string, string>
  onSave: (mapping: Record<string, string>) => void
  onCancel?: () => void
}

export const FieldMapper: React.FC<FieldMapperProps> = ({
  externalFields,
  initialMapping = {},
  onSave,
  onCancel,
}) => {
  const [mapping, setMapping] = useState<Record<string, string>>(initialMapping)
  const [suggestions, setSuggestions] = useState<Record<string, string>>({})

  useEffect(() => {
    // Auto-suggest matching fields
    const newSuggestions: Record<string, string> = {}
    externalFields.forEach((field) => {
      const fieldName = field.name.toLowerCase()
      const matched = GLOBAL_FIELDS.find((gf) => {
        const globalName = gf.value.toLowerCase()
        return (
          fieldName.includes(globalName) ||
          globalName.includes(fieldName) ||
          (fieldName.includes('name') && globalName.includes('name')) ||
          (fieldName.includes('email') && globalName.includes('email')) ||
          (fieldName.includes('phone') && globalName.includes('phone'))
        )
      })
      if (matched && !mapping[field.name]) {
        newSuggestions[field.name] = matched.value
      }
    })
    setSuggestions(newSuggestions)
  }, [externalFields, mapping])

  const handleMappingChange = (externalField: string, globalField: string) => {
    setMapping((prev) => {
      const newMapping = { ...prev }
      if (globalField) {
        newMapping[externalField] = globalField
      } else {
        delete newMapping[externalField]
      }
      return newMapping
    })
  }

  const applySuggestion = (externalField: string) => {
    if (suggestions[externalField]) {
      handleMappingChange(externalField, suggestions[externalField])
    }
  }

  const requiredFields = externalFields.filter((f) => f.required)
  const unmappedRequired = requiredFields.filter(
    (f) => !mapping[f.name] || mapping[f.name] === ''
  )

  const handleSave = () => {
    const cleanedMapping: Record<string, string> = {}
    Object.entries(mapping).forEach(([key, value]) => {
      if (value) {
        cleanedMapping[key] = value
      }
    })
    onSave(cleanedMapping)
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Field Mapping</CardTitle>
        {unmappedRequired.length > 0 && (
          <div className="flex items-center gap-2 text-sm text-destructive mt-2">
            <AlertCircle className="h-4 w-4" />
            <span>{unmappedRequired.length} required field(s) unmapped</span>
          </div>
        )}
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4">
          {/* External Fields */}
          <div>
            <h3 className="text-sm font-medium mb-3">External Fields</h3>
            <div className="space-y-2">
              {externalFields.map((field) => (
                <div
                  key={field.name}
                  className={cn(
                    'p-3 border border-border rounded-md',
                    field.required && !mapping[field.name] && 'border-destructive'
                  )}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium">{field.name}</span>
                    {field.required && (
                      <span className="text-xs text-destructive">*</span>
                    )}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    {field.type} {field.description && `• ${field.description}`}
                  </div>
                  {suggestions[field.name] && !mapping[field.name] && (
                    <Button
                      variant="ghost"
                      size="sm"
                      className="mt-2 text-xs"
                      onClick={() => applySuggestion(field.name)}
                    >
                      Use suggestion: {GLOBAL_FIELDS.find((f) => f.value === suggestions[field.name])?.label}
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Global Fields */}
          <div>
            <h3 className="text-sm font-medium mb-3">Global Fields</h3>
            <div className="space-y-2">
              {externalFields.map((field) => (
                <div key={field.name} className="p-3">
                  <select
                    value={mapping[field.name] || ''}
                    onChange={(e) => handleMappingChange(field.name, e.target.value)}
                    className="w-full h-10 rounded-md border border-input bg-background px-3 py-2 text-sm"
                  >
                    <option value="">-- Select --</option>
                    {GLOBAL_FIELDS.map((gf) => (
                      <option key={gf.value} value={gf.value}>
                        {gf.label}
                      </option>
                    ))}
                  </select>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-2 mt-6">
          {onCancel && (
            <Button variant="outline" onClick={onCancel}>
              Cancel
            </Button>
          )}
          <Button onClick={handleSave} disabled={unmappedRequired.length > 0}>
            Save Mapping
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}



