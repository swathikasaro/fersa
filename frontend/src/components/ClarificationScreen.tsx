import React from 'react'

interface ClarificationScreenProps {
  payload: {
    action: string
    options: string[]
  }
  onSelect: (option: string) => void
}

const ClarificationScreen: React.FC<ClarificationScreenProps> = ({ payload, onSelect }) => {
  return (
    <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
      {payload.options.map((opt, idx) => (
        <button 
          key={idx}
          onClick={() => onSelect(opt)}
          style={{
            background: 'transparent',
            border: '1px solid var(--border)',
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontSize: '0.8125rem',
            fontWeight: 500,
            color: 'var(--text-main)',
            cursor: 'pointer',
            transition: 'all 0.2s ease'
          }}
          onMouseOver={(e) => {
            e.currentTarget.style.borderColor = 'var(--primary)';
            e.currentTarget.style.color = 'var(--primary)';
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.borderColor = 'var(--border)';
            e.currentTarget.style.color = 'var(--text-main)';
          }}
        >
          {opt}
        </button>
      ))}
    </div>
  )
}

export default ClarificationScreen
