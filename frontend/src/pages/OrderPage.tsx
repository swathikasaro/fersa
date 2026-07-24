import { Card, Empty, Button } from 'antd';
import { ShoppingCartOutlined } from '@ant-design/icons';

export default function OrderPage() {
  return (
    <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Card style={{ width: 400, textAlign: 'center', borderRadius: 12 }}>
            <Empty
                image={<ShoppingCartOutlined style={{ fontSize: 64, color: '#f0f0f0' }} />}
                description={
                    <span>
                        <div style={{ fontSize: 18, fontWeight: 600, color: '#262626', marginBottom: 8 }}>Order Creation Agent</div>
                        <div style={{ color: '#8c8c8c' }}>The Order Creation pipeline (Agent 2) is currently under maintenance or being migrated to the new Ant Design theme.</div>
                    </span>
                }
            >
                <Button type="primary" style={{ background: '#185FA5', borderColor: '#185FA5' }}>Check Integration Status</Button>
            </Empty>
        </Card>
    </div>
  );
}
