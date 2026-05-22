import asyncio
from pyinjective.indexer_client import IndexerClient
from pyinjective.core.network import Network

async def main():
    network = Network.mainnet()
    client = IndexerClient(network)
    
    market_id = "0x9b9980167ecc3645ff1a5517886652d94a0825e54a77d2057cbbe3ebee015963" # INJ/USDT PERP on Mainnet
    
    print("Fetching funding rates from Mainnet Indexer...")
    try:
        res = await client.fetch_funding_rates(market_id=market_id)
        rates = res.get("fundingRates", [])
        print(f"Fetched {len(rates)} funding rates.")
        if rates:
            print("Latest funding rate:")
            print(rates[0])
    except Exception as e:
        print("Error fetching funding rates:", e)
        
    print("\nFetching derivative trades from Mainnet Indexer...")
    try:
        res = await client.fetch_derivative_trades(market_ids=[market_id])
        trades = res.get("trades", [])
        print(f"Fetched {len(trades)} trades.")
        if trades:
            print("Latest trade price and details:")
            print(trades[0])
    except Exception as e:
        print("Error fetching trades:", e)

if __name__ == '__main__':
    asyncio.run(main())
