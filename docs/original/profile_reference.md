# Original Profile Reference

オリジナルキーキャップ High/Low の形状メモです。

## 方針

- `opk.keycap()` のデフォルト形状は変更しない。
- High/Low の差分は `work/profile_presets.py` のプリセットと `work/original/layout.py` の割り当てで管理する。
- `original_cherry_*` と `original_thumb` は旧名互換 alias として残す。新しい変更では `original_high_*` を使う。

## High

High は旧 `original_cherry_*` 相当です。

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
out/original/high/
out/original/low/
out/legend_dxf/original/
```

Copy final release artifacts to `release/` only when they are intentionally preserved.
