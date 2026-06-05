# Original Profile Reference

オリジナルキーキャップの寸法・形状検討メモです。

`work/profile_reference.md` は商用近似を含む参照メモとして残し、このファイルでは自作プロファイル固有の狙いと判断理由を管理します。

## 基本方針

- `topConfig=None` の OPK 互換形状は変更しない。
- 新しい形状は `PROFILE_PRESETS` のプリセットとして追加する。
- 天面差分は `topConfig.surface`, `topConfig.outline`, `depthX`, `depthY`, `insetX`, `insetY`, `wallCurve` で表現する。
- STEP/STL を完成版として残す場合は `release/` にバージョン付きで保存する。

## 初期プリセット候補

| Preset | Surface | Outline | Notes |
| --- | --- | --- | --- |
| original_cherry_r1 | spherical | rounded_rect | 低めの行別形状 |
| original_cherry_r2 | spherical | rounded_rect | 低めの行別形状 |
| original_cherry_r3 | spherical | rounded_rect | 初期確認用 |
| original_cherry_r4 | spherical | rounded_rect | 低めの行別形状 |
| original_thumb | spherical | rounded_rect | 親指列用 |

## Roof thickness

- `original_cherry_*` uses `topConfig.roofThickness=3.0`.
- The value means minimum material thickness from the deepest top scoop to the inner top surface.
- `original_cherry_r4` uses `height=7.85` so the 2.5mm roof target and MX socket depth constraint can both be satisfied.
- `original_thumb` also uses `topConfig.roofThickness=3.0`.

## Angles

| Preset | Height | Angle |
| --- | ---: | ---: |
| original_cherry_r1 | 9.175 | 0 |
| original_cherry_r2 | 9.0 | 0 |
| original_cherry_r3 | 8.5 | -3 |
| original_cherry_r4 | 9.0 | -6 |
| original_thumb | 8.5 | 6 |

## Thumb row

- `original_thumb` uses `topConfig.surface="spherical"` for a concave thumb key top.

## Stem fit

- `original_cherry_*` and `original_thumb` use `crossLength=4.10`.
- `original_cherry_*` and `original_thumb` use `crossHorizontalWidth=1.20`.
- `original_cherry_*` and `original_thumb` use `crossVerticalWidth=1.10`.
- `original_cherry_*` and `original_thumb` use `chamfer=0.04`.
- Stem support ribs are disabled with `ribWidth=0`.

## Original Low Profile Variant

- `original_low_*` keeps the same original legend layout.
- `stemConfig.switchStemLength` is `3.3`.
- `stemConfig.socketClearance` is `0.4`, so the target insertion length is `3.7`.
- `stemConfig.cutDepth` is `3.7`.
- `stemConfig.baseOffset` is `1.4` and `stemConfig.lowerExtension` is `1.9`.
- The stem floor is `-0.5` relative to the skirt bottom, so the actual 3.3mm
  switch stem reaches `2.8` above the skirt bottom.
- `topConfig.roofThickness` is reduced to `1.60` for the lower body.
- Top scoop depth is reduced to `depthX=0.60`, `depthY=0.45`.

| Preset | Height | Angle |
| --- | ---: | ---: |
| original_low_r1 | 6.1 | 0 |
| original_low_r2 | 6.1 | 0 |
| original_low_r3 | 6.3 | -3 |
| original_low_r4 | 6.4 | -6 |
| original_low_thumb | 6.4 | 6 |
