'use client'

import { useEffect, useState } from 'react'
import axios from 'axios'

interface Rule {
  id: number
  name: string
  description: string
  scope: string
  action: string
  destination_ip?: string
  destination_port?: number
  domain?: string
  protocol?: string
  priority: number
  is_active: boolean
}

export default function RulesView() {
  const [rules, setRules] = useState<Rule[]>([])
  const [devices, setDevices] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)

  // Use a separate interface for form data to handle string inputs before parsing
  interface RuleFormData {
    name: string
    description: string
    scope: string
    action: string
    destination_ip: string
    destination_port: string
    domain: string
    protocol: string
    priority: string
    device_id: string
  }

  const [formData, setFormData] = useState<RuleFormData>({
    name: '',
    description: '',
    scope: 'global',
    action: 'deny',
    destination_ip: '',
    destination_port: '',
    domain: '',
    protocol: '',
    priority: '100',
    device_id: '',
  })

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const token = localStorage.getItem('token')
      const headers = { Authorization: `Bearer ${token}` }
      const baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      const [rulesRes, devicesRes] = await Promise.all([
        axios.get(`${baseUrl}/api/v1/rules`, { headers }),
        axios.get(`${baseUrl}/api/v1/devices`, { headers })
      ])

      setRules(rulesRes.data)
      setDevices(devicesRes.data)
    } catch (error) {
      console.error('Failed to fetch data:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchRules = async () => {
    try {
      const token = localStorage.getItem('token')
      const response = await axios.get(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/rules`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )
      setRules(response.data)
    } catch (error) {
      console.error('Failed to fetch rules:', error)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const token = localStorage.getItem('token')

      // Safely parse numbers
      const port = formData.destination_port ? parseInt(formData.destination_port) : null
      const priorityVal = parseInt(formData.priority) || 100
      const deviceIdVal = formData.scope === 'device' && formData.device_id ? parseInt(formData.device_id) : null

      await axios.post(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/rules`,
        {
          ...formData,
          destination_port: port,
          priority: priorityVal,
          device_id: deviceIdVal,
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )
      setShowForm(false)
      fetchRules()
      setFormData({
        name: '',
        description: '',
        scope: 'global',
        action: 'deny',
        destination_ip: '',
        destination_port: '',
        domain: '',
        protocol: '',
        priority: '100',
        device_id: '',
      })
    } catch (error) {
      console.error('Failed to create rule:', error)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this rule?')) return

    try {
      const token = localStorage.getItem('token')
      await axios.delete(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/rules/${id}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )
      fetchRules()
    } catch (error) {
      console.error('Failed to delete rule:', error)
    }
  }

  if (loading) {
    return <div className="p-8">Loading rules...</div>
  }

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Firewall Rules</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
        >
          {showForm ? 'Cancel' : '+ New Rule'}
        </button>
      </div>

      {showForm && (
        <div className="bg-white p-6 rounded-lg shadow mb-6">
          <h2 className="text-xl font-semibold mb-4">Create New Rule</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-1">Name</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Scope</label>
                <select
                  value={formData.scope}
                  onChange={(e) => setFormData({ ...formData, scope: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                >
                  <option value="global">Global</option>
                  <option value="device">Device</option>
                  <option value="application">Application</option>
                </select>
              </div>

              {formData.scope === 'device' && (
                <div>
                  <label className="block text-sm font-medium mb-1">Select Device</label>
                  <select
                    value={formData.device_id}
                    onChange={(e) => setFormData({ ...formData, device_id: e.target.value })}
                    style={{ color: 'black', backgroundColor: 'white' }}
                    className="w-full px-3 py-2 border rounded-md text-gray-900"
                    required
                  >
                    <option value="">Select a device...</option>
                    {devices.map((device) => (
                      <option key={device.id} value={device.id}>
                        {device.hostname} ({device.ip_address || 'No IP'})
                      </option>
                    ))}
                  </select>
                </div>
              )}
              <div>
                <label className="block text-sm font-medium mb-1">Action</label>
                <select
                  value={formData.action}
                  onChange={(e) => setFormData({ ...formData, action: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                >
                  <option value="allow">Allow</option>
                  <option value="deny">Deny</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Priority</label>
                <input
                  type="number"
                  value={formData.priority}
                  onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Destination IP</label>
                <input
                  type="text"
                  value={formData.destination_ip}
                  onChange={(e) => setFormData({ ...formData, destination_ip: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                  placeholder="e.g., 192.168.1.1 or *"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Destination Port</label>
                <input
                  type="number"
                  value={formData.destination_port}
                  onChange={(e) => setFormData({ ...formData, destination_port: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                  placeholder="e.g., 80, 443"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Domain</label>
                <input
                  type="text"
                  value={formData.domain}
                  onChange={(e) => setFormData({ ...formData, domain: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                  placeholder="e.g., example.com"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Protocol</label>
                <select
                  value={formData.protocol}
                  onChange={(e) => setFormData({ ...formData, protocol: e.target.value })}
                  style={{ color: 'black', backgroundColor: 'white' }}
                  className="w-full px-3 py-2 border rounded-md text-gray-900"
                >
                  <option value="">Any</option>
                  <option value="tcp">TCP</option>
                  <option value="udp">UDP</option>
                  <option value="icmp">ICMP</option>
                </select>
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Description</label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                className="w-full px-3 py-2 border rounded-md text-gray-900"
                rows={3}
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              Create Rule
            </button>
          </form>
        </div>
      )}

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Scope</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Destination</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Priority</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {rules.map((rule) => (
              <tr key={rule.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{rule.name}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{rule.scope}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 py-1 text-xs rounded ${rule.action === 'allow' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                    {rule.action}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {rule.destination_ip || rule.domain || '-'}
                  {rule.destination_port && `:${rule.destination_port}`}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{rule.priority}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 py-1 text-xs rounded ${rule.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                    }`}>
                    {rule.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <button
                    onClick={() => handleDelete(rule.id)}
                    className="text-red-600 hover:text-red-800"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

