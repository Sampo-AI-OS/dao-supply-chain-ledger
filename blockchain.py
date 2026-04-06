"""
Optional blockchain anchoring for Supply Chain Audit Ledger.

Modes:
  - live: ETH_PROVIDER_URI is configured and reachable
  - simulated: default public-edition mode using salted SHA-256 hashes
"""

import hashlib
import logging
import os
import uuid

logger = logging.getLogger(__name__)


def _sha256_hash(data: str) -> str:
    salt = str(uuid.uuid4())
    return "0x" + hashlib.sha256(f"{data}{salt}".encode()).hexdigest()


class BlockchainService:
    def __init__(self):
        self._web3 = None
        self._contract = None
        self.mode = "simulated"
        self._try_connect()

    def _try_connect(self) -> None:
        provider_uri = os.getenv("ETH_PROVIDER_URI", "")
        if not provider_uri:
            logger.info("[Blockchain] No ETH_PROVIDER_URI set, using simulated mode")
            return

        try:
            from web3 import Web3

            web3_client = Web3(Web3.HTTPProvider(provider_uri))
            if not web3_client.is_connected():
                logger.warning("[Blockchain] Provider configured but unreachable, using simulated mode")
                return

            self._web3 = web3_client
            self.mode = "live"

            contract_address = os.getenv("BLOCKCHAIN_CONTRACT_ADDRESS", "")
            if contract_address:
                abi = [
                    {
                        "inputs": [{"internalType": "string", "name": "dataHash", "type": "string"}],
                        "name": "storeHash",
                        "outputs": [],
                        "stateMutability": "nonpayable",
                        "type": "function",
                    }
                ]
                self._contract = web3_client.eth.contract(address=Web3.to_checksum_address(contract_address), abi=abi)
        except Exception as error:
            logger.warning("[Blockchain] Connection error: %s. Using simulated mode", error)

    @property
    def is_live(self) -> bool:
        return self.mode == "live"

    def status(self) -> dict:
        return {
            "mode": self.mode,
            "connected": self.is_live,
            "network": str(self._web3.eth.chain_id) if self._web3 else None,
            "provider": os.getenv("ETH_PROVIDER_URI", ""),
        }

    def record_event(self, event_id: str, product_id: str) -> tuple[str, bool]:
        payload = f"event:{event_id}|product:{product_id}"

        if not self.is_live or self._contract is None or self._web3 is None:
            return _sha256_hash(payload), True

        try:
            private_key = os.getenv("BLOCKCHAIN_PRIVATE_KEY", "")
            if not private_key:
                logger.warning("[Blockchain] No private key configured, using simulated mode")
                return _sha256_hash(payload), True

            account = self._web3.eth.account.from_key(private_key)
            nonce = self._web3.eth.get_transaction_count(account.address)
            tx = self._contract.functions.storeHash(payload).build_transaction(
                {"from": account.address, "nonce": nonce, "gas": 100_000}
            )
            signed = self._web3.eth.account.sign_transaction(tx, private_key)
            tx_hash = self._web3.eth.send_raw_transaction(signed.raw_transaction)
            receipt = self._web3.eth.wait_for_transaction_receipt(tx_hash, timeout=30)
            return receipt.transactionHash.hex(), False
        except Exception as error:
            logger.error("[Blockchain] TX failed: %s. Using simulated mode", error)
            return _sha256_hash(payload), True


blockchain_service = BlockchainService()
