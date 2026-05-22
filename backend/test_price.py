import asyncio
from pyinjective.indexer_client import IndexerClient
from pyinjective.core.network import Network

async def main():
    network = Network.mainnet()
    client = IndexerClient(network)
    
    market_id = "0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963"
    
    print("Fetching INJ/USDT PERP orderbook...")
    try:
        r = await client.fetch_derivative_orderbook_v2(market_id=market_id, depth=2)
        bids = r.get("orderbook", {}).get("bids", [])
        asks = r.get("orderbook", {}).get("asks", [])
        print("Bids:")
        for b in bids:
            print(f"  Price: {b.get('price')}, Quantity: {b.get('quantity')}")
        print("Asks:")
        for a in asks:
            print(f"  Price: {a.get('price')}, Quantity: {a.get('quantity')}")
    except Exception as e:
        print("Error fetching orderbook:", e)

if __name__ == '__main__':
    asyncio.run(main())
