import { Layout, Badge } from 'antd';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useState } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import ReservationPage from './pages/ReservationPage';
import OrderPage from './pages/OrderPage';
import AuditPage from './pages/AuditPage';
import Login from './components/Login';
import { ShieldOutlined } from '@ant-design/icons';
import './App.css';

const { Sider, Content } = Layout;

function App() {
  const [token, setToken] = useState<string | null>(localStorage.getItem('fersa_token'));

  const handleLogin = (newToken: string) => {
    localStorage.setItem('fersa_token', newToken);
    setToken(newToken);
  };

  if (!token) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <Router>
      <Layout style={{ minHeight: '100vh', background: '#f0f2f5' }}>
        {/* Sidebar */}
        <Sider width={240} theme="dark" className="main-sider" style={{ borderRight: '1px solid rgba(255,255,255,0.1)' }}>
          <div style={{
            height: 90,
            padding: '24px 20px',
            display: 'flex',
            alignItems: 'center',
            gap: 12
          }}>
            <div style={{
              width: 36,
              height: 36,
              borderRadius: 8,
              background: 'linear-gradient(135deg, #185FA5 0%, #0C447C 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(0,0,0,0.2)'
            }}>
              <ShieldOutlined style={{ color: '#fff', fontSize: 20 }} />
            </div>
            <div>
              <div style={{ 
                fontSize: 16, 
                color: '#fff',
                fontWeight: 700,
                letterSpacing: '0.05em'
              }}>
                FERSA AI
              </div>
              <Badge status="processing" text={<span style={{ color: '#1D9E75', fontSize: 10, fontWeight: 600 }}>v1.0 DRAFT</span>} />
            </div>
          </div>
          
          <div style={{ padding: '4px 16px 12px', fontSize: 11, color: 'rgba(255,255,255,0.4)', fontWeight: 600, letterSpacing: '0.05em' }}>
            AI AGENTS
          </div>
          <Sidebar />
          
          <div style={{ position: 'absolute', bottom: 20, left: 24, fontSize: 11, color: 'rgba(255,255,255,0.25)' }}>
             Enterprise Deployment v1.4
          </div>
        </Sider>

        <Layout>
          <Header />
          <Content style={{ 
              margin: '24px', 
              padding: 0, 
              minHeight: 280, 
              display: 'flex', 
              flexDirection: 'column' 
          }}>
            <Routes>
              <Route path="/" element={<Navigate to="/reservations" replace />} />
              <Route path="/reservations" element={<ReservationPage />} />
              <Route path="/orders" element={<OrderPage />} />
              <Route path="/audit" element={<AuditPage />} />
              <Route path="*" element={<Navigate to="/reservations" replace />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </Router>
  );
}

export default App;
