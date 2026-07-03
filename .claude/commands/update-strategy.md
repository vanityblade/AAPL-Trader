# Update AAPL 3-Attempt Strategy

Use this skill to modify the AAPL trading strategy parameters or logic.

## Current Strategy Location
src/strategies/aapl_3attempt.py

## Current Parameters
| Parameter | Value | Description |
|---|---|---|
| LONG_QTY | 150 | Shares to buy on Attempt 1 |
| SHORT_QTY | 300 | Shares to short on Attempt 2 |
| LONG_STOP | $0.50 | Max loss per share on long |
| SHORT_STOP | $0.50 | Max loss per share on short |
| CONTINUATION | $0.10 | Drop below long exit to trigger short |
| TRAIL_PCT | 10% | Trailing stop percentage |
| ENTRY_TIME | 9:55 AM EST | Time to enter the first trade |
| SYMBOL | AAPL | Stock to trade |

## How to Update
Update the relevant constant in src/strategies/aapl_3attempt.py then:
1. Update the parameter table above
2. Commit with message: update strategy: what changed
3. Push to claude/aapl-strategy-v1
4. Remind user to run git pull on the server
