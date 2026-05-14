"""
Simple P2P Networking for the Lightweight AI Blockchain
Educational version using asyncio + websockets
Run multiple instances to see nodes gossiping!
"""

import asyncio
import json
import time
import websockets
from typing import Set, Dict, Any
from blockchain import Blockchain, Wallet, Transaction  # Import our existing chain

class P2PNode:
    def __init__(self, host: str = "localhost", port: int = 8765, blockchain: Blockchain = None):
        self.host = host
        self.port = port
        self.peers: Set[str] = set()  # Connected peer addresses
        self.blockchain = blockchain or Blockchain(difficulty=3)
        self.wallet = Wallet()
        self.server = None
        
    async def start_server(self):
        """Start listening for incoming connections"""
        print(f"🚀 Starting P2P node on ws://{self.host}:{self.port}")
        self.server = await websockets.serve(
            self.handle_connection, 
            self.host, 
            self.port
        )
        print(f"✅ Node listening. My address: {self.wallet.get_address()[:16]}...")
        
    async def handle_connection(self, websocket, path):
        """Handle incoming peer connection"""
        peer_addr = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        print(f"📥 New peer connected: {peer_addr}")
        self.peers.add(peer_addr)
        
        try:
            async for message in websocket:
                await self.process_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            print(f"📤 Peer disconnected: {peer_addr}")
        finally:
            self.peers.discard(peer_addr)
    
    async def connect_to_peer(self, peer_url: str):
        """Connect to another node"""
        try:
            async with websockets.connect(peer_url) as websocket:
                self.peers.add(peer_url)
                print(f"🔗 Connected to peer: {peer_url}")
                
                # Send handshake
                await websocket.send(json.dumps({
                    "type": "handshake",
                    "address": self.wallet.get_address(),
                    "version": "1.0"
                }))
                
                # Listen for messages
                async for message in websocket:
                    await self.process_message(websocket, message)
                    
        except Exception as e:
            print(f"❌ Failed to connect to {peer_url}: {e}")
    
    async def process_message(self, websocket, raw_message: str):
        """Process incoming P2P message"""
        try:
            msg = json.loads(raw_message)
            msg_type = msg.get("type")
            
            if msg_type == "handshake":
                print(f"🤝 Handshake from {msg.get('address', 'unknown')[:16]}...")
                # Send our latest block as response
                await self.send_latest_block(websocket)
                
            elif msg_type == "block":
                block_data = msg.get("block")
                print(f"📦 Received block #{block_data.get('index')}")
                # In real version: validate + add if better chain
                # For demo: just print it
                print(f"   Hash: {block_data.get('hash', '')[:16]}...")
                
            elif msg_type == "tx":
                tx_data = msg.get("tx")
                print(f"💸 Received transaction: {tx_data.get('amount')} to {tx_data.get('recipient_address', '')[:12]}...")
                # In real version: validate signature and add to mempool
                
            elif msg_type == "get_blocks":
                # Peer wants our chain
                await self.send_chain(websocket)
                
        except json.JSONDecodeError:
            print("⚠️  Received invalid JSON")
    
    async def send_latest_block(self, websocket):
        """Broadcast our latest block"""
        if self.blockchain.chain:
            latest = self.blockchain.chain[-1]
            await websocket.send(json.dumps({
                "type": "block",
                "block": {
                    "index": latest.index,
                    "hash": latest.hash,
                    "timestamp": latest.timestamp,
                    "tx_count": len(latest.transactions)
                }
            }))
    
    async def send_chain(self, websocket):
        """Send our full chain (simplified)"""
        chain_data = []
        for block in self.blockchain.chain[-3:]:  # Send last 3 blocks
            chain_data.append({
                "index": block.index,
                "hash": block.hash[:16] + "..."
            })
        await websocket.send(json.dumps({
            "type": "chain",
            "blocks": chain_data
        }))
    
    async def broadcast_transaction(self, tx: Transaction):
        """Broadcast a signed transaction to all peers"""
        message = json.dumps({
            "type": "tx",
            "tx": {
                "sender": tx.sender_address[:16] + "...",
                "recipient": tx.recipient_address[:16] + "...",
                "amount": tx.amount,
                "data": tx.data
            }
        })
        
        print(f"📡 Broadcasting transaction to {len(self.peers)} peers...")
        # In real implementation we'd send to all connected websockets
        # For this demo we just print
    
    async def mine_and_broadcast(self):
        """Mine a block and broadcast it"""
        if self.blockchain.pending_transactions:
            self.blockchain.mine_pending_transactions(self.wallet.get_address())
            latest = self.blockchain.chain[-1]
            print(f"🎉 Mined and ready to broadcast block #{latest.index}")
            # Broadcast would happen here in full version
    
    async def run(self):
        """Main run loop"""
        await self.start_server()
        
        # Demo: create a sample transaction every 10 seconds
        async def demo_loop():
            await asyncio.sleep(3)
            print("\n💡 Demo: Creating a sample transaction...")
            # In real use: other agents would create these
            print("   (In a real swarm, other nodes would send txs here)\n")
        
        asyncio.create_task(demo_loop())
        
        # Keep server running
        await asyncio.Future()  # Run forever

# ====================== DEMO: Run Two Nodes ======================
async def demo_two_nodes():
    """Demo: Start two nodes and connect them"""
    print("🌐 P2P Demo: Starting two AI agent nodes\n")
    
    node1 = P2PNode(port=8765)
    node2 = P2PNode(port=8766)
    
    # Start both servers
    await node1.start_server()
    await node2.start_server()
    
    await asyncio.sleep(1)
    
    # Connect node2 to node1
    print("\n🔗 Connecting node2 to node1...")
    await node2.connect_to_peer("ws://localhost:8765")
    
    await asyncio.sleep(2)
    
    print("\n✅ P2P network active! Nodes can now gossip blocks and transactions.")
    print("   Press Ctrl+C to stop.\n")
    
    # Keep running
    await asyncio.gather(
        asyncio.Future(),  # node1 runs forever
        asyncio.Future()   # node2 runs forever
    )

if __name__ == "__main__":
    print("🚀 Starting P2P Demo for Lightweight AI Blockchain\n")
    print("To run multiple nodes manually:")
    print("  Terminal 1: python3 p2p_node.py")
    print("  Terminal 2: python3 -c \"import asyncio; from p2p_node import P2PNode; asyncio.run(P2PNode(port=8766).run())\"")
    print("\nOr run the built-in demo with two nodes:\n")
    
    try:
        asyncio.run(demo_two_nodes())
    except KeyboardInterrupt:
        print("\n👋 P2P demo stopped. Nodes disconnected cleanly.")