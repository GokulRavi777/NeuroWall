import { useEffect, useRef, useState } from 'react'

export function useWebSocket(url: string) {
  const [lastMessage, setLastMessage] = useState<MessageEvent | null>(null)
  const [readyState, setReadyState] = useState<number>(WebSocket.CONNECTING)
  const ws = useRef<WebSocket | null>(null)

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (!token) return

    const wsUrl = `${url}?token=${token}`
    ws.current = new WebSocket(wsUrl)

    ws.current.onopen = () => {
      setReadyState(WebSocket.OPEN)
    }

    ws.current.onmessage = (event) => {
      setLastMessage(event)
    }

    ws.current.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    ws.current.onclose = () => {
      setReadyState(WebSocket.CLOSED)
      // Attempt to reconnect after 5 seconds
      setTimeout(() => {
        if (ws.current?.readyState === WebSocket.CLOSED) {
          setReadyState(WebSocket.CONNECTING)
        }
      }, 5000)
    }

    return () => {
      ws.current?.close()
    }
  }, [url])

  return { lastMessage, readyState }
}

