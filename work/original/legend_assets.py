from __future__ import annotations

import math
import re
from pathlib import Path

import ezdxf
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont


ORIGINAL_DIR = Path(__file__).resolve().parent
WORK_DIR = ORIGINAL_DIR.parent
OPK_ROOT = WORK_DIR.parent
KEYCAP_ROOT = OPK_ROOT.parent
KEYBOARD_SVG_DIR = KEYCAP_ROOT / "keyboard-svg"
KEYCAP_SET_GENERATOR = KEYBOARD_SVG_DIR / "generate-keycap-set.js"
OUT_DIR = OPK_ROOT / "out" / "legend_dxf" / "original"
BAHNSCHRIFT = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
LOGO_DXF = Path(r"C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf")

CUSTOM_TEXT_CONTOURS = {
    "N": [
        [(180.0, 1.0), (180.0, 1454.0), (382.0, 1454.0), (382.0, 1.0), (180.0, 1.0)],
        [(1052.0, 1.0), (1052.0, 1454.0), (1254.0, 1454.0), (1254.0, 1.0), (1052.0, 1.0)],
        [(365.0, 1454.0), (1076.0, 330.0), (1067.0, 1.0), (358.0, 1108.0), (365.0, 1454.0)],
    ],
    "M": [
        [(180.0, 0.0), (180.0, 1454.0), (379.0, 1454.0), (379.0, 0.0), (180.0, 0.0)],
        [(1217.0, 0.0), (1217.0, 1454.0), (1416.0, 1454.0), (1416.0, 0.0), (1217.0, 0.0)],
        [(371.0, 1454.0), (798.0, 494.0), (727.0, 202.0), (369.0, 1005.0), (371.0, 1454.0)],
        [(798.0, 494.0), (1225.0, 1454.0), (1217.0, 1089.0), (869.0, 202.0), (798.0, 494.0)],
    ],
}

PATH_TOKEN_RE = re.compile(
    r"[AaCcHhLlMmQqVvZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
)


def ensure_original_legend_assets() -> dict[str, str]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in OUT_DIR.glob("*.dxf"):
        path.unlink()

    assets: dict[str, str] = {}
    if LOGO_DXF.exists():
        assets["logo"] = str(LOGO_DXF)

    for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        assets[char] = str(_write_text_asset(f"alpha_{char}", char, font_size=5.3, max_width=8.0, x_scale=0.8))

    assets["quote_pair"] = str(_write_pair_asset("quote_pair", "'", '"'))
    assets["minus_equal_pair"] = str(_write_pair_asset("minus_equal_pair", "-", "="))
    assets["comma_pair"] = str(_write_pair_asset("comma_pair", ",", "<"))
    assets["dot_pair"] = str(_write_pair_asset("dot_pair", ".", ">"))
    assets["slash_pair"] = str(_write_pair_asset("slash_pair", "/", "?"))

    for icon in ("diamond", "option", "command", "backspace", "control"):
        assets[icon] = str(_write_icon_asset(icon, icon, size=18.0 * 0.285))

    return assets


def _write_text_asset(
    name: str,
    text: str,
    *,
    font_size: float,
    max_width: float,
    x_scale: float = 1.0,
) -> Path:
    path = OUT_DIR / f"{name}.dxf"
    contours = _scaled_text_contours(text, font_size=font_size, center=(0, 0), max_width=max_width, x_scale=x_scale)
    _write_dxf(path, contours)
    return path


def _write_pair_asset(name: str, main: str, sub: str) -> Path:
    path = OUT_DIR / f"{name}.dxf"
    sub_size = 4.0 if sub in {"<", ">"} else 3.3
    main_size = 4.0 if main == "/" else 5.1
    contours = []
    contours.extend(_scaled_text_contours(sub, font_size=sub_size, center=(0, 3.8), max_width=6.5))
    contours.extend(_scaled_text_contours(main, font_size=main_size, center=(0, -3.1), max_width=7.0))
    _write_dxf(path, contours)
    return path


def _write_icon_asset(name: str, icon_name: str, *, size: float) -> Path:
    path = OUT_DIR / f"{name}.dxf"
    contours = _phosphor_icon_contours(icon_name, center=(0, 0), size=size)
    _write_dxf(path, contours)
    return path


def _text_contours(text: str) -> list[list[tuple[float, float]]]:
    if text in CUSTOM_TEXT_CONTOURS:
        return [[(float(x), float(y)) for x, y in contour] for contour in CUSTOM_TEXT_CONTOURS[text]]

    font_path = BAHNSCHRIFT
    if not font_path.exists():
        raise FileNotFoundError(f"Missing font: {font_path}")

    font = TTFont(font_path)
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"].metrics
    units_per_em = font["head"].unitsPerEm
    cursor_x = 0.0
    contours: list[list[tuple[float, float]]] = []

    for char in text:
        if char == " ":
            cursor_x += hmtx.get(cmap.get(ord(" "), ""), (units_per_em * 0.35, 0))[0]
            continue

        glyph_name = cmap.get(ord(char))
        if not glyph_name:
            raise ValueError(f"Font does not contain U+{ord(char):04X} ({char!r})")

        for contour in _flatten_glyph(glyph_set[glyph_name], glyph_set):
            contours.append([(x + cursor_x, y) for x, y in contour])

        cursor_x += hmtx[glyph_name][0]

    return contours


def _scaled_text_contours(
    text: str,
    *,
    font_size: float,
    center: tuple[float, float],
    max_width: float | None = None,
    x_scale: float = 1.0,
) -> list[list[tuple[float, float]]]:
    contours = _text_contours(text)
    if not contours:
        return []

    units_per_em = _font_units_per_em()
    scale = font_size / units_per_em
    transformed = [
        [(x * scale * x_scale, y * scale) for x, y in contour]
        for contour in contours
    ]
    if max_width is not None:
        min_x, max_x, _, _ = _bounds(transformed)
        width = max_x - min_x
        if width > max_width:
            shrink = max_width / width
            transformed = [
                [(x * shrink, y * shrink) for x, y in contour]
                for contour in transformed
            ]

    return _center_contours(transformed, center)


def _font_units_per_em() -> int:
    font_path = BAHNSCHRIFT
    if not font_path.exists():
        raise FileNotFoundError(f"Missing font: {font_path}")
    return TTFont(font_path)["head"].unitsPerEm


def _flatten_glyph(glyph, glyph_set, segments: int = 14) -> list[list[tuple[float, float]]]:
    pen = DecomposingRecordingPen(glyph_set)
    glyph.draw(pen)
    contours = []
    contour: list[tuple[float, float]] = []
    current = None
    start = None

    for op, pts in pen.value:
        if op == "moveTo":
            if contour:
                contours.append(contour)
            current = tuple(pts[0])
            start = current
            contour = [current]
        elif op == "lineTo":
            current = tuple(pts[0])
            contour.append(current)
        elif op == "qCurveTo":
            controls = [None if point is None else tuple(point) for point in pts]
            if controls[-1] is None:
                controls[-1] = start
            p0 = current
            for index, p1 in enumerate(controls[:-1]):
                p2 = controls[-1] if index == len(controls) - 2 else _midpoint(p1, controls[index + 1])
                for step in range(1, segments + 1):
                    contour.append(_quad_point(p0, p1, p2, step / segments))
                p0 = p2
            current = p0
        elif op == "curveTo":
            p1, p2, p3 = [tuple(point) for point in pts]
            for step in range(1, segments + 1):
                contour.append(_cubic_point(current, p1, p2, p3, step / segments))
            current = p3
        elif op == "closePath":
            if contour and _distance(contour[0], contour[-1]) > 1e-6:
                contour.append(contour[0])
            if contour:
                contours.append(contour)
            contour = []
            current = None
            start = None
        elif op == "endPath":
            if contour:
                contours.append(contour)
            contour = []
            current = None
            start = None

    if contour:
        contours.append(contour)

    return contours


def _phosphor_icon_contours(
    icon_name: str,
    *,
    center: tuple[float, float],
    size: float,
) -> list[list[tuple[float, float]]]:
    scale = size / 256.0
    cx, cy = center
    return [
        [(cx + (x - 128.0) * scale, cy + (128.0 - y) * scale) for x, y in contour]
        for contour in _icon_contours(icon_name)
    ]


def _icon_contours(icon_name: str) -> list[list[tuple[float, float]]]:
    js = KEYCAP_SET_GENERATOR.read_text(encoding="utf8")
    match = re.search(rf"\b{re.escape(icon_name)}:\s*`(.+?)`,", js, re.S)
    if not match:
        raise KeyError(f"Missing icon in {KEYCAP_SET_GENERATOR}: {icon_name}")

    contours = []
    for path_data in re.findall(r'<path\b[^>]*\sd="([^"]+)"', match.group(1), re.S):
        contours.extend(_parse_svg_path(path_data))
    return contours


def _parse_svg_path(path_data: str) -> list[list[tuple[float, float]]]:
    tokens = PATH_TOKEN_RE.findall(path_data.replace(",", " "))
    index = 0
    command = None
    current = (0.0, 0.0)
    start = (0.0, 0.0)
    contour: list[tuple[float, float]] = []
    contours: list[list[tuple[float, float]]] = []

    def has_number() -> bool:
        return index < len(tokens) and not re.match(r"^[A-Za-z]$", tokens[index])

    def number() -> float:
        nonlocal index
        value = float(tokens[index])
        index += 1
        return value

    def move_to(point: tuple[float, float]) -> None:
        nonlocal contour, current, start
        if contour:
            contours.append(contour)
        current = point
        start = point
        contour = [point]

    def line_to(point: tuple[float, float]) -> None:
        nonlocal current
        current = point
        contour.append(point)

    while index < len(tokens):
        token = tokens[index]
        if re.match(r"^[A-Za-z]$", token):
            command = token
            index += 1
        if command is None:
            raise ValueError(f"SVG path starts without a command: {path_data}")

        relative = command.islower()
        cmd = command.upper()

        if cmd == "M":
            first = True
            while has_number():
                x, y = number(), number()
                if relative:
                    x += current[0]
                    y += current[1]
                if first:
                    move_to((x, y))
                    first = False
                else:
                    line_to((x, y))
            command = "l" if relative else "L"
        elif cmd == "L":
            while has_number():
                x, y = number(), number()
                if relative:
                    x += current[0]
                    y += current[1]
                line_to((x, y))
        elif cmd == "H":
            while has_number():
                x = number() + (current[0] if relative else 0)
                line_to((x, current[1]))
        elif cmd == "V":
            while has_number():
                y = number() + (current[1] if relative else 0)
                line_to((current[0], y))
        elif cmd == "Q":
            while has_number():
                p1 = (number(), number())
                p2 = (number(), number())
                if relative:
                    p1 = (p1[0] + current[0], p1[1] + current[1])
                    p2 = (p2[0] + current[0], p2[1] + current[1])
                p0 = current
                for step in range(1, 15):
                    line_to(_quad_point(p0, p1, p2, step / 14))
        elif cmd == "C":
            while has_number():
                p1 = (number(), number())
                p2 = (number(), number())
                p3 = (number(), number())
                if relative:
                    p1 = (p1[0] + current[0], p1[1] + current[1])
                    p2 = (p2[0] + current[0], p2[1] + current[1])
                    p3 = (p3[0] + current[0], p3[1] + current[1])
                p0 = current
                for step in range(1, 17):
                    line_to(_cubic_point(p0, p1, p2, p3, step / 16))
        elif cmd == "A":
            while has_number():
                rx, ry = number(), number()
                rotation = number()
                large_arc = int(number())
                sweep = int(number())
                x, y = number(), number()
                if relative:
                    x += current[0]
                    y += current[1]
                for point in _arc_points(current, (x, y), rx, ry, rotation, large_arc, sweep):
                    line_to(point)
        elif cmd == "Z":
            if contour and _distance(contour[0], contour[-1]) > 1e-6:
                contour.append(contour[0])
            if contour:
                contours.append(contour)
            contour = []
            current = start
        else:
            raise ValueError(f"Unsupported SVG path command: {command}")

    if contour:
        contours.append(contour)

    return contours


def _arc_points(
    p0: tuple[float, float],
    p1: tuple[float, float],
    rx: float,
    ry: float,
    rotation: float,
    large_arc: int,
    sweep: int,
) -> list[tuple[float, float]]:
    x1, y1 = p0
    x2, y2 = p1
    rx = abs(rx)
    ry = abs(ry)
    if rx == 0 or ry == 0 or _distance(p0, p1) < 1e-9:
        return [p1]

    phi = math.radians(rotation % 360)
    cos_phi = math.cos(phi)
    sin_phi = math.sin(phi)
    dx = (x1 - x2) / 2
    dy = (y1 - y2) / 2
    x1p = cos_phi * dx + sin_phi * dy
    y1p = -sin_phi * dx + cos_phi * dy

    radius_check = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if radius_check > 1:
        scale = math.sqrt(radius_check)
        rx *= scale
        ry *= scale

    numerator = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    denominator = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    coef = 0 if denominator == 0 else math.sqrt(max(0, numerator / denominator))
    if large_arc == sweep:
        coef = -coef

    cxp = coef * (rx * y1p / ry)
    cyp = coef * (-ry * x1p / rx)
    cx = cos_phi * cxp - sin_phi * cyp + (x1 + x2) / 2
    cy = sin_phi * cxp + cos_phi * cyp + (y1 + y2) / 2

    def angle_between(a: tuple[float, float], b: tuple[float, float]) -> float:
        dot = a[0] * b[0] + a[1] * b[1]
        det = a[0] * b[1] - a[1] * b[0]
        return math.atan2(det, dot)

    v1 = ((x1p - cxp) / rx, (y1p - cyp) / ry)
    v2 = ((-x1p - cxp) / rx, (-y1p - cyp) / ry)
    theta1 = angle_between((1, 0), v1)
    delta = angle_between(v1, v2)
    if not sweep and delta > 0:
        delta -= 2 * math.pi
    elif sweep and delta < 0:
        delta += 2 * math.pi

    segments = max(4, math.ceil(abs(delta) / (math.pi / 8)))
    points = []
    for step in range(1, segments + 1):
        theta = theta1 + delta * step / segments
        x = cx + rx * math.cos(theta) * cos_phi - ry * math.sin(theta) * sin_phi
        y = cy + rx * math.cos(theta) * sin_phi + ry * math.sin(theta) * cos_phi
        points.append((x, y))
    return points


def _bounds(contours: list[list[tuple[float, float]]]) -> tuple[float, float, float, float]:
    points = [point for contour in contours for point in contour]
    return (
        min(point[0] for point in points),
        max(point[0] for point in points),
        min(point[1] for point in points),
        max(point[1] for point in points),
    )


def _center_contours(
    contours: list[list[tuple[float, float]]],
    center: tuple[float, float],
) -> list[list[tuple[float, float]]]:
    min_x, max_x, min_y, max_y = _bounds(contours)
    offset_x = center[0] - (min_x + max_x) / 2
    offset_y = center[1] - (min_y + max_y) / 2
    return [[(x + offset_x, y + offset_y) for x, y in contour] for contour in contours]


def _write_dxf(path: Path, contours: list[list[tuple[float, float]]]) -> None:
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    if "LEGEND" not in doc.layers:
        doc.layers.add("LEGEND")
    msp = doc.modelspace()
    for contour in contours:
        cleaned = _clean_contour(contour)
        if len(cleaned) < 2:
            continue
        closed = len(cleaned) > 2 and _distance(cleaned[0], cleaned[-1]) < 1e-5
        points = cleaned[:-1] if closed else cleaned
        msp.add_lwpolyline(points, close=closed, dxfattribs={"layer": "LEGEND"})
    doc.saveas(path)


def _clean_contour(contour: list[tuple[float, float]]) -> list[tuple[float, float]]:
    cleaned = []
    for point in contour:
        if not cleaned or _distance(cleaned[-1], point) > 1e-5:
            cleaned.append(point)
    return cleaned


def _midpoint(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _quad_point(p0, p1, p2, t):
    mt = 1 - t
    return (
        mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
        mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
    )


def _cubic_point(p0, p1, p2, p3, t):
    mt = 1 - t
    return (
        mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
        mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1],
    )


def _distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])
