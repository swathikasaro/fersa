import React, { useState, useEffect } from 'react'
import { chatApi } from '../api/client'
import { motion } from 'framer-motion'
import { ListFilter, Search, Clock } from 'lucide-react'

interface AuditLog {
  id: number
  created_at: string
  action: string
  status: string
  source_customer: string
  target_customer: string
  line_id: string
  product_id: string
  product_name: string
  user_id: string
  order_ref: string
  customer_vendor_id: string
}

const AuditLogs: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchLogs()
  }, [])

  const fetchLogs = async () => {
    try {
      const data = await chatApi.getAuditLogs()
      setLogs(data.logs)
    } catch (error) {
      console.error("Failed to fetch logs", error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="glass h-full flex flex-col p-6 overflow-hidden">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-xl font-bold text-white">ERP Audit Logs</h2>
          <p className="text-sm text-slate-400">Track stock reservation changes, saga compensations, and order creation</p>
        </div>
        <div className="flex gap-2">
          <button onClick={fetchLogs} className="nav-item" style={{ padding: '0.5rem 1rem' }}>
            <Clock size={16} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto">
        <table className="lines-table" style={{ fontSize: '0.875rem' }}>
          <thead>
            <tr style={{ background: 'rgba(255,255,255,0.02)' }}>
              <th>Timestamp</th>
              <th>Action</th>
              <th>Customer</th>
              <th>Product</th>
              <th>Status</th>
              <th>Line</th>
              <th>User</th>
            </tr>
          </thead>
          <tbody>
            {logs.length > 0 ? logs.map(log => (
              <tr key={log.id}>
                <td style={{ color: 'var(--text-muted)' }}>{log.created_at ? new Date(log.created_at).toLocaleString() : '—'}</td>
                <td style={{ fontWeight: 'bold' }}>
                   <span style={{
                     color: log.action === 'COMPENSATE' ? 'var(--warning)' :
                            log.action === 'RELEASE' ? 'var(--primary)' :
                            log.action === 'SALES_ORDER' ? 'var(--success)' :
                            log.action === 'PURCHASE_ORDER' ? 'var(--warning)' :
                            'var(--success)'
                   }}>
                     {log.action}
                   </span>
                </td>
                <td>
                  {log.customer_vendor_id
                    ? log.customer_vendor_id
                    : (log.source_customer || '—') + (log.target_customer ? ` → ${log.target_customer}` : '')}
                </td>
                <td>{log.action === 'SALES_ORDER' || log.action === 'PURCHASE_ORDER' ? (log.order_ref || '—') : (log.product_name || log.product_id || '—')}</td>
                <td>
                  <span className={`status-badge ${log.status === 'SUCCESS' ? 'moving' : ''}`} style={{ background: log.status === 'SUCCESS' ? '' : 'rgba(239, 68, 68, 0.1)', color: log.status === 'SUCCESS' ? '' : 'var(--error)' }}>
                    {log.status}
                  </span>
                </td>
                <td style={{ fontFamily: 'monospace', fontSize: '0.75rem' }}>{log.action === 'SALES_ORDER' || log.action === 'PURCHASE_ORDER' ? (log.order_ref || '—') : (log.line_id || '—')}</td>
                <td>{log.user_id}</td>
              </tr>
            )) : (
              <tr>
                <td colSpan={7} style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>
                  No audit logs found. Perform some operations in the assistant first.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default AuditLogs
