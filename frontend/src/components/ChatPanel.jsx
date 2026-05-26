import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, Send, Bot, User, HelpCircle } from 'lucide-react';

export default function ChatPanel() {
  const [wallet, setWallet] = useState('inj1h08853227t7p4h2h038318e847n613n6h4k3s6'); // Sample wallet
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      sender: 'agent',
      text: "👋 **Welcome to the Injective AI On-Chain Auditor Panel.**\n\nI scan and parse compact trade journals written directly into Cosmos transaction memos on Injective Mainnet. I verify carry premiums, fractal Hurst regimes, and lookback adjustments to ensure institutional execution quality.\n\nInput your Injective wallet address below and ask me any self-audit question! \n\n*Example queries:*\n- *'How did my last trades perform?'*\n- *'Is my average Hurst exponent indicating a mean-reverting regime?'*\n- *'Show me a summary of my trading metrics.'*",
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);

  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || !wallet.trim()) return;

    const userMessage = input.trim();
    setInput('');
    setMessages(prev => [...prev, {
      sender: 'user',
      text: userMessage,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }]);

    setLoading(true);

    try {
      // Query the FastAPI audit endpoint
      const response = await fetch(`http://localhost:8000/audit?wallet=${encodeURIComponent(wallet)}&question=${encodeURIComponent(userMessage)}`);
      if (!response.ok) {
        throw new Error("Backend server response failed");
      }
      
      const data = await response.json();
      setMessages(prev => [...prev, {
        sender: 'agent',
        text: data.answer || "No response received.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        sender: 'agent',
        text: `❌ **Failed to Connect with AI Auditor**\n\nCould not fetch audit report from backend. Ensure the FastAPI server is running on \`http://localhost:8000\` and the agent has logged trade states.\n\n*Technical Details:* ${error.message}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setLoading(false);
    }
  };

  // Quick prompt buttons
  const applyQuickPrompt = (promptText) => {
    setInput(promptText);
  };

  // Elegant lightweight Markdown parser for high-fidelity chat presentation
  const renderMessageContent = (text) => {
    return text.split('\n\n').map((paragraph, pIdx) => {
      // Check for headings
      if (paragraph.startsWith('### ')) {
        return <h3 key={pIdx} className="text-sm font-bold text-indigo-300 mt-3 mb-1 uppercase tracking-wider">{paragraph.replace('### ', '')}</h3>;
      }
      if (paragraph.startsWith('📊 ') || paragraph.startsWith('🔍 ')) {
        return <h2 key={pIdx} className="text-base font-bold text-white border-b border-indigo-500/10 pb-1 mb-2 flex items-center gap-1">{paragraph}</h2>;
      }

      // Check for list items
      if (paragraph.startsWith('- ') || paragraph.startsWith('* ')) {
        return (
          <ul key={pIdx} className="list-disc pl-4 space-y-1 my-2">
            {paragraph.split('\n').map((item, iIdx) => {
              const cleaned = item.replace(/^[-*]\s+/, '');
              return <li key={iIdx} className="text-sm text-gray-200">{parseBoldAndCode(cleaned)}</li>;
            })}
          </ul>
        );
      }

      return (
        <p key={pIdx} className="text-sm text-gray-200 leading-relaxed mb-2">
          {parseBoldAndCode(paragraph)}
        </p>
      );
    });
  };

  const parseBoldAndCode = (text) => {
    // Basic regex splitting for **bold** and `code` tags
    const parts = text.split(/(\*\*.*?\*\*|`.*?`|\*.*?\*)/g);
    return parts.map((part, index) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={index} className="text-white font-semibold">{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith('*') && part.endsWith('*')) {
        return <em key={index} className="italic text-gray-300">{part.slice(1, -1)}</em>;
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return <code key={index} className="bg-black/40 text-cyan-400 font-mono text-xs px-1 py-0.5 rounded border border-white/5">{part.slice(1, -1)}</code>;
      }
      return part;
    });
  };

  return (
    <div className="glass-panel chat-panel-layout">
      <h2 className="panel-title">
        <MessageSquare size={20} />
        AI Self-Audit Dialogue
      </h2>

      {/* Wallet Address Configuration */}
      <div className="wallet-config-row">
        <div className="text-xs text-gray-400 font-mono flex items-center justify-between w-full mb-1">
          <span>Injective Wallet to Audit:</span>
        </div>
        <input 
          type="text" 
          className="form-input font-mono text-xs" 
          value={wallet} 
          onChange={(e) => setWallet(e.target.value)} 
          placeholder="inj1..."
        />
      </div>

      {/* Messages Scroll Area */}
      <div className="chat-messages-container">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-bubble ${msg.sender}`}>
            <div className="flex items-center gap-1.5 text-xs text-gray-400 font-mono mb-1.5">
              {msg.sender === 'agent' ? <Bot size={13} className="text-indigo-400" /> : <User size={13} className="text-cyan-400" />}
              <span>{msg.sender === 'agent' ? 'AI Auditor Agent' : 'Portfolio Owner'}</span>
              <span className="text-gray-600 ml-auto">{msg.timestamp}</span>
            </div>
            <div className="chat-bubble-content">
              {renderMessageContent(msg.text)}
            </div>
          </div>
        ))}
        {loading && (
          <div className="chat-bubble agent">
            <div className="flex items-center gap-1.5 text-xs text-gray-400 font-mono mb-1.5">
              <Bot size={13} className="text-indigo-400" />
              <span>Scanning On-Chain Memos & Generating Report...</span>
            </div>
            <div className="chat-loading-dots">
              <div className="chat-dot" />
              <div className="chat-dot" />
              <div className="chat-dot" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Prompts Helper */}
      <div className="flex gap-2 overflow-x-auto pb-2 mb-2 scrollbar-thin">
        <button 
          onClick={() => applyQuickPrompt("How did my last trades perform?")}
          className="text-[10px] bg-white/5 border border-white/5 text-gray-300 px-2 py-1 rounded hover:bg-indigo-500/10 hover:border-indigo-500/20 whitespace-nowrap transition"
        >
          🔍 Performance Report
        </button>
        <button 
          onClick={() => applyQuickPrompt("Evaluate the Hurst exponent safety.")}
          className="text-[10px] bg-white/5 border border-white/5 text-gray-300 px-2 py-1 rounded hover:bg-indigo-500/10 hover:border-indigo-500/20 whitespace-nowrap transition"
        >
          🔬 Hurst Regime Validation
        </button>
        <button 
          onClick={() => applyQuickPrompt("Show me a summary of my trading metrics.")}
          className="text-[10px] bg-white/5 border border-white/5 text-gray-300 px-2 py-1 rounded hover:bg-indigo-500/10 hover:border-indigo-500/20 whitespace-nowrap transition"
        >
          📊 Portfolio Metrics Summary
        </button>
      </div>

      {/* Chat Input form */}
      <form onSubmit={handleSend} className="chat-input-row">
        <input 
          type="text" 
          className="form-input" 
          value={input} 
          onChange={(e) => setInput(e.target.value)} 
          placeholder="Ask a question about your trades..."
          disabled={loading}
        />
        <button 
          type="submit" 
          className="btn btn-primary"
          style={{ padding: '0.6rem 1rem' }}
          disabled={loading}
        >
          <Send size={15} />
        </button>
      </form>
    </div>
  );
}
