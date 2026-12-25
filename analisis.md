# Analisis — Hourly SOL/USDC Paper Trading Challenge (Dec 25)

- Slug: `u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc`
- URL: https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc
- Reward: $2,01 USDC (top 5: 0,76 / 0,50 / 0,35 / 0,25 / 0,15)
- Deadline entri: 2026-12-27T00:00:00Z (07:00 WIB)
- Gratis terverifikasi API 25 Des 2026: `entryFeeUsd: null`, `entryFeesUsd: "0.00"`, status open, acceptingSubmissions true, submissionCount 0 saat dicek.
- Harness: `bars-replay/v1` (template solana-bars-1h), modal paper 10.000 USDC, universe FARTCOIN/JITOSOL/POPCAT/RAY/SOL/WETH/WIF, bar 1 jam.
- Final: 3 hari UTC penuh sesudah deadline (jendela forward yang belum ada saat entri ditutup), ranking Net PnL, hadiah hanya bila di atas buy-and-hold, minimum 8 trade, max drawdown ≤25%, deterministik (dua eksekusi identik), tanpa network.
- Kuota: sampai 5 submission/hari.

## Strategi
Momentum multi-horizon (6/12/24 jam) dikurangi penalti volatilitas, filter tren EMA12>EMA36 dan harga di atas EMA36, rebalance tiap 4 bar ke top-3 skor positif, alokasi ±30% ekuitas per posisi (dibatasi max_weight kit), jual posisi yang keluar target, stop-loss −6% dari cost. Bila tidak ada skor positif, pegang kas (menghindari drawdown dan berpotensi mengalahkan buy-and-hold saat pasar turun). Deterministik: tanpa jam, random, network, atau secret.

## Status
Dibangun lokal, belum disubmit (sesuai instruksi hook). Langkah berikutnya untuk submit: repo GitHub publik baru (dibuat sesudah opensAt 2026-12-25T00:16:25Z), About terisi topics `makefun`, bundle transkrip sesi ini, tanda tangan wallet @oyenn86 yang sudah tertaut.

## Skor lokal
- `py_compile` lulus. grade-local resmi tidak bisa jalan di VM ini: driver docker tidak ada, driver process butuh python3.13 di PATH.
- Simulasi kasar sendiri di jendela dev kit (136 bar, warmup 64, tanpa fee/impact/stop-loss): ±18 trade, PnL ≈ −$79,66 dari $10.000, maxDD ≈ −0,91%, buy-and-hold ≈ −$274,73 — jadi di dev bot kalah absolut tetapi mengalahkan baseline, memenuhi syarat ≥8 trade dan DD ≤25%. Angka final ditentukan jendela forward 27–30 Des yang belum ada.
