import re
from functools import lru_cache
from lrclib import LrcLibAPI

_lrclib_api = LrcLibAPI(user_agent="Cadence/1.0 (https://github.com/cadence)")


def parse_lrc(synced_lyrics: str) -> list[tuple[float, str]]:
    lines = []
    pattern = re.compile(r"\[(\d{2}):(\d{2})\.(\d{2,3})\]\s*(.*)")
    for raw_line in synced_lyrics.strip().splitlines():
        m = pattern.match(raw_line.strip())
        if m:
            minutes = int(m.group(1))
            seconds = int(m.group(2))
            centis = m.group(3)
            if len(centis) == 2:
                ms = int(centis) * 10
            else:
                ms = int(centis)
            ts = minutes * 60 + seconds + ms / 1000.0
            text = m.group(4).strip()
            if text:
                lines.append((ts, text))
    lines.sort(key=lambda x: x[0])
    return lines


@lru_cache(maxsize=64)
def _fetch_cached(name: str, artist: str, album: str, duration_s: int) -> tuple[str, int] | None:
    """Cached lyrics fetch. Tries direct lookup first (1 API call), falls back to search."""
    try:
        # Fast path: direct lookup by exact signature (single API call)
        lyrics = _lrclib_api.get_lyrics(
            track_name=name,
            artist_name=artist,
            album_name=album,
            duration=duration_s,
        )
        if lyrics.synced_lyrics:
            return (lyrics.synced_lyrics, 1)
        elif lyrics.plain_lyrics:
            return (lyrics.plain_lyrics, 0)
    except Exception:
        pass

    try:
        # Fallback: search endpoint (still a single call)
        results = _lrclib_api.search_lyrics(track_name=name, artist_name=artist)
        if results:
            best = results[0]
            if best.synced_lyrics:
                return (best.synced_lyrics, 1)
            elif best.plain_lyrics:
                return (best.plain_lyrics, 0)
    except Exception:
        pass

    return None


def get_lyrics(name: str, artist: str, album: str = "", duration_s: int = 0) -> tuple[str, int] | None:
    return _fetch_cached(name, artist, album, duration_s)


def current_lyric_index(lyrics: list[tuple[float, str]], progress_s: float) -> int:
    lo, hi = 0, len(lyrics) - 1
    result = -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if lyrics[mid][0] <= progress_s:
            result = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return result
