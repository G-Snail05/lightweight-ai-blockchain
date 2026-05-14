import hashlib
import time
from dataclasses import dataclass, field
from typing import List, Optional
import ecdsa
from ecdsa import SigningKey, VerifyingKey, SECP256k1
import json

# ====================== ECDSA WALLET ======================
class Wallet:
    """Simple ECDSA wallet using secp256k1 (Bitcoin curve)"""
    def __init__(self):
        self.private_key: SigningKey = SigningKey.generate(curve=SECP256k1)
        self.public_key: VerifyingKey = self.private_key.get_verifying_key()
    
    def get_public_key_hex(self) -> str:
        return self.public_key.to_string().hex()
    
    def sign(self, message: str) -> str:
        """Sign a message and return hex signature"""
        message_hash = hashlib.sha256(message.encode()).digest()
        signature = self.private_key.sign(message_hash)
        return signature.hex()
    
    @staticmethod
    def verify(signature_hex: str, message: str, public_key_hex: str) -> bool:
        """Verify signature"""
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
    sender_pubkey: str      # hex public key of sender
    recipient: str          # could be pubkey or address
    amount: float
    data: str = ""
    signature: Optional[str] = None  # hex signature
    timestamp: float = field(default_factory=time.time)
    
    def to_message(self) -> str:
        """Create canonical string for signing"""
        tx_dict = {
            "sender": self.sender_pubkey,
            "recipient": self.recipient,
            "amount": self.amount,
            "data": self.data,
            "timestamp": self.timestamp
        }
        return json.dumps(tx_dict, sort_keys=True)
    
    def sign(self, wallet: Wallet):
        """Sign this transaction with wallet"""
        if wallet.get_public_key_hex() != self.sender_pubkey:
            raise ValueError("Wallet public key does not match sender")
        self.signature = wallet.sign(self.to_message())
    
    def is_valid(self) -> bool:
        """Verify the signature"""
        if not self.signature:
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
        # Convert transactions to serializable form
        tx_list = []
        for tx in self.transactions:
            tx_dict = {
                "sender": tx.sender_pubkey,
                "recipient": tx.recipient,
                "amount": tx.amount,
                "data": tx.data,
                "signature": tx.signature,
                "timestamp": tx.timestamp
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
            sender_pubkey="GENESIS",
            recipient="AI Agents Network",
            amount=0,
            data="Genesis Block - Welcome to the Lightweight AI Blockchain!"
        )
        genesis = Block(0, "0", time.time(), [genesis_tx])
        genesis.hash = genesis.compute_hash()
        return genesis
    
    def get_latest_block(self) -> Block:
        return self.chain[-1]
    
    def add_transaction(self, tx: Transaction):
        if tx.is_valid():
            self.pending_transactions.append(tx)
            print(f"✅ Transaction added: {tx.amount} from {tx.sender_pubkey[:16]}...")
        else:
            print("❌ Invalid transaction signature - rejected!")
    
    def mine_pending_transactions(self, miner_address: str):
        if not self.pending_transactions:
            print("No transactions to mine.")
            return
        
        # Add mining reward (simple)
        reward_tx = Transaction(
            sender_pubkey="NETWORK",
            recipient=miner_address,
            amount=10.0,
            data="Mining Reward"
        )
        self.pending_transactions.append(reward_tx)
        
        new_block = Block(
            len(self.chain),
            self.get_latest_block().hash,
            time.time(),
            self.pending_transactions.copy()
        )
        
        # Proof of Work
        print(f"⛏️  Mining block {new_block.index} with {len(new_block.transactions)} txs...")
        while new_block.hash[:self.difficulty] != "0" * self.difficulty:
            new_block.nonce += 1
            new_block.hash = new_block.compute_hash()
        
        self.chain.append(new_block)
        self.pending_transactions = []
        print(f"🎉 Block mined! Hash: {new_block.hash[:16]}... Nonce: {new_block.nonce}")
    
    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i-1]
            
            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != prev.hash:
                return False
            
            # Verify all transactions in block
            for tx in current.transactions:
                if tx.sender_pubkey != "GENESIS" and tx.sender_pubkey != "NETWORK":
                    if not tx.is_valid():
                        return False
        return True
    
    def get_balance(self, pubkey: str) -> float:
        balance = 0.0
        for block in self.chain:
            for tx in block.transactions:
                if tx.recipient == pubkey:
                    balance += tx.amount
                if tx.sender_pubkey == pubkey:
                    balance -= tx.amount
        return balance

# ====================== DEMO ======================
if __name__ == "__main__":
    print("🚀 Starting Lightweight AI Blockchain with ECDSA Signatures\n")
    
    # Create wallets for AI agents
    agent1 = Wallet()
    agent2 = Wallet()
    print(f"Agent 1 Public Key: {agent1.get_public_key_hex()[:32]}...")
    print(f"Agent 2 Public Key: {agent2.get_public_key_hex()[:32]}...\n")
    
    # Create blockchain
    bc = Blockchain(difficulty=3)  # Lower difficulty for demo
    
    # Create and sign a transaction
    tx1 = Transaction(
        sender_pubkey=agent1.get_public_key_hex(),
        recipient=agent2.get_public_key_hex(),
        amount=5.0,
        data="AI training data transfer"
    )
    tx1.sign(agent1)
    print(f"Transaction signed: {tx1.signature[:32]}...\n")
    
    # Add to chain
    bc.add_transaction(tx1)
    bc.mine_pending_transactions(agent1.get_public_key_hex())
    
    # Another transaction
    tx2 = Transaction(
        sender_pubkey=agent2.get_public_key_hex(),
        recipient=agent1.get_public_key_hex(),
        amount=2.5,
        data="Model weights shared"
    )
    tx2.sign(agent2)
    bc.add_transaction(tx2)
    bc.mine_pending_transactions(agent2.get_public_key_hex())
    
    # Check validity and balances
    print(f"\nChain valid? {bc.is_valid()}")
    print(f"Agent 1 balance: {bc.get_balance(agent1.get_public_key_hex())}")
    print(f"Agent 2 balance: {bc.get_balance(agent2.get_public_key_hex())}")
    
    print("\n✅ Demo complete! Your AI agents can now sign and verify transactions securely.")