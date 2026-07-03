import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

log = logging.getLogger("aapl.notifier")


class EmailNotifier:
    def __init__(self, smtp_user, smtp_password, recipient,
                 smtp_host="smtp.gmail.com", smtp_port=587):
        self._user      = smtp_user
        self._password  = smtp_password
        self._recipient = recipient
        self._host      = smtp_host
        self._port      = smtp_port

    def send(self, subject, body):
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = self._user
        msg["To"]      = self._recipient
        msg.attach(MIMEText(body, "plain"))
        try:
            with smtplib.SMTP(self._host, self._port) as server:
                server.ehlo()
                server.starttls()
                server.login(self._user, self._password)
                server.sendmail(self._user, self._recipient, msg.as_string())
            log.info("Email sent: %s", subject)
        except Exception as e:
            log.error("Email failed: %s", e)

    def trade_alert(self, action, symbol, qty, price, reason=""):
        emoji = {"buy": "BUY", "sell": "SELL",
                 "short": "SHORT", "cover": "COVER"}.get(action, action.upper())
        subject = f"[AAPL-Trader] {emoji} {qty}x {symbol} @ ${price:.2f}"
        lines = [
            f"Trade Alert - {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC",
            "",
            f"  Action : {action.upper()}",
            f"  Symbol : {symbol}",
            f"  Qty    : {qty}",
            f"  Price  : ${price:.2f}",
        ]
        if reason:
            lines.append(f"  Reason : {reason}")
        lines += ["", "- AAPL Trader Bot"]
        self.send(subject, "\n".join(lines))
