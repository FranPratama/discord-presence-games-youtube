import logging
import sys
import time
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

import pygetwindow as gw
from pypresence import DiscordError, DiscordNotFound, InvalidID, PipeClosed, Presence

# ---------------------------------[ Logging ]---------------------------------
LOG_PATH = Path(__file__).with_name('game-presence.log')

_file_handler = TimedRotatingFileHandler(LOG_PATH, when='midnight', encoding='utf-8')
_file_handler.rotator = lambda source, dest: Path(source).unlink(missing_ok=True)
_log_handlers = [_file_handler]
if sys.stderr:
    _log_handlers.append(logging.StreamHandler())

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=_log_handlers
)

# ---------------------------------[ Config ]----------------------------------
POLL_INTERVAL = 15
RECONNECT_DELAY = 10

GAMES = [
    {
        "name": "Granblue Fantasy",
        "client_id": "1460467337718403102",
        "triggers": ["Granblue Fantasy", "グランブルーファンタジー"],
        "require_browser": "Chrome",
        "image_key": "game-logo",
        "image_text": "Granblue Fantasy",
        "details": "Exploring the Sky Realm",
        "buttons": [
            {"label": "Official Site", "url": "http://game.granbluefantasy.jp"},
            {"label": "GBF Community Wiki", "url": "https://gbf.wiki"}
        ]
    },
    {
        "name": "NIKKE",
        "client_id": "1472409955809366047",
        "triggers": ["GODDESS OF VICTORY", "NIKKE"],
        "require_browser": None,
        "ignored_terms": ["Chrome", "Edge", "Firefox", "Opera", "Brave", "Wiki", "Guide"],
        "image_key": "game-logo",
        "image_text": "GODDESS OF VICTORY: NIKKE",
        "details": "Reclaiming the Surface",
        "buttons": [
            {"label": "Official Site", "url": "https://nikke-en.com"},
            {"label": "Strongest Party", "url": "https://gamewith.jp/nikke/article/show/376374"}
        ]
    }
]

# -----------------------------[ Game detection ]------------------------------
def _matches(game, title):
    title = title.lower()
    triggers = [trigger.lower() for trigger in game["triggers"]]
    browser = game["require_browser"]
    if browser:
        return browser.lower() in title and any(
            title == trigger or title.startswith(trigger + " -") for trigger in triggers
        )
    ignored = [term.lower() for term in game.get("ignored_terms", [])]
    return any(trigger in title for trigger in triggers) and not any(term in title for term in ignored)

def get_active_game():
    try:
        titles = gw.getAllTitles()
    except Exception as e:
        logging.warning(f"Failed to read window titles: {e}")
        return None
    return next((game for game in GAMES for title in titles if _matches(game, title)), None)

# ---------------------------------[ Discord ]---------------------------------
def _close_rpc(rpc, clear=False):
    if not rpc:
        return
    try:
        if clear:
            rpc.clear()
        rpc.close()
    except Exception:
        pass

# ----------------------------------[ Main ]-----------------------------------
def main():
    current_rpc = None
    current_client_id = None
    start_time = None

    logging.info("Script started. Searching for games...")

    try:
        while True:
            try:
                active_game = get_active_game()

                if active_game:
                    if active_game['client_id'] != current_client_id:
                        logging.info(f"Detected: {active_game['name']}")
                        _close_rpc(current_rpc)
                        current_rpc = None
                        current_client_id = None

                        rpc = Presence(active_game['client_id'])
                        rpc.connect()
                        current_rpc = rpc
                        current_client_id = active_game['client_id']
                        start_time = int(time.time())

                    current_rpc.update(
                        details=active_game.get('details'),
                        large_image=active_game['image_key'],
                        large_text=active_game['image_text'],
                        buttons=active_game.get('buttons'),
                        start=start_time
                    )

                elif current_rpc:
                    logging.info("Game closed. Clearing status.")
                    _close_rpc(current_rpc, clear=True)
                    current_rpc = None
                    current_client_id = None

                time.sleep(POLL_INTERVAL)

            except (PipeClosed, InvalidID, DiscordNotFound, DiscordError, OSError) as e:
                logging.warning(f"Discord connection lost ({e}). Reconnecting...")
                _close_rpc(current_rpc)
                current_rpc = None
                current_client_id = None
                time.sleep(RECONNECT_DELAY)

            except Exception:
                logging.exception("Unexpected error")
                time.sleep(RECONNECT_DELAY)

    except KeyboardInterrupt:
        logging.info("Script stopped by user. Goodbye!")
    finally:
        _close_rpc(current_rpc, clear=True)

if __name__ == "__main__":
    main()
