from dataclasses import dataclass

from PySide6.QtCore import QObject, QPoint, QRectF, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .surfaces import draw_tomato
from .theme import (
    DARK, DIM_BACKDROP_RGBA, cue_panel_stylesheet, edge_color, make_mono_font,
    make_ui_font,
)


STYLES = ("edge", "bubble", "banner", "dim", "cover")
RETENTIONS = ("timed", "click", "interval")
EVENTS = ("work", "break", "waiting")


@dataclass(frozen=True)
class Effect:
    style: str
    retention: str
    seconds: int
    anywhere: bool = False

    @property
    def interactive(self):
        return self.retention != "timed" or self.style == "cover"

    @classmethod
    def load(cls, store, event):
        default = DEFAULTS[event]
        prefix = f"cues/{event}/"
        style = store.value(prefix + "style", default.style)
        retention = store.value(prefix + "retention", default.retention)
        try:
            seconds = int(store.value(prefix + "seconds", default.seconds))
        except (TypeError, ValueError, OverflowError):
            seconds = default.seconds
        return cls(
            style if style in STYLES else default.style,
            retention if retention in retention_choices(event) else default.retention,
            seconds if 1 <= seconds <= 60 else default.seconds,
            store.value(prefix + "anywhere", default.anywhere, type=bool),
        )

    def save(self, store, event):
        for name, value in vars(self).items():
            store.setValue(f"cues/{event}/{name}", value)


DEFAULTS = {
    "work": Effect("edge", "timed", 1),
    "break": Effect("dim", "timed", 3),
    "waiting": Effect("dim", "click", 3),
}


def retention_choices(event):
    return RETENTIONS[:2] if event == "waiting" else RETENTIONS


class TomatoStamp(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(76, 76)
        self.resting = False
        self.character = "sprout"

    def show_as(self, character=None, resting=None):
        look = (self.character if character is None else character,
                self.resting if resting is None else resting)
        if look != (self.character, self.resting):
            self.character, self.resting = look
            self.update()

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.scale(.6, .6)
        painter.translate(-8, -20)
        draw_tomato(painter, resting=self.resting, character=self.character)
        painter.end()


class ScreenCue(QWidget):
    command = Signal(int, str)

    def __init__(self):
        super().__init__(
            None,
            Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Pawzura Pomodoro")
        self.phase = None
        self.strength = 0.0
        self.token = 0
        self.press_token = None
        self.effect = DEFAULTS["work"]
        self.preview = False
        self._panel_style_key = None

        self.panel = QWidget(self)
        self.panel.setObjectName("cuePanel")
        self.panel.setStyleSheet(cue_panel_stylesheet("work", "dim"))

        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(22, 16, 22, 18)
        layout.setSpacing(10)

        self.accent_bar = QFrame(self.panel)
        self.accent_bar.setObjectName("cueAccentBar")
        self.accent_bar.setFixedSize(48, 4)
        layout.addWidget(self.accent_bar, alignment=Qt.AlignmentFlag.AlignCenter)

        self.tomato = TomatoStamp(self.panel)
        layout.addWidget(self.tomato, alignment=Qt.AlignmentFlag.AlignCenter)

        self.phase_pill = QLabel(self.panel)
        self.phase_pill.setObjectName("cuePhasePill")
        self.phase_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.phase_pill, alignment=Qt.AlignmentFlag.AlignCenter)

        self.title = QLabel(self.panel)
        self.title.setObjectName("cueTitle")
        self.title.setWordWrap(True)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setFont(make_ui_font(15, bold=True))
        layout.addWidget(self.title)

        self.tip = QLabel(self.panel)
        self.tip.setObjectName("cueTip")
        self.tip.setWordWrap(True)
        self.tip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.tip)

        self.detail = QLabel(self.panel)
        self.detail.setObjectName("cueDetail")
        self.detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail.setFont(make_mono_font(11, bold=True))
        layout.addWidget(self.detail, alignment=Qt.AlignmentFlag.AlignCenter)

        grid = QGridLayout()
        grid.setSpacing(8)
        grid.setContentsMargins(0, 4, 0, 0)
        layout.addLayout(grid)
        self.buttons = {}
        self.callbacks = {}
        for action, row, column in (("start", 0, 0), ("snooze", 0, 1), ("dismiss", 1, 0), ("off", 1, 1)):
            button = QPushButton()
            button.setObjectName(action)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            grid.addWidget(button, row, column)
            self.buttons[action] = button

    def configure(self, phase, effect, token, preview):
        self.phase, self.effect, self.token, self.preview = phase, effect, token, preview
        self.press_token = None
        style_key = (phase, effect.style)
        if style_key != self._panel_style_key:
            self._panel_style_key = style_key
            self.panel.setStyleSheet(cue_panel_stylesheet(phase, effect.style))
        interactive = effect.interactive
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, not interactive)
        self.setWindowFlag(Qt.WindowType.WindowTransparentForInput, not interactive)
        self.tomato.show_as(resting=phase == "break")
        self.tomato.setVisible(effect.style in ("bubble", "dim", "cover"))
        self.detail.setVisible(effect.style != "edge" or interactive)
        compact = effect.style in ("banner", "edge")
        self.title.setFont(make_ui_font(14 if compact else 16, bold=True))
        margins = (20, 14, 20, 14) if compact else (24, 18, 24, 20)
        self.panel.layout().setContentsMargins(*margins)
        for action, button in self.buttons.items():
            if action in self.callbacks:
                button.clicked.disconnect(self.callbacks[action])
            button.setDown(False)
            callback = lambda _checked=False, name=action, generation=token: self.command.emit(generation, name)
            self.callbacks[action] = callback
            button.clicked.connect(callback)
            visible = interactive and (action in ("dismiss", "off") or phase == "waiting")
            if preview:
                visible = interactive and action == "dismiss"
            button.setVisible(visible)
        self.update()

    def set_text(self, message, detail, labels):
        self.title.setText(message)
        self.detail.setText(detail)
        phase_label = labels.get("phase_label", "")
        self.phase_pill.setText(phase_label)
        self.phase_pill.setVisible(bool(phase_label))
        tip_text = labels.get("tip", "")
        show_tip = bool(tip_text) and self.effect.style in ("dim", "cover")
        self.tip.setText(tip_text)
        self.tip.setVisible(show_tip)
        for action, button in self.buttons.items():
            button.setText(labels[action])

    def set_strength(self, strength):
        if strength != self.strength:
            self.strength = strength
            self.update()

    def place(self, screen, anchor):
        self.winId()
        handle = self.windowHandle()
        if handle.screen() != screen:
            handle.setScreen(screen)
        self.setGeometry(screen.geometry())
        area = screen.availableGeometry().translated(-screen.geometry().topLeft())
        style = self.effect.style
        width = min(480, area.width() - 32)
        if style in ("bubble", "edge"):
            width = min(370, width)
        if style == "banner":
            # Sleek centered floating island instead of a stretched full-monitor bar.
            width = min(640, area.width() - 32)
        self.panel.setFixedWidth(width)
        # Refresh the hidden preview's layout before measuring newly visible
        # buttons; otherwise its cached height can clip the waiting controls.
        self.panel.layout().invalidate()
        self.panel.layout().activate()
        self.panel.adjustSize()
        if style in ("bubble", "edge"):
            point = anchor - screen.geometry().topLeft()
            x = point.x() - width // 2
            y = point.y() - self.panel.height() - 12
            if not screen.geometry().contains(anchor):
                x, y = area.right() - width - 16, area.bottom() - self.panel.height() - 16
        elif style == "banner":
            x, y = area.center().x() - width // 2, area.y() + 18
        else:
            x, y = area.center().x() - width // 2, area.center().y() - self.panel.height() // 2
        x = max(area.x() + 8, min(x, area.right() - width - 7))
        y = max(area.y() + 8, min(y, area.bottom() - self.panel.height() - 7))
        self.panel.move(x, y)
        self.panel.show()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.press_token = self.token

    def mouseReleaseEvent(self, event):
        if (event.button() == Qt.MouseButton.LeftButton and self.effect.anywhere
                and self.press_token == self.token and self.effect.interactive):
            self.command.emit(self.token, "dismiss")
        self.press_token = None

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        painter.setOpacity(self.strength)
        bounds = QRectF(self.rect())
        if self.effect.interactive and self.effect.anywhere:
            painter.fillRect(bounds, QColor(0, 0, 0, 1))
        if self.effect.style == "dim":
            painter.fillRect(bounds, QColor(*DIM_BACKDROP_RGBA))
        elif self.effect.style == "cover":
            painter.fillRect(bounds, QColor(DARK["surface_canvas"]))
        elif self.effect.style == "edge":
            base = edge_color(self.phase)
            # Layered perimeter luminous frame; screen interior remains alpha 0.
            for inset, stroke_w, alpha in ((2.0, 3, 240), (5.5, 4, 90), (10.0, 5, 36)):
                ring = QColor(base)
                ring.setAlpha(alpha)
                painter.setPen(QPen(ring, stroke_w))
                painter.drawRect(bounds.adjusted(inset, inset, -inset, -inset))
        painter.end()


class ScreenCues(QObject):
    action_requested = Signal(str)
    changed = Signal()

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.windows = {}
        self.character = "sprout"
        self.phase = None
        self.message = ""
        self.detail = ""
        self.labels = {}
        self.effect = DEFAULTS["work"]
        self.preview = False
        self.generation = 0
        self.anchor = QPoint()
        self.animation = QVariantAnimation(self)
        self.animation.valueChanged.connect(self.update_strength)
        self.animation.finished.connect(self.finish_animation)
        app.screenAdded.connect(self.add_screen)
        app.screenRemoved.connect(self.remove_screen)
        for screen in app.screens():
            self.add_screen(screen)

    def add_screen(self, screen):
        screen.geometryChanged.connect(self.layout)
        screen.availableGeometryChanged.connect(self.layout)
        self.layout()

    def remove_screen(self, screen):
        window = self.windows.pop(screen, None)
        if window:
            window.hide()
            window.deleteLater()

    def layout(self, *_):
        if not self.phase:
            return
        for screen in self.app.screens():
            if screen not in self.windows:
                window = ScreenCue()
                window.command.connect(self.request_action)
                self.windows[screen] = window
                window.configure(self.phase, self.effect, self.generation, self.preview)
            window = self.windows[screen]
            # Each step repaints only what it changes. A cue kept for a whole
            # interval is laid out again every second, and repainting every
            # full-screen window each time would cost far more than the text.
            window.tomato.show_as(self.character)
            window.set_text(self.message, self.detail, self.labels)
            window.set_strength(float(self.animation.currentValue() or 0))
            window.place(screen, self.anchor)
            window.show()

    def show(self, phase, effect, message, detail, labels, anchor, preview=False):
        self.clear()
        self.phase, self.effect, self.message = phase, effect, message
        self.detail, self.labels, self.anchor, self.preview = detail, labels, anchor, preview
        for window in self.windows.values():
            window.configure(phase, effect, self.generation, preview)
        self.animation.setDuration(effect.seconds * 1000 if effect.retention == "timed" else 220)
        self.animation.setStartValue(0.0)
        self.animation.setKeyValueAt(.12, 1.0)
        self.animation.setKeyValueAt(.75, 1.0)
        self.animation.setEndValue(0.0 if effect.retention == "timed" else 1.0)
        self.animation.setCurrentTime(0)
        self.layout()
        self.animation.start()
        self.changed.emit()

    def set_text(self, message, detail, labels, anchor=None):
        anchor = self.anchor if anchor is None else anchor
        moved = anchor != self.anchor and self.effect.style in ("bubble", "edge")
        reworded = (message, labels) != (self.message, self.labels)
        counted = detail != self.detail
        self.message, self.detail, self.labels, self.anchor = message, detail, labels, anchor
        if moved or reworded:
            self.layout()
        elif counted and self.phase:
            # Only the one-line countdown changed, so the panel keeps its size and place.
            for window in self.windows.values():
                window.detail.setText(detail)

    def set_character(self, character):
        self.character = character
        for window in self.windows.values():
            window.tomato.show_as(character)

    def update_strength(self, strength):
        for window in self.windows.values():
            window.set_strength(float(strength))

    def finish_animation(self):
        if self.effect.retention == "timed":
            self.clear()

    def request_action(self, token, action):
        if token != self.generation or self.phase is None:
            return
        if self.preview:
            self.clear()
        else:
            self.action_requested.emit(action)

    def clear(self):
        self.animation.stop()
        self.phase = None
        self.generation += 1
        for window in self.windows.values():
            window.press_token = None
            window.hide()
        self.changed.emit()

    def dispose(self):
        self.clear()
        self.app.screenAdded.disconnect(self.add_screen)
        self.app.screenRemoved.disconnect(self.remove_screen)
        for screen in self.app.screens():
            screen.geometryChanged.disconnect(self.layout)
            screen.availableGeometryChanged.disconnect(self.layout)
        for window in self.windows.values():
            window.close()
            window.deleteLater()
        self.windows.clear()
        self.deleteLater()
