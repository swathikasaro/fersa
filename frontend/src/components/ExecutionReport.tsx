import { Table, Tag, Typography } from 'antd';

const { Text } = Typography;

interface ExecutionReportProps {
  result: any;
  payload?: any;
}

export default function ExecutionReport({ result, payload }: ExecutionReportProps) {
  if (!result) return null;

  const columns = [
    {
      title: 'Order',
      dataIndex: 'order_ref',
      key: 'order_ref',
      width: 100,
    },
    {
      title: 'Product',
      dataIndex: 'product',
      key: 'product',
    },
    {
      title: 'Qty',
      dataIndex: 'quantity',
      key: 'quantity',
      width: 60,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => (
        <Tag color={status === 'SUCCESS' ? 'success' : 'error'} style={{ borderRadius: 4, fontWeight: 600 }}>
          {status === 'SUCCESS' ? '✓ DONE' : '✗ FAILED'}
        </Tag>
      )
    }
  ];

  // Map the backend result structure to table data
  // We now prioritize 'line_results' from the tool return
  const displayData = result.line_results || [
    { 
      order_ref: 'ALL LINES', 
      product: 'Selected Items',
      quantity: '-',
      status: result.status === 'completed' ? 'SUCCESS' : 'FAILED' 
    }
  ];

  return (
    <div className="execution-report-container" style={{
      background: '#fff',
      border: '0.5px solid #d9d9d9',
      borderRadius: 8,
      padding: 16,
      marginTop: 12,
      boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
    }}>
      <div style={{
        fontSize: 10,
        textTransform: 'uppercase',
        color: '#8c8c8c',
        marginBottom: 12,
        fontWeight: 600,
        letterSpacing: '0.05em',
        display: 'flex',
        justifyContent: 'space-between'
      }}>
        <span>Execution Summary</span>
        {payload?.action && (
            <span style={{ color: 'var(--primary)' }}>{payload.action.toUpperCase()}</span>
        )}
      </div>

      <Table
        dataSource={displayData}
        columns={columns}
        pagination={false}
        size="small"
        rowKey={(record, index) => `${record.order_ref}-${index}`}
        expandable={{
          expandedRowRender: (record) => (
            record.status === 'FAILED' && (
              <div style={{
                fontSize: 12,
                padding: '8px 12px',
                background: '#fff1f0',
                borderRadius: 4,
                border: '1px solid #ffa39e'
              }}>
                <Text type="danger" strong>Error: </Text>
                <Text type="secondary">{record.message || 'Unknown ERP Error'}</Text>
              </div>
            )
          ),
          rowExpandable: (record) => record.status === 'FAILED',
        }}
      />
      
      <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
         <div style={{ fontSize: 11, color: '#8c8c8c' }}>
            Logged: Swathi S. • {new Date().toLocaleDateString()}
         </div>
         {result.message && (
             <div style={{
                fontSize: 11,
                padding: '2px 8px',
                background: '#e6f7ff',
                color: '#1890ff',
                borderRadius: 10,
                border: '1px solid #91d5ff'
             }}>
                {result.message}
             </div>
         )}
      </div>
    </div>
  );
}
