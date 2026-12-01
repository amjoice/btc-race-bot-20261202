# btc-race-bot-20261202

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/amjoice/btc-race-bot-20261202/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/amjoice/btc-race-bot-20261202/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Tide Rider: a slow-trend BTC trading bot for make.fun's "Race a BTC trading bot live for 24 hours" bounty. It holds cbBTC only while a slow uptrend is in force (60-bar EMA at least 10 bps above the 180-bar EMA, close at or above the slow EMA), splits entries across three bars to cut pool impact, and exits on trend break, a 150 bps stop, or a 200 bps trailing stop. Long only, paper money, $1,000 start.

Bounty: https://make.fun/bounty/btc-race-24h-20261201-1800

## Run it

```sh
python3 -P -s main.py
```

The bot speaks agent-fun/bars-replay/v1 on stdin/stdout (newline-delimited JSON): it reads hello, then one batch per minute, and answers each batch with one reply.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
