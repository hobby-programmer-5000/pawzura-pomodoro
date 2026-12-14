"""MIT classic tomato, restored from alpha 2 with MIT seated-pose support.

Historical source:23cec9d547204b726c636a496ac14efb5452b622/pomodoro/surfaces.py.
Standing geometry and palette preserve the earlier MIT drawing.
"""
from functools import lru_cache
from math import cos, sin
from types import SimpleNamespace
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen


@lru_cache(maxsize=1)
def parts():
    """Fixed outlines, pens and fills, built once instead of on every frame."""
    outline = QColor("#682f30")
    face = QColor("#45232b")
    solid, round_cap = Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap
    tomato = QPainterPath(QPointF(72, 48))
    tomato.cubicTo(42, 32, 20, 54, 20, 82)
    tomato.cubicTo(20, 111, 44, 127, 72, 125)
    tomato.cubicTo(102, 127, 124, 110, 124, 82)
    tomato.cubicTo(124, 54, 102, 33, 72, 48)
    tomato.closeSubpath()
    skin = QLinearGradient(34, 45, 105, 123)
    skin.setColorAt(0, QColor("#ff8c6b"))
    skin.setColorAt(0.52, QColor("#f35d4c"))
    skin.setColorAt(1, QColor("#d64140"))
    cap = QPainterPath(QPointF(67, 44))
    cap.cubicTo(56, 31, 43, 32, 37, 37)
    cap.cubicTo(45, 48, 56, 49, 62, 48)
    cap.cubicTo(54, 53, 52, 57, 52, 62)
    cap.cubicTo(66, 62, 74, 56, 77, 50)
    cap.cubicTo(87, 57, 96, 54, 105, 49)
    cap.cubicTo(98, 39, 88, 37, 76, 42)
    cap.cubicTo(75, 35, 77, 30, 82, 28)
    cap.cubicTo(80, 24, 77, 24, 73, 26)
    cap.cubicTo(67, 30, 66, 37, 67, 44)
    cap.closeSubpath()
    return SimpleNamespace(
        outline=outline, face=face, tomato=tomato, cap=cap, skin=QBrush(skin),
        limb=QPen(outline, 6, solid, round_cap), body=QPen(outline, 3),
        cap_pen=QPen(QColor("#244639"), 2.5), cap_fill=QColor("#6cbe77"),
        shine=QColor("#ffb496"), blush=QColor("#ff9c90"),
        closed_eye=QPen(face, 2.8, solid, round_cap), mouth=QPen(face, 3, solid, round_cap),
    )


def draw_classic(painter, phase=0.0, direction=1, walking=False, resting=False, reaction=None, seated=0.0):
    walking = walking and seated == 0
    resting = resting and seated >= .5
    art = parts()
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(72, 0)
    painter.scale(direction, 1)
    painter.translate(-72, -abs(sin(phase)) * 3 if walking else 0)

    if seated:
        painter.translate(72, 0)
        painter.scale(1 + .08 * seated, 1 - .15 * seated)
        painter.translate(-72, 22 * seated / (1 - .15 * seated))

    no_pen = Qt.PenStyle.NoPen
    painter.setPen(art.limb)
    step = sin(phase) * 9 if walking else -7 * seated
    lift = cos(phase) * 5 if walking else 0
    left_lift, right_lift = max(0, lift), max(0, -lift)
    painter.drawLine(QPointF(53, 116), QPointF(50 + step, 131 - left_lift))
    painter.drawLine(QPointF(90, 116), QPointF(90 - step, 131 - right_lift))
    painter.setPen(no_pen)
    painter.setBrush(art.outline)
    painter.drawEllipse(QRectF(40 + step, 127 - left_lift, 23, 11))
    painter.drawEllipse(QRectF(80 - step, 127 - right_lift, 23, 11))

    painter.setPen(art.limb)
    wave = sin(phase * 2) * 7 if reaction == "wave" else 0
    painter.drawLine(QPointF(28, 87), QPointF(16, 73 if reaction == "cheer" else 97))
    painter.drawLine(QPointF(115, 87), QPointF(130, 69 + wave if reaction in ("wave", "cheer") else 96))

    painter.setPen(art.body)
    painter.setBrush(art.skin)
    painter.drawPath(art.tomato)
    painter.setPen(no_pen)
    painter.setBrush(art.shine)
    painter.drawEllipse(QRectF(32, 63, 9, 16))

    painter.setPen(art.cap_pen)
    painter.setBrush(art.cap_fill)
    painter.drawPath(art.cap)

    painter.setPen(no_pen)
    painter.setBrush(art.blush)
    painter.drawEllipse(QRectF(40, 92, 14, 7))
    painter.drawEllipse(QRectF(92, 92, 14, 7))
    painter.setBrush(art.face)
    for x in (59, 88):
        if resting:
            painter.setPen(art.closed_eye)
            painter.drawArc(QRectF(x - 5, 79, 10, 10), 180 * 16, 180 * 16)
        else:
            painter.drawEllipse(QRectF(x - 3.5, 76, 7, 12))
    painter.setPen(art.mouth)
    painter.drawArc(QRectF(67, 88, 13, 12), 180 * 16, 180 * 16)
    painter.restore()
