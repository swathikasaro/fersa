import React from 'react'
import { Package } from 'lucide-react'
import './ConfirmationScreen.css'

interface Line {
  line_id?: string
  product_id: string
  product_name?: string
  order_number?: string
  quantity: number
  date?: string
}

interface PreviewPayload {
  action: string
  entity?: { id: string; name: string }
  items?: Line[]
  moving_lines?: Line[]
}

interface Props {
  payload: PreviewPayload
}

const ListingScreen: React.FC<Props> = ({ payload }) => {
  const lines = payload.moving_lines || payload.items || []

  return (
    <div className="confirmation-screen">
      <div className="status-pill-container">
        <span className="status-pill" style={{ background: 'rgba(52, 211, 153, 0.1)', color: '#34d399' }}>
           ERP Data View — Read Only
        </span>
      </div>

      <div className="inner-white-box">
        <div className="planned-actions-label">RESERVATION LINES</div>
        
        <div className="action-description">
          Active reservations for <strong>{payload.entity?.name} ({payload.entity?.id})</strong>
        </div>

        <div className="table-container">
          <table className="lines-table">
            <thead>
              <tr>
                <th>RES ID</th>
                <th>PRODUCT</th>
                <th>QTY</th>
                <th>DATE</th>
                <th>ORDER</th>
              </tr>
            </thead>
            <tbody>
              {lines.map((line, idx) => (
                <tr key={line.line_id || idx}>
                  <td>{line.line_id}</td>
                  <td>{line.product_name || line.product_id}</td>
                  <td>{line.quantity} u</td>
                  <td style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{line.date || 'N/A'}</td>
                  <td>
                    <span className="action-link">
                      {line.order_number || 'N/A'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="total-summary">
          Total: <strong>{lines.reduce((acc, curr) => acc + curr.quantity, 0)} units across {lines.length} lines</strong>
        </div>
      </div>
    </div>
  )
}

export default ListingScreen
