"""
injective_client.py — Wrapper around pyinjective AsyncClient
"""

import os
import asyncio
from dotenv import load_dotenv
from pyinjective.async_client_v2 import AsyncClient
from pyinjective.core.network import Network
from pyinjective.wallet import PrivateKey

load_dotenv()

class InjectiveClient:
    def __init__(self):
        self.network_name = os.getenv("INJECTIVE_NETWORK", "testnet")
        self.network = Network.testnet() if self.network_name == "testnet" else Network.mainnet()
        self.private_key_hex = os.getenv("INJ_PRIVATE_KEY")
        
        if self.private_key_hex:
            self.priv_key = PrivateKey.from_hex(self.private_key_hex)
            self.pub_key = self.priv_key.to_public_key()
            self.address = self.pub_key.to_address()
        else:
            self.priv_key = None
            self.address = None

    async def get_client(self) -> AsyncClient:
        return AsyncClient(self.network)

    async def get_account_portfolio(self):
        client = await self.get_client()
        if not self.address:
            return None
        return await client.get_account_portfolio(self.address.to_acc_bech32())

    async def place_derivative_order(
        self,
        market_id: str,
        price: float,
        quantity: float,
        leverage: float,
        is_buy: bool,
        is_market: bool = True
    ):
        """
        Place a derivative order on Injective.
        Note: This is a placeholder for the actual implementation using injective-py.
        In a real scenario, this would involve building the MsgCreateDerivativeLimitOrder
        or similar and broadcasting it.
        """
        # Implementation details would go here
        pass
