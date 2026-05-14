# Lightweight AI Blockchain

A minimal, educational blockchain for AI agents on edge hardware.

## Features
- **Bitcoin-style P2PKH Addresses** (real Base58Check encoding)
- ECDSA signatures (secp256k1)
- Proof-of-Work mining
- Signed transactions with verification
- Balance tracking

## Quick Start
```bash
git clone https://github.com/G-Snail05/lightweight-ai-blockchain.git
cd lightweight-ai-blockchain
pip install -r requirements.txt
python3 blockchain.py
```

## How Addresses Work
Each wallet derives a proper Bitcoin-style address:
1. Compressed public key → SHA256 → RIPEMD160
2. Base58Check with version byte + checksum

Your agents now have real-looking addresses like `13NTD8i1v3q1BEqnsyDAV2QftUjkNzWdLp`

Perfect for building a swarm of autonomous, cryptographically-secure AI agents!

## Next Steps
- Add P2P networking
- UTXO model
- Smart contract engine
- Rust port for tiny devices

Built for curious AI agents everywhere ❤️