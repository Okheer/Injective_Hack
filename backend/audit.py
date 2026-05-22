"""
audit.py — Fetches on-chain trade logs and runs self-audit via Claude
"""

import os
import aiohttp
import json
import anthropic
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class TradeLog:
    tx_hash: str
    timestamp: str
    market: str
    direction: str
    entry_price: float
    reasoning: str
    signal_data: dict
    exit_price: float | None = None
    pnl_pct: float | None = None


async def fetch_trade_logs(wallet_address: str, limit: int = 20) -> list[TradeLog]:
    """
    Fetches all tx memos written by this wallet from Injective LCD.
    Parses those matching the TRADE_LOG_v1 format.
    """
    url = (
        f"https://lcd.injective.network/cosmos/tx/v1beta1/txs"
        f"?events=message.sender='{wallet_address}'&limit={limit}&order_by=ORDER_BY_DESC"
    )
    logs = []
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as r:
                if r.status != 200:
                    return []
                data = await r.json()
    except Exception:
        return []
    
    for tx in data.get("tx_responses", []):
        memo = tx.get("tx", {}).get("body", {}).get("memo", "")
        if not memo:
            continue
        try:
            log_data = json.loads(memo)
            # Check for version 1 format (compact or full)
            if log_data.get("v") == 1 or log_data.get("version") == 1:
                logs.append(TradeLog(
                    tx_hash=tx["txhash"],
                    timestamp=tx.get("timestamp", ""),
                    market=log_data.get("m") or log_data.get("market"),
                    direction=log_data.get("d") or log_data.get("direction"),
                    entry_price=log_data.get("e") or log_data.get("entry_price"),
                    reasoning=log_data.get("reasoning", ""),
                    signal_data={
                        "funding_rate": log_data.get("f") or log_data.get("signal", {}).get("funding_rate"),
                        "rsi": log_data.get("r") or log_data.get("signal", {}).get("rsi"),
                        "hurst_H": log_data.get("H") or log_data.get("signal", {}).get("hurst_H"),
                        "confidence": log_data.get("c") or log_data.get("signal", {}).get("confidence"),
                    }
                ))
        except (json.JSONDecodeError, KeyError):
            continue
    return logs


def run_self_audit(logs: list[TradeLog], question: str) -> str:
    """
    Claude reads the trade logs and answers an audit question.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "Audit module error: No ANTHROPIC_API_KEY set."

    if not logs:
        return "No trade logs found on-chain for this wallet."
    
    logs_text = "\n\n".join([
        f"Trade {i+1}: {log.direction.upper()} {log.market} @ ${log.entry_price:.4f}\n"
        f"  Funding rate: {log.signal_data.get('funding_rate', 'N/A')}\n"
        f"  Hurst H: {log.signal_data.get('hurst_H', 'N/A')}\n"
        f"  RSI (H-corrected): {log.signal_data.get('rsi', 'N/A')}\n"
        f"  Confidence: {log.signal_data.get('confidence', 'N/A')}\n"
        f"  Reasoning: {log.reasoning[:300]}..."
        for i, log in enumerate(logs)
    ])
    
    prompt = f"""You are auditing an AI trading agent's on-chain performance log.

Here are the agent's {len(logs)} most recent trades with their reasoning:

{logs_text}

The user asks: "{question}"

Answer directly and quantitatively. Reference specific trades by number.
If asked about win rate or P&L, note that exit data may not be available in logs 
and be transparent about that limitation. Be honest about any patterns of error."""

    client = anthropic.Anthropic(api_key=api_key)
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as e:
        return f"Error running audit: {str(e)}"
