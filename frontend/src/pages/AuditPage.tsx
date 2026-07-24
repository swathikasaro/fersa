import { useState, useEffect } from 'react';
import { Card, Table, Tag, Typography, Button, Space } from 'antd';
import { ReloadOutlined, HistoryOutlined } from '@ant-design/icons';
import { chatApi } from '../api/client';

const { Title, Text } = Typography;

export default function AuditPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLogs();
  }, []);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const data = await chatApi.getAuditLogs();
      setLogs(data.logs || []);
    } catch (error) {
      console.error("Failed to fetch logs", error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    {
      title: 'Timestamp',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (text: string) => <Text style={{ color: '#8c8c8c' }}>{text ? new Date(text).toLocaleString() : '—'}</Text>,
    },
    {
      title: 'Action',
      dataIndex: 'action',
      key: 'action',
      render: (action: string) => (
        <Tag color={action === 'COMPENSATE' ? 'warning' : action === 'RELEASE' ? 'processing' : 'success'}>
          {action}
        </Tag>
      ),
    },
    {
      title: 'Entity Details',
      key: 'entity',
      render: (record: any) => (
        <span>
          <Text strong>{record.source_customer || '—'}</Text>
          {record.target_customer && (
              <>
                <Text type="secondary" style={{ margin: '0 8px' }}>→</Text>
                <Text strong>{record.target_customer}</Text>
              </>
          )}
        </span>
      ),
    },
    {
      title: 'Line ID',
      dataIndex: 'line_id',
      key: 'line_id',
      render: (text: string) => <Text style={{ fontFamily: 'monospace', fontSize: 12 }}>{text || '—'}</Text>,
    },
    {
      title: 'Product',
      dataIndex: 'product_id',
      key: 'product_id',
      render: (text: string) => <Text type="secondary">{text || '—'}</Text>,
    },
    {
        title: 'Qty',
        dataIndex: 'quantity',
        key: 'quantity',
        align: 'center',
        render: (q: number) => <Text strong>{q ?? '—'}</Text>
    },
    {
        title: 'Status',
        dataIndex: 'status',
        key: 'status',
        render: (status: string) => (
            <Tag color={status === 'SUCCESS' ? 'green' : 'red'} bordered={false} style={{ fontWeight: 600 }}>
                {status}
            </Tag>
        )
    },
    {
      title: 'User',
      dataIndex: 'user_id',
      key: 'user_id',
    },
  ];

  return (
    <Card 
        style={{ borderRadius: 12, border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,0.05)' }}
        title={
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <HistoryOutlined style={{ color: '#185FA5' }} />
                <span>ERP Audit Logs</span>
            </div>
        }
        extra={
            <Button 
                icon={<ReloadOutlined />} 
                onClick={fetchLogs} 
                loading={loading}
                type="text"
            >
                Refresh
            </Button>
        }
    >
      <div style={{ marginBottom: 16 }}>
        <Text type="secondary">Track all stock reservation changes and saga compensations initiated by AI agents.</Text>
      </div>

      <Table 
        columns={columns} 
        dataSource={logs} 
        loading={loading}
        rowKey="id"
        size="middle"
        pagination={{ pageSize: 15 }}
      />
    </Card>
  );
}
