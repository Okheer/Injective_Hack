import React, { useState, useEffect, useRef } from 'react';
import { Play, Square, RefreshCw, Cpu } from 'lucide-react';
import SignalDashboard from './components/SignalDashboard';
import TradeLogFeed from './components/TradeLogFeed';
import ChatPanel from './components/ChatPanel';
import TerminalLogs from './components/TerminalLogs';
import './App.css';

export default function App() {
  const [isRunning, setIsRunning] = useState(false);
  const [wsStatus, setWsStatus] = useState('disconnected');
  const [agentState, setAgentState] = useState({
    running: false,
    market: 'INJ/USDT PERP',
    last_signal: null,
    trades_count: 0,
    trades: []
  });
  const [terminalLogs, setTerminalLogs] = useState([]);
  const logsRef = useRef([]);

  // Resilient Auto-Reconnecting WebSocket
  useEffect(() => {
    let ws;
    let reconnectTimeout;

    const connectWebSocket = () => {
      setWsStatus('connecting');
      ws = new WebSocket('ws://localhost:8000/ws');

      ws.onopen = () => {
        setWsStatus('connected');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          // Extract terminal logs from the payload
          const { terminal_logs, ...state } = data;
          setAgentState(state);
          setIsRunning(state.running);

          // Append new log entries
          if (terminal_logs && terminal_logs.length > 0) {
            logsRef.current = [...logsRef.current, ...terminal_logs].slice(-500);
            setTerminalLogs([...logsRef.current]);
          }
        } catch (e) {
          console.error('Error parsing WebSocket message:', e);
        }
      };

      ws.onerror = () => {
        ws.close();
      };

      ws.onclose = () => {
        setWsStatus('disconnected');
        reconnectTimeout = setTimeout(connectWebSocket, 3000);
      };
    };

    connectWebSocket();

    return () => {
      if (ws) ws.close();
      clearTimeout(reconnectTimeout);
    };
  }, []);

  const handleStartAgent = async () => {
    try {
      const response = await fetch('http://localhost:8000/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          market: 'INJ/USDT PERP',
          market_id: '0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963',
          strategy: 'Funding rate carry + Hurst-corrected RSI',
          size_inj: 0.5,
          leverage: 2,
          stop_loss_pct: 1.5,
          dry_run: true
        })
      });
      const data = await response.json();
      if (data.status !== 'agent started') {
        alert(`Error: ${data.message}`);
      }
    } catch (e) {
      alert('Backend server offline.');
    }
  };

  const handleStopAgent = async () => {
    try {
      await fetch('http://localhost:8000/stop', { method: 'POST' });
    } catch (e) {
      console.error('Failed to stop agent:', e);
    }
  };

  return (
    <div className="app-container">
      
      {/* Header */}
      <header className="app-header">
        <div className="brand-section">
          <div className="brand-logo-container">
            <div className="pulse-glow" />
            <div className="brand-logo">Ω</div>
          </div>
          <div className="brand-text">
            <h1>Antigravity</h1>
            <p>ON-CHAIN AI TRADING JOURNAL — INJECTIVE PROTOCOL</p>
          </div>
        </div>

        <div className="agent-control-panel">
          <div className="status-badge">
            <RefreshCw 
              size={13} 
              className={wsStatus === 'connecting' ? 'animate-spin' : ''} 
              style={{ color: '#818cf8' }}
            />
            <span>
              WS: {wsStatus === 'connected' ? (
                <strong style={{ color: '#10b981' }}>CONNECTED</strong>
              ) : wsStatus === 'connecting' ? (
                <strong style={{ color: '#f59e0b' }}>CONNECTING</strong>
              ) : (
                <strong style={{ color: '#ef4444' }}>OFFLINE</strong>
              )}
            </span>
          </div>

          <div className="status-badge">
            <div className={`status-indicator ${isRunning ? 'running' : 'stopped'}`} />
            <span>AGENT: {isRunning ? 'ACTIVE' : 'IDLE'}</span>
          </div>

          {isRunning ? (
            <button className="btn btn-danger" onClick={handleStopAgent}>
              <Square size={14} />
              Stop Agent
            </button>
          ) : (
            <button className="btn btn-primary" onClick={handleStartAgent}>
              <Play size={14} fill="currentColor" />
              Start Agent
            </button>
          )}
        </div>
      </header>

      {/* Terminal Logs — Full Width */}
      <TerminalLogs logs={terminalLogs} />

      {/* Dashboard Grid */}
      <main className="dashboard-grid">
        <div className="layout-col">
          <SignalDashboard lastSignal={agentState.last_signal} />
          <TradeLogFeed trades={agentState.trades} />
        </div>

        <div className="layout-col">
          <ChatPanel />
          
          <div className="glass-panel">
            <h3 className="panel-title" style={{ fontSize: '0.85rem', color: '#a5b4fc', margin: 0, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              <Cpu size={16} />
              Engine Architecture
            </h3>
            <ul style={{ listStyle: 'disc', paddingLeft: '1.25rem', marginTop: '0.75rem', fontSize: '0.78rem', color: '#9ca3af', lineHeight: '1.6' }}>
              <li><strong style={{ color: 'white' }}>Carry UIP:</strong> Funding rate deviance from Uncovered Interest Parity</li>
              <li><strong style={{ color: 'white' }}>Fractal Filter:</strong> GHE Hurst exponent scales 14-day RSI for anti-persistent markets</li>
              <li><strong style={{ color: 'white' }}>AI Reasoning:</strong> Gemini / Claude writes scientific trade logs for on-chain storage</li>
              <li><strong style={{ color: 'white' }}>On-Chain Memo:</strong> Compressed signal coordinates in ≤256 byte Cosmos tx memo</li>
            </ul>
          </div>
        </div>
      </main>
      
      <footer style={{ textAlign: 'center', fontSize: '0.75rem', color: '#4b5563', marginTop: '1rem', borderTop: '1px solid rgba(255,255,255,0.05)', paddingTop: '1rem', fontFamily: 'var(--font-mono)', display: 'flex', justifyContent: 'space-between' }}>
        <span>Injective Protocol — INJ/USDT PERP</span>
        <span>v1.0.0 (Dry-Run Simulation)</span>
      </footer>
    </div>
  );
}
