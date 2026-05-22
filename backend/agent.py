"""
agent.py — Main trading agent loop
"""

import asyncio
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

from signals import generate_signal, fetch_funding_rate, fetch_recent_prices
from injective_client import InjectiveClient
from memo_store import build_compact_memo

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingAgent:
    def __init__(self, config: dict):
        self.market_id = config.get("market_id", os.getenv("INJ_MARKET_ID"))
        self.market_name = config.get("market", "INJ/USDT PERP")
        self.strategy_desc = config.get("strategy", "Funding rate carry + Hurst-corrected RSI")
        self.size_inj = config.get("size_inj", 0.5)
        self.leverage = config.get("leverage", 2)
        self.stop_loss_pct = config.get("stop_loss_pct", 1.5)
        
        self.running = False
        self.client = InjectiveClient()
        self.last_signal = None
        self.trades = []

    async def run(self):
        self.running = True
        logger.info(f"Starting agent for {self.market_name} with strategy: {self.strategy_desc}")
        
        poll_interval = int(os.getenv("POLL_INTERVAL_SECONDS", 2))
        
        while self.running:
            try:
                # 1. Fetch Market Data
                funding_rate = await fetch_funding_rate(self.market_id)
                prices = await fetch_recent_prices(self.market_id)
                
                # 2. Generate Signal
                signal = generate_signal(funding_rate, prices)
                self.last_signal = signal
                
                logger.info(f"Market: {self.market_name} | Action: {signal.action} | Funding: {signal.funding_rate:.6f} | RSI: {signal.rsi} | Hurst: {signal.hurst_H}")

                # 3. Check for Execution
                if signal.action != "hold":
                    await self.execute_trade(signal)
                
                await asyncio.sleep(poll_interval)
            except Exception as e:
                logger.error(f"Error in agent loop: {e}")
                await asyncio.sleep(5)

    async def execute_trade(self, signal):
        logger.info(f"TRIGGERED: {signal.action.upper()} on {self.market_name}")
        
        # Build trade data for memo
        current_price = (await fetch_recent_prices(self.market_id, 1))[0]
        trade_data = {
            "market": self.market_name,
            "direction": signal.action,
            "entry_price": current_price,
            "size": self.size_inj,
            "leverage": self.leverage,
            "stop_loss_pct": self.stop_loss_pct
        }
        
        # Build compact memo for on-chain storage
        memo = build_compact_memo(signal.__dict__, trade_data)
        logger.info(f"On-chain reasoning memo: {memo}")

        # Execute on Injective (Actual call would go here)
        # result = await self.client.place_derivative_order(...)
        
        # Log trade locally
        self.trades.append({
            "timestamp": datetime.now().isoformat(),
            "trade_data": trade_data,
            "signal": signal.__dict__,
            "memo": memo
        })

    def get_state(self):
        """Returns current agent state for API/WS"""
        return {
            "running": self.running,
            "market": self.market_name,
            "last_signal": self.last_signal.__dict__ if self.last_signal else None,
            "trades_count": len(self.trades)
        }
