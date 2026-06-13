"""Original High/Low profile presets used by the keycap generator.

The public OPK default remains in ``opk.keycap()``. These presets are only
the tuned original keycap variants used by the scripts under ``work/original``.
"""


def _preset(
    *,
    base,
    top,
    height,
    angle,
    depth,
    curv,
    bFillet,
    tFillet,
    thickness,
    outline,
    surface,
    topEdgeFillet,
    axis="x",
    topX=None,
    topY=None,
    insetX=2.0,
    insetY=2.0,
    depthX=None,
    depthY=None,
    outerLimit=False,
    wallCurve=0.0,
    roofThickness=None,
    stemBaseOffset=2.0,
    stemLowerExtension=1.4,
    stemRibBaseOffset=None,
    stemRibHeight=None,
    stemRibReference=None,
    stemRibWidth=0.8,
    stemCrossLength=4.25,
    stemCrossHorizontalWidth=1.25,
    stemCrossVerticalWidth=1.25,
    stemChamfer=0.08,
    stemCutDepth=4.6,
    stemSwitchStemLength=3.7,
    stemSocketClearance=0.5,
):
    top_config = {
        "outline": outline,
        "surface": surface,
        "axis": axis,
        "depth": depth,
        "depthX": depthX,
        "depthY": depthY,
        "insetX": insetX,
        "insetY": insetY,
        "topEdgeFillet": topEdgeFillet,
        "outerLimit": outerLimit,
        "wallCurve": wallCurve,
        "roofThickness": roofThickness,
    }
    preset = {
        "base": base,
        "top": top,
        "height": height,
        "angle": angle,
        "depth": depth,
        "curv": curv,
        "bFillet": bFillet,
        "tFillet": tFillet,
        "thickness": thickness,
        "topConfig": top_config,
        "stemConfig": {
            "outerRadius": 2.85,
            "crossLength": stemCrossLength,
            "crossHorizontalWidth": stemCrossHorizontalWidth,
            "crossVerticalWidth": stemCrossVerticalWidth,
            "baseOffset": stemBaseOffset,
            "lowerExtension": stemLowerExtension,
            "cutDepth": stemCutDepth,
            "switchStemLength": stemSwitchStemLength,
            "socketClearance": stemSocketClearance,
            "chamfer": stemChamfer,
            "ribWidth": stemRibWidth,
        },
    }
    if stemRibBaseOffset is not None:
        preset["stemConfig"]["ribBaseOffset"] = stemRibBaseOffset
    if stemRibHeight is not None:
        preset["stemConfig"]["ribHeight"] = stemRibHeight
    if stemRibReference is not None:
        preset["stemConfig"]["ribReference"] = stemRibReference
    if topX is not None:
        preset["topX"] = topX
    if topY is not None:
        preset["topY"] = topY
    return preset


def _original_high(*, height, angle):
    return _preset(
        base=18.2,
        top=13.2,
        height=height,
        angle=angle,
        depth=0.65,
        curv=1.2,
        bFillet=0.9,
        tFillet=2.8,
        thickness=1.4,
        outline="rounded_rect",
        surface="spherical",
        topEdgeFillet=0.25,
        depthX=0.85,
        depthY=0.65,
        insetX=1.2,
        insetY=1.2,
        outerLimit=True,
        wallCurve=0.75,
        roofThickness=3.0,
        stemBaseOffset=1.4,
        stemRibReference="inner_top",
        stemRibWidth=0,
        stemCrossLength=4.10,
        stemCrossHorizontalWidth=1.20,
        stemCrossVerticalWidth=1.10,
        stemChamfer=0.04,
    )


def _original_low(*, height, angle):
    return _preset(
        base=18.2,
        top=13.2,
        height=height,
        angle=angle,
        depth=0.45,
        curv=1.2,
        bFillet=0.7,
        tFillet=1.8,
        thickness=1.25,
        outline="rounded_rect",
        surface="spherical",
        topEdgeFillet=0.2,
        depthX=0.60,
        depthY=0.45,
        insetX=1.2,
        insetY=1.2,
        outerLimit=True,
        wallCurve=0.55,
        roofThickness=1.60,
        stemBaseOffset=1.4,
        stemLowerExtension=1.9,
        stemRibReference="inner_top",
        stemRibWidth=0,
        stemCrossLength=4.10,
        stemCrossHorizontalWidth=1.20,
        stemCrossVerticalWidth=1.10,
        stemChamfer=0,
        stemCutDepth=3.7,
        stemSwitchStemLength=3.3,
        stemSocketClearance=0.4,
    )


PROFILE_PRESETS = {
    "original_high_r1": _original_high(height=9.175, angle=0),
    "original_high_r2": _original_high(height=9.0, angle=0),
    "original_high_r3": _original_high(height=8.5, angle=-3),
    "original_high_r4": _original_high(height=9.0, angle=-6),
    "original_high_thumb": _original_high(height=8.5, angle=6),
    "original_low_r1": _original_low(height=6.1, angle=0),
    "original_low_r2": _original_low(height=6.1, angle=0),
    "original_low_r3": _original_low(height=6.3, angle=-3),
    "original_low_r4": _original_low(height=6.4, angle=-6),
    "original_low_thumb": _original_low(height=6.4, angle=6),
}


# Compatibility aliases for scripts or notes that still use the previous names.
PROFILE_PRESETS.update(
    {
        "original_cherry_r1": PROFILE_PRESETS["original_high_r1"],
        "original_cherry_r2": PROFILE_PRESETS["original_high_r2"],
        "original_cherry_r3": PROFILE_PRESETS["original_high_r3"],
        "original_cherry_r4": PROFILE_PRESETS["original_high_r4"],
        "original_thumb": PROFILE_PRESETS["original_high_thumb"],
    }
)
