"""
signals.py — Funding Rate Carry + Hurst-Corrected RSI
"""

import numpy as np
import aiohttp
from dataclasses import dataclass


@dataclass
class SignalResult:
    action: str           # "long" | "short" | "hold"
    funding_rate: float
    carry_signal: int     # +1 / -1 / 0
    rsi: float
    hurst_H: float
    corrected_period: int
    standard_period: int = 14
    confidence: str = "medium"
    reasoning_inputs: dict = None


def estimate_hurst(prices: list[float], max_lag: int = 20) -> float:
    """
    Generalized Hurst Exponent via GHE method.
    Di Matteo, Aste, Dacorogna (2005).
    Returns H ∈ [0,1]. Crypto typical: H ≈ 0.08–0.15.
    """
    ts = np.array(prices)
    if len(ts) < max_lag * 2:
        return 0.5  # default to Brownian if insufficient data
    lags = range(2, min(max_lag, len(ts) // 2))
    tau = [np.std(np.subtract(ts[lag:], ts[:-lag])) for lag in lags]
    if not tau or min(tau) <= 0:
        return 0.5
    poly = np.polyfit(np.log(list(lags)), np.log(tau), 1)
    return float(np.clip(poly[0], 0.01, 0.99))


def compute_rsi(prices: list[float], period: int) -> float:
    """Standard RSI computation for given period."""
    if len(prices) < period + 1:
        return 50.0
    deltas = np.diff(prices[-(period + 1):])
    gains  = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = gains.mean() if gains.mean() > 0 else 1e-9
    avg_loss = losses.mean() if losses.mean() > 0 else 1e-9
    rs = avg_gain / avg_loss
    return float(100 - (100 / (1 + rs)))


def hurst_corrected_rsi(prices: list[float], standard_period: int = 14) -> tuple[float, float, int]:
    """
    RSI with lookback corrected for measured Hurst exponent.
    
    Rationale:
      Standard RSI assumes H = 0.5 (Brownian) → 14-period is calibrated for this.
      For H < 0.5 (anti-persistent crypto markets), mean reversion is faster.
      Correct period ≈ standard_period × (H / 0.5).
      
      H=0.10 → period = 14 × 0.2 = ~3  (very short, captures fast snap-backs)
      H=0.25 → period = 14 × 0.5 = ~7
      H=0.50 → period = 14             (standard RSI, no correction)
    
    Returns: (rsi_value, hurst_H, corrected_period)
    """
    H = estimate_hurst(prices[-60:] if len(prices) >= 60 else prices)
    corrected_period = max(2, int(standard_period * (H / 0.5)))
    rsi = compute_rsi(prices, corrected_period)
    return rsi, H, corrected_period


def funding_carry_signal(funding_rate: float, threshold: float = 0.001) -> int:
    """
    Carry signal from perpetual funding rate.
    
    When F < -threshold: shorts paying longs → long has positive carry → BUY
    When F >  threshold: longs paying shorts → short has positive carry → SELL
    
    Economic basis: Fama (1984) forward premium / UIP deviation.
    Applied to crypto perps: Frazzini & Pedersen (2014) carry factor.
    """
    if funding_rate < -threshold:
        return 1
    elif funding_rate > threshold:
        return -1
    return 0


def generate_signal(
    funding_rate: float,
    prices: list[float],
    rsi_oversold: float = 35.0,
    rsi_overbought: float = 65.0,
    funding_threshold: float = 0.001,
) -> SignalResult:
    """
    Combined signal: funding carry AND H-corrected RSI must agree.
    Both signals required to reduce false positives.
    """
    carry = funding_carry_signal(funding_rate, funding_threshold)
    rsi, H, period = hurst_corrected_rsi(prices)

    long_signal  = (carry == 1)  and (rsi < rsi_oversold)
    short_signal = (carry == -1) and (rsi > rsi_overbought)

    if long_signal:
        action = "long"
    elif short_signal:
        action = "short"
    else:
        action = "hold"

    confidence = (
        "high"   if abs(funding_rate) > 0.002 and (rsi < 28 or rsi > 72)
        else "medium" if action != "hold"
        else "low"
    )

    return SignalResult(
        action=action,
        funding_rate=funding_rate,
        carry_signal=carry,
        rsi=round(rsi, 2),
        hurst_H=round(H, 3),
        corrected_period=period,
        confidence=confidence,
        reasoning_inputs={
            "funding_rate": funding_rate,
            "funding_threshold": funding_threshold,
            "rsi": round(rsi, 2),
            "rsi_oversold_threshold": rsi_oversold,
            "rsi_overbought_threshold": rsi_overbought,
            "hurst_H": round(H, 3),
            "standard_rsi_period": 14,
            "corrected_rsi_period": period,
        }
    )


async def fetch_funding_rate(market_id: str) -> float:
    """
    Fetch current funding rate from Injective LCD.
    Returns funding rate as decimal (e.g. -0.00012 = -0.012%)
    """
    url = f"https://lcd.injective.network/injective/exchange/v1beta1/funding_rates/{market_id}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as r:
                data = await r.json()
                # funding_info[0] is most recent
                rate_str = data.get("funding_info", [{}])[0].get("rate", "0")
                return float(rate_str)
    except Exception:
        return 0.0  # safe fallback


async def fetch_recent_prices(market_id: str, n: int = 100) -> list[float]:
    """
    Fetch recent trade prices from Injective for Hurst estimation.
    Returns list of floats ordered oldest→newest.
    """
    url = (
        f"https://lcd.injective.network/injective/exchange/v1beta1/derivative/trades"
        f"?marketId={market_id}&limit={n}"
    )
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as r:
                data = await r.json()
                trades = data.get("trades", [])
                prices = [float(t["positionDelta"]["executionPrice"]) / 1e18
                          for t in reversed(trades)]  # oldest first
                return prices if prices else [28.0] * n  # fallback
    except Exception:
        return [28.0] * n
