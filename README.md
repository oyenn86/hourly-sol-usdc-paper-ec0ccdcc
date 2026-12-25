# Hourly SOL/USDC Paper Trading Bot

[![make.fun · u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)
[![rank](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/oyenn86/hourly-sol-usdc-paper-ec0ccdcc/rank.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)
[![reward](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/oyenn86/hourly-sol-usdc-paper-ec0ccdcc/reward.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)


Deterministic paper-trading bot for the make.fun bounty
`u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc`
(https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc),
harness `bars-replay/v1` on hourly Solana DEX bars.

## Strategy

- Score every symbol by multi-horizon momentum (6/12/24h returns,
  weighted 0.5/0.3/0.2) minus a 24h volatility penalty.
- Trend gate: EMA12 above EMA36 and price above EMA36, otherwise the
  symbol is not eligible.
- Rebalance every 4 bars into the top-3 positive scores at about 30%
  of equity each, capped by the kit's maximum weight; sell holdings
  that leave the target set; hold cash when nothing scores positive.
- Stop-loss at -6% versus cost, checked every bar.
- Fully deterministic: no clock, randomness, network, or secrets, so
  the grader's two executions produce identical action logs.

## Layout

- `main.py` — the bot (Python 3, standard library only).
- `vendor/makefun_bars.py` — the kit's bars-replay/v1 shim, vendored
  as the kit instructs.

Paper money only; no real funds are traded.
