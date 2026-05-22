import asyncio
from pyinjective.indexer_client import IndexerClient
from pyinjective.core.network import Network

async def main():
    network = Network.mainnet()
    client = IndexerClient(network)
    
    market_id = "0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963"
    
    print("Fetching active derivative markets...")
    res = await client.fetch_derivative_markets(market_statuses=["active"])
    markets = res.get("markets", [])
    
    inj_market = None
    for m in markets:
        if m.get("marketId") == market_id:
            inj_market = m
            break
            
    if inj_market:
        print("INJ Market Details:")
        print("Ticker:", inj_market.get("ticker"))
        print("Quote Token Decimal:", inj_market.get("quoteToken", {}).get("decimals"))
        print("Maker Fee Rate:", inj_market.get("makerFeeRate"))
        print("Taker Fee Rate:", inj_market.get("takerFeeRate"))
        print("Min Price Tick Size:", inj_market.get("minPriceTickSize"))
        print("Min Quantity Tick Size:", inj_market.get("minQuantityTickSize"))
        print("Initial Margin Ratio:", inj_market.get("initialMarginRatio"))
        
    print("\nFetching trades and printing raw values vs scaled values:")
    res_trades = await client.fetch_derivative_trades(market_ids=[market_id])
    trades = res_trades.get("trades", [])
    if trades:
        for t in trades[:3]:
            raw_price = float(t["positionDelta"]["executionPrice"])
            raw_qty = float(t["positionDelta"]["executionQuantity"])
            print(f"Trade ID: {t.get('tradeId')}")
            print(f"  Raw Price: {raw_price}, Raw Qty: {raw_qty}")
            # Usually prices in derivative markets are scaled by 1e18 or quote token decimals?
            # Let's see: quote token is USDT (6 decimals). 
            # In perpetual contracts on Injective, the price is scaled by 1e18? Or 1e18 / 1e6 = 1e12?
            # Let's see: if raw_price is 5102000, and INJ is ~$51.02, then scaling is 1e5!
            # Wait, let's print and compare.
            print(f"  If scaled by 1e5: Price = {raw_price / 1e5:.4f}, Qty = {raw_qty}")
            print(f"  If scaled by 1e18: Price = {raw_price / 1e18:.18f}")
            print(f"  If scaled by 1e6: Price = {raw_price / 1e6:.6f}")

if __name__ == '__main__':
    asyncio.run(main())
