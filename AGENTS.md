# AGENTS.md

## 作業方針

- このリポジトリは CadQuery によるオリジナルキーキャップ High/Low 生成用です。
- 既存の `opk.keycap()` のデフォルト挙動を壊さないでください。
- 新しい形状差分は可能な限り `topConfig` と `work/profile_presets.py` に閉じ込めてください。
- High は旧 `original_cherry_*` 相当、Low は `original_low_*` 相当です。
- 商用キーキャッププロファイルは完全再現ではなく、退避済みの参考近似として扱ってください。

## 主要ファイル

- `opk.py`: キーキャップ生成本体
- `work/profile_presets.py`: High/Low 形状プリセット
- `work/original/layout.py`: オリジナル配列、刻印、High/Low プリセット割り当て
- `work/original/legend_assets.py`: 刻印用 DXF 生成ヘルパ
- `work/original/generate.py`: High/Low の STEP/STL 一括生成
- `work/original/preview_high.py`: High の作業プレビュー
- `work/original/preview_low.py`: Low の作業プレビュー
- `docs/original/`: 設計メモ
- `archive/`: 元 OPK サンプル、汎用プロファイル検証、旧プレビューの退避先

## 実行環境

Windows PowerShell 前提です。

```powershell
cd C:\Users\iwkno\Documents\keyboard\meteorite40_ZMK\keycap\programmatic-keycap
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py
```

CadQuery が未導入の場合:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: cadquery
.\.venv\Scripts\python.exe -m pip install ezdxf fonttools
```

## 検証コマンド

基本チェック:

```powershell
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py work\original\generate.py work\original\layout.py work\original\legend_assets.py work\original\preview_high.py work\original\preview_low.py
```

パラメータ制約テスト:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

プレビュー寸法確認:

```powershell
.\.venv\Scripts\python.exe work\original\preview_high.py
.\.venv\Scripts\python.exe work\original\preview_low.py
```

オリジナル配列の STEP/STL 生成:

```powershell
.\.venv\Scripts\python.exe work\original\generate.py --variant high
.\.venv\Scripts\python.exe work\original\generate.py --variant low
.\.venv\Scripts\python.exe work\original\generate.py --variant both
```

## Git 管理

- `.venv/`, `out/`, `work/out/`, `__pycache__/` は生成物として扱います。
- `out/legend_dxf/original/` は `work/original/legend_assets.py` が生成する刻印用 DXF です。
- 生成した STEP/STL をコミットする場合は、意図を明確にしてください。
- 元 OPK サンプル出力と汎用プロファイル検証は `archive/` に退避しています。

## オリジナル刻印プレビュー手順

- `work/original/preview_high.py` と `work/original/preview_low.py` は CQ-Editor で開くと代表キーを表示します。
- PowerShell から直接実行した場合は代表キーだけを生成して寸法を表示します。
- `work/original/generate.py` は `out/original/high/` と `out/original/low/` に一体プレビュー STEP/STL、個別 STL、行単位 STL、manifest を出力します。
- `opk.keycap()` は SVG を直接刻印できないため、`work/original/legend_assets.py` で CadQuery が読める DXF を生成してから `legend` に渡します。
- アイコンは `keyboard-svg/generate-keycap-set.js` 内の既存 Phosphor SVG path を再利用します。
- ロゴは `C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf` を使います。パスが存在しない環境ではロゴ刻印プレビューが失敗するため、代替 DXF を用意して `work/original/legend_assets.py` の `LOGO_DXF` を更新してください。

## 実装上の注意

- `topConfig=None` は従来の OPK 互換形状です。
- `topConfig.surface` は `opk_spherical`, `spherical`, `cylindrical`, `flat`, `convex` のみを許可します。
- `topConfig.outline` は `opk`, `rounded_rect` のみを許可します。
- High/Low の推奨プリセット名は `original_high_*` と `original_low_*` です。旧 `original_cherry_*` と `original_thumb` は互換 alias です。
- `unitX`, `unitY`, `base`, `top`, `topX`, `topY`, `height`, `thickness` は 0 より大きい有限数値です。派生寸法 `bx/by/tx/ty` とシェル内側寸法が正になる条件を維持してください。
- `topConfig.outerLimit=False` の場合、中間断面フィレットは `(tFillet - bFillet) / 3` なので `tFillet >= bFillet` が必要です。各フィレットは対象断面の短辺半分未満に収めてください。
- 側壁を湾曲させる場合は `topConfig.wallCurve` を使います。`0` が従来挙動です。
- MX ステム穴は `stemConfig` で調整できます。十字が潰れて見える場合は `crossVerticalWidth`, `crossHorizontalWidth`, `chamfer` を優先し、ステム長が不自然な場合はプロファイル別に `baseOffset`, `lowerExtension` を見直します。
- `stemConfig.cutDepth` は `switchStemLength + socketClearance` 以上にしてください。リブやステムボスを追加した後に十字穴を切削する順序を維持してください。
- 低い行では固定の内側天面位置だけに頼らず、`baseOffset - lowerExtension + switchStemLength + socketClearance + outerRadius * abs(sin(radians(angle)))` を満たすよう内側天面を引き上げる制約を維持してください。
- CadQuery の fillet は不安定なため、半径を大きくしすぎないでください。
