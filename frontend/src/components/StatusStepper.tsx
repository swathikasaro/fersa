import React from 'react'
import './StatusStepper.css'

interface StatusStepperProps {
  currentStep: 'idle' | 'analyzing' | 'confirming' | 'executing' | 'completed'
}

const StatusStepper: React.FC<StatusStepperProps> = ({ currentStep }) => {
  const steps = [
    { key: 'idle', label: 'Input received' },
    { key: 'analyzing', label: 'Entities identified' },
    { key: 'confirming', label: 'Confirmed' },
    { key: 'executing', label: 'Executed' },
    { key: 'completed', label: 'Report ready' }
  ]

  const getStatusClass = (stepKey: string) => {
    const stepOrder = ['idle', 'analyzing', 'confirming', 'executing', 'completed']
    const currentIndex = stepOrder.indexOf(currentStep)
    const stepIndex = stepOrder.indexOf(stepKey)
    
    if (stepIndex < currentIndex) return 'completed'
    if (stepIndex === currentIndex) return 'active'
    return 'pending'
  }

  return (
    <div className="status-stepper">
      {steps.map((step) => (
        <div key={step.key} className={`stepper-item ${getStatusClass(step.key)}`}>
          <div className="stepper-dot"></div>
          <span>{step.label}</span>
        </div>
      ))}
    </div>
  )
}

export default StatusStepper
