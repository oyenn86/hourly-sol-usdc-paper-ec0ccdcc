"""Deterministic hourly paper-trading bot for make.fun bars-replay/v1.

Strategy: multi-horizon momentum (6/12/24h) minus a volatility penalty,
gated by an EMA trend filter. Every 4 bars it rotates into the top-3
positive-scoring symbols at roughly 30% of equity each (capped by the
kit's max weight), sells holdings that leave the target set, and applies
a -6% stop-loss versus cost. With no positive score it holds cash.
No clock, randomness, network, or secrets: two runs are byte-identical.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars  # noqa: E402

TOP_N = 3
REBALANCE_EVERY = 4
TARGET_WEIGHT_BPS = 3000
STOP_LOSS = -0.06
MAX_SLIPPAGE_BPS = 300
HISTORY_KEEP = 96

history = {}  # symbol -> list of closes (int price units), oldest first
last_rebalance_seq = -10**9


def ema(values, span):
    if not values:
        return None
    k = 2.0 / (span + 1.0)
    out = float(values[0])
    for v in values[1:]:
        out += k * (float(v) - out)
    return out


def score(closes):
    """Momentum score, or None when history/trend is insufficient."""
    if len(closes) < 37:
        return None
    now = float(closes[-1])
    if now <= 0:
        return None
    rets = {}
    for h in (6, 12, 24):
        then = float(closes[-1 - h])
        if then <= 0:
            return None
        rets[h] = now / then - 1.0
    # Hourly log-return volatility over the last 24 bars.
    logs = []
    for a, b in zip(closes[-25:-1], closes[-24:]):
        if a > 0 and b > 0:
            logs.append(math.log(float(b) / float(a)))
    if len(logs) < 12:
        return None
    mean = sum(logs) / len(logs)
    vol = math.sqrt(sum((x - mean) ** 2 for x in logs) / len(logs))
    fast = ema(closes[-36:], 12)
    slow = ema(closes[-36:], 36)
    if fast is None or slow is None or fast <= slow or now <= slow:
        return None
    momentum = 0.5 * rets[6] + 0.3 * rets[12] + 0.2 * rets[24]
    return momentum - 1.5 * vol


def on_batch(state, batch):
    global last_rebalance_seq
    symbols = [s["symbol"] for s in state.hello["symbols"]]
    for sym in symbols:
        close = state.close(sym)
        if close is not None:
            series = history.setdefault(sym, [])
            series.append(int(close))
            if len(series) > HISTORY_KEEP:
                del series[: len(series) - HISTORY_KEEP]

    if state.warming_up:
        return []

    caps = state.hello["caps"]
    fees = state.hello.get("fees", {})
    min_notional = int(fees.get("min_notional_quote_units", 0) or 0)
    max_orders = int(caps["max_orders_per_bar"])
    orders = []

    # Stop-loss first, checked every bar.
    stopped = set()
    for sym, holding in sorted(state.positions.items()):
        if holding.qty <= 0 or holding.cost <= 0:
            continue
        value = state.value(sym, holding.qty)
        if value > 0 and value / holding.cost - 1.0 <= STOP_LOSS:
            orders.append(
                {"side": "sell", "symbol": sym, "qty": holding.qty,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}
            )
            stopped.add(sym)
    if orders:
        return orders[:max_orders]

    if state.seq - last_rebalance_seq < REBALANCE_EVERY:
        return []
    last_rebalance_seq = state.seq

    ranked = []
    for sym in symbols:
        s = score(history.get(sym, []))
        if s is not None and s > 0:
            ranked.append((s, sym))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    slots = min(TOP_N, int(caps["max_open_positions"]), max_orders)
    target = [sym for _, sym in ranked[:slots]]
    target_set = set(target)

    # Sell holdings that are no longer targets (proceeds fund next bar).
    for sym, holding in sorted(state.positions.items()):
        if sym not in target_set and holding.qty > 0:
            orders.append(
                {"side": "sell", "symbol": sym, "qty": holding.qty,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}
            )
    if orders:
        return orders[:max_orders]

    # Buy/top-up targets toward the target weight with available cash.
    cash = state.cash
    for sym in target:
        if len(orders) >= max_orders or cash <= 0:
            break
        held = state.positions.get(sym)
        held_value = state.value(sym, held.qty) if held and held.qty > 0 else 0
        desired = state.equity * TARGET_WEIGHT_BPS // 10000
        room = state.weight_room(sym)
        amount = min(desired - held_value, room, cash)
        # Keep a small cash buffer so fees/impact cannot reject the order.
        amount = amount * 995 // 1000
        if amount <= 0 or amount < min_notional:
            continue
        if state.close(sym) is None:
            continue
        orders.append(
            {"side": "buy", "symbol": sym, "notional_quote_units": amount,
             "max_slippage_bps": MAX_SLIPPAGE_BPS}
        )
        cash -= amount
    return orders[:max_orders]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
