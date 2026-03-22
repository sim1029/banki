from __future__ import annotations

import os

from aqt import mw
from aqt.qt import (
    QLabel,
    QMovie,
    QPixmap,
    QTimer,
    QVBoxLayout,
    QWidget,
    Qt,
)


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

        # Image / GIF label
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

        # Message text
        msg_label = QLabel(message, container)
        msg_label.setWordWrap(True)
        msg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg_label.setStyleSheet("font-size: 14px; color: #f0f0f0;")
        msg_label.setMaximumWidth(self.IMAGE_SIZE + 20)
        layout.addWidget(msg_label)

        # Dismiss hint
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
