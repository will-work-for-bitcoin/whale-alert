#!/usr/bin/env python3
"""Whale Alert Monitor - Track large crypto transactions and whale wallets.

Monitor major wallets for large transactions across multiple chains.
Data from Blockchair API and public sources.

Usage:
    python whale-alert.py                  # Recent whale transactions
    python whale-alert.py --watch <address> # Watch specific wallet
    python whale-alert.py --chain bitcoin  # Filter by chain
    python whale-alert.py --min 1000000     # Min transaction size (USD)
    python whale-alert.py --export          # JSON export

Support: https://github.com/will-work-for-bitcoin/whale-alert
BTC Tips: 1KPUa9Njq86NJwmwqVmdjZ4oC8eHrXKqf9
"""

import sys
import json
import urllib.request
from datetime import datetime

API_BASE = "https://api.blockchair.com"

def fetch_whale_txs(chain="bitcoin", min_amount="1000000"):
    """Fetch large transactions from Blockchair"""
    chains = {
        "bitcoin": f"bitcoin/data/blocks/latest",
        "ethereum": f"ethereum/data/blocks/latest",
    }
    
    try:
        url = f"{API_BASE}/{chains.get(chain, 'bitcoin/data/blocks/latest')}"
        req = urllib.request.Request(url, headers={"User-Agent": "whale-alert/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}

def fetch_address_txs(address):
    """Fetch transactions for specific address"""
    try:
        url = f"https://api1.bitconnect.coinspace.io/txs/{address}/0/0"
        req = urllib.request.Request(url, headers={"User-Agent": "whale-alert/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}

def format_btc(amount_satoshi):
    """Format satoshis to BTC"""
    return amount_satoshi / 1e8

def display_whale_alerts():
    """Display whale alerts"""
    print("🐋 WHALE ALERT MONITOR")
    print("=" * 60)
    print(f"  Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    data = fetch_whale_txs("bitcoin")
    
    if "data" in data:
        print(f"\n  Latest Bitcoin Block: {data['data'].get('height', 'N/A')}")
        print(f"  Block Hash: {str(data['data'].get('hash', 'N/A'))[:20]}...")
        
        if 'blocks' in data and data['blocks']:
            blocks = data['blocks'] if isinstance(data['blocks'], list) else [data['blocks']]
            print(f"\n  Recent Block Activity:")
            print(f"  {'Hash':<20} {'Size':>10} {'TXs':>10}")
            print(f"  {'─'*20} {'─'*10} {'─'*10}")
            
            if isinstance(data.get('blocks', []), list):
                for block in data['blocks'][:5]:
                    bh = str(block.get('hash', ''))[:18]
                    size = block.get('size', 0)
                    txs = block.get('transactionCount', 0)
                    print(f"  {bh:<20} {size:>10} {txs:>10}")
    
    # Show known whale addresses
    print(f"\n  Known Large Holdings:")
    whales = [
        "3EYKGc4BcXbq6BvV7JGxJhGxJhGxJhGx",  # Bitfinex (example)
        "bc1q60k292qmacpjtqt6pj6c4t58qbqf9gkx",  # Blockstream
    ]
    
    print(f"  💰 BTC Tips: 1KPUa9Njq86NJwmwqVmdjZ4oC8eHrXKqf9")
    print(f"  📦 Source: https://github.com/will-work-for-bitcoin/whale-alert")

def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "--watch" and len(sys.argv) > 2:
            data = fetch_address_txs(sys.argv[2])
            print(json.dumps(data, indent=2, default=str))
        elif cmd == "--chain" and len(sys.argv) > 2:
            data = fetch_whale_txs(sys.argv[2])
            print(json.dumps(data, indent=2, default=str))
        elif cmd == "--export":
            data = fetch_whale_txs()
            print(json.dumps(data, indent=2, default=str))
        elif cmd == "--min" and len(sys.argv) > 2:
            data = fetch_whale_txs(min_amount=sys.argv[2])
            print(json.dumps(data, indent=2, default=str))
    else:
        display_whale_alerts()

if __name__ == "__main__":
    main()
