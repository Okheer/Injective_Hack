import React, { useState } from 'react';
import { ShieldCheck, ChevronDown, Award, Calendar, Database, Eye } from 'lucide-react';

export default function TradeLogFeed({ trades = [] }) {
  // Store expanded state for card accordions by their index or unique ID
  const [expandedIndex, setExpandedIndex] = useState(null);

  const toggleExpand = (index) => {
    if (expandedIndex === index) {
      setExpandedIndex(null);
    } else {
      setExpandedIndex(index);
    }
  };

  const formatTimestamp = (isoString) => {
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) + ' ' + date.toLocaleDateString();
    } catch (e) {
      return isoString;
    }
  };

  return (
    <div className="glass-panel">
      <h2 className="panel-title">
        <Award size={20} />
        Real-Time On-Chain Trade Journal
      </h2>

      <div className="trades-feed-layout">
        {trades.length === 0 ? (
          <div className="no-trades-state">
            <Database />
            <div>
              <div className="font-semibold text-white text-base">No Trades Executed Yet</div>
              <p className="text-xs text-gray-400 mt-1 max-w-xs mx-auto">
                The agent is actively scanning the gRPC Indexer. A trade will trigger as soon as Carry premium and fractal RSI calculations align.
              </p>
            </div>
          </div>
        ) : (
          trades.map((trade, index) => {
            const data = trade.trade_data || {};
            const sig = trade.signal || {};
            const isLong = data.direction?.toLowerCase() === 'long';
            const isExpanded = expandedIndex === index;
            
            // Parse structured reasoning log
            let reasoningObj = {};
            try {
              reasoningObj = JSON.parse(trade.reasoning_log);
            } catch (e) {
              reasoningObj = { reasoning: trade.reasoning_log || '' };
            }

            return (
              <div className="trade-card" key={index}>
                {/* Header Row */}
                <div 
                  className="trade-card-header" 
                  onClick={() => toggleExpand(index)}
                >
                  <div className="trade-card-main-info">
                    <span className={`trade-direction-tag ${isLong ? 'long' : 'short'}`}>
                      {data.direction}
                    </span>
                    <div>
                      <div className="trade-market-name">{data.market}</div>
                      <div className="trade-timestamp flex items-center gap-1 mt-0.5">
                        <Calendar size={11} />
                        {formatTimestamp(trade.timestamp)}
                      </div>
                    </div>
                  </div>

                  <div className="trade-card-stats">
                    <div className="trade-stat-group">
                      <span className="trade-stat-label">Entry Price</span>
                      <span className="trade-stat-value text-white">${Number(data.entry_price).toFixed(4)}</span>
                    </div>
                    <div className="trade-stat-group">
                      <span className="trade-stat-label">Leverage</span>
                      <span className="trade-stat-value text-indigo-300">{data.leverage}x</span>
                    </div>
                    <div className="trade-accordion-arrow">
                      <ChevronDown 
                        size={16} 
                        className={`trade-accordion-arrow ${isExpanded ? 'expanded' : ''}`} 
                      />
                    </div>
                  </div>
                </div>

                {/* Sliding Accordion Content */}
                {isExpanded && (
                  <div className="trade-card-details">
                    
                    {/* Metrics Grid */}
                    <div className="trade-details-grid">
                      <div className="detail-metric-card">
                        <span className="detail-metric-label">Position Size</span>
                        <div className="detail-metric-value text-white">{data.size} INJ</div>
                      </div>
                      <div className="detail-metric-card">
                        <span className="detail-metric-label">Hurst Fractal (H)</span>
                        <div className="detail-metric-value text-emerald-400">{sig.hurst_H ?? 'N/A'}</div>
                      </div>
                      <div className="detail-metric-card">
                        <span className="detail-metric-label">Corrected RSI</span>
                        <div className="detail-metric-value text-indigo-400">{sig.rsi ?? 'N/A'} (p={sig.corrected_period ?? 14})</div>
                      </div>
                      <div className="detail-metric-card">
                        <span className="detail-metric-label">Stop Loss Target</span>
                        <div className="detail-metric-value text-red-400">{data.stop_loss_pct}%</div>
                      </div>
                    </div>

                    {/* Tx Hash Row */}
                    <div className="trade-tx-hash-row">
                      <span className="tx-label flex items-center gap-1">
                        <Database size={12} />
                        Simulated Injective Tx Hash:
                      </span>
                      <span className="tx-hash">{data.tx_hash}</span>
                    </div>

                    {/* Compact On-Chain Memo compliance */}
                    <div className="bg-black/25 border border-white/5 rounded-lg p-3">
                      <div className="flex justify-between items-center text-xs mb-2">
                        <span className="text-gray-400 flex items-center gap-1">
                          <ShieldCheck size={12} className="text-emerald-400" />
                          Cosmos Transaction Memo (256-Limit Compliance):
                        </span>
                        <span className="font-mono text-gray-500 font-semibold">
                          Length: <strong className="text-emerald-400">{trade.memo?.length || 0}</strong>/256 chars
                        </span>
                      </div>
                      <div className="font-mono text-xs text-indigo-300 break-all select-all bg-black/40 p-2 rounded">
                        {trade.memo}
                      </div>
                    </div>

                    {/* Claude/fallback reasoning log box */}
                    <div className="trade-reasoning-log-box">
                      <div className="reasoning-box-header">
                        <Eye size={13} />
                        Autonomous Agent AI Reasoning Log
                      </div>
                      <div className="reasoning-text">
                        {reasoningObj.reasoning ? (
                          reasoningObj.reasoning.split('\n').map((line, idx) => {
                            const [heading, ...rest] = line.split(':');
                            if (rest.length > 0 && ['SIGNAL', 'RATIONALE', 'EXPECTED', 'RISK'].includes(heading)) {
                              return (
                                <p key={idx} className="mb-2">
                                  <strong className="text-indigo-300 text-xs tracking-wider uppercase block">{heading}</strong>
                                  <span className="text-sm text-gray-200">{rest.join(':').trim()}</span>
                                </p>
                              );
                            }
                            return <p key={idx} className="text-sm text-gray-300 mb-1">{line}</p>;
                          })
                        ) : (
                          <span className="text-gray-400 text-xs italic">No reasoning generated for this entry.</span>
                        )}
                      </div>
                    </div>

                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
