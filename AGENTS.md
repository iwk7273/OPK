# AGENTS.md

## 作業方針

- このリポジトリは CadQuery によるキーキャップ生成スクリプトです。
- 既存の `opk.keycap()` のデフォルト挙動を壊さないでください。
- 新しい形状差分は可能な限り `topConfig` と `work/profile_presets.py` に閉じ込めてください。
- 商用キーキャッププロファイルは完全再現ではなく、OPK 上の近似として扱ってください。

## 主要ファイル

- `opk.py`: キーキャップ生成本体
- `keycap.py`: 最小サンプル
- `generate_exports.py`: 既存の一括生成サンプル
- `work/preview_test_key.py`: CQ-Editor 用の作業プレビュー
- `work/preview_all_profiles.py`: 全プロファイルプリセットの一覧プレビュー
- `work/previews/`: プロファイル別プレビュー
- `work/previews/original_cherry.py`: オリジナル配列の文字・アイコン・ロゴ刻印プレビュー
- `work/original_legend_assets.py`: オリジナル刻印プレビュー用 DXF 生成ヘルパ
- `work/make_original_cherry_set.py`: オリジナル配列の一体プレビュー STEP/STL と個別 STL 生成
- `work/profile_presets.py`: プロファイル近似プリセット
- `work/profile_reference.md`: 寸法参照メモ

## 実行環境

Windows PowerShell 前提です。

```powershell
cd C:\Users\iwkno\Documents\keyboard\meteorite40_ZMK\keycap\OPK
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py
```

CadQuery が未導入の場合:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: cadquery
```

## 検証コマンド

基本チェック:

```powershell
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py work\preview_test_key.py work\make_test_key.py work\original_legend_assets.py work\previews\original_cherry.py
```

パラメータ制約テスト:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

全プロファイルプレビューの生成チェック:

```powershell
.\.venv\Scripts\python.exe work\preview_all_profiles.py
```

プロファイル別プレビューの生成チェック例:

```powershell
.\.venv\Scripts\python.exe work\previews\cherry.py
.\.venv\Scripts\python.exe work\previews\sa.py
```

オリジナル刻印プレビューの生成チェック:

```powershell
.\.venv\Scripts\python.exe work\previews\original_cherry.py
```

オリジナル配列の一体プレビュー STEP/STL と個別 STL 生成:

```powershell
.\.venv\Scripts\python.exe work\make_original_cherry_set.py
```

既存互換チェック:

```powershell
.\.venv\Scripts\python.exe generate_exports.py
```

作業用 STEP/STL 生成:

```powershell
.\.venv\Scripts\python.exe work\make_test_key.py
```

## Git 管理

- `.venv/`, `out/`, `work/out/`, `__pycache__/` は生成物として扱います。
- `work/out/legend_dxf/original/` は `work/original_legend_assets.py` が生成する刻印用 DXF なので生成物として扱います。
- 生成した STEP/STL をコミットする場合は、意図を明確にしてください。
- 既存の `export/` は元リポジトリ由来のサンプル出力です。

## オリジナル刻印プレビュー手順

- `work/previews/original_cherry.py` は CQ-Editor で開くと、`keyboard-svg/keycap-set-original.svg` に合わせた 48 キーを表示します。親指中央キーは SVG と同じく無刻印です。
- PowerShell から直接実行した場合は処理時間を抑えるため、代表キーだけを生成して寸法を表示します。
- `work/make_original_cherry_set.py` は `work/out/original_cherry_set/preview/` に一体プレビュー STEP/STL、`work/out/original_cherry_set/stl/` に個別 STL、`work/out/original_cherry_set/manifest.txt` に一覧を出力します。
- `opk.keycap()` は SVG を直接刻印できないため、`work/original_legend_assets.py` で CadQuery が読める DXF を生成してから `legend` に渡します。
- アイコンは `keyboard-svg/generate-keycap-set.js` 内の既存 Phosphor SVG path を再利用します。アイコン形状を変更した場合は、`work\previews\original_cherry.py` を再実行して `work/out/legend_dxf/original/` を再生成してください。
- ロゴは `C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf` を使います。パスが存在しない環境ではロゴ刻印プレビューが失敗するため、代替 DXF を用意して `work/original_legend_assets.py` の `LOGO_DXF` を更新してください。

## 実装上の注意

- `topConfig=None` は従来の OPK 互換形状です。
- `topConfig.surface` は `opk_spherical`, `spherical`, `cylindrical`, `flat`, `convex` のみを許可します。
- `topConfig.outline` は `opk`, `rounded_rect` のみを許可します。
- `cylindrical` は Cherry/OEM/DCS 風の近似に使います。通常は `axis="x"` を指定します。
- Cherry のような非正方形天面は `topX` / `topY` で指定します。外形がロフトで膨らむ場合は `topConfig.outerLimit=True` で中間断面を絞り、クリップ由来の段差を作らずに最大外形を抑えます。
- 側壁を湾曲させる場合は `topConfig.wallCurve` を使います。`0` が従来挙動で、既存互換が必要なプリセットでは指定しないでください。
- `unitX`, `unitY`, `base`, `top`, `topX`, `topY`, `height`, `thickness` は 0 より大きい有限数値です。派生寸法 `bx/by/tx/ty` とシェル内側寸法が正になる条件を維持してください。
- `topConfig.outerLimit=False` の場合、中間断面フィレットは `(tFillet - bFillet) / 3` なので `tFillet >= bFillet` が必要です。各フィレットは対象断面の短辺半分未満に収めてください。
- MX ステム穴は `stemConfig` で調整できます。十字が潰れて見える場合は `crossVerticalWidth`, `crossHorizontalWidth`, `chamfer` を優先し、ステム長が不自然な場合はプロファイル別に `baseOffset`, `lowerExtension` を見直します。ステムサポートリブは高さ差の影響を避けるため、Cherry のような低背プロファイルでは `ribReference="inner_top"` を使い、`ribHeight` は未指定にして有効差し込み長を侵さない範囲で自動調整します。
- `stemConfig.cutDepth` は `switchStemLength + socketClearance` 以上にしてください。リブやステムボスを追加した後に十字穴を切削する順序を維持し、有効なMXステム差し込み長をリブで潰さないでください。
- 低い行では固定の内側天面位置だけに頼らず、`baseOffset - lowerExtension + switchStemLength + socketClearance + outerRadius * abs(sin(radians(angle)))` を満たすよう内側天面を引き上げる制約を維持してください。
- CadQuery の fillet は不安定なため、半径を大きくしすぎないでください。
