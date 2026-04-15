import React, { useState, useRef, useEffect } from 'react';
import { ConfigProvider, theme, Input, Button, Spin, message } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import axios from 'axios';

const { TextArea } = Input;

// 消息类型
const ROLE_USER = 'user';
const ROLE_ASSISTANT = 'assistant';

// 后端 API 地址
const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // 自动滚动到底部
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // 发送消息
  const sendMessage = async () => {
    if (!inputValue.trim() || loading) return;

    const userMessage = {
      role: ROLE_USER,
      content: inputValue.trim(),
      timestamp: Date.now(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/query`, {
        message: userMessage.content,
        session_id: 'default',
      });

      const assistantMessage = {
        role: ROLE_ASSISTANT,
        content: response.data.message,
        timestamp: Date.now(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('查询失败:', error);
      message.error('查询失败，请检查后端服务是否启动');
      
      const errorMessage = {
        role: ROLE_ASSISTANT,
        content: '抱歉，查询过程中出现错误。请确认后端服务正常运行。',
        timestamp: Date.now(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  // 处理键盘事件
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  // 渲染消息气泡
  const renderMessage = (msg) => {
    const isUser = msg.role === ROLE_USER;
    return (
      <div
        key={msg.timestamp}
        style={{
          display: 'flex',
          justifyContent: isUser ? 'flex-end' : 'flex-start',
          marginBottom: 16,
        }}
      >
        <div
          style={{
            maxWidth: '70%',
            padding: '12px 16px',
            borderRadius: 12,
            backgroundColor: isUser ? '#1677ff' : msg.isError ? '#fff2f0' : '#fff',
            color: isUser ? '#fff' : msg.isError ? '#ff4d4f' : '#333',
            boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
            wordBreak: 'break-word',
          }}
        >
          {msg.content}
        </div>
      </div>
    );
  };

  return (
    <ConfigProvider
      theme={{
        algorithm: theme.defaultAlgorithm,
      }}
    >
      <div
        style={{
          height: '100vh',
          display: 'flex',
          flexDirection: 'column',
          backgroundColor: '#f5f5f5',
        }}
      >
        {/* 头部 */}
        <div
          style={{
            padding: '16px 24px',
            backgroundColor: '#fff',
            borderBottom: '1px solid #e8e8e8',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <div
            style={{
              width: 40,
              height: 40,
              borderRadius: '50%',
              backgroundColor: '#1677ff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#fff',
              fontSize: 20,
            }}
          >
            🔍
          </div>
          <div>
            <div style={{ fontSize: 18, fontWeight: 600 }}>系统查询助手</div>
            <div style={{ fontSize: 12, color: '#999' }}>
              通过关键词查询系统信息
            </div>
          </div>
        </div>

        {/* 消息区域 */}
        <div
          style={{
            flex: 1,
            overflow: 'auto',
            padding: '24px',
          }}
        >
          {messages.length === 0 ? (
            <div
              style={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#999',
              }}
            >
              <div style={{ fontSize: 48, marginBottom: 16 }}>💬</div>
              <div style={{ fontSize: 16, marginBottom: 8 }}>
                开始对话吧
              </div>
              <div style={{ fontSize: 14 }}>
                输入关键词查询系统信息
              </div>
            </div>
          ) : (
            messages.map(renderMessage)
          )}
          {loading && (
            <div
              style={{
                display: 'flex',
                justifyContent: 'flex-start',
                marginBottom: 16,
              }}
            >
              <div
                style={{
                  padding: '12px 16px',
                  borderRadius: 12,
                  backgroundColor: '#fff',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
                }}
              >
                <Spin size="small" />
                <span style={{ marginLeft: 8, color: '#999' }}>思考中...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* 输入区域 */}
        <div
          style={{
            padding: '16px 24px',
            backgroundColor: '#fff',
            borderTop: '1px solid #e8e8e8',
          }}
        >
          <div style={{ display: 'flex', gap: 12 }}>
            <TextArea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="输入查询关键词，例如：用户管理、订单系统..."
              autoSize={{ minRows: 1, maxRows: 4 }}
              style={{ flex: 1 }}
              disabled={loading}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={sendMessage}
              loading={loading}
              style={{ height: 'auto' }}
            >
              发送
            </Button>
          </div>
          <div
            style={{
              marginTop: 8,
              fontSize: 12,
              color: '#999',
              textAlign: 'center',
            }}
          >
            按 Enter 发送，Shift + Enter 换行
          </div>
        </div>
      </div>
    </ConfigProvider>
  );
}

export default App;
