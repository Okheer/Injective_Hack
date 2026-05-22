import asyncio
from pyinjective.indexer_client import IndexerClient
from pyinjective.core.network import Network
from pyinjective.client.model.pagination import PaginationOption

async def main():
    network = Network.mainnet()
    client = IndexerClient(network)
    market_id = "0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963"
    
    print("Test 1: Fetching 500 trades with PaginationOption...")
    try:
        pagination = PaginationOption(limit=500)
        res = await client.fetch_derivative_trades(market_ids=[market_id], pagination=pagination)
        trades = res.get("trades", [])
        print(f"Fetched {len(trades)} trades.")
        
        # Analyze types
        types = {}
        for t in trades:
            ttype = t.get("tradeExecutionType", "unknown")
            types[ttype] = types.get(ttype, 0) + 1
        print("Trade types found:", types)
        
        # Prices list
        prices = []
        for t in trades:
            if "positionDelta" in t and "executionPrice" in t["positionDelta"]:
                prices.append(float(t["positionDelta"]["executionPrice"]) / 1e6)
                
        unique_prices = set(prices)
        print(f"Unique prices in 500 trades: {len(unique_prices)}")
        
        # Check non-liquidation trades if any
        non_liq_prices = []
        for t in trades:
            if t.get("tradeExecutionType") != "marketLiquidation":
                if "positionDelta" in t and "executionPrice" in t["positionDelta"]:
                    non_liq_prices.append(float(t["positionDelta"]["executionPrice"]) / 1e6)
        print(f"Non-liquidation trades count: {len(non_liq_prices)}")
        print(f"Unique prices in non-liquidation: {len(set(non_liq_prices))}")
        
    except Exception as e:
        print("Error in Test 1:", e)
        
    print("\nTest 2: Try fetching trades with execution_types=['market', 'limit']...")
    try:
        res = await client.fetch_derivative_trades(market_ids=[market_id], execution_types=["market", "limit"])
        trades = res.get("trades", [])
        print(f"Fetched {len(trades)} trades with execution_types filter.")
        if trades:
            print("First trade type:", trades[0].get("tradeExecutionType"))
    except Exception as e:
        print("Error in Test 2:", e)

if __name__ == '__main__':
    asyncio.run(main())
