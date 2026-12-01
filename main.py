"""Tide Rider: a slow-trend BTC bot for agent-fun/bars-replay/v1.

The bot is long only and trades rarely. One-minute bars are mostly noise and
a full-size round trip costs roughly 26 bps in fees, slippage and pool
impact, so the bot only holds cbBTC while a slow uptrend is in force: the
60-bar EMA of closes must sit at least 10 bps above the 180-bar EMA, and the
close itself must be at or above the slow EMA (the second condition keeps
the bot out of bear-market bounces where the fast EMA pops over the slow
one while price is still below it). Entries are split across three
consecutive bars, each fill meeting a fresh pool, so the position pays less
price impact than one large fill. Exits sell the whole position when the
fast EMA falls back below the slow EMA, when the position is 150 bps under
its average cost, or when price drops 200 bps from its highest close since
entry. At all other times the bot sits in cash.

Deterministic: EMA updates use only +, -, *, / in a fixed order on the
closes in the order the harness sends them; no clock, no environment, no
randomness, no files, no network.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

FAST_SPAN = 60
SLOW_SPAN = 180
CONFIRM_BPS = 10
STOP_BPS = 150
TRAIL_BPS = 200
BUY_SLIP_BPS = 250
SELL_SLIP_BPS = 1000
PARTS = 3


class Ema:
    """An exponential moving average seeded with the mean of its first span."""

    def __init__(self, span):
        self.span = span
        self.warm = []
        self.value = None

    def update(self, x):
        if self.value is not None:
            self.value += (2.0 / (self.span + 1)) * (x - self.value)
            return self.value
        self.warm.append(x)
        if len(self.warm) == self.span:
            self.value = sum(self.warm) / self.span
            self.warm = []
            return self.value
        return None


class TideRider:
    def __init__(self):
        self.fast = Ema(FAST_SPAN)
        self.slow = Ema(SLOW_SPAN)
        self.symbol = None
        self.price_scale = 5
        self.qty_scale = 8
        self.quote_scale = 6
        self.min_notional = 1000000
        self.peak_px = None
        self.parts_left = 0

    def on_hello(self, state):
        first = state.hello["symbols"][0]
        self.symbol = first["symbol"]
        self.price_scale = first["price_scale"]
        self.qty_scale = first["qty_scale"]
        self.quote_scale = state.hello["capital"]["quote_scale"]
        self.min_notional = int(state.hello["fees"]["min_notional_quote_units"])

    def avg_cost_px(self, holding):
        # Dollars per whole unit: (cost / 10^quote_scale) / (qty / 10^qty_scale).
        return holding.cost * (10 ** self.qty_scale) / (holding.qty * (10 ** self.quote_scale))

    def buy_order(self, amount):
        return {"side": "buy", "symbol": self.symbol,
                "notional_quote_units": amount,
                "max_slippage_bps": BUY_SLIP_BPS}

    def on_batch(self, state, batch):
        symbol = self.symbol
        holding = state.positions.get(symbol)
        if holding is None:
            self.peak_px = None
            self.parts_left = 0
        bar = None
        for b in batch["bars"]:
            if b["symbol"] == symbol:
                bar = b
                break
        if bar is None:
            return []
        close_px = int(bar["c"]) / (10 ** self.price_scale)
        fast_v = self.fast.update(close_px)
        slow_v = self.slow.update(close_px)
        if state.warming_up:
            return []
        if fast_v is None or slow_v is None:
            return []
        trend_up = fast_v > slow_v * (1 + CONFIRM_BPS / 10000)
        if holding is not None:
            if self.peak_px is None or close_px > self.peak_px:
                self.peak_px = close_px
            entry_px = self.avg_cost_px(holding)
            chg_bps = (close_px / entry_px - 1) * 10000
            drop_bps = (close_px / self.peak_px - 1) * 10000
            if chg_bps <= -STOP_BPS or drop_bps <= -TRAIL_BPS or fast_v < slow_v:
                self.parts_left = 0
                return [{"side": "sell", "symbol": symbol, "qty": holding.qty,
                         "max_slippage_bps": SELL_SLIP_BPS}]
            if self.parts_left > 0:
                self.parts_left -= 1
                if trend_up:
                    room = state.weight_room(symbol)
                    amount = min(state.cash * 98 // (100 * (self.parts_left + 1)), room)
                    if amount >= self.min_notional:
                        return [self.buy_order(amount)]
            return []
        if not trend_up or close_px < slow_v:
            return []
        room = state.weight_room(symbol)
        amount = min(state.cash * 98 // (100 * PARTS), room)
        if amount < self.min_notional:
            return []
        self.parts_left = PARTS - 1
        return [self.buy_order(amount)]


_bot = TideRider()


def on_hello(state):
    _bot.on_hello(state)


def on_batch(state, batch):
    return _bot.on_batch(state, batch)


makefun_bars.run(on_batch, on_hello=on_hello)
