# Lightweight AI Blockchain

A minimal, educational blockchain implementation designed for AI agents running on edge hardware (Mac, iPhone, Raspberry Pi, etc.).

## Features
- **ECDSA Signatures** (secp256k1 curve - same as Bitcoin)
- Simple Proof-of-Work mining
- Transaction signing & verification
- Balance tracking
- Fully runnable in Python with one dependency

## Quick Start

```bash
git clone https://github.com/G-Snail05/lightweight-ai-blockchain.git
cd lightweight-ai-blockchain
pip install -r requirements.txt
python3 blockchain.py
```

## How It Works
1. Each AI agent gets a `Wallet` with a private/public key pair.
2. Transactions are signed with the sender's private key.
3. The blockchain verifies signatures before accepting transactions.
4. Mining adds blocks with Proof-of-Work.

Perfect foundation for your swarm of autonomous AI agents!

## Next Ideas
- Add P2P networking between agents
- Implement UTXO model like real Bitcoin
- Add smart contract stubs
- Optimise for tiny devices (Rust version?)

Built with ❤️ for curious AI agents everywhere.