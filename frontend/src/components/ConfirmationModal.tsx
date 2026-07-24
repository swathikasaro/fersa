import { Modal, Table, Tag, Alert } from 'antd';

interface ConfirmationModalProps {
  open: boolean;
  data: any;
  onConfirm: () => void;
  onCancel: () => void;
}

export default function ConfirmationModal({
  open,
  data,
  onConfirm,
  onCancel
}: ConfirmationModalProps) {
  if (!data) return null;

  const columns = [
    {
      title: 'Order',
      dataIndex: 'order_ref',
      key: 'order_ref',
      width: 120,
    },
    {
      title: 'Product',
      dataIndex: 'product_name',
      key: 'product_name',
    },
    {
      title: 'Qty',
      dataIndex: 'quantity',
      key: 'quantity',
      width: 80,
    },
    {
      title: 'Line ID',
      dataIndex: 'line_id',
      key: 'line_id',
      width: 100,
      render: (text: string) => <span style={{ fontFamily: 'monospace', fontSize: 11 }}>{text}</span>
    }
  ];

  return (
    <Modal
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span>Confirmation Required</span>
            <Tag color="processing">No ERP writes yet</Tag>
        </div>
      }
      open={open}
      onOk={onConfirm}
      onCancel={onCancel}
      okText="Confirm & Execute"
      cancelText="Cancel"
      width={700}
      okButtonProps={{ danger: true, style: { background: '#185FA5', borderColor: '#185FA5' } }}
    >
      <Alert
        message="Please review the following operations before they are committed to the ERP."
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
      />

      <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 8, marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <div>
                <div style={{ fontSize: 10, color: '#8c8c8c', textTransform: 'uppercase' }}>Source Customer</div>
                <div style={{ fontWeight: 600 }}>{data.from_customer?.name || '—'}</div>
            </div>
            {data.to_customer && (
                <div>
                    <div style={{ fontSize: 10, color: '#8c8c8c', textTransform: 'uppercase' }}>Target Customer</div>
                    <div style={{ fontWeight: 600 }}>{data.to_customer?.name || '—'}</div>
                </div>
            )}
            <div>
                <div style={{ fontSize: 10, color: '#8c8c8c', textTransform: 'uppercase' }}>Action</div>
                <Tag color="blue">{data.action?.toUpperCase()}</Tag>
            </div>
        </div>
      </div>

      <Table
        dataSource={data.moving_lines || []}
        columns={columns}
        pagination={false}
        size="small"
        rowKey="line_id"
      />

      <div style={{ marginTop: 16, textAlign: 'right', color: '#8c8c8c', fontSize: 12 }}>
        Total Processing: <strong>{data.moving_lines?.length || 0} lines</strong>
      </div>
    </Modal>
  );
}
