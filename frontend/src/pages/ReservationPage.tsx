import { useState, useRef, useEffect } from 'react';
import { Card, Input, Button, Avatar, Space, Typography, Badge, Spin } from 'antd';
import { SendOutlined, RobotOutlined, UserOutlined, LoadingOutlined } from '@ant-design/icons';
import ConfirmationModal from '../components/ConfirmationModal';
import ExecutionReport from '../components/ExecutionReport';
import { chatApi } from '../api/client';
import { motion, AnimatePresence } from 'framer-motion';

const { TextArea } = Input;
const { Text } = Typography;

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  state?: string;
  preview_payload?: any;
  executionResult?: any;
}

export default function ReservationPage() {
  const [messages, setMessages] = useState<Message[]>([
      {
          role: 'assistant',
          content: 'Hello! I am your Stock Reservation Agent. I can help you release and reassign stock. Which customer or product would you like to manage?',
          timestamp: new Date().toLocaleTimeString(),
          state: 'idle'
      }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [confirmationData, setConfirmationData] = useState<any>(null);
  const [activeMessageIndex, setActiveMessageIndex] = useState<number | null>(null);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSend = async (overrideInput?: string) => {
    const textToSend = overrideInput || input;
    if (!textToSend.trim() || loading) return;

    const userMsg: Message = {
      role: 'user',
      content: textToSend,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMsg]);
    if (!overrideInput) setInput('');
    setLoading(true);

    try {
      const data = await chatApi.sendMessage(textToSend, sessionId, 'admin');

      if (data.session_id) setSessionId(data.session_id);

      const botMsg: Message = {
        role: 'assistant',
        content: data.reply,
        timestamp: new Date().toLocaleTimeString(),
        state: data.state,
        preview_payload: data.preview_payload
      };

      setMessages(prev => {
          const newMsgs = [...prev, botMsg];
          if (data.state === 'awaiting_confirmation' && data.preview_payload) {
              setConfirmationData(data.preview_payload);
              setActiveMessageIndex(newMsgs.length - 1);
              setShowConfirmation(true);
          }
          return newMsgs;
      });

    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, I encountered an error connecting to the system.',
        timestamp: new Date().toLocaleTimeString()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleConfirm = async () => {
    if (activeMessageIndex === null || !confirmationData) return;
    
    setShowConfirmation(false);
    setLoading(true);
    
    // Set message to executing
    setMessages(prev => {
        const newMsgs = [...prev];
        newMsgs[activeMessageIndex] = { ...newMsgs[activeMessageIndex], state: 'executing' };
        return newMsgs;
    });

    try {
      const data = await chatApi.confirmAction(
          confirmationData.token, 
          confirmationData, 
          sessionId, 
          'admin'
      );

      setMessages(prev => {
        const newMsgs = [...prev];
        newMsgs[activeMessageIndex] = { 
          ...newMsgs[activeMessageIndex], 
          state: 'completed',
          executionResult: data 
        };
        return newMsgs;
      });

    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
      setActiveMessageIndex(null);
    }
  };

  return (
    <Card
      style={{ height: '100%', display: 'flex', flexDirection: 'column', borderRadius: 12, overflow: 'hidden', border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,0.05)' }}
      bodyStyle={{ flex: 1, display: 'flex', flexDirection: 'column', padding: 0 }}
    >
      {/* Messages Area */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px 24px 0' }}>
        <AnimatePresence initial={false}>
            {messages.map((msg, index) => (
            <motion.div
                key={index}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                style={{
                display: 'flex',
                gap: 12,
                marginBottom: 20,
                flexDirection: msg.role === 'user' ? 'row-reverse' : 'row'
                }}
            >
                <Avatar
                    size="small"
                    icon={msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />}
                    style={{
                        backgroundColor: msg.role === 'user' ? '#185FA5' : '#E1F5EE',
                        color: msg.role === 'user' ? '#fff' : '#0F6E56',
                        flexShrink: 0,
                        marginTop: 4
                    }}
                />

                <div style={{ maxWidth: '75%' }}>
                <div style={{
                    fontSize: 11,
                    color: '#8c8c8c',
                    marginBottom: 4,
                    textAlign: msg.role === 'user' ? 'right' : 'left'
                }}>
                    {msg.role === 'user' ? 'Jane Doe' : `Agent — ${msg.state?.replace('_', ' ').toUpperCase() || 'Assistance'}`}
                </div>

                <div style={{
                    padding: '12px 16px',
                    borderRadius: msg.role === 'user' ? '16px 4px 16px 16px' : '4px 16px 16px 16px',
                    background: msg.role === 'user' ? '#185FA5' : '#fff',
                    color: msg.role === 'user' ? '#fff' : '#262626',
                    boxShadow: msg.role === 'assistant' ? '0 2px 8px rgba(0,0,0,0.04)' : 'none',
                    border: msg.role === 'assistant' ? '1px solid #f0f0f0' : 'none',
                    fontSize: 14,
                    lineHeight: 1.6
                }}>
                    {msg.content}
                    
                    {msg.state === 'executing' && (
                        <div style={{ marginTop: 12, color: '#185FA5', display: 'flex', alignItems: 'center', gap: 8 }}>
                            <LoadingOutlined /> 
                            <Text size="small" style={{ color: '#185FA5' }}>Executing ERP Write...</Text>
                        </div>
                    )}

                    {msg.executionResult && (
                        <ExecutionReport result={msg.executionResult} />
                    )}
                </div>
                </div>
            </motion.div>
            ))}
        </AnimatePresence>
        
        {loading && (
           <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
               <Avatar size="small" icon={<RobotOutlined />} style={{ backgroundColor: '#E1F5EE', color: '#0F6E56', marginTop: 4 }} />
               <div style={{ padding: '12px 20px', background: '#fff', borderRadius: '4px 16px 16px 16px', border: '1px solid #f0f0f0' }}>
                   <Spin indicator={<LoadingOutlined style={{ fontSize: 18 }} spin />} />
               </div>
           </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <div style={{
        padding: '20px 24px',
        borderTop: '1px solid #f0f0f0',
        background: '#fff'
      }}>
        <Space.Compact style={{ width: '100%' }}>
            <TextArea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Type your instruction... (e.g., 'Move stock from Acme to Global')"
                autoSize={{ minRows: 1, maxRows: 4 }}
                disabled={loading}
                onPressEnter={(e) => {
                    if (!e.shiftKey) {
                    e.preventDefault();
                    handleSend();
                    }
                }}
                style={{ borderRadius: '8px 0 0 8px', padding: '8px 12px' }}
            />
            <Button
                type="primary"
                icon={<SendOutlined />}
                onClick={() => handleSend()}
                loading={loading}
                style={{ height: 'auto', padding: '0 20px', background: '#185FA5', borderColor: '#185FA5' }}
            />
        </Space.Compact>
        <div style={{ marginTop: 8, fontSize: 11, color: '#bfbfbf', textAlign: 'center' }}>
            Fersa AI ERP • Connected to Qwen 2.5 via Ollama
        </div>
      </div>

      {/* Confirmation Modal */}
      <ConfirmationModal
        open={showConfirmation}
        data={confirmationData}
        onConfirm={handleConfirm}
        onCancel={() => {
          setShowConfirmation(false);
          setActiveMessageIndex(null);
        }}
      />
    </Card>
  );
}
