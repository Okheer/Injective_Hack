#!/usr/bin/env python3
"""
validate_signals.py — Validate Milestone 1 (gRPC Signal Engine)
Fetches live Mainnet data, computes Uncovered Interest Parity carry signals,
calculates Hurst Exponent, corrected RSI period, and displays the final agent action.
"""

import asyncio
import os
import sys
import numpy as np
from dotenv import load_dotenv

# Ensure backend folder is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.signals import fetch_funding_rate, fetch_recent_prices, generate_signal, get_indexer_client

# ANSI colors for premium terminal UI
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

async def main():
    load_dotenv()
    
    network_name = os.getenv("INJECTIVE_NETWORK", "mainnet")
    market_id = os.getenv("INJ_MARKET_ID", "0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963")
    
    print(f"\n{BOLD}{CYAN}============================================================={RESET}")
    print(f"{BOLD}{CYAN}    INJECTIVE AI TRADING JOURNAL — SIGNALS VALIDATION ENGINE  {RESET}")
    print(f"{BOLD}{CYAN}============================================================={RESET}")
    print(f"{BOLD}Network:{RESET} {GREEN}{network_name.upper()}{RESET}")
    print(f"{BOLD}Target Market ID:{RESET} {BLUE}{market_id}{RESET}")
    
    # 1. Initialize Client & Fetch Market Ticker
    print(f"\n{BOLD}[1/4] Connecting to Injective gRPC Indexer...{RESET}")
    try:
        client = await get_indexer_client(network_name)
        res = await client.fetch_derivative_markets(market_statuses=["active"])
        markets = res.get("markets", [])
        
        ticker = "Unknown Market"
        for m in markets:
            if m.get("marketId") == market_id:
                ticker = m.get("ticker", "INJ/USDT PERP")
                break
        print(f"{GREEN}✓ Connected successfully!{RESET} Market Ticker: {BOLD}{ticker}{RESET}")
    except Exception as e:
        print(f"{RED}✗ Failed to connect to gRPC Indexer or fetch markets: {e}{RESET}")
        return

    # 2. Fetch Live Funding Rate (Carry)
    print(f"\n{BOLD}[2/4] Fetching Perpetual Funding Rate...{RESET}")
    try:
        funding_rate = await fetch_funding_rate(market_id, client)
        # funding rate is typically represented as a decimal per funding interval
        # e.g., 0.0001 = 0.01%
        rate_percentage = funding_rate * 100
        print(f"{GREEN}✓ Funding Rate fetched:{RESET} {BOLD}{funding_rate:.8f}{RESET} ({BOLD}{rate_percentage:.6f}%{RESET})")
        
        # Explain the Carry logic
        if funding_rate < -0.001:
            carry_status = f"{GREEN}Positive Carry for Longs (Under-priced relative to spot, shorts pay longs){RESET}"
        elif funding_rate > 0.001:
            carry_status = f"{RED}Positive Carry for Shorts (Over-priced relative to spot, longs pay shorts){RESET}"
        else:
            carry_status = f"{YELLOW}Neutral Carry (Within threshold){RESET}"
        print(f"  {BOLD}Carry Analysis:{RESET} {carry_status}")
    except Exception as e:
        print(f"{RED}✗ Failed to fetch funding rate: {e}{RESET}")
        funding_rate = 0.0

    # 3. Fetch Recent Prices for Hurst Estimation
    print(f"\n{BOLD}[3/4] Fetching Recent Derivative Trade Prices...{RESET}")
    try:
        prices = await fetch_recent_prices(market_id, n=100, client=client)
        print(f"{GREEN}✓ Fetched {len(prices)} recent trades.{RESET}")
        if len(prices) >= 5:
            print(f"  {BOLD}Earliest Price in Sample:{RESET} ${prices[0]:.4f}")
            print(f"  {BOLD}Latest Price in Sample:  {RESET} ${prices[-1]:.4f}")
            price_change = ((prices[-1] - prices[0]) / prices[0]) * 100
            color = GREEN if price_change >= 0 else RED
            print(f"  {BOLD}Sample Net Return:      {RESET} {color}{price_change:+.4f}%{RESET}")
        else:
            print(f"{YELLOW}! Warning: Insufficient trade history fetched. Falling back to default lists.{RESET}")
    except Exception as e:
        print(f"{RED}✗ Failed to fetch trade prices: {e}{RESET}")
        prices = [5.1] * 100

    # 4. Generate Signal and Analyze Mathematical Validity
    print(f"\n{BOLD}[4/4] Executing Quantitative Signal Calculations...{RESET}")
    try:
        signal = generate_signal(funding_rate, prices)
        
        # Print results of the computed signal
        print(f"\n{BOLD}{MAGENTA}--- COMPUTED QUANTITATIVE METRICS ---{RESET}")
        
        # Hurst Exponent Explanation
        h = signal.hurst_H
        h_color = RED if h > 0.5 else (GREEN if h < 0.2 else YELLOW)
        print(f"• {BOLD}Fractal Hurst Exponent (H):{RESET} {h_color}{h:.4f}{RESET}")
        if h < 0.4:
            h_desc = f"{GREEN}Anti-persistent / Mean-reverting{RESET} (Crypto typical: fast snap-backs)"
        elif h > 0.6:
            h_desc = f"{RED}Persistent / Trend-following{RESET} (Standard RSI is prone to false signals here)"
        else:
            h_desc = f"{YELLOW}Geometric Brownian Motion / Random Walk{RESET}"
        print(f"  {BOLD}Market Fractal Class:{RESET} {h_desc}")
        
        # RSI Corrected Period
        print(f"• {BOLD}Standard RSI Period:{RESET} {signal.standard_period}")
        print(f"• {BOLD}Hurst-Corrected Period:{RESET} {BOLD}{signal.corrected_period}{RESET}")
        
        # RSI Value
        rsi_val = signal.rsi
        rsi_color = GREEN if rsi_val < 35 else (RED if rsi_val > 65 else YELLOW)
        print(f"• {BOLD}Hurst-Corrected RSI Value:{RESET} {rsi_color}{rsi_val:.2f}{RESET}")
        
        # Signal Action & Confidence
        action = signal.action
        if action == "long":
            action_styled = f"{BOLD}{GREEN}LONG (BUY){RESET}"
        elif action == "short":
            action_styled = f"{BOLD}{RED}SHORT (SELL){RESET}"
        else:
            action_styled = f"{BOLD}{YELLOW}HOLD (NEUTRAL){RESET}"
            
        conf_color = GREEN if signal.confidence == "high" else (YELLOW if signal.confidence == "medium" else RED)
        confidence_styled = f"{conf_color}{signal.confidence.upper()}{RESET}"
        
        print(f"\n{BOLD}{CYAN}------------------------------------------------------------{RESET}")
        print(f"{BOLD}  FINAL STRATEGY RECOMMENDATION:  {action_styled}")
        print(f"{BOLD}  CONFIDENCE LEVEL:               {confidence_styled}")
        print(f"{BOLD}{CYAN}------------------------------------------------------------{RESET}")
        
        print(f"\n{BOLD}Reasoning Inputs Schema Passed to Claude:{RESET}")
        for k, v in signal.reasoning_inputs.items():
            print(f"  - {BOLD}{k}:{RESET} {v}")
            
    except Exception as e:
        print(f"{RED}✗ Error during signal calculation: {e}{RESET}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
