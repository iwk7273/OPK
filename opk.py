"""
==========================
  ██████  ██████  ██   ██
 ██    ██ ██   ██ ██  ██
 ██    ██ ██████  █████ 
 ██    ██ ██      ██  ██ 
  ██████  ██      ██   ██
==========================
 Open Programmatic Keycap
==========================

OPK is a spherical top keycap profile developed in CadQuery
(https://github.com/CadQuery/cadquery) and released under the very permissive
Apache License 2.0. It's especially suited for creating high/medium profile,
spherical top keycaps.

!!! The profile is still highly experimental and very alpha stage. ¡¡¡

If you use the code please give credit, if you do modifications consider 
releasing them back to the public under a permissive open source license.

Copyright (c) 2022 Matteo "Matt3o" Spinelli
https://matt3o.com
"""

import math
import cadquery as cq

_TOP_CONFIG_KEYS = {
    "outline",
    "surface",
    "axis",
    "depth",
    "depthX",
    "depthY",
    "insetX",
    "insetY",
    "topEdgeFillet",
    "outerLimit",
    "wallCurve",
}

_STEM_CONFIG_KEYS = {
    "outerRadius",
    "crossLength",
    "crossHorizontalWidth",
    "crossVerticalWidth",
    "baseOffset",
    "lowerExtension",
    "cutDepth",
    "switchStemLength",
    "socketClearance",
    "chamfer",
    "ribWidth",
    "ribBaseOffset",
    "ribHeight",
    "ribReference",
}

_INNER_TOP_LEGACY_MARGIN = 4.5
_DIMENSION_EPS = 0.01


def _require_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _positive_number(value, name):
    value = _require_number(value, name)
    if value <= 0:
        raise ValueError(f"{name} must be > 0")
    return value


def _non_negative_number(value, name):
    value = _require_number(value, name)
    if value < 0:
        raise ValueError(f"{name} must be >= 0")
    return value


def _number_config(config, key, default, prefix="topConfig"):
    value = config.get(key, default)
    if value is None:
        return None
    try:
        return _require_number(value, f"{prefix}.{key}")
    except ValueError as exc:
        raise ValueError(f"{prefix}.{key} must be a number or None") from exc


def _bool_config(config, key, default, prefix="topConfig"):
    value = config.get(key, default)
    if not isinstance(value, bool):
        raise ValueError(f"{prefix}.{key} must be a bool")
    return value


def _normalize_top_config(topConfig, depth, convex):
    config = dict(topConfig or {})
    unknown = set(config) - _TOP_CONFIG_KEYS
    if unknown:
        names = ", ".join(sorted(unknown))
        raise ValueError(f"Unsupported topConfig keys: {names}")

    outline = config.get("outline", "opk")
    if outline not in {"opk", "rounded_rect"}:
        raise ValueError("topConfig.outline must be 'opk' or 'rounded_rect'")

    surface = config.get("surface", "convex" if convex else "opk_spherical")
    if surface not in {"opk_spherical", "spherical", "cylindrical", "flat", "convex"}:
        raise ValueError(
            "topConfig.surface must be one of: opk_spherical, spherical, "
            "cylindrical, flat, convex"
        )

    axis = config.get("axis", "x")
    if axis not in {"x", "y"}:
        raise ValueError("topConfig.axis must be 'x' or 'y'")

    normalized = {
        "outline": outline,
        "surface": surface,
        "axis": axis,
        "depth": _number_config(config, "depth", depth),
        "depthX": _number_config(config, "depthX", None),
        "depthY": _number_config(config, "depthY", None),
        "insetX": _number_config(config, "insetX", 2.0),
        "insetY": _number_config(config, "insetY", 2.0),
        "topEdgeFillet": _number_config(config, "topEdgeFillet", 0.6),
        "outerLimit": _bool_config(config, "outerLimit", False),
        "wallCurve": _number_config(config, "wallCurve", 0.0),
    }

    for key in ("depth", "insetX", "insetY", "topEdgeFillet", "wallCurve"):
        if normalized[key] is not None and normalized[key] < 0:
            raise ValueError(f"topConfig.{key} must be >= 0")
    for key in ("depthX", "depthY"):
        if normalized[key] is not None and normalized[key] < 0:
            raise ValueError(f"topConfig.{key} must be >= 0")

    return normalized


def _normalize_stem_config(stemConfig):
    config = dict(stemConfig or {})
    unknown = set(config) - _STEM_CONFIG_KEYS
    if unknown:
        names = ", ".join(sorted(unknown))
        raise ValueError(f"Unsupported stemConfig keys: {names}")

    normalized = {
        "outerRadius": _number_config(config, "outerRadius", 2.85, "stemConfig"),
        "crossLength": _number_config(config, "crossLength", 4.25, "stemConfig"),
        "crossHorizontalWidth": _number_config(config, "crossHorizontalWidth", 1.30, "stemConfig"),
        "crossVerticalWidth": _number_config(config, "crossVerticalWidth", 1.30, "stemConfig"),
        "baseOffset": _number_config(config, "baseOffset", 4.5, "stemConfig"),
        "lowerExtension": _number_config(config, "lowerExtension", 0.6, "stemConfig"),
        "cutDepth": _number_config(config, "cutDepth", 4.6, "stemConfig"),
        "switchStemLength": _number_config(config, "switchStemLength", 3.7, "stemConfig"),
        "socketClearance": _number_config(config, "socketClearance", 0.5, "stemConfig"),
        "chamfer": _number_config(config, "chamfer", 0.08, "stemConfig"),
        "ribWidth": _number_config(config, "ribWidth", 0.8, "stemConfig"),
        "ribBaseOffset": _number_config(config, "ribBaseOffset", None, "stemConfig"),
        "ribHeight": _number_config(config, "ribHeight", None, "stemConfig"),
        "ribReference": config.get("ribReference", "base"),
    }

    for key, value in normalized.items():
        if key == "ribReference":
            continue
        if value is not None and value < 0:
            raise ValueError(f"stemConfig.{key} must be >= 0")
    if normalized["ribBaseOffset"] is None:
        normalized["ribBaseOffset"] = normalized["baseOffset"]
    if normalized["ribReference"] not in {"base", "inner_top"}:
        raise ValueError("stemConfig.ribReference must be 'base' or 'inner_top'")

    if normalized["crossLength"] <= normalized["crossHorizontalWidth"]:
        raise ValueError("stemConfig.crossLength must be larger than crossHorizontalWidth")
    if normalized["crossLength"] <= normalized["crossVerticalWidth"]:
        raise ValueError("stemConfig.crossLength must be larger than crossVerticalWidth")
    if normalized["baseOffset"] < normalized["lowerExtension"]:
        raise ValueError("stemConfig.baseOffset must be >= lowerExtension")
    required_socket_depth = normalized["switchStemLength"] + normalized["socketClearance"]
    if normalized["cutDepth"] < required_socket_depth:
        raise ValueError(
            "stemConfig.cutDepth must be >= switchStemLength + socketClearance "
            f"({required_socket_depth:.2f})"
        )

    return normalized


def _validate_positive_dimension(name, value, reason):
    if value <= _DIMENSION_EPS:
        raise ValueError(f"{name} must be > {_DIMENSION_EPS:.2f}mm; {reason}")


def _resolve_keycap_dimensions(
    *,
    unitX,
    unitY,
    base,
    top,
    topX,
    topY,
    curv,
    bFillet,
    tFillet,
    height,
    angle,
    thickness,
    topConfig,
):
    unitX = _positive_number(unitX, "unitX")
    unitY = _positive_number(unitY, "unitY")
    base = _positive_number(base, "base")
    top = _positive_number(top, "top")
    topX = top if topX is None else _positive_number(topX, "topX")
    topY = top if topY is None else _positive_number(topY, "topY")
    curv = min(_non_negative_number(curv, "curv"), 1.9)
    bFillet = _non_negative_number(bFillet, "bFillet")
    tFillet = _non_negative_number(tFillet, "tFillet")
    height = _positive_number(height, "height")
    angle = _require_number(angle, "angle")
    thickness = _positive_number(thickness, "thickness")

    bx = 19.05 * unitX - (19.05 - base)
    by = 19.05 * unitY - (19.05 - base)
    tx = 19.05 * unitX - (19.05 - topX)
    ty = 19.05 * unitY - (19.05 - topY)

    _validate_positive_dimension("derived base width", bx, "increase unitX or base")
    _validate_positive_dimension("derived base depth", by, "increase unitY or base")
    _validate_positive_dimension("derived top width", tx, "increase unitX or topX")
    _validate_positive_dimension("derived top depth", ty, "increase unitY or topY")

    mid_taper = 0.25 if topConfig["outerLimit"] else 0
    midx = bx - (bx - tx) * mid_taper
    midy = by - (by - ty) * mid_taper
    mid_fillet = bFillet if topConfig["outerLimit"] else (tFillet - bFillet) / 3

    _validate_positive_dimension("derived middle width", midx, "adjust base/topX/unitX")
    _validate_positive_dimension("derived middle depth", midy, "adjust base/topY/unitY")
    if mid_fillet < 0:
        raise ValueError("tFillet must be >= bFillet when topConfig.outerLimit is False")

    for name, size, radius in (
        ("bFillet", min(bx, by), bFillet),
        ("middle fillet", min(midx, midy), mid_fillet),
        ("tFillet", min(tx, ty), tFillet),
    ):
        max_radius = size / 2 - _DIMENSION_EPS
        if radius > max_radius:
            raise ValueError(f"{name} must be <= {max_radius:.2f}mm for the current dimensions")

    _validate_positive_dimension(
        "inner base width",
        bx - thickness * 2,
        "thickness must leave a positive inside width",
    )
    _validate_positive_dimension(
        "inner base depth",
        by - thickness * 2,
        "thickness must leave a positive inside depth",
    )
    _validate_positive_dimension(
        "inner middle width",
        midx - thickness * 3,
        "thickness must leave a positive middle shell width",
    )
    _validate_positive_dimension(
        "inner middle depth",
        midy - thickness * 3,
        "thickness must leave a positive middle shell depth",
    )
    _validate_positive_dimension(
        "inner top width",
        tx - thickness * 2 + 0.5,
        "thickness must leave a positive top shell width",
    )
    _validate_positive_dimension(
        "inner top depth",
        ty - thickness * 2 + 0.5,
        "thickness must leave a positive top shell depth",
    )

    return {
        "unitX": unitX,
        "unitY": unitY,
        "base": base,
        "top": top,
        "topX": topX,
        "topY": topY,
        "curv": curv,
        "bFillet": bFillet,
        "tFillet": tFillet,
        "height": height,
        "angle": angle,
        "thickness": thickness,
        "bx": bx,
        "by": by,
        "tx": tx,
        "ty": ty,
        "midx": midx,
        "midy": midy,
        "midFillet": mid_fillet,
    }


def _resolve_stem_geometry(stemConfig, height, angle):
    height = _positive_number(height, "height")
    angle = _require_number(angle, "angle")
    stem_floor = stemConfig["baseOffset"] - stemConfig["lowerExtension"]
    required_socket_depth = stemConfig["switchStemLength"] + stemConfig["socketClearance"]
    stem_tilt_allowance = stemConfig["outerRadius"] * abs(math.sin(math.radians(angle)))
    safe_socket_top_z = stem_floor + required_socket_depth + stem_tilt_allowance
    inner_top_z = max(height - _INNER_TOP_LEGACY_MARGIN, safe_socket_top_z)
    if inner_top_z >= height:
        raise ValueError(
            "Keycap is too low for the configured MX stem socket depth; "
            "reduce switchStemLength/socketClearance/cutDepth requirements or increase height"
        )

    max_rib_height = max(0, inner_top_z - safe_socket_top_z)
    resolved_rib_height = stemConfig["ribHeight"]
    if stemConfig["ribReference"] == "inner_top":
        resolved_rib_height = max_rib_height
        if stemConfig["ribHeight"] is not None:
            resolved_rib_height = min(stemConfig["ribHeight"], max_rib_height)

    return {
        "stemFloor": stem_floor,
        "requiredSocketDepth": required_socket_depth,
        "stemTiltAllowance": stem_tilt_allowance,
        "safeSocketTopZ": safe_socket_top_z,
        "innerTopZ": inner_top_z,
        "innerTopMargin": height - inner_top_z,
        "maxRibHeight": max_rib_height,
        "resolvedRibHeight": resolved_rib_height,
    }


def _fillet_sketch_vertices(sketch, radius, width, height):
    max_radius = max(0, min(width, height) / 2 - 0.01)
    radius = min(max(radius, 0), max_radius)
    if radius == 0:
        return sketch
    return sketch.vertices().fillet(radius)


def _make_top_outline(outline, tx, ty, curv, tension, tFillet):
    if outline == "rounded_rect":
        return _fillet_sketch_vertices(cq.Sketch().rect(tx, ty), tFillet, tx, ty)

    return (
        cq.Sketch()
        .arc((curv, curv*tension), (0, ty/2), (curv, ty-curv*tension))
        .arc((curv, ty-curv*tension), (tx/2, ty), (tx-curv, ty-curv*tension))
        .arc((tx-curv, ty-curv*tension), (tx, ty/2), (tx-curv, curv*tension))
        .arc((tx-curv, curv*tension), (tx/2, 0), (curv, curv*tension))
        .assemble()
        .vertices()
        .fillet(tFillet)
        .moved(cq.Location(cq.Vector(-tx/2, -ty/2, 0)))
    )


def _make_wall_section(width, depth, fillet):
    return _fillet_sketch_vertices(cq.Sketch().rect(width, depth), fillet, width, depth)


def _wall_dimension(base_size, top_size, t, wall_curve):
    linear_size = base_size + (top_size - base_size) * t
    curved_size = linear_size + wall_curve * math.sin(math.pi * t)
    return min(max(base_size, top_size), max(min(base_size, top_size), curved_size))


def _make_convex_scoop_cutter(bx, by, height, angle):
    return (
        cq.Workplane("YZ").transformed(offset=cq.Vector(0, height-2.1, -bx/2), rotate=cq.Vector(0, 0, angle))
        .moveTo(-by/2, -1)
        .threePointArc((0, 2), (by/2, -1))
        .lineTo(by/2, 10)
        .lineTo(-by/2, 10)
        .close()
        .extrude(bx, combine=False)
    )


def _make_opk_spherical_scoop_cutter(bx, by, height, angle, depth):
    return (
        cq.Workplane("YZ").transformed(offset=cq.Vector(0, height, bx/2), rotate=cq.Vector(0, 0, angle))
        .moveTo(-by/2+2,0)
        .threePointArc((0, min(-0.1, -depth+1.5)), (by/2-2, 0))
        .lineTo(by/2, height)
        .lineTo(-by/2, height)
        .close()
        .workplane(offset=-bx/2)
        .moveTo(-by/2-2, -0.5)
        .threePointArc((0, -depth), (by/2+2, -0.5))
        .lineTo(by/2, height)
        .lineTo(-by/2, height)
        .close()
        .workplane(offset=-bx/2)
        .moveTo(-by/2+2, 0)
        .threePointArc((0, min(-0.1, -depth+1.5)), (by/2-2, 0))
        .lineTo(by/2, height)
        .lineTo(-by/2, height)
        .close()
        .loft(combine=False)
    )


def _make_spherical_scoop_cutter(bx, by, height, angle, config):
    depth_y = config["depthY"] if config["depthY"] is not None else config["depth"]
    depth_x = config["depthX"] if config["depthX"] is not None else depth_y * 0.65
    inset_y = min(config["insetY"], max(0, by / 2 - 0.01))
    inset_x = min(config["insetX"], max(0, bx / 2 - 0.01))
    edge_depth = max(0, depth_y - depth_x)
    usable_half_x = max(0.01, bx / 2 - inset_x)

    def profile_depth(x_pos):
        normalized = min(1, abs(x_pos) / usable_half_x)
        x_curve = 1 - normalized**2
        return edge_depth + depth_x * x_curve

    def add_section(wp, section_depth):
        wp = wp.moveTo(-by/2 + inset_y, 0)
        if section_depth > 0.001:
            wp = wp.threePointArc((0, -section_depth), (by/2 - inset_y, 0))
        else:
            wp = wp.lineTo(by/2 - inset_y, 0)
        return wp.lineTo(by/2, height).lineTo(-by/2, height).close()

    x_positions = [
        bx/2,
        bx*3/8,
        bx/4,
        bx/8,
        0,
        -bx/8,
        -bx/4,
        -bx*3/8,
        -bx/2,
    ]
    scoop = cq.Workplane("YZ").transformed(
        offset=cq.Vector(0, height, x_positions[0]),
        rotate=cq.Vector(0, 0, angle),
    )
    scoop = add_section(scoop, profile_depth(x_positions[0]))
    previous_x = x_positions[0]
    for x_pos in x_positions[1:]:
        scoop = add_section(scoop.workplane(offset=x_pos - previous_x), profile_depth(x_pos))
        previous_x = x_pos

    return scoop.loft(combine=False)


def _make_cylindrical_x_scoop_cutter(bx, by, height, angle, depth, inset_y):
    inset_y = min(inset_y, max(0, by / 2 - 0.01))
    return (
        cq.Workplane("YZ").transformed(offset=cq.Vector(0, height, bx/2), rotate=cq.Vector(0, 0, angle))
        .moveTo(-by/2+inset_y, 0)
        .threePointArc((0, -depth), (by/2-inset_y, 0))
        .lineTo(by/2, height)
        .lineTo(-by/2, height)
        .close()
        .extrude(-bx, combine=False)
    )


def _make_cylindrical_scoop_cutter(bx, by, height, angle, config):
    if config["axis"] == "x":
        depth = config["depthY"] if config["depthY"] is not None else config["depth"]
        return _make_cylindrical_x_scoop_cutter(bx, by, height, angle, depth, config["insetY"])

    depth = config["depthX"] if config["depthX"] is not None else config["depth"]
    return _make_cylindrical_x_scoop_cutter(
        by,
        bx,
        height,
        angle,
        depth,
        config["insetX"],
    ).rotate((0, 0, 0), (0, 0, 1), 90)


def _make_scoop_cutter(config, bx, by, height, angle):
    surface = config["surface"]
    if surface == "flat" or config["depth"] == 0:
        return None
    if surface == "convex":
        return _make_convex_scoop_cutter(bx, by, height, angle)
    if surface == "opk_spherical":
        return _make_opk_spherical_scoop_cutter(bx, by, height, angle, config["depth"])
    if surface == "spherical":
        return _make_spherical_scoop_cutter(bx, by, height, angle, config)
    if surface == "cylindrical":
        return _make_cylindrical_scoop_cutter(bx, by, height, angle, config)
    raise ValueError(f"Unsupported topConfig.surface: {surface}")


def _fillet_top_edges(shape, radius):
    if radius <= 0:
        return shape

    radii = [radius]
    for fallback in (0.4, 0.25, 0.1):
        if fallback < radius and fallback not in radii:
            radii.append(fallback)

    for candidate in radii:
        try:
            return shape.edges(">Z").fillet(candidate)
        except Exception:
            pass

    return shape


def keycap(
    unitX: float = 1,           # keycap size in unit. Standard sizes: 1, 1.25, 1.5, ...
    unitY: float = 1,
    base: float = 18.2,         # 1-unit size in mm at the base
    top: float = 13.2,          # 1-unit size in mm at the top, actual hitting area will be slightly bigger
    curv: float = 1.7,          # Top side curvature. Higher value makes the top rounder (use small increments)
    bFillet: float = 0.5,       # Fillet at the base
    tFillet: float = 5,         # Fillet at the top
    height: float = 13,         # Height of the keycap before cutting the scoop (final height is lower)
    angle: float = 7,           # Angle of the top surface
    depth: float = 2.8,         # Scoop depth
    thickness: float = 1.5,     # Keycap sides thickness
    convex: bool = False,       # Is this a spacebar?
    legend: str = "",           # Legend
    legendDepth: float = -1.0,  # How deep to carve the legend, positive value makes the legend embossed
    font: str = "sans-serif",   # font name, use a font name including extension to use a local file
    fontsize: float = 10,       # the font size is in units
    pos: bool = False,          # use POS style stabilizers
    topX: float | None = None,  # optional top width for non-square top surfaces
    topY: float | None = None,  # optional top depth for non-square top surfaces
    topConfig: dict | None = None,
    stemConfig: dict | None = None
):

    topConfig = _normalize_top_config(topConfig, depth, convex)
    stemConfig = _normalize_stem_config(stemConfig)
    dims = _resolve_keycap_dimensions(
        unitX=unitX,
        unitY=unitY,
        base=base,
        top=top,
        topX=topX,
        topY=topY,
        curv=curv,
        bFillet=bFillet,
        tFillet=tFillet,
        height=height,
        angle=angle,
        thickness=thickness,
        topConfig=topConfig,
    )
    stem_geometry = _resolve_stem_geometry(stemConfig, dims["height"], dims["angle"])

    unitX = dims["unitX"]
    unitY = dims["unitY"]
    curv = dims["curv"]
    bFillet = dims["bFillet"]
    tFillet = dims["tFillet"]
    height = dims["height"]
    angle = dims["angle"]
    thickness = dims["thickness"]
    bx = dims["bx"]
    by = dims["by"]
    tx = dims["tx"]
    ty = dims["ty"]
    midx = dims["midx"]
    midy = dims["midy"]
    mid_fillet = dims["midFillet"]
    stem_floor = stem_geometry["stemFloor"]
    required_socket_depth = stem_geometry["requiredSocketDepth"]
    stem_tilt_allowance = stem_geometry["stemTiltAllowance"]
    inner_top_z = stem_geometry["innerTopZ"]
    inner_top_margin = stem_geometry["innerTopMargin"]

    # if spacebar make the top less round-y
    tension = .4 if topConfig["surface"] == "convex" else 1

    if unitX < 2 and unitY < 2:
        pos = False

    # Loft of rounded rectangles. wallCurve adds intermediate sections so the
    # side walls can bow slightly instead of tapering as flat planes.
    base = (
        cq.Sketch()
        .rect(bx, by)
        .vertices()
        .fillet(bFillet)
    )

    mid = (
        cq.Sketch()
        .rect(midx, midy)
        .vertices()
        .fillet(mid_fillet)
    )

    top = _make_top_outline(topConfig["outline"], tx, ty, curv, tension, tFillet)

    # Main shape
    if topConfig["wallCurve"] > 0:
        wall_sections = [base]
        for t in (0.22, 0.45, 0.68):
            section_width = _wall_dimension(bx, tx, t, topConfig["wallCurve"])
            section_depth = _wall_dimension(by, ty, t, topConfig["wallCurve"])
            section_fillet = bFillet + (tFillet - bFillet) * t
            wall_sections.append(
                _make_wall_section(section_width, section_depth, section_fillet)
                .moved(cq.Location(cq.Vector(0, 0, height*t), cq.Vector(1,0,0), angle*t))
            )
        wall_sections.append(top.moved(cq.Location(cq.Vector(0, 0, height), cq.Vector(1,0,0), angle)))
        keycap = cq.Workplane("XY").placeSketch(*wall_sections).loft()
    else:
        keycap = (
            cq.Workplane("XY")
            .placeSketch(base,
                        mid.moved(cq.Location(cq.Vector(0, 0, height/4), cq.Vector(1,0,0), angle/4)),
                        top.moved(cq.Location(cq.Vector(0, 0, height), cq.Vector(1,0,0), angle))
                        )
            .loft()
        )

    # Create a body that will be carved from the main shape to create the top scoop
    scoop = _make_scoop_cutter(topConfig, bx, by, height, angle)

    #show_object(tool, options={'alpha': 0.4})
    if scoop is not None:
        keycap = keycap - scoop
    
    # Top edge fillet
    keycap = _fillet_top_edges(keycap, topConfig["topEdgeFillet"])

    # Since the shell() function is not able to deal with complex shapes
    # we need to subtract a smaller keycap from the main shape
    shell = (
        cq.Workplane("XY").rect(bx-thickness*2, by-thickness*2)
        .workplane(offset=height/4).rect(midx-thickness*3, midy-thickness*3)
        .workplane().transformed(offset=cq.Vector(0, 0, height-height/4-inner_top_margin), rotate=cq.Vector(angle, 0, 0)).rect(tx-thickness*2+.5, ty-thickness*2+.5)
        .loft()
    )
    keycap = keycap - shell

    # create a temporary surface that will be used to project the stems to
    # this is needed because extrude(face) needs the entire extruded outline to be contained inside the destination face
    tmpface = shell.faces('>Z').workplane().rect(bx*2, by*2).val()
    tmpface = cq.Face.makeFromWires(tmpface)

    # Build the stem and the keycap guts

    if pos:     # POS-like stems
        stem_pts = []
        ribh_pts = []
        ribv_pts = []

        stem_num_x = math.floor(unitX)
        stem_num_y = math.floor(unitY)
        stem_start_x = round(-19.05 * (stem_num_x / 2) + 19.05 / 2, 6)
        stem_start_y = round(-19.05 * (stem_num_y / 2) + 19.05 / 2, 6)

        for i in range(0, stem_num_y):
            ribh_pts.extend([(0, stem_start_y+i*19.05)])
            for l in range(0, stem_num_x):
                if i == 0:
                    ribv_pts.extend([(stem_start_x+l*19.05, 0)])
                stem_pts.extend([(stem_start_x+l*19.05, stem_start_y+i*19.05)])

    else:       # standard stems
        stem_pts = [(0,0)]

        if ( unitY > unitX ):
            if unitY > 2.75:
                dist = unitY / 2 * 19.05 - 19.05 / 2
                stem_pts.extend([(0, dist), (0, -dist)])
            elif unitY > 1.75:
                dist = 2.25 / 2 * 19.05 - 19.05 / 2
                stem_pts.extend([(0, -dist), (0, dist)])
            
            ribh_pts = stem_pts
            ribv_pts = [(0,0)]
        else:
            if unitX > 2.75:
                dist = unitX / 2 * 19.05 - 19.05 / 2
                stem_pts.extend([(dist, 0), (-dist,0)])
            elif unitX > 1.75:      # keycaps smaller than 3unit all have 2.25 stabilizers
                dist = 2.25 / 2 * 19.05 - 19.05 / 2
                stem_pts.extend([(dist, 0), (-dist,0)])
            
            ribh_pts = [(0,0)]
            ribv_pts = stem_pts

    # this is the stem +
    stem2 = (
        cq.Sketch()
        .push(stem_pts)
        .rect(stemConfig["crossLength"], stemConfig["crossHorizontalWidth"])
        .rect(stemConfig["crossVerticalWidth"], stemConfig["crossLength"])
        .clean()
    )

    keycap = (
        keycap.faces("<Z").transformed(offset=cq.Vector(0, 0, stemConfig["baseOffset"])).workplane()
        .pushPoints(stem_pts)
        .circle(stemConfig["outerRadius"])
        .extrude(tmpface)
    )

    if stemConfig["ribWidth"] > 0:
        if stemConfig["ribReference"] == "inner_top":
            safe_socket_top_z = stem_floor + required_socket_depth + stem_tilt_allowance
            max_rib_height = max(0, inner_top_z - safe_socket_top_z)
            rib_height = max_rib_height
            if stemConfig["ribHeight"] is not None:
                rib_height = min(stemConfig["ribHeight"], max_rib_height)

            if rib_height > 0.01:
                rib_wp = cq.Workplane("XY").transformed(
                    offset=cq.Vector(0, 0, inner_top_z - rib_height),
                    rotate=cq.Vector(angle, 0, 0),
                )
                rib_h = (
                    rib_wp
                    .pushPoints(ribh_pts)
                    .rect(tx, stemConfig["ribWidth"])
                    .extrude(rib_height, combine=False)
                )
                rib_wp = cq.Workplane("XY").transformed(
                    offset=cq.Vector(0, 0, inner_top_z - rib_height),
                    rotate=cq.Vector(angle, 0, 0),
                )
                rib_v = (
                    rib_wp
                    .pushPoints(ribv_pts)
                    .rect(stemConfig["ribWidth"], ty)
                    .extrude(rib_height, combine=False)
                )
                keycap = keycap.union(rib_h).union(rib_v)
        elif stemConfig["ribHeight"] is None:
            keycap = (
                keycap.faces("<Z").transformed(offset=cq.Vector(0, 0, stemConfig["baseOffset"])).workplane()
                .pushPoints(ribh_pts)
                .rect(tx, stemConfig["ribWidth"])
                .extrude(tmpface)
                .pushPoints(ribv_pts)
                .rect(stemConfig["ribWidth"], ty)
                .extrude(tmpface)
            )
        else:
            rib_h = (
                cq.Workplane("XY")
                .workplane(offset=stemConfig["ribBaseOffset"])
                .pushPoints(ribh_pts)
                .rect(tx, stemConfig["ribWidth"])
                .extrude(stemConfig["ribHeight"])
            )
            rib_v = (
                cq.Workplane("XY")
                .workplane(offset=stemConfig["ribBaseOffset"])
                .pushPoints(ribv_pts)
                .rect(stemConfig["ribWidth"], ty)
                .extrude(stemConfig["ribHeight"])
            )
            keycap = keycap.union(rib_h).union(rib_v)

    if stemConfig["lowerExtension"] > 0:
        lower_stem = (
            cq.Workplane("XY")
            .workplane(offset=stem_floor)
            .pushPoints(stem_pts)
            .circle(stemConfig["outerRadius"])
            .extrude(stemConfig["lowerExtension"] + 0.02)
        )
        keycap = keycap.union(lower_stem)

    stem_cut = (
        cq.Workplane("XY")
        .workplane(offset=stem_floor - 0.02)
        .placeSketch(stem2)
        .extrude(stemConfig["cutDepth"] + 0.04, combine=False)
    )
    # Keep this cut after every boss/rib union so the required MX socket depth is
    # preserved even when profile-specific support ribs are added.
    keycap = keycap - stem_cut

    if stemConfig["chamfer"] > 0:
        keycap = keycap.faces(">Z[1]").edges("|X or |Y").chamfer(stemConfig["chamfer"])

    # Add the legend if present
    if legend and legendDepth != 0:
        fontPath = ''
        if font.endswith((".otf", ".ttf", ".ttc")):
            fontPath = font
            font = ''

        if legend.endswith('.dxf'):
            legend = (
                cq.importers
                .importDXF(legend)
                .wires().toPending()
                .extrude(-4)
                .translate((0,0,height+1))
                .rotateAboutCenter((1,0,0), angle)
            )
            # center the legend
            bb = legend.val().BoundingBox()
            legend = legend.translate((-bb.center.x, -bb.center.y, 0))
        else:
            legend = (
                cq.Workplane("XY").transformed(offset=cq.Vector(0, 0, height+1), rotate=cq.Vector(angle, 0, 0))
                .text(legend, fontsize, -4, font=font, fontPath=fontPath, halign="center", valign="center")
            )
            bb = legend.val().BoundingBox()
            # only center horizontally to keep the baseline
            legend = legend.translate((-bb.center.x, 0, 0))
        
        if legendDepth < 0:
            legend = legend - keycap
            legend = legend.translate((0,0,legendDepth))
            keycap = keycap - legend
            if scoop is not None:
                legend = legend - scoop      # this can be used to export the legend for 2 colors 3D printing
        else:
            if scoop is not None:
                scoop = scoop.translate((0,0,legendDepth))
                legend = legend - scoop
            legend = legend - keycap    # use this for multi-color 3D printing
            keycap = keycap + legend

        #show_object(legend, name="legend", options={'color': 'blue', 'alpha': 0})

    return keycap
