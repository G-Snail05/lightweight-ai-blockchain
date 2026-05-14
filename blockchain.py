import hashlib
import time
from dataclasses import dataclass, field
from typing import List, Optional
import ecdsa
from ecdsa import SigningKey, VerifyingKey, SECP256k1
import json

# ====================== BASE58 (Pure Python - Bitcoin style) ======================
BASE58_ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

def base58_encode(data: bytes) -> str:
    """Bitcoin-style base58 encoding"""
    if not data:
        return ''
    leading_zeros = 0
    for byte in data:
        if byte == 0:
            leading_zeros += 1
        else:
            break
    num = int.from_bytes(data, 'big')
    encoded = ''
    while num > 0:
        num, remainder = divmod(num, 58)
        encoded = BASE58_ALPHABET[remainder] + encoded
    return '1' * leading_zeros + encoded

def base58_check_encode(version: int, payload: bytes) -> str:
    """Base58Check encoding with checksum"""
    versioned = bytes([version]) + payload
    checksum = hashlib.sha256(hashlib.sha256(versioned).digest()).digest()[:4]
    return base58_encode(versioned + checksum)

# ====================== WALLET WITH ADDRESSES ======================
class Wallet:
    """ECDSA wallet with Bitcoin-style P2PKH addresses"""
    def __init__(self):
        self.private_key: SigningKey = SigningKey.generate(curve=SECP256k1)
        self.public_key: VerifyingKey = self.private_key.get_verifying_key()
        self._address: Optional[str] = None
    
    def get_public_key_hex(self, compressed: bool = True) -> str:
        if compressed:
            return self.public_key.to_string("compressed").hex()
        return self.public_key.to_string().hex()
    
    def get_address(self) -> str:
        if self._address:
            return self._address
        pubkey_bytes = bytes.fromhex(self.get_public_key_hex(compressed=True))
        sha256_hash = hashlib.sha256(pubkey_bytes).digest()
        ripemd160 = hashlib.new('ripemd160', sha256_hash).digest()
        self._address = base58_check_encode(0x00, ripemd160)
        return self._address
    
    def sign(self, message: str) -> str:
        message_hash = hashlib.sha256(message.encode()).digest()
        signature = self.private_key.sign(message_hash)
        return signature.hex()
    
    @staticmethod
    def verify(signature_hex: str, message: str, public_key_hex: str) -> bool:
        try:
            message_hash = hashlib.sha256(message.encode()).digest()
            signature = bytes.fromhex(signature_hex)
            public_key = VerifyingKey.from_string(bytes.fromhex(public_key_hex), curve=SECP256k1)
            return public_key.verify(signature, message_hash)
        except Exception:
            return False

# ====================== TRANSACTION ======================
@dataclass
class Transaction:
    sender_address: str
    recipient_address: str
    amount: float
    data: str = ""
    signature: Optional[str] = None
    timestamp: float = field(default_factory=time.time)
    sender_pubkey: Optional[str] = None
    
    def to_message(self) -> str:
        tx_dict = {
            "sender": self.sender_address,
            "recipient": self.recipient_address,
            "amount": self.amount,
            "data": self.data,
            "timestamp": self.timestamp
        }
        return json.dumps(tx_dict, sort_keys=True)
    
    def sign(self, wallet: Wallet):
        if wallet.get_address() != self.sender_address:
            raise ValueError("Wallet address does not match sender_address")
        self.sender_pubkey = wallet.get_public_key_hex(compressed=True)
        self.signature = wallet.sign(self.to_message())
    
    def is_valid(self) -> bool:
        if not self.signature or not self.sender_pubkey:
            return False
        return Wallet.verify(self.signature, self.to_message(), self.sender_pubkey)

# ====================== BLOCK ======================
@dataclass
class Block:
    index: int
    previous_hash: str
    timestamp: float
    transactions: List[Transaction]
    nonce: int = 0
    hash: str = ""
    
    def compute_hash(self) -> str:
        tx_list = []
        for tx in self.transactions:
            tx_dict = {
                "sender": tx.sender_address,
                "recipient": tx.recipient_address,
                "amount": tx.amount,
                "data": tx.data,
                "signature": tx.signature,
                "timestamp": tx.timestamp,
                "sender_pubkey": tx.sender_pubkey
            }
            tx_list.append(tx_dict)
        block_string = json.dumps({
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "transactions": tx_list,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

# ====================== BLOCKCHAIN ======================
class Blockchain:
    def __init__(self, difficulty: int = 4):
        self.chain: List[Block] = [self.create_genesis_block()]
        self.difficulty = difficulty
        self.pending_transactions: List[Transaction] = []
    
    def create_genesis_block(self) -> Block:
        genesis_tx = Transaction(
            sender_address="GENESIS",
            recipient_address="AI Agents Network",
            amount=0,
            data="Genesis Block - Welcome to the Lightweight AI Blockchain with Addresses!"
        )
        genesis = Block(0, "0", time.time(), [genesis_tx])
        genesis.hash = genesis.compute_hash()
        return genesis
    
    def get_latest_block(self) -> Block:
        return self.chain[-1]
    
    def add_transaction(self, tx: Transaction):
        if tx.is_valid():
            self.pending_transactions.append(tx)
            print(f"✅ Tx added: {tx.amount} {tx.sender_address[:12]}... → {tx.recipient_address[:12]}...")
        else:
            print("❌ Invalid signature - transaction rejected!")
    
    def mine_pending_transactions(self, miner_address: str):
        if not self.pending_transactions:
            print("No pending transactions.")
            return
        reward_tx = Transaction(
            sender_address="NETWORK",
            recipient_address=miner_address,
            amount=10.0,
            data="Block Reward"
        )
        self.pending_transactions.append(reward_tx)
        new_block = Block(
            len(self.chain),
            self.get_latest_block().hash,
            time.time(),
            self.pending_transactions.copy()
        )
        print(f"⛏️  Mining block #{new_block.index} ({len(new_block.transactions)} txs)...")
        while new_block.hash[:self.difficulty] != "0" * self.difficulty:
            new_block.nonce += 1
            new_block.hash = new_block.compute_hash()
        self.chain.append(new_block)
        self.pending_transactions = []
        print(f"🎉 Mined! Hash: {new_block.hash[:16]}... Nonce: {new_block.nonce}")
    
    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i-1]
            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != prev.hash:
                return False
            for tx in current.transactions:
                if tx.sender_address not in ["GENESIS", "NETWORK"]:
                    if not tx.is_valid():
                        return False
        return True
    
    def get_balance(self, address: str) -> float:
        balance = 0.0
        for block in self.chain:
            for tx in block.transactions:
                if tx.recipient_address == address:
                    balance += tx.amount
                if tx.sender_address == address:
                    balance -= tx.amount
        return round(balance, 8)

# ====================== DEMO ======================
if __name__ == "__main__":
    print("🚀 Lightweight AI Blockchain with Bitcoin-Style Addresses\n")
    agent1 = Wallet()
    agent2 = Wallet()
    print(f"Agent 1 Address: {agent1.get_address()}")
    print(f"Agent 2 Address: {agent2.get_address()}\n")
    bc = Blockchain(difficulty=3)
    tx1 = Transaction(
        sender_address=agent1.get_address(),
        recipient_address=agent2.get_address(),
        amount=5.0,
        data="Training dataset shard #42"
    )
    tx1.sign(agent1)
    bc.add_transaction(tx1)
    bc.mine_pending_transactions(agent1.get_address())
    tx2 = Transaction(
        sender_address=agent2.get_address(),
        recipient_address=agent1.get_address(),
        amount=2.0,
        data="Model checkpoint v3.1"
    )
    tx2.sign(agent2)
    bc.add_transaction(tx2)
    bc.mine_pending_transactions(agent2.get_address())
    print(f"\nChain valid? {bc.is_valid()}")
    print(f"Agent 1 balance: {bc.get_balance(agent1.get_address())}")
    print(f"Agent 2 balance: {bc.get_balance(agent2.get_address())}")
    print("\n✅ Addresses added! Your agents now have proper Bitcoin-style P2PKH addresses.")