# Profile Reference

High/Low キーキャップの形状メモです。

## 方針

- High/Low の差分は `work/profile_presets.py` のプリセットと `work/layout.py` の割り当てで管理する。
- High は `original_high_*`、Low は `original_low_*` を使う。

## High

High は `original_high_*` プリセットです。

| Preset | Height | Angle | Surface | Roof |
| --- | ---: | ---: | --- | ---: |
| original_high_r1 | 9.175 | 0 | spherical | 3.0 |
| original_high_r2 | 9.0 | 0 | spherical | 3.0 |
| original_high_r3 | 8.5 | -3 | spherical | 3.0 |
| original_high_r4 | 9.0 | -6 | spherical | 3.0 |
| original_high_thumb | 8.5 | 6 | spherical | 3.0 |

Stem settings:

- `crossLength=4.10`
- `crossHorizontalWidth=1.20`
- `crossVerticalWidth=1.10`
- `chamfer=0.04`
- `ribWidth=0`

## Low

Low は High と同じ配列・刻印を使い、低背用プリセットだけを差し替えます。

| Preset | Height | Angle | Surface | Roof |
| --- | ---: | ---: | --- | ---: |
| original_low_r1 | 6.1 | 0 | spherical | 1.60 |
| original_low_r2 | 6.1 | 0 | spherical | 1.60 |
| original_low_r3 | 6.3 | -3 | spherical | 1.60 |
| original_low_r4 | 6.4 | -6 | spherical | 1.60 |
| original_low_thumb | 6.4 | 6 | spherical | 1.60 |

Stem settings:

- `switchStemLength=3.3`
- `socketClearance=0.4`
- `cutDepth=3.7`
- `baseOffset=1.4`
- `lowerExtension=1.9`
- `crossLength=4.10`
- `crossHorizontalWidth=1.20`
- `crossVerticalWidth=1.10`
- `chamfer=0`
- `ribWidth=0`

## Output

Generated files go under:

```text
out/high/
out/low/
out/legend_dxf/
```
