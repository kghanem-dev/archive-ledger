# Discovery: who has this problem

Status: **draft, Phase 0.** Collected by an AI research agent from the public pages on
2026-11-30 and paraphrased. The owner reads each link and corrects this page before the
Phase 0 gate; until then treat every row as unverified second-hand reading.

## The problem in one paragraph

People who download the exchange's free archive assume each file is complete and correct
because its checksum matches. The reports below show files that pass their checksum and
are still wrong: rows duplicated, IDs missing, monthly files that disagree with the daily
files for the same period, and trades that do not add up to the published bars. Reports
sit open with no answer, so each new user rediscovers the same defects alone.

## Public reports

Issues are in the exchange's public-data repository on GitHub.

| Source | Opened | Who | What they found | Reply | Rule that should catch it |
|---|---|---|---|---|---|
| [#203](https://github.com/binance/binance-public-data/issues/203) | 2022-12 | Self-described institutional user, USD-M aggTrades | BTCUSDT 2022-09 monthly aggTrades: rows duplicated from 2022-09-12 onward | One acknowledgement, no fix seen, open ~4 years | R9 (duplicate IDs) |
| [#353](https://github.com/binance/binance-public-data/issues/353) | 2024-09 | Spot aggTrades user | ZILBTC: one aggTrade ID is the last row of 2021-02-28 and the first of 2021-03-01, with different contents | None | R9, across a file boundary |
| [#424](https://github.com/binance/binance-public-data/issues/424) | 2025-06 | Researcher, USD-M raw trades | BTCUSDT monthly trades 2020–2025: ID gaps in nine months, up to ~2.3% of a month; duplicates in 2022-04 | None | R6 (futures: `unexplained_gap` until R9/R10 confirm) |
| [#475](https://github.com/binance/binance-public-data/issues/475) | 2026-06 | Anyone building spot candles from monthly files | Monthly klines for ten major symbols disagree with daily files and the API on specific dates; daily and API agree | None; two other users reproduced and extended it | **None today.** R3 compares trades, not klines |
| [#492](https://github.com/binance/binance-public-data/issues/492) | 2026-08 | COIN-M trades user | Recent daily files hold about two hours of the day; buyer-maker flag constant since 2026-07 | None | **Out of scope** (COIN-M cut, D10) |
| [#528](https://github.com/binance/binance-public-data/issues/528) | 2026-11 | Team reconciling USD-M trades and klines | BTCUSDT, two minutes in 2022-07: trade volume exceeds bar volume; one trade's quote quantity is not price × quantity | None | R10, R8 |
| [#529](https://github.com/binance/binance-public-data/issues/529) | 2026-11 | USD-M trades user | 2025-08-29, five symbols: 15 trade IDs each appear twice with different contents | None | R6 (duplicate IDs), R10 |
| [#537](https://github.com/binance/binance-public-data/issues/537) | 2026-11 | USD-M mark-price kline user | Monthly 1h mark-price klines miss a whole day that the daily files have | None | **Out of scope** (mark-price klines not covered) |
| [Forum 19793](https://dev.binance.vision/t/19793) | 2024-04 | User comparing USD-M aggTrades with klines | BTCUSDT, one minute on 2024-01-01: bar's trade count differs from the aggTrades ID span | One clarifying question, no resolution; ~990 views | R9, R10 |

Also on file from the 2026-11-29 prior-art search, not re-read here: the missing-ranges
report (the "134 pairs" class), which is the Phase 1 gate target for R2.

## What the reports say about the product

1. **Checksums are not enough.** Almost every reporter says the checksum matched. That is
   the case for rules beyond R1.
2. **Three families recur:** duplicates in trades and aggTrades; monthly files stale or
   incomplete against daily files; trades that do not reconcile with bars.
3. **Nobody answers.** All eight issues are open; six have no reply. A ledger that records
   "known, reported, unanswered since" is useful on its own.
4. **Demand is thinly evidenced.** Comment and reaction counts are near zero. The better
   signals are independent reproduction (#475) and forum views. The plan's honest claim
   stays "nobody publishes this", not "many people are asking for this".

## Questions this raises for the owner

- **#475 is the best-evidenced report and no current rule covers it.** A "monthly klines
  reconcile with daily klines" check is R3 applied to bars. Add it, or record why not?
- **#492 argues against the COIN-M cut** (D10's "reopen if" condition). The cut can stand
  on hours alone; the record should say the report exists.
- **#424 is on futures**, where ID gaps can be by design. It is a test of whether R6 plus
  R9/R10 can tell a real gap from a designed one, not a spot-style proof.

## Not yet done

- No user has been spoken to. Phase 1b posts the first finding and records any response.
- "In their words": the owner adds one short quoted line per report after reading it.
