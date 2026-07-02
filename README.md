# Cadence

A minimal, transparent desktop lyrics player for Spotify. Cadence sits quietly on top of your screen and displays real-time, time-synced lyrics for whatever you're listening to.

<p align="center">
  <img src="https://cdn.ayushanand.com/cad.png" alt="CAD">
</p>

---

**Demo:** 



https://github.com/user-attachments/assets/c4e0a086-bcb5-4a01-946d-be7387253edc

https://cdn.ayushanand.com/cadence.mp4

---

## What it does

Cadence connects to your Spotify account, detects the currently playing track, and fetches time-synced lyrics from the [LRCLIB](https://lrclib.net/) API. The lyrics scroll in sync with the music, highlighting the current line while showing surrounding context with a natural fade.

The window is frameless, always-on-top, and draggable. Designed to stay out of your way while keeping lyrics in sight.

## Features

- **Time-synced lyrics** - lines highlight precisely when they're sung
- **Transparent, borderless UI** - glassmorphic dark panel that floats over your workspace
- **Always-on-top** - stays visible without stealing focus
- **Drag anywhere** - click and drag to reposition
- **Context display** - shows 3 lines above and below the current lyric with gradual opacity fade
- **Track detection** - automatically picks up song changes from Spotify
- **Progress bar** - displays elapsed and total time

## Project Structure

```
Cadence/
├── main.py          # Entry point
├── ui.py            # Window layout, styling, and lyric rendering
├── worker.py        # Background thread for Spotify polling
├── lyrics.py        # LRCLIB integration and LRC parsing
├── config.py        # Environment variable loading
├── .env.example     # Template for Spotify credentials
└── requirements.txt
```

## Prerequisites

- Python 3.10+
- A [Spotify Developer](https://developer.spotify.com/dashboard) application (for Client ID and Client Secret)
- Spotify desktop or web player running and playing music

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/iayushanand/Cadence-SpotifyLyricsVisualizer
   cd Cadence
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   python -m venv env
   env\Scripts\activate        # Windows
   # source env/bin/activate   # macOS / Linux
   pip install -r requirements.txt
   ```

3. **Configure Spotify credentials**

   Copy the example env file and fill in your credentials:

   ```bash
   cp .env.example .env
   ```

   ```env
   SPOTIFY_CLIENT_ID=your_client_id
   SPOTIFY_CLIENT_SECRET=your_client_secret
   SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/callback
   ```

   > The redirect URI must match the one registered in your Spotify Developer Dashboard.

4. **Run**

   ```bash
   python main.py
   ```

   On first launch, a browser window will open for Spotify authorization. After granting access, Cadence will start displaying lyrics.

## Built With

- [PySide6](https://doc.qt.io/qtforpython-6/) - Qt for Python, handles the UI and threading
- [Spotipy](https://spotipy.readthedocs.io/) - Spotify Web API wrapper
- [lrclibapi](https://github.com/tranxuanthang/lrclib-api) - Client for the LRCLIB synced lyrics API

## License

This project is open source and available under the [MIT License](LICENSE).

---

<p align="center">
  <sub>Made with 💜 by Ayu</sub>
</p>
