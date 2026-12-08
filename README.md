# Discord Presence for Games and YouTube

Two Python scripts for Windows that show what you're doing on your Discord profile.

- `game-presence.pyw` checks window titles every 15 seconds and shows the game it finds (Granblue Fantasy and NIKKE for now).
- `youtube-presence.pyw` shows what's playing on YouTube or YouTube Music: title, artist, album, cover art and a link.

## Setup

Needs Windows 10/11, Python 3.11+ and the Discord desktop app.

```bash
git clone https://github.com/FranPratama/discord-presence-games-youtube.git
cd discord-presence-games-youtube
pip install -r requirements.txt
```

Double-click a `.pyw` file to run it in the background, or run `python <file>` to watch the log in a terminal. Each script also writes a `.log` file next to itself. `restart.bat` restarts `youtube-presence.pyw`.

## Browser extension

The `extension` folder feeds `youtube-presence` exact data from your YouTube tabs, incognito included, with real ad detection. Without it the script falls back to Windows "now playing" info, only while a YouTube tab is the active tab, and guesses the rest.

1. Open `chrome://extensions`, turn on Developer mode, click Load unpacked and pick `extension`.
2. For incognito, turn on Allow in Incognito in the extension's details.
3. Reload any YouTube tabs that were already open.

## Adding a game

Create an application in the [Discord Developer Portal](https://discord.com/developers/applications), then add its Application ID, window title keywords and display text to `GAMES` in `game-presence.pyw`.

## Good to know

- Only one game and one video are shown at a time.
- Discord limits how often a status can change, so fast skipping can lag up to about 20 seconds.
- The extension talks to the script on port 48217.
