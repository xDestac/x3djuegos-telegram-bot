import json
import os
import sys
import time
from pathlib import Path

import feedparser
import requests

HISTORY_FILE = Path(__file__).parent / "historial.json"
DEFAULT_RSS_URL = "https://www.3djuegos.com/universo/rss/rss.php"
DEFAULT_CHAT_ID = "@x3Djuegos"
USER_AGENT = "x3DjuegosTelegramBot/1.0 (+https://t.me/x3Djuegos)"
MAX_HISTORY_ITEMS = 500
SEND_DELAY_SECONDS = 1.5
INITIAL_SEND_COUNT = int(os.environ.get("INITIAL_SEND_COUNT", "1"))


def load_history() -> dict:
    if not HISTORY_FILE.exists():
        return {"sent_ids": [], "etag": None, "last_modified": None}
    with HISTORY_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("sent_ids", [])
    data.setdefault("etag", None)
    data.setdefault("last_modified", None)
    return data


def save_history(history: dict) -> None:
    history["sent_ids"] = history["sent_ids"][-MAX_HISTORY_ITEMS:]
    with HISTORY_FILE.open("w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
        f.write("\n")


def fetch_feed(rss_url: str, history: dict):
    headers = {"User-Agent": USER_AGENT}
    if history.get("etag"):
        headers["If-None-Match"] = history["etag"]
    if history.get("last_modified"):
        headers["If-Modified-Since"] = history["last_modified"]

    response = requests.get(rss_url, headers=headers, timeout=20)
    if response.status_code == 304:
        print("Feed sin cambios (HTTP 304 Not Modified).")
        return None

    response.raise_for_status()
    history["etag"] = response.headers.get("ETag")
    history["last_modified"] = response.headers.get("Last-Modified")

    feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        raise RuntimeError(f"Error al parsear el RSS: {feed.bozo_exception}")
    return feed


def get_entry_id(entry) -> str:
    return (
        entry.get("id")
        or entry.get("guid")
        or entry.get("link")
        or entry.get("title", "")
    ).strip()


def send_telegram_message(token: str, chat_id: str, title: str, link: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": f"{title}\n{link}",
        "link_preview_options": {
            "is_disabled": False,
            "url": link,
            "prefer_large_media": True,
            "show_above_text": False,
        },
    }
    response = requests.post(url, json=payload, timeout=20)
    if not response.ok:
        raise RuntimeError(
            f"Error de Telegram ({response.status_code}): {response.text}"
        )


def main() -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip() or DEFAULT_CHAT_ID
    rss_url = os.environ.get("RSS_URL", "").strip() or DEFAULT_RSS_URL

    if not token:
        print("Error: falta la variable de entorno TELEGRAM_BOT_TOKEN.", file=sys.stderr)
        return 1

    history = load_history()
    sent_set = set(history["sent_ids"])
    is_first_run = len(sent_set) == 0

    feed = fetch_feed(rss_url, history)
    if feed is None:
        return 0

    entries = list(feed.entries)
    if not entries:
        print("El feed no contiene entradas.")
        save_history(history)
        return 0

    if is_first_run:
        # En la primera ejecución, evita inundar el canal con noticias antiguas.
        # Marca el resto como vistas y publica solo las N más recientes (por defecto 1).
        to_send = list(reversed(entries[:INITIAL_SEND_COUNT]))
        already_seen = entries[INITIAL_SEND_COUNT:]
        for entry in reversed(already_seen):
            eid = get_entry_id(entry)
            if eid and eid not in sent_set:
                history["sent_ids"].append(eid)
                sent_set.add(eid)
    else:
        # Orden cronológico: de la más antigua nueva a la más reciente.
        to_send = [
            entry
            for entry in reversed(entries)
            if get_entry_id(entry) and get_entry_id(entry) not in sent_set
        ]

    if not to_send:
        print("No hay noticias nuevas.")
        save_history(history)
        return 0

    print(f"Publicando {len(to_send)} noticia(s) nueva(s) en {chat_id}...")
    for index, entry in enumerate(to_send):
        eid = get_entry_id(entry)
        title = (entry.get("title") or "").strip()
        link = (entry.get("link") or "").strip()
        if not title or not link:
            continue

        send_telegram_message(token, chat_id, title, link)
        history["sent_ids"].append(eid)
        sent_set.add(eid)
        print(f"Publicado: {title}")

        if index < len(to_send) - 1:
            time.sleep(SEND_DELAY_SECONDS)

    save_history(history)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
