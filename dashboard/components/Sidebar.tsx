'use client'

import clsx from 'clsx'

type View = 'stats' | 'rules' | 'devices' | 'alerts' | 'logs'

interface SidebarProps {
  currentView: View
  setCurrentView: (view: View) => void
}

export default function Sidebar({ currentView, setCurrentView }: SidebarProps) {
  const menuItems = [
    { id: 'stats' as View, label: 'Dashboard', icon: '📊' },
    { id: 'rules' as View, label: 'Rules', icon: '🔒' },
    { id: 'logs' as View, label: 'Logs', icon: '📝' },
    { id: 'devices' as View, label: 'Devices', icon: '💻' },
    { id: 'alerts' as View, label: 'Alerts', icon: '🚨' },
  ]

  const handleLogout = () => {
    localStorage.removeItem('token')
    window.location.href = '/login'
  }

  return (
    <div className="w-64 bg-gray-800 text-white flex flex-col">
      <div className="p-6 border-b border-gray-700">
        <h1 className="text-2xl font-bold">NeuroWall</h1>
        <p className="text-sm text-gray-400 mt-1">AI Firewall</p>
      </div>
      <nav className="flex-1 p-4">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setCurrentView(item.id)}
            className={clsx(
              'w-full flex items-center space-x-3 px-4 py-3 rounded-lg mb-2 transition-colors',
              currentView === item.id
                ? 'bg-primary-600 text-white'
                : 'text-gray-300 hover:bg-gray-700'
            )}
          >
            <span className="text-xl">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
      <div className="p-4 border-t border-gray-700">
        <button
          onClick={handleLogout}
          className="w-full px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg transition-colors"
        >
          Logout
        </button>
      </div>
    </div>
  )
}

