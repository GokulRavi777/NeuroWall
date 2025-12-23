'use client'

import { useEffect, useState, useRef } from 'react'
import axios from 'axios'
import { format } from 'date-fns'

interface TelemetryLog {
    id: number
    device_id: number
    timestamp: string
    process_name: string
    protocol: string
    direction: string
    source_ip: string
    source_port: number
    destination_ip: string
    destination_port: number
    bytes_sent: number
    bytes_received: number
    action_taken: string
    is_anomaly: boolean
}

export default function LogsView() {
    const [logs, setLogs] = useState<TelemetryLog[]>([])
    const [loading, setLoading] = useState(true)
    const LIMIT = 20 // Fetch small batches frequently
    const MAX_DISPLAY_LOGS = 100 // Keep list size manageable
    const isFirstLoad = useRef(true)

    useEffect(() => {
        // Initial fetch
        fetchLogs()

        // Auto-refresh every 1 second for "fast scrolling" feel
        const interval = setInterval(() => fetchLogs(), 1000)
        return () => clearInterval(interval)
    }, [])

    const fetchLogs = async () => {
        try {
            const token = localStorage.getItem('token')
            // Always fetch the very latest logs
            const response = await axios.get(
                `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/telemetry/?limit=${LIMIT}`,
                {
                    headers: { Authorization: `Bearer ${token}` },
                }
            )

            const newLogs = response.data

            setLogs(prevLogs => {
                // If it's the very first load, just set the data
                if (isFirstLoad.current) {
                    isFirstLoad.current = false
                    return newLogs
                }

                // If no logs yet, just set
                if (prevLogs.length === 0) return newLogs

                // Filter out duplicates based on ID
                // We assume newLogs are sorted desc (newest first)
                // We want to add ANY new log that isn't in our current list
                const output = [...prevLogs]
                let addedCount = 0

                // Iterate through new logs (newest to oldest)
                // Since API returns desc, newLogs[0] is newest
                for (let i = newLogs.length - 1; i >= 0; i--) {
                    const log = newLogs[i]
                    if (!output.some(existing => existing.id === log.id)) {
                        // Prepend to top (standard "latest first" view)
                        output.unshift(log)
                        addedCount++
                    }
                }

                // If we want to simulate "scrolling", new items appear at top.
                // Limit the total buffer to avoid memory issues
                return output.slice(0, MAX_DISPLAY_LOGS)
            })

        } catch (error) {
            console.error('Failed to fetch logs:', error)
        } finally {
            setLoading(false)
        }
    }

    const formatBytes = (bytes: number) => {
        if (bytes === 0) return '0 B'
        const k = 1024
        const sizes = ['B', 'KB', 'MB', 'GB']
        const i = Math.floor(Math.log(bytes) / Math.log(k))
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    if (loading && logs.length === 0) {
        return <div className="p-8">Loading logs...</div>
    }

    return (
        <div className="p-8">
            <div className="flex justify-between items-center mb-6">
                <h1 className="text-3xl font-bold">Network Logs</h1>
                <div className="flex items-center space-x-2">
                    <span className="relative flex h-3 w-3">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                    </span>
                    <span className="text-sm font-medium text-gray-900">Live Stream</span>
                </div>
            </div>

            <div className="bg-white rounded-lg shadow overflow-hidden">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                        <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Timestamp</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Process</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Protocol</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Source</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Destination</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Sent</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Recv</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Analysis</th>
                        </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200 transition-all">
                        {logs.map((log) => (
                            <tr key={log.id} className="animate-fade-in-down">
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 font-mono">
                                    {format(new Date(log.timestamp), 'HH:mm:ss.SSS')}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                                    {log.process_name}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {log.protocol}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {log.source_ip}:{log.source_port}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {log.destination_ip}:{log.destination_port}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {formatBytes(log.bytes_sent)}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                    {formatBytes(log.bytes_received)}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <span className={`px-2 py-1 text-xs rounded ${log.action_taken === 'allow' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                                        }`}>
                                        {log.action_taken}
                                    </span>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <span className={`px-2 py-1 text-xs rounded ${log.is_anomaly ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-800'
                                        }`}>
                                        {log.is_anomaly ? 'Anomaly' : 'Normal'}
                                    </span>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    )
}
