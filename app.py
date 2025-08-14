import os
import time
import json
import logging
import threading
from typing import Optional, Tuple, Union

import requests
from requests.adapters import HTTPAdapter, Retry
from flask import Flask, jsonify

# ----------------------------
# Configuration
# ----------------------------
COMMUNICATOR_BASE_URL = os.getenv("COMMUNICATOR_BASE_URL", "https://api.1bluerock.com/v2")
QUEUE_NAME = os.getenv("QUEUE_NAME", "A_Deudas_libres")
COMMUNICATOR_TOKEN = os.getenv("COMMUNICATOR_TOKEN")  # required
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "20"))    # adjust as needed
STARTUP_NOTIFY = os.getenv("STARTUP_NOTIFY", "false").lower() == "true"

# Slack options (choose one)
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")     # simplest
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")         # for chat.postMessage
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL")             # required if using bot token

APP_PORT = int(os.getenv("PORT", "8080"))  # Render/Heroku uses PORT
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ----------------------------
# Logging
# ----------------------------
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("agent-availability-bot")

# ----------------------------
# HTTP Session with retries
# ----------------------------
def build_session() -> requests.Session:
    s = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "POST"])
    )
    adapter = HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=10)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({"User-Agent": "AgentAvailabilityBot/1.0"})
    return s

HTTP = build_session()

# ----------------------------
# Slack senders
# ----------------------------
def send_slack_message(text: str) -> None:
    """
    Sends a message via Incoming Webhook (preferred simplest) or Slack Bot token.
    """
    if SLACK_WEBHOOK_URL:
        payload = {"text": text}
        try:
            resp = HTTP.post(SLACK_WEBHOOK_URL, json=payload, timeout=10)
            resp.raise_for_status()
        except Exception as e:
            logger.error("Slack webhook send failed: %s", e)
        return

    if SLACK_BOT_TOKEN and SLACK_CHANNEL:
        try:
            resp = HTTP.post(
                "https://slack.com/api/chat.postMessage",
                headers={"Authorization": f"Bearer {SLACK_BOT_TOKEN}"},
                json={"channel": SLACK_CHANNEL, "text": text},
                timeout=10,
            )
            data = resp.json()
            if not data.get("ok"):
                logger.error("Slack API error: %s", data)
        except Exception as e:
            logger.error("Slack bot send failed: %s", e)
        return

    logger.warning("No Slack configuration present. Message not sent: %s", text)

# ----------------------------
# Communicator API client
# ----------------------------
def get_agents_available(queue: str) -> Tuple[Optional[int], Optional[str]]:
    """
    Returns (available_count, error_message)
    Handles schema flexibility: number or string in JSON.
    """
    if not COMMUNICATOR_TOKEN:
        return None, "Missing COMMUNICATOR_TOKEN"

    url = f"{COMMUNICATOR_BASE_URL}/queue/{queue}/agentsavailable"
    headers = {"Authorization": f"Bearer {COMMUNICATOR_TOKEN}"}
    try:
        r = HTTP.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()

        # Expect envelope with success/response (be defensive if shape changes)
        if not isinstance(data, dict):
            return None, "Unexpected response type"

        if str(data.get("success", 0)) not in ("1", "true", "True"):
            return None, f"API error: {data.get('error') or 'success flag not true'}"

        resp = data.get("response", {})
        raw_value: Union[str, int, float, None] = resp.get("available")
        if raw_value is None:
            return None, "Missing 'available' in response"
        try:
            return int(raw_value), None
        except Exception:
            # Try float->int just in case
            return int(float(str(raw_value))), None

    except requests.HTTPError as e:
        # Surface 401 meaning token issue; others retry automatically via adapter
        if e.response is not None:
            return None, f"HTTP {e.response.status_code}: {e.response.text}"
        return None, f"HTTP error: {e}"
    except Exception as e:
        return None, f"Request error: {e}"

# ----------------------------
# Poller
# ----------------------------
class AvailabilityPoller(threading.Thread):
    daemon = True

    def __init__(self):
        super().__init__()
        self._stop = threading.Event()
        self.last_value: Optional[int] = None

    def stop(self):
        self._stop.set()

    def run(self):
        # Optional startup notify
        if STARTUP_NOTIFY:
            send_slack_message(f"🟢 Agent Availability bot started. Monitoring *{QUEUE_NAME}* every {POLL_SECONDS}s.")

        while not self._stop.is_set():
            value, err = get_agents_available(QUEUE_NAME)
            if err:
                logger.error("Fetch error: %s", err)
            else:
                # First sample: record baseline silently to avoid noise, or notify — choose here
                if self.last_value is None:
                    logger.info("Initial available agents = %s", value)
                    self.last_value = value
                elif value != self.last_value:
                    diff = value - self.last_value
                    arrow = "⬆️" if diff > 0 else "⬇️"
                    sign = "+" if diff > 0 else ""
                    msg = f"{arrow} *{QUEUE_NAME}* available agents changed: *{value}* ({sign}{diff} from {self.last_value})"
                    logger.info(msg)
                    send_slack_message(msg)
                    self.last_value = value
                else:
                    logger.debug("No change (%s)", value)
            time.sleep(POLL_SECONDS)

# ----------------------------
# Flask app for health & control
# ----------------------------
app = Flask(__name__)
poller = AvailabilityPoller()

@app.route("/healthz")
def health():
    return jsonify(status="ok", queue=QUEUE_NAME, last_value=poller.last_value), 200

@app.route("/")
def root():
    return jsonify(app="agent-availability-bot", queue=QUEUE_NAME), 200

def main():
    poller.start()
    app.run(host="0.0.0.0", port=APP_PORT)

if __name__ == "__main__":
    main()