"""MIT renderer for bounded MIT vector-art data."""
from functools import lru_cache
from importlib.resources import files
import json
from math import isfinite, sin
import re

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen

from .classic import draw_classic


CHARACTERS = ("sprout", "classic")


def safe_character(value):
    return value if value in CHARACTERS else "sprout"


@lru_cache(maxsize=1)
def artwork():
    raw = files("pomodoro").joinpath("art/sprout-tomato-v1.json").read_bytes()
    if len(raw) > 100000:
        raise ValueError("Character asset too large")
    return validate_artwork(json.loads(raw))


def validate_artwork(data):
    """Accept only bounded drawing data, never executable paths or markup."""
    if not isinstance(data, dict) or type(data.get("schema")) is not int or data["schema"] != 1:
        raise ValueError("Invalid character schema")
    layers = data.get("layers")
    if not isinstance(layers, list) or not 1 <= len(layers) <= 64:
        raise ValueError("Invalid character layers")
    palette = data.get("palette", {})
    if not isinstance(palette, dict) or not 1 <= len(palette) <= 32 or any(
            not isinstance(k, str) or not isinstance(c, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", c)
            for k, c in palette.items()):
        raise ValueError("Invalid character colors")

    def number(value):
        if type(value) not in (int, float) or not isfinite(value) or not -100 <= value <= 240:
            raise ValueError("Invalid character coordinate")

    if not isinstance(data.get("gradient"), list) or len(data["gradient"]) != 4:
        raise ValueError("Invalid gradient")
    for v in data["gradient"]:
        number(v)
    for layer in data["layers"]:
        if not isinstance(layer, dict):
            raise ValueError("Invalid character layer")
        if not isinstance(layer.get("kind"), str) or layer["kind"] not in {"path", "ellipse", "line"}:
            raise ValueError("Invalid drawing primitive")
        if layer.get("role") is not None and (not isinstance(layer["role"], str) or layer["role"] not in {"eye", "left_foot", "right_foot", "left_arm", "right_arm"}):
            raise ValueError("Invalid drawing role")
        for key in ("fill", "stroke"):
            colors = layer.get(key)
            if colors is None:
                continue
            if isinstance(colors, str):
                colors = [colors]
            if (not isinstance(colors, list) or not 1 <= len(colors) <= (2 if key == "fill" else 1)
                    or any(not isinstance(c, str) or c not in palette for c in colors)):
                raise ValueError("Unknown character color")
            if key == "stroke" and not isinstance(layer[key], str):
                raise ValueError("Invalid stroke")
        if layer.get("role") == "eye" and not isinstance(layer.get("fill"), str):
            raise ValueError("Invalid eye color")
        width = layer.get("width", 0)
        number(width)
        if not 0 <= width <= 10:
            raise ValueError("Invalid line width")
        left, right = layer.get("standing"), layer.get("seated")
        if not isinstance(left, list) or not isinstance(right, list) or len(left) != len(right):
            raise ValueError("Pose topology differs")
        if layer["kind"] == "path":
            if not 1 <= len(left) <= 64:
                raise ValueError("Invalid path size")
            for a, b in zip(left, right):
                if (not isinstance(a, list) or not isinstance(b, list) or not a or not b
                        or not isinstance(a[0], str) or a[0] not in {"M", "L", "C", "Z"} or a[0] != b[0]):
                    raise ValueError("Invalid path command")
                length = {"M": 3, "L": 3, "C": 7, "Z": 1}[a[0]]
                if len(a) != length or len(b) != length:
                    raise ValueError("Invalid path coordinates")
                for v in (*a[1:], *b[1:]):
                    number(v)
            if left[0][0] != "M":
                raise ValueError("Path must start with a move")
        else:
            if len(left) != 4:
                raise ValueError("Invalid primitive bounds")
            for v in (*left, *right):
                number(v)
            if layer["kind"] == "ellipse" and any(v < 0 for v in (*left[2:], *right[2:])):
                raise ValueError("Negative ellipse size")
    return data


def blend(a, b, amount):
    return [x + (y - x) * amount for x, y in zip(a, b)]


def pose_path(standing, seated, amount):
    path = QPainterPath()
    for a, b in zip(standing, seated):
        coords = blend(a[1:], b[1:], amount)
        if a[0] == "M": path.moveTo(*coords)
        elif a[0] == "L": path.lineTo(*coords)
        elif a[0] == "C": path.cubicTo(*coords)
        else: path.closeSubpath()
    return path


@lru_cache(maxsize=1)
def compiled():
    """Pens, brushes and both settled poses, built once instead of on every frame.

    A pet spends nearly all its time fully standing or fully seated, so only the
    short sit/stand transition still interpolates its geometry while painting.
    """
    data = artwork()
    palette = {name: QColor(value) for name, value in data["palette"].items()}
    layers = []
    for layer in data["layers"]:
        stroke, fill, kind = layer.get("stroke"), layer.get("fill"), layer["kind"]
        pen = QPen(palette[stroke], layer.get("width", 1), Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin) if stroke else Qt.PenStyle.NoPen
        if isinstance(fill, list):
            gradient = QLinearGradient(*data["gradient"])
            gradient.setColorAt(0, palette[fill[0]])
            gradient.setColorAt(1, palette[fill[-1]])
            brush = QBrush(gradient)
        else:
            brush = palette[fill] if fill else Qt.BrushStyle.NoBrush
        standing, seated = layer["standing"], layer["seated"]
        if kind == "path":
            settled = {amount: pose_path(standing, seated, amount) for amount in (0.0, 1.0)}
        else:
            settled = {amount: blend(standing, seated, amount) for amount in (0.0, 1.0)}
        closed_eye = None
        if layer.get("role") == "eye":
            closed_eye = QPen(palette[fill], 2.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        layers.append((layer.get("role"), kind, pen, brush, standing, seated, settled, closed_eye))
    return tuple(layers)


def draw_tomato(painter, phase=0.0, direction=1, walking=False, resting=False, reaction=None, seated=None, character="sprout"):
    seated = float(resting) if seated is None else max(0.0, min(1.0, seated))
    if character == "classic":
        return draw_classic(painter, phase, direction, walking, resting, reaction, seated)
    layers = compiled()
    walking = walking and seated == 0
    closed = resting and seated >= .5
    lifted = bool(reaction) and seated == 0
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(72, 0)
    painter.scale(direction, 1)
    painter.translate(-72, -abs(sin(phase)) * 2.5 if walking else 0)
    for role, kind, pen, brush, standing, seated_pose, settled, closed_eye in layers:
        moved = (walking and role in ("left_foot", "right_foot")) or (lifted and role in ("left_arm", "right_arm"))
        if moved:
            painter.save()
            if walking and role in ("left_foot", "right_foot"):
                sign = 1 if role == "left_foot" else -1
                painter.translate(sign * sin(phase) * 7, -max(0, sign * sin(phase)) * 4)
            if lifted and role in ("left_arm", "right_arm"):
                painter.translate(0, -8 * abs(sin(phase)) if reaction == "wave" else -7 if reaction == "cheer" else 0)
        painter.setPen(pen)
        painter.setBrush(brush)
        if kind == "path":
            painter.drawPath(settled[seated] if seated in settled else pose_path(standing, seated_pose, seated))
        else:
            values = settled[seated] if seated in settled else blend(standing, seated_pose, seated)
            if closed_eye is not None and closed:
                x, y, w, h = values
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(closed_eye)
                painter.drawArc(QRectF(x - 1, y + h * .15, w + 2, h * .7), 180 * 16, 180 * 16)
            elif kind == "ellipse":
                painter.drawEllipse(QRectF(*values))
            else:
                painter.drawLine(QPointF(*values[:2]), QPointF(*values[2:]))
        if moved:
            painter.restore()
    painter.restore()
