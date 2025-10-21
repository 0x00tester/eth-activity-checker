# eth-activity-checker

Simple Ethereum on-chain activity checker (Python) using Etherscan API.

## Fitur
- Ambil transaksi normal (txlist) terbaru untuk sebuah address
- Ambil transfer token ERC-20 terbaru untuk address
- Ringkasan singkat: tx terbaru, nilai, status, token transfers

## Persyaratan
- Python 3.8+
- pip install requests

## Cara pakai
1. Daftar dan dapatkan API key Etherscan: https://docs.etherscan.io/ (atau gunakan provider lain seperti Alchemy untuk fitur lebih lanjut).  
2. Set environment variable:
