import React, { useRef, useEffect, useState } from 'react';
import { Terminal, ChevronDown, ChevronUp, Cpu } from 'lucide-react';

const LEVEL_COLORS = {
  INFO: '#10b981',
  WARNING: '#f59e0b',
  ERROR: '#ef4444',
  DEBUG: '#6b7280',
};

const LEVEL_BADGES = {
  INFO: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/20',
  WARNING: 'bg-amber-500/15 text-amber-400 border-amber-500/20',
  ERROR: 'bg-red-500/15 text-red-400 border-red-500/20',
  DEBUG: 'bg-gray-500/15 text-gray-400 border-gray-500/20',
};

function highlightLogLine(msg) {
  // Highlight key mathematical/agent values
  return msg
    .replace(/(Funding:\s*[\-\d.]+)/g, '<span class="log-hl-cyan">$1</span>')
    .replace(/(RSI:\s*[\d.]+)/g, '<span class="log-hl-indigo">$1</span>')
    .replace(/(Hurst:\s*[\d.]+)/g, '<span class="log-hl-emerald">$1</span>')
    .replace(/(Action:\s*\w+)/g, '<span class="log-hl-amber">$1</span>')
    .replace(/(TRIGGERED:.*)/g, '<span class="log-hl-fire">$1</span>')
    .replace(/(✓|✗|🚀|🛑|🔍|📊)/g, '<span class="log-hl-emoji">$1</span>')
    .replace(/(DRY RUN)/g, '<span class="log-hl-dry">$1</span>')
    .replace(/(Gemini|Anthropic|Claude)/gi, '<span class="log-hl-ai">$1</span>')
    .replace(/(\$[\d.]+)/g, '<span class="log-hl-price">$1</span>');
}

export default function TerminalLogs({ logs = [] }) {
  const scrollRef = useRef(null);
  const [autoScroll, setAutoScroll] = useState(true);
  const [expanded, setExpanded] = useState(true);

  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs, autoScroll]);

  const handleScroll = () => {
    if (!scrollRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = scrollRef.current;
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 40;
    setAutoScroll(isAtBottom);
  };

  return (
    <div className="glass-panel terminal-panel">
      <div 
        className="panel-title cursor-pointer select-none"
        onClick={() => setExpanded(!expanded)}
        style={{ marginBottom: expanded ? '1rem' : 0 }}
      >
        <Terminal size={18} className="text-emerald-400" />
        <span>Agent Terminal Logs</span>
        <span className="terminal-count">{logs.length} entries</span>
        <span className="ml-auto">
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </span>
      </div>

      {expanded && (
        <div 
          className="terminal-scroll-area"
          ref={scrollRef}
          onScroll={handleScroll}
        >
          {logs.length === 0 ? (
            <div className="terminal-empty">
              <Cpu size={20} className="text-gray-600" />
              <span>Waiting for agent activity...</span>
            </div>
          ) : (
            logs.map((entry, i) => (
              <div key={i} className="terminal-line">
                <span className="terminal-ts">{entry.ts}</span>
                <span className={`terminal-badge ${LEVEL_BADGES[entry.level] || LEVEL_BADGES.INFO}`}>
                  {entry.level}
                </span>
                <span 
                  className="terminal-msg"
                  dangerouslySetInnerHTML={{ __html: highlightLogLine(entry.msg) }}
                />
              </div>
            ))
          )}

          {!autoScroll && (
            <button 
              className="terminal-scroll-btn"
              onClick={() => {
                setAutoScroll(true);
                if (scrollRef.current) {
                  scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
                }
              }}
            >
              ↓ Scroll to bottom
            </button>
          )}
        </div>
      )}
    </div>
  );
}
