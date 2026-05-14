# Lightweight AI Blockchain

A minimal, educational blockchain for AI agents on edge hardware (Mac, iPhone, Raspberry Pi).

## Features
- **Bitcoin-style P2PKH Addresses**
- ECDSA signatures (secp256k1)
- Proof-of-Work mining
- **P2P Networking** (asyncio + websockets)
- Signed transactions + balance tracking

## Quick Start
```bash
git clone https://github.com/G-Snail05/lightweight-ai-blockchain.git
cd lightweight-ai-blockchain
pip install -r requirements.txt
python3 blockchain.py          # Basic chain demo
python3 p2p_node.py            # P2P networking demo
```

## How P2P Works (Simple Explanation)
1. **Nodes** = your AI agents running the blockchain
2. Each node starts a WebSocket server (port 8765+)
3. Nodes connect to each other (handshake)
4. They **gossip**:
   - New transactions
   - New blocks
   - Chain requests
5. Longest valid chain wins (just like Bitcoin)

This is a simplified educational version. Real Bitcoin uses TCP + custom binary protocol.

## Run Multiple Nodes
Open two terminals:
```bash
# Terminal 1
python3 p2p_node.py

# Terminal 2 (different port)
python3 -c "import asyncio; from p2p_node import P2PNode; n = P2PNode(port=8766); asyncio.run(n.run())"
```

Then in Terminal 2, connect:
```python
await n.connect_to_peer("ws://localhost:8765")
```

## Next Steps
- Full block validation on receive
- Persistent peer list + discovery
- Encrypted connections (TLS)
- Rust version for tiny devices

Built for swarms of autonomous AI agents ❤️