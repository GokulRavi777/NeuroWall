'use client'

import { format } from 'date-fns'

interface Alert {
  id: number
  device_id: number
  severity: string
  title: string
  description: string
  z_score: number
  created_at: string
  is_acknowledged: boolean
}

interface AlertsViewProps {
  alerts: Alert[]
}

export default function AlertsView({ alerts }: AlertsViewProps) {
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-100 text-red-800 border-red-300'
      case 'high':
        return 'bg-orange-100 text-orange-800 border-orange-300'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'low':
        return 'bg-blue-100 text-blue-800 border-blue-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Alerts</h1>
      
      {alerts.length === 0 ? (
        <div className="bg-white p-8 rounded-lg shadow text-center text-gray-500">
          No alerts at this time
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={`bg-white p-6 rounded-lg shadow border-l-4 ${getSeverityColor(alert.severity)}`}
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <h3 className="text-lg font-semibold">{alert.title}</h3>
                    <span className={`px-2 py-1 text-xs rounded ${getSeverityColor(alert.severity)}`}>
                      {alert.severity.toUpperCase()}
                    </span>
                    {alert.is_acknowledged && (
                      <span className="px-2 py-1 text-xs rounded bg-gray-100 text-gray-800">
                        Acknowledged
                      </span>
                    )}
                  </div>
                  <p className="text-gray-700 mb-2">{alert.description}</p>
                  <div className="text-sm text-gray-500">
                    <span>Z-Score: {alert.z_score.toFixed(2)}</span>
                    <span className="mx-2">•</span>
                    <span>{format(new Date(alert.created_at), 'MMM d, yyyy HH:mm:ss')}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

