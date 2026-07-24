import React, { useState, useEffect } from 'react'
import { AlertTriangle, Check, ArrowRight, XCircle, DollarSign } from 'lucide-react'
import './ConfirmationScreen.css'

interface Line {
  line_id?: string
  product_id: string
  product_name?: string
  order_number?: string
  quantity: number
  price?: number
}

interface PreviewPayload {
  token: string
  action: string
  order_type?: 'sales_order' | 'purchase_order'
  entity?: { id: string; name: string }
  items?: Line[]
  from_customer?: { id: string; name: string }
  to_customer?: { id: string; name: string }
  moving_lines?: Line[]
  untouched_count?: number
  delivery_date?: string
  pricing_condition?: string
}

interface Props {
  payload: PreviewPayload
  onConfirm: (token: string, payload: any) => void
  onCancel: () => void
  disabled?: boolean
}

const ConfirmationScreen: React.FC<Props> = ({ payload, onConfirm, onCancel, disabled }) => {
  const isOrder = payload.action === 'create_order'
  
  const [items, setItems] = useState<Line[]>(payload.items || [])
  const [movingLines, setMovingLines] = useState<Line[]>(payload.moving_lines || [])
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set())
  const [step, setStep] = useState<'edit' | 'review'>('edit')

  useEffect(() => {
    if (payload.items) {
        setItems(payload.items)
        const ids = new Set(payload.items.map((_, idx) => `item-${idx}`))
        setSelectedIds(ids)
    }
    if (payload.moving_lines) {
      setMovingLines(payload.moving_lines)
      const ids = new Set(payload.moving_lines.map(l => l.line_id || ""))
      setSelectedIds(ids)
    }
  }, [payload])

  const handleFieldChange = (idx: number, field: keyof Line, val: string) => {
    if (isOrder) {
      const newItems = [...items]
      const num = field === 'quantity' ? parseInt(val) || 0 : parseFloat(val) || 0
      newItems[idx] = { ...newItems[idx], [field]: num }
      setItems(newItems)
    } else {
        const newLines = [...movingLines]
        newLines[idx] = { ...newLines[idx], [field]: parseInt(val) || 0 }
        setMovingLines(newLines)
    }
  }

  const toggleSelection = (id: string) => {
    const newSelected = new Set(selectedIds)
    if (newSelected.has(id)) newSelected.delete(id)
    else newSelected.add(id)
    setSelectedIds(newSelected)
  }

  const activeLines = movingLines.filter(l => selectedIds.has(l.line_id || ""))
  const activeItems = items.filter((_, idx) => selectedIds.has(`item-${idx}`))
  
  const totalQty = isOrder 
    ? activeItems.reduce((s, i) => s + i.quantity, 0)
    : activeLines.reduce((s, i) => s + i.quantity, 0)

  const totalPrice = isOrder
    ? activeItems.reduce((s, i) => s + (i.quantity * (i.price || 0)), 0)
    : 0

  const handleProceedToReview = () => {
    if (selectedIds.size === 0) return
    setStep('review')
  }

  const handleFinalConfirm = () => {
    let finalPayload = { ...payload }
    if (isOrder) finalPayload.items = activeItems
    else finalPayload.moving_lines = activeLines
    onConfirm(payload.token, finalPayload)
  }

  if (step === 'review') {
    return (
      <div className="confirmation-screen review-mode">
        <div className="status-pill-container">
          <span className="status-pill" style={{ background: '#fef3c7', color: '#92400e' }}>
            Final Review Required
          </span>
        </div>

        <div className="inner-white-box">
          <div className="review-question">
             I have prepared <strong>{selectedIds.size} items</strong> ({totalQty} units).
             <br />
             {isOrder ? (
                 <>Can I proceed to create the <strong>{payload.order_type?.replace('_', ' ')}</strong> for <strong>{payload.entity?.name} ({payload.entity?.id})</strong>? 
                   <br/>Total Value: <strong>${totalPrice.toFixed(2)}</strong>
                 </>
             ) : (
                 <>Can I proceed with the reallocation from <strong>{payload.from_customer?.name}</strong> to <strong>{payload.to_customer?.name}</strong>?</>
             )}
          </div>

          <div className="review-actions">
            <button className="action-btn confirm large" onClick={handleFinalConfirm} disabled={disabled}>
               <Check size={18} /> {isOrder ? 'Yes, Create Order' : 'Yes, Proceed Reallocation'}
            </button>
            <button className="action-btn cancel large" onClick={onCancel} disabled={disabled}>
               <XCircle size={18} /> No, Reject Request
            </button>
          </div>
          
          <button className="back-link" onClick={() => setStep('edit')}>
             ← Back to Edit Selections
          </button>
        </div>
      </div>
    )
  }

  const displayLines = isOrder ? items : movingLines
  
  return (
    <div className="confirmation-screen">
      <div className="status-pill-container">
        <span className="status-pill">Confirmation required — Manual Edit Enabled</span>
      </div>

      <div className="inner-white-box">
        <div className="planned-actions-label">PLANNED ACTIONS</div>
        
        <div className="action-description">
          {isOrder ? (
              <>Create <strong>{payload.order_type?.replace('_', ' ')}</strong> for <strong>{payload.entity?.name} ({payload.entity?.id})</strong></>
          ) : (
              <>
                Release from <strong>{payload.from_customer?.name} ({payload.from_customer?.id})</strong>
                {payload.to_customer && (
                    <> → Reassign to <strong>{payload.to_customer.name} ({payload.to_customer.id})</strong></>
                )}
              </>
          )}
          {isOrder && (
              <div style={{ marginTop: 8, fontSize: 12, color: '#666' }}>
                Delivery: {payload.delivery_date}
              </div>
          )}
        </div>

        <div className="table-container">
          <table className="lines-table">
            <thead>
              <tr>
                <th style={{ width: '40px' }}>SEL</th>
                <th>{isOrder ? 'CODE' : 'ORDER'}</th>
                <th>PRODUCT</th>
                <th>QTY</th>
                {isOrder && <th>PRICE</th>}
                <th>ACTION</th>
              </tr>
            </thead>
            <tbody>
              {displayLines.map((line, idx) => {
                const id = isOrder ? `item-${idx}` : (line.line_id || "")
                const isSelected = selectedIds.has(id)
                return (
                  <tr key={id} className={!isSelected ? 'dimmed' : ''}>
                    <td>
                      <input type="checkbox" checked={isSelected} onChange={() => toggleSelection(id)} />
                    </td>
                    <td><code style={{fontSize: '11px', color: '#1f649f'}}>{isOrder ? line.product_id : (line.order_number || line.line_id)}</code></td>
                    <td>{line.product_name}</td>
                    <td>
                      <input 
                        type="number" 
                        className="qty-input"
                        value={line.quantity} 
                        onChange={(e) => handleFieldChange(idx, 'quantity', e.target.value)}
                        disabled={!isSelected}
                      />
                    </td>
                    {isOrder && (
                        <td style={{ verticalAlign: 'middle' }}>
                          <span style={{ color: '#4b5563', fontWeight: 600 }}>
                            ${((line.price || 0) * line.quantity).toFixed(2)}
                          </span>
                          <div style={{fontSize: '10px', color: '#9ca3af'}}>
                            (${line.price?.toFixed(2)} ea)
                          </div>
                        </td>
                    )}
                    <td>
                      <span className="action-link" onClick={() => toggleSelection(id)} style={{ cursor: 'pointer' }}>
                        {isSelected ? (isOrder ? 'Add' : (payload.action === 'reassign' ? 'Release→Assign' : 'Release')) : 'Skip'}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        <div className="total-summary">
          {isOrder ? (
              <span>Total Value: <strong>${totalPrice.toFixed(2)}</strong> ({totalQty} units)</span>
          ) : (
              <span>Total: <strong>{totalQty} units across {selectedIds.size} lines</strong></span>
          )}
        </div>
      </div>

      <div className="actions-row">
        <button className="action-btn confirm" onClick={handleProceedToReview} disabled={disabled || selectedIds.size === 0}>
           Review & Proceed <ArrowRight size={16} />
        </button>
        <button className="action-btn cancel" onClick={onCancel} disabled={disabled}>
           No, Reject Request
        </button>
      </div>
    </div>
  )
}

export default ConfirmationScreen
