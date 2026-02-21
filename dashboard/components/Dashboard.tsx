'use client'

import { useState, useEffect } from 'react'
import Sidebar from './Sidebar'
import RulesView from './RulesView'
import DevicesView from './DevicesView'
import AlertsView from './AlertsView'
import StatsView from './StatsView'
import LogsView from './LogsView'
import { useWebSocket } from '@/hooks/useWebSocket'

type View = 'stats' | 'rules' | 'devices' | 'alerts' | 'logs'

import axios from 'axios'

export default function Dashboard() {
  const [currentView, setCurrentView] = useState<View>('stats')
  const [alerts, setAlerts] = useState<any[]>([])

  const { lastMessage, readyState } = useWebSocket(
    `${process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'}/ws/alerts`
  )

  useEffect(() => {
    // Fetch initial alerts
    const fetchInitialAlerts = async () => {
      try {
        const token = localStorage.getItem('token')
        if (!token) return

        const response = await axios.get(
          `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/alerts`,
          { headers: { Authorization: `Bearer ${token}` } }
        )
        setAlerts(response.data)
      } catch (e) {
        console.error('Failed to fetch initial alerts:', e)
      }
    }

    fetchInitialAlerts()
  }, [])

  useEffect(() => {
    if (lastMessage) {
      try {
        const data = JSON.parse(lastMessage.data)
        if (data.type === 'alert') {
          setAlerts((prev) => [data.data, ...prev].slice(0, 100))
        }
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }
  }, [lastMessage])

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar currentView={currentView} setCurrentView={setCurrentView} />
      <main className="flex-1 overflow-auto">
        {currentView === 'stats' && <StatsView />}
        {currentView === 'rules' && <RulesView />}
        {currentView === 'logs' && <LogsView />}
        {currentView === 'devices' && <DevicesView />}
        {currentView === 'alerts' && <AlertsView alerts={alerts} />}
      </main>
    </div>
  )
}
