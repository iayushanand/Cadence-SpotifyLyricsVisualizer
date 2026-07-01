from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QGraphicsDropShadowEffect,
)
from PySide6.QtGui import QColor

from worker import SpotifyWorker
from lyrics import current_lyric_index


class CadenceWindow(QWidget):
    CONTEXT_LINES = 3

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.resize(440, 360)
        self.oldPos = None

        self.lyrics = None
        self.last_lyric_idx = -1
        self._progress_ms = 0
        self._is_playing = False
        self._duration_ms = 0

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(15, 15, 15, 15)

        self.container = QWidget(self)
        self.container.setObjectName("Container")

        self.container.setStyleSheet("""
            QWidget#Container {
                background-color: rgba(18, 18, 18, 210);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 18px;
            }

            QLabel {
                color: white;
                font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            QPushButton#CloseButton {
                background: transparent;
                border: none;
                color: rgba(255, 255, 255, .45);
                font-size: 14px;
            }

            QPushButton#CloseButton:hover {
                color: #ff5f56;
            }
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(32)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 220))
        self.container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(8)

        top = QHBoxLayout()
        logo = QLabel("Cadance - By Ayu 💜")
        logo.setStyleSheet(
            "font-size:10px; font-weight:800; color:rgba(255, 255, 255, .4);"
        )
        top.addWidget(logo)
        top.addStretch()

        close = QPushButton("✕")
        close.setObjectName("CloseButton")
        close.clicked.connect(self.close)
        close.setFixedSize(22, 22)
        top.addWidget(close)

        layout.addLayout(top)

        self.title_label = QLabel("Connecting to Spotify…")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("font-size:16px; font-weight:700; margin-top:4px;")

        self.artist_label = QLabel("")
        self.artist_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.artist_label.setStyleSheet("font-size:12px; color:rgba(255, 255, 255, .6); margin-bottom:6px;")

        layout.addWidget(self.title_label)
        layout.addWidget(self.artist_label)

        self.lyric_labels: list[QLabel] = []
        total_lines = self.CONTEXT_LINES * 2 + 1
        for i in range(total_lines):
            lbl = QLabel("")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setWordWrap(True)
            if i == self.CONTEXT_LINES:
                lbl.setStyleSheet(
                    "font-size:18px; font-weight:700; color:#B388FF;"
                    "margin-top:4px; margin-bottom:4px;"
                )
            else:
                distance = abs(i - self.CONTEXT_LINES)
                opacity = max(0.12, 0.50 - distance * 0.12)
                lbl.setStyleSheet(
                    f"font-size:14px; font-weight:400; color:rgba(255, 255, 255, {opacity});"
                    "margin-top:2px; margin-bottom:2px;"
                )
            layout.addWidget(lbl)
            self.lyric_labels.append(lbl)

        self.progress_label = QLabel("")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_label.setStyleSheet("font-size:11px; color:rgba(255, 255, 255, .4); margin-top:6px;")
        layout.addWidget(self.progress_label)

        layout.addStretch()
        outer_layout.addWidget(self.container)

        self.worker = SpotifyWorker()
        self.worker.playback_updated.connect(self.on_playback_updated)
        self.worker.lyrics_loaded.connect(self.on_lyrics_loaded)
        self.worker.lyrics_status.connect(self.on_lyrics_status)
        self.worker.start()

        self.lyric_timer = QTimer()
        self.lyric_timer.timeout.connect(self.update_lyrics_display)
        self.lyric_timer.start(200)

    @Slot(dict)
    def on_playback_updated(self, data):
        self._progress_ms = data["progress_ms"]
        self._duration_ms = data["duration_ms"]
        self._is_playing = data["is_playing"]

        self.title_label.setText(data["title"])
        self.artist_label.setText(data["artist"])

        p = self._progress_ms // 1000
        d = self._duration_ms // 1000
        self.progress_label.setText(
            f"{p // 60}:{p % 60:02d} / {d // 60}:{d % 60:02d}"
        )

        if not data["active"]:
            self._clear_lyrics_display()

    @Slot(list)
    def on_lyrics_loaded(self, lyrics):
        self.last_lyric_idx = -1
        self._clear_lyrics_display()
        if lyrics:
            self.lyrics = lyrics
        else:
            self.lyrics = None

    @Slot(str)
    def on_lyrics_status(self, message):
        self.lyric_labels[self.CONTEXT_LINES].setText(message)
        self.lyric_labels[self.CONTEXT_LINES].setStyleSheet(
            "font-size:14px; font-weight:500; color:rgba(255, 255, 255, .4);"
        )

    def update_lyrics_display(self):
        if not self.lyrics:
            return

        if self._is_playing:
            self._progress_ms += 200

        progress_s = self._progress_ms / 1000.0
        idx = current_lyric_index(self.lyrics, progress_s)

        if idx == self.last_lyric_idx:
            p = self._progress_ms // 1000
            d = self._duration_ms // 1000
            self.progress_label.setText(
                f"{p // 60}:{p % 60:02d} / {d // 60}:{d % 60:02d}"
            )
            return

        self.last_lyric_idx = idx

        for slot, offset in enumerate(
            range(-self.CONTEXT_LINES, self.CONTEXT_LINES + 1)
        ):
            real_idx = idx + offset
            lbl = self.lyric_labels[slot]
            if 0 <= real_idx < len(self.lyrics):
                lbl.setText(self.lyrics[real_idx][1])
            else:
                lbl.setText("")

            if slot == self.CONTEXT_LINES:
                lbl.setStyleSheet(
                    "font-size:18px; font-weight:700; color:#B388FF;"
                    "margin-top:4px; margin-bottom:4px;"
                )
            else:
                distance = abs(slot - self.CONTEXT_LINES)
                opacity = max(0.12, 0.50 - distance * 0.12)
                lbl.setStyleSheet(
                    f"font-size:14px; font-weight:400; color:rgba(255, 255, 255,{opacity});"
                    "margin-top:2px; margin-bottom:2px;"
                )

        p = self._progress_ms // 1000
        d = self._duration_ms // 1000
        self.progress_label.setText(
            f"{p // 60}:{p % 60:02d} / {d // 60}:{d % 60:02d}"
        )

    def _clear_lyrics_display(self):
        for lbl in self.lyric_labels:
            lbl.setText("")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.oldPos is not None:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = None
            event.accept()

    def closeEvent(self, event):
        self.worker.stop()
        self.worker.wait()
        event.accept()
