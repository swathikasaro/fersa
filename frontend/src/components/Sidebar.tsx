import { Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import { DashboardOutlined, ShoppingCartOutlined, HistoryOutlined, SettingOutlined } from '@ant-design/icons';

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();

  const currentPath = location.pathname === '/' ? '/reservations' : location.pathname;

  return (
    <Menu
      theme="dark"
      mode="inline"
      selectedKeys={[currentPath]}
      style={{ borderRight: 0 }}
      items={[
        {
          key: '/reservations',
          icon: <DashboardOutlined />,
          label: 'Stock Reservations',
          onClick: () => navigate('/reservations'),
          style: { 
            padding: '9px 14px',
            fontSize: 13,
            height: 'auto'
          }
        },
        {
          key: '/orders',
          icon: <ShoppingCartOutlined />,
          label: 'Order Creation',
          onClick: () => navigate('/orders'),
          style: { 
            padding: '9px 14px',
            fontSize: 13,
            height: 'auto'
          }
        },
        {
          key: '/audit',
          icon: <HistoryOutlined />,
          label: 'Audit Log',
          onClick: () => navigate('/audit'),
          style: { 
            padding: '9px 14px',
            fontSize: 13,
            height: 'auto'
          }
        },
        {
          key: '/settings',
          icon: <SettingOutlined />,
          label: 'Settings',
          disabled: true,
          style: { 
            padding: '9px 14px',
            fontSize: 12,
            height: 'auto',
            color: 'rgba(255,255,255,0.3)'
          }
        }
      ]}
    />
  );
}
