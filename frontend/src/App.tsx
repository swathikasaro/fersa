import React, { useState } from 'react'
import './index.css'
import './App.css'
import ChatWindow from './components/ChatWindow'
import AuditLogs from './components/AuditLogs'
import Login from './components/Login'
import ExecutiveDashboard from './pages/ExecutiveDashboard'
import { Shield, LayoutDashboard, ShoppingCart, ListChecks, Settings, LogOut, User as UserIcon } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'reservation' | 'order' | 'audit' | 'dashboard'>('dashboard')
  const [token, setToken] = useState<string | null>(localStorage.getItem('fersa_token'))

  const handleLogin = (newToken: string) => {
    localStorage.setItem('fersa_token', newToken)
    setToken(newToken)
  }

  if (!token) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className="app-container">
      {/* Sidebar */}
      <nav className="sidebar">
        <div className="sidebar-header">
          <div className="logo-section">
            <div className="logo-icon">
              <Shield size={20} color="white" />
            </div>
            <div className="logo-text">
              <h1 className="brand-name">FERSA AI</h1>
            </div>
          </div>
        </div>

        <div className="sidebar-section">
          <h2 className="section-title">EXECUTIVE</h2>
          <div className="nav-list" style={{ marginBottom: '1.5rem' }}>
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
            >
              <LayoutDashboard size={18} />
              <span>Dashboard</span>
            </button>
          </div>

          <h2 className="section-title">AI AGENTS</h2>
          <div className="nav-list">
            <button
              onClick={() => setActiveTab('reservation')}
              className={`nav-item ${activeTab === 'reservation' ? 'active' : ''}`}
            >
              <LayoutDashboard size={18} />
              <span>Stock Reservations</span>
            </button>
            <button
              onClick={() => setActiveTab('order')}
              className={`nav-item ${activeTab === 'order' ? 'active' : ''}`}
            >
              <ShoppingCart size={18} />
              <span>Order Creation</span>
            </button>
          </div>
        </div>

        <div className="sidebar-section">
          <h2 className="section-title">SYSTEM</h2>
          <div className="nav-list">
            <button
              onClick={() => setActiveTab('audit')}
              className={`nav-item ${activeTab === 'audit' ? 'active' : ''}`}
            >
              <ListChecks size={18} />
              <span>Audit Log</span>
            </button>
            <button className="nav-item">
              <Settings size={18} />
              <span>Settings</span>
            </button>
          </div>
        </div>

        <div className="sidebar-footer">
          <div className="user-profile">
            <div className="user-avatar">
              <UserIcon size={16} />
            </div>
            <div className="user-info">
              <div className="user-name">Swathi S.</div>
              <div className="user-role">Back Office Agent</div>
            </div>
            <button onClick={() => { localStorage.removeItem('fersa_token'); window.location.reload(); }} className="logout-btn">
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">


        <div className="content-area">
          <AnimatePresence mode="wait">
            {activeTab === 'reservation' ? (
              <motion.div
                key="chat-res"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                style={{ height: '100%' }}
              >
                <ChatWindow 
                  agentType="reservation" 
                  title="Stock Reservation Agent"
                  description="Release & reassign physical stock reservations"
                  initialMessage="Hello! I am your Stock Reservation Agent. I can help you release and reassign stock. Which customer or product would you like to manage?"
                  placeholder="Type your request... (e.g., move 3 cables from Acme to Global)"
                />
              </motion.div>
            ) : activeTab === 'order' ? (
              <motion.div
                key="chat-ord"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                style={{ height: '100%' }}
              >
                <ChatWindow 
                  agentType="order" 
                  title="Order Creation Agent"
                  description="Create and manage Sales Orders and Purchase Orders"
                  initialMessage="Hello! I am your Order Creation Agent. I can help you manage Sales Orders and Purchase Orders. What would you like to do today?"
                  placeholder="Type your request... (e.g., Create a PO for 5 laptops)"
                />
              </motion.div>
            ) : activeTab === 'audit' ? (
              <motion.div
                key="audit"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 1.05 }}
                style={{ height: '100%' }}
              >
                <AuditLogs />
              </motion.div>
            ) : (
              <motion.div
                key="dashboard"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                style={{ height: '100%' }}
              >
                <ExecutiveDashboard />
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </div>
  )
}

export default App
