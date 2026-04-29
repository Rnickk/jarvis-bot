import requests
import json
import time
import os
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# ── Configuration ─────────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "TON_TOKEN_ICI")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "TON_CHAT_ID_ICI")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "300"))  # secondes entre chaque vérif
MAX_PRICE = float(os.getenv("MAX_PRICE", "9999"))          # prix max en €, 9999 = pas de limite

SEARCH_QUERIES = [
    {"label": "Nike Running", "query": "nike running"},
    {"label": "Under Armour Running", "query": "under armour running"},
]

# ── Vinted API ────────────────────────────────────────────────────────────────
VINTED_BASE = "https://www.vinted.fr"
VINTED_API  = f"{VINTED_BASE}/api/v2"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "fr-FR,fr;q=0.9",
    "Referer": VINTED_BASE,
}

session = requests.Session()
session.headers.update(HEADERS)

def get_vinted_cookie() -> bool:
    """Récupère le cookie de session Vinted (obligatoire pour l'API)."""
    try:
        r = session.get(VINTED_BASE, timeout=10)
        return r.status_code == 200
    except Exception as e:
        log.error(f"Impossible d'obtenir le cookie Vinted : {e}")
        return False

def search_vinted(query: str, per_page: int = 20) -> list[dict]:
    """Recherche des articles sur Vinted et retourne la liste brute."""
    params = {
        "search_text": query,
        "per_page": per_page,
        "order": "newest_first",
    }
    try:
        r = session.get(f"{VINTED_API}/items", params=params, timeout=10)
        if r.status_code == 401:
            log.warning("Cookie expiré, renouvellement...")
            get_vinted_cookie()
            r = session.get(f"{VINTED_API}/items", params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        return data.get("items", [])
    except Exception as e:
        log.error(f"Erreur lors de la recherche '{query}' : {e}")
        return []

def format_item(item: dict, label: str) -> str:
    """Formate un article Vinted en message Telegram (Markdown)."""
    title     = item.get("title", "Sans titre")
    price     = item.get("price", "?")
    currency  = item.get("currency", "€")
    size      = item.get("size_title", "")
    brand     = item.get("brand_title", "")
    condition = item.get("status", "")
    url       = f"{VINTED_BASE}/items/{item.get('id')}"

    size_str      = f"📐 Taille : *{size}*\n" if size else ""
    brand_str     = f"👟 Marque : *{brand}*\n" if brand else ""
    condition_str = f"✨ État : {condition}\n" if condition else ""

    return (
        f"🔥 *Nouveau bon plan {label}*\n\n"
        f"*{title}*\n\n"
        f"💶 Prix : *{price} {currency}*\n"
        f"{size_str}"
        f"{brand_str}"
        f"{condition_str}"
        f"\n[👉 Voir l'annonce]({url})"
    )

# ── Telegram ──────────────────────────────────────────────────────────────────
def send_telegram(text: str, photo_url: str | None = None) -> bool:
    """Envoie un message (avec ou sans photo) sur Telegram."""
    base = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
    try:
        if photo_url:
            r = requests.post(
                f"{base}/sendPhoto",
                json={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "photo": photo_url,
                    "caption": text,
                    "parse_mode": "Markdown",
                },
                timeout=10,
            )
        else:
            r = requests.post(
                f"{base}/sendMessage",
                json={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": text,
                    "parse_mode": "Markdown",
                    "disable_web_page_preview": False,
                },
                timeout=10,
            )
        r.raise_for_status()
        return True
    except Exception as e:
        log.error(f"Erreur Telegram : {e}")
        return False

# ── Mémoire des annonces déjà vues ────────────────────────────────────────────
SEEN_FILE = "seen_ids.json"

def load_seen() -> set:
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    return set()

def save_seen(seen: set):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

# ── Boucle principale ─────────────────────────────────────────────────────────
def run():
    log.info("🤖 Bot Vinted démarré !")
    send_telegram("🤖 *Bot Vinted démarré !*\nJe surveille Nike Running & Under Armour Running sur Vinted 👟")

    seen = load_seen()
    get_vinted_cookie()

    while True:
        log.info(f"🔍 Vérification en cours... ({datetime.now().strftime('%H:%M:%S')})")
        new_count = 0

        for sq in SEARCH_QUERIES:
            items = search_vinted(sq["query"])
            for item in items:
                item_id = str(item.get("id"))
                if item_id in seen:
                    continue

                # Filtre prix
                try:
                    price = float(item.get("price", 9999))
                except (ValueError, TypeError):
                    price = 9999

                if price > MAX_PRICE:
                    seen.add(item_id)
                    continue

                # Photo
                photo_url = None
                photos = item.get("photos", [])
                if photos:
                    photo_url = photos[0].get("url") or photos[0].get("full_size_url")

                msg = format_item(item, sq["label"])
                if send_telegram(msg, photo_url):
                    log.info(f"✅ Alerte envoyée : {item.get('title')} ({price} €)")
                    new_count += 1
                    time.sleep(0.5)  # anti-flood Telegram

                seen.add(item_id)

        save_seen(seen)

        if new_count == 0:
            log.info("Aucune nouvelle annonce.")

        log.info(f"⏳ Prochaine vérif dans {CHECK_INTERVAL // 60} min...")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    run()
