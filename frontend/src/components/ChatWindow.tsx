import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Send, Loader2, Package, History, Plus, MessageSquare, Trash2, ChevronLeft } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { chatApi } from '../api/client'
import './ChatWindow.css'
import ConfirmationScreen from './ConfirmationScreen'
import ExecutionReport from './ExecutionReport'
import ClarificationScreen from './ClarificationScreen'
import ListingScreen from './ListingScreen'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  payload?: any
  executionResult?: any
  state?: 'idle' | 'awaiting_clarification' | 'awaiting_confirmation' | 'executing' | 'completed' | 'cancelled'
}

interface SavedSession {
  id: string
  title: string
  messages: Message[]
  sessionId: string | null
  lastUpdated: string
}

interface ChatWindowProps {
  agentType?: 'reservation' | 'order'
  title: string
  description: string
  initialMessage: string
  placeholder: string
}

const STORAGE_KEY = 'fersa_chat_sessions'

const ChatWindow: React.FC<ChatWindowProps> = ({
  agentType = 'reservation',
  title,
  description,
  initialMessage,
  placeholder
}) => {
  const [messages, setMessages] = useState<Message[]>(() => {
    const saved = loadSessions()
    const existing = saved.find(s => s.id === getActiveId())
    return existing ? existing.messages : [{
      role: 'assistant' as const,
      content: initialMessage,
      timestamp: new Date().toLocaleTimeString(),
      state: 'idle' as const
    }]
  })
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(() => {
    const saved = loadSessions()
    const existing = saved.find(s => s.id === getActiveId())
    return existing ? existing.sessionId : null
  })
  const [activeSessionId, setActiveSessionId] = useState<string>(() => getActiveId())
  const [savedSessions, setSavedSessions] = useState<SavedSession[]>(() => loadSessions())
  const [showHistory, setShowHistory] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  function getActiveId(): string {
    return localStorage.getItem(`fersa_active_${agentType}`) || 'default'
  }

  function setActiveId(id: string) {
    localStorage.setItem(`fersa_active_${agentType}`, id)
  }

  function loadSessions(): SavedSession[] {
    try {
      const raw = localStorage.getItem(`${STORAGE_KEY}_${agentType}`)
      return raw ? JSON.parse(raw) : []
    } catch { return [] }
  }

  function saveSessions(sessions: SavedSession[]) {
    localStorage.setItem(`${STORAGE_KEY}_${agentType}`, JSON.stringify(sessions))
  }

  const persistCurrentSession = useCallback((msgs: Message[], sid: string | null, activeId: string) => {
    if (msgs.length <= 1) return
    const sessions = loadSessions()
    const firstUserMsg = msgs.find(m => m.role === 'user')
    const title = firstUserMsg
      ? firstUserMsg.content.length > 40
        ? firstUserMsg.content.slice(0, 40) + '...'
        : firstUserMsg.content
      : 'New conversation'

    const idx = sessions.findIndex(s => s.id === activeId)
    const entry: SavedSession = {
      id: activeId,
      title,
      messages: msgs,
      sessionId: sid,
      lastUpdated: new Date().toISOString()
    }
    if (idx >= 0) {
      sessions[idx] = entry
    } else {
      sessions.unshift(entry)
    }
    saveSessions(sessions)
    setSavedSessions(sessions)
  }, [agentType])

  useEffect(() => {
    scrollToBottom()
    if (messages.length > 1) {
      persistCurrentSession(messages, sessionId, activeSessionId)
    }
  }, [messages, sessionId, activeSessionId, persistCurrentSession])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const startNewSession = () => {
    persistCurrentSession(messages, sessionId, activeSessionId)
    const newId = 'conv_' + Date.now()
    setActiveId(newId)
    setActiveSessionId(newId)
    setSessionId(null)
    setMessages([{
      role: 'assistant',
      content: initialMessage,
      timestamp: new Date().toLocaleTimeString(),
      state: 'idle'
    }])
    setShowHistory(false)
  }

  const resumeSession = (saved: SavedSession) => {
    persistCurrentSession(messages, sessionId, activeSessionId)
    setActiveId(saved.id)
    setActiveSessionId(saved.id)
    setSessionId(saved.sessionId)
    setMessages(saved.messages)
    setShowHistory(false)
  }

  const deleteSession = (e: React.MouseEvent, id: string) => {
    e.stopPropagation()
    const sessions = loadSessions().filter(s => s.id !== id)
    saveSessions(sessions)
    setSavedSessions(sessions)
    if (id === activeSessionId) {
      startNewSession()
    }
  }

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMsg: Message = {
      role: 'user',
      content: input,
      timestamp: new Date().toLocaleTimeString()
    }
    setMessages(prev => [...prev, userMsg])
    const currentInput = input
    setInput('')
    setLoading(true)

    try {
      const responseData = await chatApi.sendMessage(currentInput, sessionId, 'default_user')
      if (responseData.session_id) setSessionId(responseData.session_id)

      const botMsg: Message = {
        role: 'assistant',
        content: responseData.reply,
        timestamp: new Date().toLocaleTimeString(),
        payload: responseData.preview_payload,
        state: responseData.state
      }
      setMessages(prev => [...prev, botMsg])
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, I encountered an error connecting to the system. Make sure the backend is running.',
        timestamp: new Date().toLocaleTimeString()
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleConfirm = async (token: string, payload: any, messageIndex: number) => {
    setMessages(prev => {
      const newMsgs = [...prev]
      newMsgs[messageIndex] = { ...newMsgs[messageIndex], state: 'executing' }
      return newMsgs
    })
    try {
      const responseData = await chatApi.confirmAction(token, payload, sessionId, 'default_user')
      setMessages(prev => {
        const newMsgs = [...prev]
        newMsgs[messageIndex] = {
          ...newMsgs[messageIndex],
          state: 'completed',
          executionResult: responseData
        }
        return newMsgs
      })
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Failed to execute the operation. Please check the audit logs.',
        timestamp: new Date().toLocaleTimeString()
      }])
    }
  }

  const handleCancel = (messageIndex: number) => {
    setMessages(prev => {
      const newMsgs = [...prev]
      newMsgs[messageIndex] = { ...newMsgs[messageIndex], state: 'cancelled' }
      return newMsgs
    })
  }

  const groupByDate = (sessions: SavedSession[]) => {
    const today = new Date().toDateString()
    const yesterday = new Date(Date.now() - 86400000).toDateString()
    const groups: { label: string; items: SavedSession[] }[] = [
      { label: 'Today', items: [] },
      { label: 'Yesterday', items: [] },
      { label: 'Older', items: [] },
    ]
    sessions.forEach(s => {
      const d = new Date(s.lastUpdated).toDateString()
      if (d === today) groups[0].items.push(s)
      else if (d === yesterday) groups[1].items.push(s)
      else groups[2].items.push(s)
    })
    return groups.filter(g => g.items.length > 0)
  }

  return (
    <div className="chat-window-container">
      <div className="agent-header">
        <button
          className="history-toggle"
          onClick={() => setShowHistory(!showHistory)}
          title="Conversation history"
        >
          {showHistory ? <ChevronLeft size={18} /> : <History size={18} />}
        </button>
        <div className="agent-icon">
          <Package size={20} />
        </div>
        <div className="agent-title-group">
          <h2 className="agent-name">{title}</h2>
          <p className="agent-description">{description}</p>
        </div>
        <button className="new-chat-btn" onClick={startNewSession} title="New conversation">
          <Plus size={18} />
          <span>New</span>
        </button>
      </div>

      <div className="chat-body">
        <AnimatePresence>
          {showHistory && (
            <motion.div
              className="history-panel"
              initial={{ width: 0, opacity: 0 }}
              animate={{ width: 260, opacity: 1 }}
              exit={{ width: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
            >
              <div className="history-panel-inner">
                <div className="history-header">
                  <History size={16} />
                  <span>History</span>
                </div>
                <button className="new-chat-btn-full" onClick={startNewSession}>
                  <Plus size={16} />
                  <span>New conversation</span>
                </button>
                <div className="history-list">
                  {groupByDate(savedSessions).map(group => (
                    <div key={group.label} className="history-group">
                      <div className="history-group-label">{group.label}</div>
                      {group.items.map(s => (
                        <div
                          key={s.id}
                          className={`history-item ${s.id === activeSessionId ? 'active' : ''}`}
                          onClick={() => resumeSession(s)}
                        >
                          <MessageSquare size={14} />
                          <span className="history-item-title">{s.title}</span>
                          <button className="history-delete" onClick={(e) => deleteSession(e, s.id)}>
                            <Trash2 size={12} />
                          </button>
                        </div>
                      ))}
                    </div>
                  ))}
                  {savedSessions.length === 0 && (
                    <div className="history-empty">No past conversations</div>
                  )}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="messages-area">
          <div className="messages-container">
            {messages.map((msg, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: msg.role === 'user' ? 20 : -20 }}
                animate={{ opacity: 1, x: 0 }}
                className={`message-wrapper ${msg.role}`}
              >
                <div className="avatar">
                  {msg.role === 'assistant' ? 'AI' : 'JD'}
                </div>
                <div className="message-bubble">
                  {msg.role === 'assistant' && msg.content.includes('\n') && msg.content.startsWith('Agent') ? (
                    <>
                      <div className="message-header">{msg.content.split('\n')[0]}</div>
                      <div className="message-content">{msg.content.substring(msg.content.indexOf('\n') + 1)}</div>
                    </>
                  ) : (
                    <div className="message-content">{msg.content}</div>
                  )}

                  {msg.payload && msg.state === 'idle' && (
                    <ListingScreen payload={msg.payload} />
                  )}

                  {msg.payload && msg.state === 'awaiting_clarification' && (
                    <ClarificationScreen
                      payload={msg.payload}
                      onSelect={(option: string) => {
                        setInput(option)
                        setTimeout(() => handleSend(), 0)
                      }}
                    />
                  )}

                  {msg.payload && msg.state === 'awaiting_confirmation' && (
                    <ConfirmationScreen
                      payload={msg.payload}
                      onConfirm={(t, p) => handleConfirm(t, p, index)}
                      onCancel={() => handleCancel(index)}
                    />
                  )}

                  {msg.state === 'executing' && (
                    <div style={{ marginTop: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontSize: '0.8125rem' }}>
                      <Loader2 size={16} className="animate-spin" />
                      <span>Executing ERP Transactions...</span>
                    </div>
                  )}

                  {msg.executionResult && msg.state === 'completed' && (
                    <ExecutionReport result={msg.executionResult} payload={msg.payload} />
                  )}

                  {msg.state === 'cancelled' && (
                    <div style={{ marginTop: '1rem', padding: '0.5rem', background: 'rgba(255,255,255,0.05)', borderRadius: '0.5rem', color: 'var(--text-muted)', fontSize: '0.75rem', textAlign: 'center' }}>
                      Operation Cancelled
                    </div>
                  )}
                </div>
              </motion.div>
            ))}
            {loading && (
              <div className="message-wrapper assistant">
                <div className="avatar">AI</div>
                <div className="message-bubble loading">
                  <Loader2 className="animate-spin" size={18} />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="input-area">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              placeholder={placeholder}
              className="chat-input"
            />
            <button onClick={handleSend} className="send-btn" disabled={loading}>
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ChatWindow
