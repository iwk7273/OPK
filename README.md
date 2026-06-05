# OPK

OPK は CadQuery でキーキャップ形状を生成するための Python/CAD リポジトリです。
元々は球面トップの中-高プロファイルキーキャップを作るための実験的なプロファイルとして公開されています。

このフォークでは、元の OPK 形状を保ちながら、トップ面の生成方式を `topConfig` で切り替えられるように拡張しています。
DSA/SA 風の球面トップだけでなく、Cherry/OEM/DCS 風の cylindrical top も近似的にプレビューできます。

## セットアップ

Python 3.11 の仮想環境を使います。

```powershell
cd C:\Users\iwkno\Documents\keyboard\meteorite40_ZMK\keycap\OPK
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: cadquery
```

CadQuery の依存関係は大きいため、初回インストールには時間がかかります。
CQ-Editor を使う場合は、CQ-Editor 側に同梱されている CadQuery でも動作します。

## 最小例

```python
import opk

cap = opk.keycap()
show_object(cap)
```

STEP/STL に書き出す場合:

```python
import opk
from cadquery import exporters

cap = opk.keycap(unitX=1, legend="")

exporters.export(cap, "keycap.step")
exporters.export(cap, "keycap.stl", tolerance=0.001, angularTolerance=0.05)
```

## `topConfig`

`opk.keycap()` は従来の引数に加えて、末尾で `topConfig` を受け取れます。
`topConfig=None` の場合は従来の OPK 互換形状です。

```python
cap = opk.keycap(
    unitX=1,
    unitY=1,
    topX=11.8,
    topY=14.4,
    height=9.0,
    angle=3,
    topConfig={
        "outline": "rounded_rect",
        "surface": "cylindrical",
        "axis": "x",
        "depth": 0.3,
        "depthX": None,
        "depthY": None,
        "insetX": 2.0,
        "insetY": 2.0,
        "topEdgeFillet": 0.35,
        "outerLimit": True,
        "wallCurve": 0.0,
        "roofThickness": None,
    },
)
```

### `outline`

- `opk`: 元の OPK に近い、丸みの強いトップ外形
- `rounded_rect`: Cherry/OEM/DCS 風に側壁のカーブを抑えた外形

### `surface`

- `opk_spherical`: 元の OPK 互換スクープ
- `spherical`: X/Y 両方向に窪む球面風スクープ
- `cylindrical`: Cherry/OEM/DCS 向けの一方向スクープ
- `flat`: スクープなしの平面トップ
- `convex`: スペースバー向けの凸形状

`cylindrical` では `axis="x"` が通常の Cherry 風の想定です。
Cherry のように天面が正方形ではないプロファイルでは、`topX` と `topY` で 1u 天面寸法を個別に指定できます。
`outerLimit=True` はクリップで外形を切るのではなく、中間断面を少し絞って、下部の垂直な帯や最大外形の膨らみを抑えます。
`wallCurve` は側壁用の追加ロフト断面を作り、側壁を少し外向きに湾曲させます。`0` は従来どおりで、プレビュー調整では `0.2-0.6mm` 程度を目安にします。

## `stemConfig`

裏面の MX ステム穴も `stemConfig` で調整できます。
未指定時は互換性を優先した共通値を使います。
`work/profile_presets.py` の各プロファイルプリセットでは、プロファイルごとに見え方が自然になるよう `stemConfig` も含めています。

```python
cap = opk.keycap(
    stemConfig={
        "outerRadius": 2.85,
        "crossLength": 4.25,
        "crossHorizontalWidth": 1.25,
        "crossVerticalWidth": 1.25,
        "baseOffset": 2.0,
        "lowerExtension": 1.4,
        "cutDepth": 4.6,
        "switchStemLength": 3.7,
        "socketClearance": 0.5,
        "chamfer": 0.08,
        "ribWidth": 0.8,
        "ribReference": "inner_top",
    },
)
```

主に調整する値:

- `crossLength`: 十字穴の全長
- `crossHorizontalWidth`: 横方向スロットの幅
- `crossVerticalWidth`: 縦方向スロットの幅
- `outerRadius`: ステム外周ボスの半径
- `baseOffset`: 内側天面へ伸びるステムボスの開始高さ
- `lowerExtension`: 裏面側へ追加で伸ばす長さ
- ステム下端の高さは `baseOffset - lowerExtension` です。Cherry プリセットはこの値が 0 になるようにして、キーキャップ底面とステム下端を揃えています。
- `switchStemLength`: 想定するスイッチ側 MX ステム長。標準値は約 3.7mm です。
- `socketClearance`: ステム穴の深さに追加する余裕です。標準値は 0.5mm で、有効差し込み長を約 4.2mm にします。
- `cutDepth`: 十字穴の切削深さ。`switchStemLength + socketClearance` 以上である必要があります。
- 低い行でも有効差し込み長が不足しないよう、キー内側天面は `baseOffset - lowerExtension + switchStemLength + socketClearance` 以上の高さへ自動調整されます。傾斜行ではステムボス半径分の傾きも補正します。
- `ribWidth`: ステムサポートリブの幅
- `ribReference`: ステムサポートリブの高さ基準。`inner_top` はキー内側天面の裏から下方向に配置します。
- `ribBaseOffset`: `ribReference="base"` の場合の開始高さ。未指定時は `baseOffset` と同じです。
- `ribHeight`: ステムサポートリブの高さ。`ribReference="inner_top"` では、未指定時に有効差し込み長を侵さない範囲で自動調整されます。
- `chamfer`: 十字穴周辺の面取り。大きすぎると穴が潰れて見えます。

## パラメータ制約

`opk.keycap()` は、CadQuery の生成途中で壊れやすい条件を先に検査します。
不正な値は `ValueError` になります。

### 基本寸法

- `unitX`, `unitY`, `base`, `top`, `topX`, `topY`, `height`, `thickness` は有限の数値で、0 より大きい必要があります。
- `curv`, `bFillet`, `tFillet`, `depth`, `depthX`, `depthY`, `insetX`, `insetY`, `topEdgeFillet`, `wallCurve` は有限の数値で、0 以上です。
- `curv` は 1.9 を超える場合、従来互換のため 1.9 に丸められます。
- `angle` は有限の数値です。負の値も行角度として許可します。
- `topX` / `topY` を省略した場合は `top` が使われます。

### 派生寸法

1u 以外も同じ式で派生寸法を計算します。

```text
bx = 19.05 * unitX - (19.05 - base)
by = 19.05 * unitY - (19.05 - base)
tx = 19.05 * unitX - (19.05 - topX)
ty = 19.05 * unitY - (19.05 - topY)
```

以下がすべて正の寸法として残る必要があります。

- 外形: `bx`, `by`, `tx`, `ty`
- 中間断面: `midx`, `midy`
- シェル内側: `bx - thickness * 2`, `by - thickness * 2`
- 中間シェル内側: `midx - thickness * 3`, `midy - thickness * 3`
- トップシェル内側: `tx - thickness * 2 + 0.5`, `ty - thickness * 2 + 0.5`

`topConfig.outerLimit=False` の場合、中間断面のフィレットは `(tFillet - bFillet) / 3` です。
そのため `tFillet >= bFillet` が必要です。
各フィレットは対象断面の短辺の半分未満にしてください。

### `topConfig` の許可値

- `outline`: `opk`, `rounded_rect`
- `surface`: `opk_spherical`, `spherical`, `cylindrical`, `flat`, `convex`
- `axis`: `x`, `y`
- `outerLimit`: `True` または `False`

### `stemConfig` の制約

- 数値パラメータは有限の数値で、0 以上です。
- `ribHeight` と `ribBaseOffset` は `None` を許可します。
- `ribReference` は `base` または `inner_top` です。
- `crossLength > crossHorizontalWidth`
- `crossLength > crossVerticalWidth`
- `baseOffset` and `lowerExtension` must be >= 0. `lowerExtension` may exceed
  `baseOffset` when a profile intentionally lets the stem boss extend below
  the skirt bottom.
- `cutDepth >= switchStemLength + socketClearance`

ステムの有効差し込み長は以下です。

```text
requiredSocketDepth = switchStemLength + socketClearance
```

標準値は `3.7 + 0.5 = 4.2mm` です。
傾斜行では片側が短く見えるため、ステムボス半径から以下の補正を入れます。

```text
stemTiltAllowance = outerRadius * abs(sin(radians(angle)))
safeSocketTopZ = baseOffset - lowerExtension + requiredSocketDepth + stemTiltAllowance
```

`height` は `safeSocketTopZ` より高い必要があります。
`ribReference="inner_top"` の場合、リブ高さは以下の範囲に自動で収まります。

```text
maxRibHeight = max(0, innerTopZ - safeSocketTopZ)
resolvedRibHeight = min(ribHeight, maxRibHeight)  # ribHeight 指定時
resolvedRibHeight = maxRibHeight                 # ribHeight 未指定時
```

Cherry R3/R4 のように低い行では、有効差し込み長 4.2mm を優先するとリブ高さが 0 になる場合があります。

### MX ステムまわりの目安

- `switchStemLength`: 3.6-3.8mm 程度
- `socketClearance`: 0.3-0.6mm 程度
- `requiredSocketDepth`: 4.0-4.4mm 程度
- `crossLength`: 4.1-4.3mm 程度
- `crossHorizontalWidth`, `crossVerticalWidth`: 1.25-1.35mm 程度
- `outerRadius`: 2.7-3.0mm 程度
- `chamfer`: 0.05-0.12mm 程度

## 作業用ファイル

実験用のファイルは `work/` に置いています。

- `work/preview_test_key.py`: CQ-Editor で開くメインのプレビュー
- `work/preview_cherry_key.py`: Cherry R3 風プレビュー
- `work/preview_all_profiles.py`: 全プロファイルプリセットの一覧プレビュー
- `work/previews/`: プロファイル別の CQ-Editor プレビュー
- `work/make_test_key.py`: プリセットから STEP/STL を生成
- `work/profile_presets.py`: プロファイル近似プリセット
- `work/profile_reference.md`: プロファイル寸法の参照メモ

CQ-Editor で確認する場合は `work/preview_test_key.py` を開いて Render します。
全プロファイルを並べて比較する場合は `work/preview_all_profiles.py` を開いて Render します。
個別に確認する場合は `work/previews/cherry.py` や `work/previews/sa.py` などを開きます。

```python
PROFILE = "cherry_r3"
```

上記を書き換えることで、`profile_presets.py` 内の別プロファイルを試せます。

## プリセット

`work/profile_presets.py` には以下の近似プリセットがあります。

- `dsa_uniform`
- `xda_uniform`
- `kam_uniform`
- `cherry_r1`, `cherry_r2`, `cherry_r3`, `cherry_r4`
- `oem_mid`
- `sa_r1`, `sa_r2`, `sa_r3`, `sa_r4`
- `dcs_r1`, `dcs_r2`, `dcs_r3`, `dcs_r4`
- `dss_r1`, `dss_r2`, `dss_r3`, `dss_r4`
- `kat_mid`

これらは商用プロファイルの完全な CAD 再現ではなく、OPK 上で形状差を比較するための近似値です。

## 既存サンプル

既存の一括生成サンプルもそのまま使えます。

```powershell
.\.venv\Scripts\python.exe generate_exports.py
```

既存の `export/` にはサンプルの STEP/STL が含まれています。

## テスト

パラメータ制約とプリセットの整合性は `unittest` で確認します。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 注意点

- このリポジトリは実験的な CAD スクリプトです。
- Cherry/OEM/DCS は本来 cylindrical top ですが、OPK の内部構造上、完全再現ではありません。
- CadQuery の fillet は形状によって失敗することがあります。このフォークではトップエッジフィレットが失敗した場合、小さい半径へフォールバックし、それでも失敗する場合はフィレットなしで続行します。
- `STEPPED` キーや ISO Enter はまだ未対応です。

## ライセンス

Apache License 2.0。
元リポジトリ: https://github.com/cubiq/OPK
