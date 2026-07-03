import os
import time
import json
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

from src.client import AlpacaClient
from src.notifier import EmailNotifier
from src.strategies.aapl_3attempt import AaplStrategy, Phase, SYMBOL
from src.config import LOGS_DIR

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("aapl.runner")

EST = ZoneInfo("America/New_York")
POLL_SECONDS = 5


def build_notifier():
    u = os.getenv("SMTP_USER")
    p = os.getenv("SMTP_PASSWORD")
    r = os.getenv("NOTIFY_EMAIL")
    if u and p and r:
        return EmailNotifier(u, p, r)
    return None


def execute_actions(client, actions, notifier, price):
    for act in actions:
        action, qty, reason = act["action"], act["qty"], act.get("reason", "")
        try:
            if action in ("buy", "cover"):
                order = client.place_order(SYMBOL, qty, "buy")
            else:
                order = client.place_order(SYMBOL, qty, "sell")
            log.info("ORDER %s %s x%d id=%s", action, SYMBOL, qty, order["id"])
            if notifier:
                notifier.trade_alert(action, SYMBOL, qty, price, reason=reason)
        except Exception as e:
            log.error("Failed %s: %s", action, e)


def run(client):
    strategy = AaplStrategy()
    notifier = build_notifier()
    log.info("AAPL bot started. Waiting for 9:55 AM EST...")

    try:
        while strategy.state.phase != Phase.DONE:
            now_est = datetime.now(EST)
            if not (9 <= now_est.hour < 16):
                log.info("Outside market hours - sleeping 60s")
                time.sleep(60)
                continue
            try:
                trade = client.get_latest_trade(SYMBOL)
                price = trade.get("p")
                if price is None:
                    time.sleep(POLL_SECONDS)
                    continue
                price = float(price)
                actions = strategy.tick(price, now_est)
                if actions:
                    execute_actions(client, actions, notifier, price)
            except Exception as e:
                log.error("Tick error: %s", e)
            time.sleep(POLL_SECONDS)
    finally:
        summary = strategy.summary()
        log.info("Done: %s", summary)
        path = LOGS_DIR / "aapl_3attempt.jsonl"
        with open(path, "a") as f:
            f.write(json.dumps(summary) + "\n")
        if notifier:
            events = summary.get("events", [])
            body = "\n".join(f"{e['ts']} {e['event'].upper()} @ ${e['price']:.2f}" for e in events)
            notifier.send("[AAPL-Trader] Session Complete", f"Summary:\n\n{body}")


def main():
    key    = os.getenv("ALPACA_API_KEY")
    secret = os.getenv("ALPACA_SECRET_KEY")
    client = AlpacaClient(api_key=key, secret_key=secret)
    run(client)


if __name__ == "__main__":
    main()
