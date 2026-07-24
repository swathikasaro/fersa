import { Layout, Space, Avatar, Button } from 'antd';
import { UserOutlined, LogOutOutlined } from '@ant-design/icons';
import { useLocation } from 'react-router-dom';

const { Header: AntHeader } = Layout;

export default function Header() {
  const location = useLocation();
  const path = location.pathname;
  
  const getHeaderInfo = () => {
    if (path.includes('orders')) return { 
        title: 'Order Creation Agent', 
        desc: 'Create and manage Sales Orders and Purchase Orders',
        icon: '🛒'
    };
    if (path.includes('audit')) return { 
        title: 'Audit Logs', 
        desc: 'Review ERP transaction history and audit trails',
        icon: '📋'
    };
    return { 
        title: 'Stock Reservation Agent', 
        desc: 'Release & reassign physical stock reservations',
        icon: '📦'
    };
  };

  const info = getHeaderInfo();

  const handleLogout = () => {
    localStorage.removeItem('fersa_token');
    window.location.reload();
  };

  return (
    <AntHeader style={{
      background: '#fff',
      padding: '0 24px',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      borderBottom: '0.5px solid #f0f0f0',
      height: 'auto',
      lineHeight: 'initial',
      paddingTop: 12,
      paddingBottom: 12
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{
          width: 40,
          height: 40,
          borderRadius: 8,
          background: '#E1F5EE',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 20
        }}>
          {info.icon}
        </div>
        <div>
          <div style={{ fontSize: 16, fontWeight: 600, color: '#1f1f1f' }}>
            {info.title}
          </div>
          <div style={{ fontSize: 12, color: '#8c8c8c' }}>
            {info.desc}
          </div>
        </div>
        <div style={{
          width: 8,
          height: 8,
          borderRadius: '50%',
          background: '#1D9E75',
          marginLeft: 8,
          boxShadow: '0 0 8px rgba(29, 158, 117, 0.4)'
        }} />
      </div>

      <Space size="middle">
        <div style={{ textAlign: 'right', display: 'flex', alignItems: 'center', gap: 12 }}>
          <div>
            <div style={{ fontSize: 14, fontWeight: 500, color: '#1f1f1f' }}>Swathi S.</div>
            <div style={{ fontSize: 11, color: '#8c8c8c' }}>Back Office Agent</div>
          </div>
          <Avatar 
            size="large" 
            icon={<UserOutlined />} 
            style={{ backgroundColor: '#B5D4F4', color: '#0C447C' }} 
          />
        </div>
        <Button 
            type="text" 
            icon={<LogOutOutlined />} 
            onClick={handleLogout}
            style={{ color: '#8c8c8c' }}
        />
      </Space>
    </AntHeader>
  );
}
