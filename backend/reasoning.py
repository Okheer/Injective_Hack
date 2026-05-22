"""
reasoning.py — Claude writes the on-chain reasoning log
"""

import os
import anthropic
import json
from dotenv import load_dotenv
from signals import SignalResult

load_dotenv()

def build_reasoning_prompt(
    signal: SignalResult,
    trade: dict,
    market_context: dict,
) -> str:
    return f"""You are the reasoning module of an autonomous trading agent on Injective blockchain.
A trade was just executed. Write a concise, precise reasoning log (max 200 words) that will be stored permanently on-chain.

TRADE EXECUTED:
  Market:     {trade['market']}
  Direction:  {trade['direction'].upper()}
  Entry:      ${trade['entry_price']:.4f}
  Size:       {trade['size']} INJ
  Leverage:   {trade['leverage']}x
  Stop Loss:  {trade['stop_loss_pct']}%

SIGNALS THAT TRIGGERED THIS TRADE:
  Funding Rate:        {signal.funding_rate:.5f} ({signal.funding_rate*100:.4f}%)
  Carry Signal:        {"LONG (shorts paying longs)" if signal.carry_signal == 1 else "SHORT (longs paying shorts)"}
  H-Corrected RSI:     {signal.rsi:.1f} (period={signal.corrected_period}, vs standard 14)
  Hurst Exponent H:    {signal.hurst_H:.3f} (anti-persistent, fast mean-reverting)
  Confidence:          {signal.confidence.upper()}

MARKET CONTEXT:
  Mark Price: ${market_context.get('mark_price', trade['entry_price']):.4f}

Write the log in this exact structure:
SIGNAL: [one sentence on what triggered the trade]
RATIONALE: [why this signal is statistically meaningful — reference the math]
EXPECTED: [specific expected outcome with timeframe]
RISK: [stop loss and why it was set at this level]

Be precise, not promotional. This is a scientific record."""


def write_reasoning(
    signal: SignalResult,
    trade: dict,
    market_context: dict = None
) -> str:
    """
    Calls Claude to generate on-chain reasoning log.
    Returns formatted string ready for tx memo or contract storage.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "Reasoning module error: No ANTHROPIC_API_KEY set."

    if market_context is None:
        market_context = {}

    client = anthropic.Anthropic(api_key=api_key)
    prompt = build_reasoning_prompt(signal, trade, market_context)
    
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        reasoning_text = message.content[0].text
        
        # Build full structured log
        log = {
            "version": 1,
            "trade_tx": trade.get("tx_hash", "pending"),
            "market": trade["market"],
            "direction": trade["direction"],
            "entry_price": trade["entry_price"],
            "signal": {
                "funding_rate": signal.funding_rate,
                "hurst_H": signal.hurst_H,
                "rsi": signal.rsi,
                "rsi_period_used": signal.corrected_period,
                "confidence": signal.confidence,
            },
            "reasoning": reasoning_text,
        }
        return json.dumps(log)
    except Exception as e:
        return f"Error generating reasoning: {str(e)}"
