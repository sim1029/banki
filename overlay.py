from __future__ import annotations

import os

from aqt import mw
from aqt.qt import (
    QColor,
    QHBoxLayout,
    QLabel,
    QMovie,
    QPainter,
    QPen,
    QPixmap,
    QPushButton,
    QTimer,
    QVBoxLayout,
    QWidget,
    Qt,
)


# ---------------------------------------------------------------------------
# Sound toggle button
# ---------------------------------------------------------------------------

class SoundToggleButton(QPushButton):
    """Satellite dish button — 📡 when sounds on, 📡 with a slash when off.

    Always visible on the overlay. Click to toggle sounds_enabled in config.
    """

    ICON_ON  = "📡"
    ICON_OFF = "📡"  # same emoji, we paint the slash ourselves

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self._sounds_on: bool = self._read_sounds_enabled()
        self._refresh_label()
        self.setFixedSize(32, 32)
        self.setFlat(True)
        self.setStyleSheet(
            "QPushButton {"
            "  background: rgba(255,255,255,0.08);"
            "  border: none;"
            "  border-radius: 6px;"
            "  font-size: 16px;"
            "  padding: 0;"
            "}"
            "QPushButton:hover { background: rgba(255,255,255,0.18); }"
        )
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clicked.connect(self._toggle)

    # ── public ────────────────────────────────────────────────────────────────

    @property
    def sounds_on(self) -> bool:
        return self._sounds_on

    # ── private ───────────────────────────────────────────────────────────────

    def _read_sounds_enabled(self) -> bool:
        cfg = mw.addonManager.getConfig(__name__) or {}
        return bool(cfg.get("sounds_enabled", True))

    def _write_sounds_enabled(self, value: bool) -> None:
        cfg = mw.addonManager.getConfig(__name__) or {}
        cfg["sounds_enabled"] = value
        mw.addonManager.writeConfig(__name__, cfg)

    def _toggle(self) -> None:
        self._sounds_on = not self._sounds_on
        self._write_sounds_enabled(self._sounds_on)
        self._refresh_label()
        self.update()

    def _refresh_label(self) -> None:
        self.setText(self.ICON_ON if self._sounds_on else self.ICON_OFF)

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        if not self._sounds_on:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            pen = QPen(QColor("#ff4444"))
            pen.setWidth(2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            margin = 5
            painter.drawLine(
                self.width() - margin, margin,
                margin, self.height() - margin,
            )
            painter.end()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        # Consume the click so it doesn't bubble up and dismiss the overlay
        event.accept()
        self._toggle()


# ---------------------------------------------------------------------------
# Main overlay
# ---------------------------------------------------------------------------

class CatOverlay(QWidget):
    """Frameless floating overlay that shows a cat image and message, then auto-dismisses."""

    IMAGE_SIZE = 300  # max display width/height in pixels

    def __init__(self, image_path: str, message: str) -> None:
        super().__init__(mw)
        self._movie: QMovie | None = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._build_ui(image_path, message)

        duration = (mw.addonManager.getConfig(__name__) or {}).get("display_duration_ms", 4000)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.close)
        self._timer.start(duration)

    def _build_ui(self, image_path: str, message: str) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        # Inner container gives us a solid rounded background that renders cleanly
        container = QWidget(self)
        container.setObjectName("banki_container")
        container.setStyleSheet(
            "#banki_container {"
            "  background-color: #1e1e1e;"
            "  border-radius: 12px;"
            "  border: 1px solid rgba(255,255,255,0.15);"
            "}"
        )
        outer.addWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(10)

        # ── Top bar: sound toggle (right-aligned) ─────────────────────────────
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self._sound_btn = SoundToggleButton(container)
        top_bar.addWidget(self._sound_btn)
        layout.addLayout(top_bar)

        # ── Image / GIF ───────────────────────────────────────────────────────
        img_label = QLabel(container)
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if image_path.lower().endswith(".gif") and os.path.isfile(image_path):
            self._movie = QMovie(image_path)
            self._movie.setScaledSize(
                self._movie.currentPixmap().size().scaled(
                    self.IMAGE_SIZE, self.IMAGE_SIZE, Qt.AspectRatioMode.KeepAspectRatio
                )
            )
            img_label.setMovie(self._movie)
            self._movie.start()
        elif os.path.isfile(image_path):
            pixmap = QPixmap(image_path).scaled(
                self.IMAGE_SIZE,
                self.IMAGE_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            img_label.setPixmap(pixmap)
        else:
            img_label.setText("🐱")
            img_label.setStyleSheet("font-size: 64px;")

        layout.addWidget(img_label)

        # ── Message text ──────────────────────────────────────────────────────
        msg_label = QLabel(message, container)
        msg_label.setWordWrap(True)
        msg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg_label.setStyleSheet("font-size: 14px; color: #f0f0f0;")
        msg_label.setMaximumWidth(self.IMAGE_SIZE + 20)
        layout.addWidget(msg_label)

        # ── Dismiss hint ──────────────────────────────────────────────────────
        hint = QLabel("tap to dismiss", container)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("font-size: 10px; color: #888;")
        layout.addWidget(hint)

        self.adjustSize()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self.close()

    def show_bottom_right(self) -> None:
        """Position in the bottom-right corner of the main Anki window and show."""
        parent_geom = mw.geometry()
        x = parent_geom.x() + parent_geom.width() - self.width() - 20
        y = parent_geom.y() + parent_geom.height() - self.height() - 40
        self.move(x, y)
        self.show()
        self.raise_()


def show_popup(image_path: str, message: str) -> None:
    """Create and display a CatOverlay. Keeps a reference on mw to prevent GC."""
    overlay = CatOverlay(image_path, message)
    mw._banki_overlay = overlay  # type: ignore[attr-defined]
    overlay.show_bottom_right()
