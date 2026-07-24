import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider } from 'antd'
import App from './App.tsx'
import './index.css'

const theme = {
  token: {
    colorPrimary: '#185FA5',
    colorSuccess: '#0F6E56',
    colorError: '#993C1D',
    borderRadius: 8,
    fontFamily: 'Inter, system-ui, -apple-system, sans-serif'
  },
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider theme={theme}>
      <App />
    </ConfigProvider>
  </React.StrictMode>,
)
