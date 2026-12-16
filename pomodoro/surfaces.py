from time import monotonic

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QPushButton

from pawzura import pet as pawzura_pet
from pawzura.pet import Pet

from .character import draw_tomato
from .posture import Posture
from .theme import badge_stylesheet


class TimerPet(Pet):
    ACTIVE_MS = 33   # walking, reacting or changing posture
    IDLE_MS = 250    # seated, pinned, hovered or held: the picture does not change

    def __init__(self, language, direction, pose_clock=None, character="sprout"):
        self.posture = Posture(pose_clock)
        self.character = character
        self.resting = False
        self._painted = None
        self._settled = False
        # Pawzura checks its own character description here, which imports its
        # online character module (urllib, ssl, socket). This pet draws its own
        # tomato and never reads that description, so it is given an empty one
        # and this application loads no network code.
        validate = pawzura_pet.safe_character
        pawzura_pet.safe_character = lambda _description: {}
        try:
            super().__init__(None, language, direction)
        finally:
            pawzura_pet.safe_character = validate
        self.setWindowTitle("Pawzura Pomodoro")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, False)
        self.badge = QPushButton(self)
        self.badge.setMaximumWidth(self.width() - 2)
        self.badge.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self._badge_style_key = ("ready", False)
        self.badge.setStyleSheet(badge_stylesheet("ready", False))
        self.menu = None

    def set_phase(self, phase):
        if self.posture.phase == phase:
            return
        self.posture.set_phase(phase)
        self.resting = phase == "break"
        if self.posture.stationary:
            self.reaction = None
            self.cancel_bite(recover=False, reset_pointer=False)
        self.wake()

    def frame(self):
        """Everything a painted frame depends on apart from the walk cycle."""
        stationary = self.posture.stationary
        walking = not (stationary or self.pinned or self.pointer_active or self.hovered or self.reaction)
        direction = self.look_direction if self.hovered and not stationary else self.direction
        return (walking, direction, self.resting, self.reaction["kind"] if self.reaction else None,
                self.posture.amount, self.character)

    @property
    def animated(self):
        """Whether consecutive frames differ: walking, reacting or changing posture."""
        if self.posture.amount != self.posture.target:
            return True
        if self.posture.stationary:
            return False
        return bool(self.reaction or self.action) or not (self.pinned or self.pointer_active or self.hovered)

    def pace(self):
        """Tick at animation speed only while something moves."""
        interval = self.ACTIVE_MS if self.animated else self.IDLE_MS
        if self.timer.isActive() and self.timer.interval() != interval:
            self.timer.start(interval)

    def wake(self):
        self.update()
        self.pace()

    def update(self, *area):
        # Pawzura's tick asks for a repaint every time. While the pet is settled
        # the frame it would paint is the one already on screen, so skip it.
        if self._settled and self.frame() == self._painted:
            return
        super().update(*area)

    def refresh(self):
        if self.frame() != self._painted:
            self.update()

    def tick(self):
        self.posture.update()
        if self.posture.stationary:
            self.last_tick = monotonic()
            self.reaction = None
            self.refresh()
        elif self.animated:
            super().tick()
        elif self.pointer_active:
            self.last_tick = monotonic()  # Held: Pawzura's tick would only repaint.
            self.refresh()
        else:
            # Pinned or hovered: Pawzura still keeps the pet inside a valid
            # screen and starts the occasional wave, only without repainting.
            self._settled = True
            try:
                super().tick()
            finally:
                self._settled = False
        self.pace()

    def react(self, kind):
        if self.posture.stationary:
            return False
        started = super().react(kind)
        if started:
            self.wake()
        return started

    def enterEvent(self, event):
        super().enterEvent(event)
        self.pace()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.pace()

    def mouseMoveEvent(self, event):
        looked = self.look_direction
        super().mouseMoveEvent(event)
        if self.look_direction != looked:
            self.update()

    def set_placement(self, pinned, position=None):
        super().set_placement(pinned, position)
        self.pace()

    def set_walk_direction(self, direction):
        super().set_walk_direction(direction)
        self.wake()  # A settled pet turns at once instead of at its next slow tick.

    def set_countdown(self, text, action, phase=None, paused=False):
        style_key = (self.posture.phase if phase is None else phase, bool(paused))
        if style_key != self._badge_style_key:
            self._badge_style_key = style_key
            self.badge.setStyleSheet(badge_stylesheet(*style_key))
        label, separator, time = text.rpartition(" · ")
        metrics = self.badge.fontMetrics()
        available = self.width() - 24 - metrics.horizontalAdvance(separator + time)
        short_label = metrics.elidedText(label, Qt.TextElideMode.ElideRight, max(0, available))
        display = short_label + separator + time if short_label else time
        if self.badge.text() != display:
            self.badge.setText(display)
            self.badge.adjustSize()
            self.badge.move((self.width() - self.badge.width()) // 2, 0)
        self.badge.setToolTip(f"{text}\n{action}")
        self.badge.setAccessibleName(f"{text} · {action}")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        frame = self.frame()
        walking, direction, resting, reaction, seated, character = frame
        draw_tomato(painter, self.phase, direction, walking, resting, reaction, seated, character)
        painter.end()
        # A repaint of the badge alone redraws only that corner, so it must not
        # count as having painted the whole picture.
        if event.rect().contains(self.rect()):
            self._painted = frame

    def contextMenuEvent(self, event):
        if self.menu:
            self.menu.popup(event.globalPos())
        event.accept()

    def screen_changed(self, *_):
        self.reset_pointer()
        self.set_placement(self.pinned, self.resting_position())
