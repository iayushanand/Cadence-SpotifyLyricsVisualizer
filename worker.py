import threading
from PySide6.QtCore import QThread, Signal
import spotipy
from spotipy.oauth2 import SpotifyOAuth

from config import CLIENT_ID, CLIENT_SECRET, REDIRECT_URI
from lyrics import get_lyrics, parse_lrc


class SpotifyWorker(QThread):
    playback_updated = Signal(dict)
    lyrics_loaded = Signal(list)
    lyrics_status = Signal(str)

    def __init__(self):
        super().__init__()
        self.running = True
        self.current_track_id = None
        self.spotify = None

    def run(self):
        try:
            self.spotify = spotipy.Spotify(
                auth_manager=SpotifyOAuth(
                    client_id=CLIENT_ID,
                    client_secret=CLIENT_SECRET,
                    redirect_uri=REDIRECT_URI,
                    scope="user-read-playback-state user-read-currently-playing",
                    open_browser=True,
                )
            )
        except Exception as e:
            self.playback_updated.emit({
                "active": False,
                "title": "Authentication Error",
                "artist": str(e)[:80],
                "progress_ms": 0,
                "duration_ms": 0,
                "is_playing": False
            })
            return

        while self.running:
            try:
                playback = self.spotify.current_playback()

                if not playback or playback.get("item") is None:
                    self.playback_updated.emit({
                        "active": False,
                        "title": "No music playing",
                        "artist": "",
                        "progress_ms": 0,
                        "duration_ms": 0,
                        "is_playing": False
                    })
                    self.current_track_id = None
                else:
                    item = playback["item"]
                    track_id = item["id"]
                    title = item["name"]
                    artist = ", ".join(a["name"] for a in item["artists"])
                    album = item.get("album", {}).get("name", "")
                    progress_ms = playback.get("progress_ms", 0)
                    duration_ms = item.get("duration_ms", 0)
                    is_playing = playback.get("is_playing", False)

                    self.playback_updated.emit({
                        "active": True,
                        "title": title,
                        "artist": artist,
                        "progress_ms": progress_ms,
                        "duration_ms": duration_ms,
                        "is_playing": is_playing
                    })

                    if track_id != self.current_track_id:
                        self.current_track_id = track_id
                        # Fire lyrics fetch on a separate daemon thread
                        # so the polling loop is never blocked by network I/O
                        threading.Thread(
                            target=self._fetch_and_emit_lyrics,
                            args=(title, artist, album, duration_ms),
                            daemon=True,
                        ).start()

            except Exception as e:
                self.playback_updated.emit({
                    "active": False,
                    "title": "Spotify Client Error",
                    "artist": str(e)[:80],
                    "progress_ms": 0,
                    "duration_ms": 0,
                    "is_playing": False
                })

            self.msleep(500)

    def _fetch_and_emit_lyrics(self, title, artist, album, duration_ms):
        """Runs on a daemon thread — never blocks the polling loop."""
        duration_s = round(duration_ms / 1000)
        result = get_lyrics(title, artist, album, duration_s)
        if result is not None:
            lyrics_text, mode = result
            if mode == 1:
                parsed = parse_lrc(lyrics_text)
                self.lyrics_loaded.emit(parsed)
            else:
                self.lyrics_loaded.emit([])
                self.lyrics_status.emit("♪  Plain lyrics only")
        else:
            self.lyrics_loaded.emit([])
            self.lyrics_status.emit("♪  No lyrics found")

    def stop(self):
        self.running = False
