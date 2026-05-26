import React from 'react';
import { Activity, Percent, Compass, Radio } from 'lucide-react';

export default function SignalDashboard({ lastSignal }) {
  // Safe default / fallback states when the agent is stopped or hasn't received a signal yet
  const funding = lastSignal?.funding_rate ?? 0.0;
  const hurst = lastSignal?.hurst_H ?? 0.5;
  const rsi = lastSignal?.rsi ?? 50.0;
  const correctedPeriod = lastSignal?.corrected_period ?? 14;
  const standardPeriod = lastSignal?.standard_period ?? 14;
  const action = lastSignal?.action ?? 'hold';
  const confidence = lastSignal?.confidence ?? 'low';

  // 1. Carry Slider Calculations (Range: -0.003 to +0.003 => -0.3% to +0.3%)
  const minFunding = -0.003;
  const maxFunding = 0.003;
  const carryPercent = Math.min(100, Math.max(0, ((funding - minFunding) / (maxFunding - minFunding)) * 100));

  // Determine carry direction text
  let carryText = 'Neutral Carry';
  let carryColorClass = 'text-gray-400';
  if (funding < -0.001) {
    carryText = 'Positive Carry for Longs';
    carryColorClass = 'text-emerald-400';
  } else if (funding > 0.001) {
    carryText = 'Positive Carry for Shorts';
    carryColorClass = 'text-red-400';
  }

  // 2. Hurst Radial Calculations
  // SVG Ring values
  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (hurst * circumference);

  // Hurst classification
  let hurstClass = 'Random Walk';
  let hurstColor = '#f59e0b'; // Amber
  let hurstBadgeClass = 'bg-amber-500/10 text-amber-400 border border-amber-500/20';
  let hurstDesc = 'Geometric Brownian Motion. Classical technical indicators are reliable.';
  
  if (hurst < 0.4) {
    hurstClass = 'Anti-Persistent';
    hurstColor = '#10b981'; // Emerald
    hurstBadgeClass = 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20';
    hurstDesc = 'Extreme mean-reverting fractal structure. Asset exhibits rapid snap-backs. RSI period scaled down to capture fast turns.';
  } else if (hurst > 0.6) {
    hurstClass = 'Persistent';
    hurstColor = '#ef4444'; // Red
    hurstBadgeClass = 'bg-red-500/10 text-red-400 border border-red-500/20';
    hurstDesc = 'Strong trending momentum. Classic oscillators like RSI suffer high false signals. Adjusted lookback is widened.';
  }

  // 3. RSI calculations
  const rsiPercent = Math.min(100, Math.max(0, rsi));
  let rsiColor = 'bg-indigo-500';
  let rsiStatus = 'Neutral';
  let rsiStatusColor = 'text-indigo-400';
  
  if (rsi < 35) {
    rsiColor = 'bg-emerald-500';
    rsiStatus = 'Oversold';
    rsiStatusColor = 'text-emerald-400';
  } else if (rsi > 65) {
    rsiColor = 'bg-red-500';
    rsiStatus = 'Overbought';
    rsiStatusColor = 'text-red-400';
  }

  return (
    <div className="glass-panel">
      <h2 className="panel-title">
        <Activity size={20} />
        Live Quantitative Signals Engine
      </h2>

      <div className="gauges-layout">
        
        {/* 1. Carry Trade / Funding Rate Gauge */}
        <div className="gauge-card">
          <div className="gauge-header">
            <div>
              <div className="gauge-label">Perpetual Funding Rate Carry</div>
              <div className="gauge-subtext">Uncovered Interest Parity (UIP) Deviation</div>
            </div>
            <div className={`gauge-value ${carryColorClass}`}>
              {(funding * 100).toFixed(4)}%
            </div>
          </div>
          
          <div className="carry-track">
            {/* Highlights the neutral boundary [-0.001, +0.001] */}
            <div 
              className="carry-fill-zone bg-indigo-500/10 border-l border-r border-indigo-500/20" 
              style={{ left: '33.33%', right: '33.33%' }}
            />
            {/* Sliding white glowing pin */}
            <div 
              className="carry-marker"
              style={{ left: `calc(${carryPercent}% - 2px)` }}
            />
          </div>
          
          <div className="carry-scale">
            <span>-0.30% (Long Carry)</span>
            <span>0.00%</span>
            <span>+0.30% (Short Carry)</span>
          </div>
          
          <div className="text-xs mt-3 flex justify-between items-center">
            <span className="text-gray-400 flex items-center gap-1">
              <Percent size={12} />
              Carry Signal Regime:
            </span>
            <span className={`font-semibold ${carryColorClass}`}>{carryText}</span>
          </div>
        </div>

        {/* 2. Hurst Exponent Gauge */}
        <div className="gauge-card">
          <div className="gauge-header">
            <div>
              <div className="gauge-label">Fractal Hurst Exponent (H)</div>
              <div className="gauge-subtext">Generalized Hurst Method (Lag=20)</div>
            </div>
            <div className="gauge-value" style={{ color: hurstColor }}>
              {hurst.toFixed(3)}
            </div>
          </div>

          <div className="hurst-radial-container">
            <div className="hurst-circle-wrapper">
              <svg className="hurst-svg" width="100" height="100">
                <circle 
                  className="hurst-circle-bg" 
                  cx="50" 
                  cy="50" 
                  r={radius} 
                />
                <circle 
                  className="hurst-circle-fill" 
                  cx="50" 
                  cy="50" 
                  r={radius} 
                  stroke={hurstColor}
                  strokeDasharray={circumference}
                  strokeDashoffset={strokeDashoffset}
                  style={{
                    filter: `drop-shadow(0 0 4px ${hurstColor}80)`
                  }}
                />
              </svg>
              <div className="hurst-indicator-val" style={{ color: hurstColor }}>
                H
              </div>
            </div>

            <div className="hurst-text-explanation">
              <span className={`hurst-badge ${hurstBadgeClass}`}>
                {hurstClass}
              </span>
              <p className="text-xs text-gray-400 leading-relaxed mt-1">
                {hurstDesc}
              </p>
            </div>
          </div>

          <div className="text-xs border-t border-white/5 pt-3 flex justify-between items-center">
            <span className="text-gray-400 flex items-center gap-1">
              <Compass size={12} />
              Estimated Hurst Exponent:
            </span>
            <span className="font-mono text-white">{hurst.toFixed(4)}</span>
          </div>
        </div>

        {/* 3. Hurst-Corrected RSI */}
        <div className="gauge-card">
          <div className="gauge-header">
            <div>
              <div className="gauge-label">Hurst-Corrected RSI</div>
              <div className="gauge-subtext">
                Lookback dynamically corrected: {standardPeriod}d → <strong className="text-indigo-300 font-semibold">{correctedPeriod}d</strong>
              </div>
            </div>
            <div className={`gauge-value ${rsiStatusColor}`}>
              {rsi.toFixed(2)}
            </div>
          </div>

          <div className="rsi-track">
            {/* Oversold / Overbought Dashed Boundaries (35% and 65%) */}
            <div className="rsi-boundaries">
              <div className="rsi-boundary-line" style={{ left: '35%' }} />
              <div className="rsi-boundary-line" style={{ left: '65%' }} />
            </div>
            {/* The RSI filled progress bar */}
            <div 
              className={`rsi-fill ${rsiColor}`}
              style={{ 
                width: `${rsiPercent}%`,
                boxShadow: `0 0 10px var(--text-primary)` 
              }}
            />
          </div>

          <div className="rsi-indicators-labels">
            <span>0</span>
            <span className="text-emerald-400 font-semibold">Oversold (35)</span>
            <span className="text-red-400 font-semibold">Overbought (65)</span>
            <span>100</span>
          </div>

          <div className="text-xs mt-3 flex justify-between items-center">
            <span className="text-gray-400 flex items-center gap-1">
              <Radio size={12} />
              RSI Status:
            </span>
            <span className={`font-semibold ${rsiStatusColor}`}>{rsiStatus}</span>
          </div>
        </div>

      </div>

      {/* Action Banner */}
      <div className={`action-banner ${action}`}>
        <div>
          <div className="action-title">Signal Recommendation</div>
          <div className="action-value">
            {action === 'long' && '🟩 LONG / BUY TRIGGERED'}
            {action === 'short' && '🟥 SHORT / SELL TRIGGERED'}
            {action === 'hold' && '⬜ HOLD / NEUTRAL'}
          </div>
        </div>
        <div className="text-right">
          <div className="action-title">Confidence</div>
          <div className="font-mono text-sm font-semibold uppercase">
            {confidence}
          </div>
        </div>
      </div>
    </div>
  );
}
