import React, { useState, useEffect } from 'react';
import { DatePicker, Card, Row, Col, Statistic, Spin } from 'antd';
import { FileText, PackageCheck, Repeat, TrendingUp, AlertCircle } from 'lucide-react';
import { SalesPurchaseVolumeChart, OrderDeliveryStatusChart } from '../components/DashboardCharts';
import { chatApi } from '../api/client';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;

const ExecutiveDashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs, dayjs.Dayjs]>([dayjs().subtract(7, 'days'), dayjs()]);
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => {
    fetchMetrics();
  }, [dateRange]);

  const fetchMetrics = async () => {
    setLoading(true);
    try {
      const data = await chatApi.getDashboardMetrics(
        dateRange[0].format('YYYY-MM-DD'),
        dateRange[1].format('YYYY-MM-DD')
      );
      setMetrics(data);
    } catch (error) {
      console.error("Failed to fetch dashboard metrics:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleDateChange = (dates: any) => {
    if (dates) {
      setDateRange(dates as [dayjs.Dayjs, dayjs.Dayjs]);
    }
  };

  if (!metrics && !loading) {
    return <div style={{ padding: 24, color: 'var(--text-primary)' }}>Error loading dashboard data.</div>;
  }

  return (
    <div style={{ padding: '24px', height: '100%', overflowY: 'auto', backgroundColor: 'var(--bg-primary)', color: 'var(--text-primary)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 600 }}>Executive Summary</h1>
        <RangePicker 
          value={dateRange} 
          onChange={handleDateChange} 
          style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)' }}
        />
      </div>

      <Spin spinning={loading}>
        {/* KPI Cards */}
        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col xs={24} sm={12} md={6}>
            <Card style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}>
              <Statistic 
                title={<span style={{ color: 'var(--text-muted)' }}>Invoices Handled</span>}
                value={metrics?.total_invoices || 0}
                prefix={<FileText size={20} color="var(--primary)" style={{ marginRight: 8 }}/>}
                valueStyle={{ color: 'var(--text-primary)', fontWeight: 600 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}>
              <Statistic 
                title={<span style={{ color: 'var(--text-muted)' }}>Reservations Handled</span>}
                value={metrics?.total_reservations || 0}
                prefix={<PackageCheck size={20} color="#10b981" style={{ marginRight: 8 }}/>}
                valueStyle={{ color: 'var(--text-primary)', fontWeight: 600 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}>
              <Statistic 
                title={<span style={{ color: 'var(--text-muted)' }}>Reallocations</span>}
                value={metrics?.total_reallocations || 0}
                prefix={<Repeat size={20} color="#f59e0b" style={{ marginRight: 8 }}/>}
                valueStyle={{ color: 'var(--text-primary)', fontWeight: 600 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}>
              <Statistic 
                title={<span style={{ color: 'var(--text-muted)' }}>Total AI Interactions</span>}
                value={metrics?.interaction_rate || 0}
                prefix={<TrendingUp size={20} color="#8b5cf6" style={{ marginRight: 8 }}/>}
                valueStyle={{ color: 'var(--text-primary)', fontWeight: 600 }}
              />
            </Card>
          </Col>
        </Row>

        {/* Charts */}
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={16}>
            <Card 
              title={<span style={{ color: 'var(--text-primary)' }}>Sales vs Purchase Volume</span>} 
              style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}
            >
              <SalesPurchaseVolumeChart data={metrics?.volume_data || []} />
            </Card>
          </Col>
          <Col xs={24} lg={8}>
            <Card 
              title={<span style={{ color: 'var(--text-primary)' }}>Order Delivery Status</span>} 
              style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}
            >
              <OrderDeliveryStatusChart data={metrics?.delivery_data || []} />
            </Card>
          </Col>
        </Row>

        {/* Data Tables Section (Scroll Down) */}
        <Row gutter={[16, 16]} style={{ marginTop: 24, paddingBottom: 24 }}>
          <Col xs={24} lg={12}>
            <Card 
              title={<span style={{ color: 'var(--text-primary)' }}>Pending Approvals</span>}
              style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}
              styles={{ body: { padding: 0 } }}
            >
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', color: 'var(--text-muted)' }}>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>ID</th>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>Type</th>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metrics?.pending_approvals?.map((item: any, i: number) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                        <td style={{ padding: '12px 16px', color: 'var(--primary)', fontWeight: 500 }}>{item.id}</td>
                        <td style={{ padding: '12px 16px', color: 'var(--text-primary)' }}>{item.type}</td>
                        <td style={{ padding: '12px 16px' }}>
                          <span style={{ 
                            padding: '4px 8px', 
                            borderRadius: '4px', 
                            fontSize: '0.75rem',
                            backgroundColor: 'rgba(245, 158, 11, 0.1)',
                            color: '#f59e0b'
                          }}>
                            {item.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </Col>

          <Col xs={24} lg={12}>
            <Card 
              title={<span style={{ color: 'var(--text-primary)' }}>Recent Audit Activity</span>}
              style={{ backgroundColor: 'var(--bg-secondary)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 12 }}
              styles={{ body: { padding: 0 } }}
            >
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', color: 'var(--text-muted)' }}>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>User</th>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>Action</th>
                      <th style={{ padding: '12px 16px', fontWeight: 500 }}>Outcome</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metrics?.recent_activity?.map((item: any, i: number) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                        <td style={{ padding: '12px 16px', color: 'var(--text-primary)' }}>{item.user}</td>
                        <td style={{ padding: '12px 16px', color: 'var(--text-primary)' }}>{item.action}</td>
                        <td style={{ padding: '12px 16px' }}>
                          <span style={{ 
                            padding: '4px 8px', 
                            borderRadius: '4px', 
                            fontSize: '0.75rem',
                            backgroundColor: item.outcome === 'Success' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                            color: item.outcome === 'Success' ? '#10b981' : '#ef4444'
                          }}>
                            {item.outcome}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  );
};

export default ExecutiveDashboard;
