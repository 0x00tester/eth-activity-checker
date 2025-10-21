#!/usr/bin/env python3
"""
eth-activity-checker
Simple on-chain activity checker for Ethereum addresses using Etherscan API.

Author: untuk tugas Discord Linera
Commit message suggested: "Initial commit: Eth on-chain activity checker using Etherscan API"
"""

import os
import requests
import datetime

ETHERSCAN_API = os.getenv("VZFDUWB3YGQ1YCDKTCU1D6DDSS")  # simpan API key di env var

if not ETHERSCAN_API:
    print("⚠️  Environment variable ETHERSCAN_API_KEY tidak ditemukan.")
    print("   (Baca README.md untuk cara dapatkan dan set API key.)\n")

BASE_V2 = "https://api.etherscan.io/v2/api"  # V2 base (docs Etherscan)
BASE_V1 = "https://api.etherscan.io/api"     # fallback untuk endpoint lama

def get_normal_txs(address, page=1, offset=10, startblock=0, endblock=99999999, sort="desc"):
    """Ambil transaksi 'normal' (txlist) untuk sebuah address."""
    params = {
        "module": "account",
        "action": "txlist",
        "address": address,
        "startblock": startblock,
        "endblock": endblock,
        "page": page,
        "offset": offset,
        "sort": sort,
        "apikey": ETHERSCAN_API
    }
    r = requests.get(BASE_V1, params=params, timeout=10)
    if r.status_code != 200:
        raise RuntimeError(f"Gagal request txlist: {r.status_code}")
    data = r.json()
    if data.get("status") == "1":
        return data.get("result", [])
    else:
        # bila tidak ada result, Etherscan seringkali mengembalikan status=0 dengan message
        return []

def get_erc20_txs(address, page=1, offset=10, sort="desc"):
    """Ambil transfer token ERC-20 untuk sebuah address."""
    params = {
        "module": "account",
        "action": "tokentx",
        "address": address,
        "page": page,
        "offset": offset,
        "sort": sort,
        "apikey": ETHERSCAN_API
    }
    r = requests.get(BASE_V1, params=params, timeout=10)
    if r.status_code != 200:
        raise RuntimeError(f"Gagal request tokentx: {r.status_code}")
    data = r.json()
    if data.get("status") == "1":
        return data.get("result", [])
    else:
        return []

def human_time_from_block_timestamp(ts):
    try:
        t = int(ts)
        return datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S UTC")
    except Exception:
        return str(ts)

def summarize(address):
    print(f"\n🔎 Memeriksa aktivitas on-chain untuk: {address}\n")
    try:
        txs = get_normal_txs(address, offset=5)  # ambil 5 tx terakhir
        tokens = get_erc20_txs(address, offset=5)
    except Exception as e:
        print("❌ Error saat mengambil data:", e)
        return

    print(f"• Jumlah transaksi (lihat hasil terbatas): {len(txs)} (menampilkan terbaru dulu)\n")
    if txs:
        latest = txs[0]
        status = "Success" if latest.get("isError") == "0" else "Failed"
        value_eth = int(latest.get("value", "0")) / 1e18
        time_human = human_time_from_block_timestamp(latest.get("timeStamp", "0"))
        print("— Transaksi terbaru —")
        print(f"  Hash: {latest.get('hash')}")
        print(f"  Dari: {latest.get('from')}")
        print(f"  Ke  : {latest.get('to')}")
        print(f"  Nilai: {value_eth:.6f} ETH")
        print(f"  Gas used: {latest.get('gasUsed')}, Gas price: {latest.get('gasPrice')}")
        print(f"  Status: {status}")
        print(f"  Waktu (ts): {time_human}\n")
    else:
        print("• Tidak menemukan transaksi normal untuk alamat ini (atau alamat baru).\n")

    if tokens:
        print("— Transfer token ERC-20 terbaru —")
        for t in tokens[:3]:
            tvalue = int(t.get("value", "0"))
            decimals = int(t.get("tokenDecimal") or 0)
            human_val = tvalue / (10 ** decimals) if decimals else tvalue
            print(f"  Token: {t.get('tokenName')} ({t.get('tokenSymbol')})")
            print(f"    Dari: {t.get('from')}")
            print(f"    Ke  : {t.get('to')}")
            print(f"    Nilai: {human_val} (decimals={decimals})")
            print(f"    Tx Hash: {t.get('hash')}\n")
    else:
        print("• Tidak ada transfer token ERC-20 yang ditemukan.\n")

    # indikator sederhana
    failed = [tx for tx in txs if tx.get("isError") == "1"]
    if failed:
        print(f"⚠️ Ditemukan {len(failed)} transaksi gagal (lihat list di atas).")
    else:
        print("✅ Tidak ada transaksi gagal di daftar terbatas ini.")

def main():
    print("=== Ethereum On-Chain Activity Checker (Etherscan) ===")
    addr = input("Masukkan alamat Ethereum (0x...): ").strip()
    if not addr.startswith("0x") or len(addr) < 20:
        print("Alamat terlihat tidak valid. Pastikan dimulai dengan 0x.")
        return
    summarize(addr)

if __name__ == "__main__":
    main()
