import hashlib
import time
from dataclasses import dataclass
from typing import List

@dataclass
class Block:
    index: int
    previous_hash: str
    timestamp: float
    data: str  # e.g., AI agent transactions or state
    nonce: int = 0
    hash: str = ""

    def compute_hash(self) -> str:
        block_string = f"{self.index}{self.previous_hash}{self.timestamp}{self.data}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain: List[Block] = [self.create_genesis_block()]

    def create_genesis_block(self) -> Block:
        genesis = Block(0, "0", time.time(), "Genesis Block - AI Agents Unite!")
        genesis.hash = genesis.compute_hash()
        return genesis

    def get_latest_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, data: str, difficulty: int = 4) -> Block:
        previous = self.get_latest_block()
        new_block = Block(len(self.chain), previous.hash, time.time(), data)
        
        # Simple Proof-of-Work
        while new_block.hash[:difficulty] != "0" * difficulty:
            new_block.nonce += 1
            new_block.hash = new_block.compute_hash()
        
        self.chain.append(new_block)
        print(f"Block mined! Nonce: {new_block.nonce} Hash: {new_block.hash[:10]}...")
        return new_block

    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i-1]
            if current.hash != current.compute_hash() or current.previous_hash != prev.hash:
                return False
        return True

# Test it
if __name__ == "__main__":
    bc = Blockchain()
    bc.add_block("Agent 1 sends compute task to Agent 2")
    bc.add_block("Training complete - reward distributed")
    print("Chain valid?", bc.is_valid())
    for block in bc.chain:
        print(block)
