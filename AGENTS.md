# AGENTS.md

## 作業方針

- このリポジトリは CadQuery によるオリジナルキーキャップ High/Low 生成用です。
- 新しい形状差分は可能な限り `topConfig` と `work/profile_presets.py` に閉じ込めてください。
- High は `original_high_*`、Low は `original_low_*` のプリセット名で扱います。
- High/Low 以外のプロファイルは通常作業対象外です。
- `archive/` は通常作業では触らない退避領域です。明示指示がない限り中身を精査・変更しないでください。

## 主要ファイル

- `opk.py`: キーキャップ生成本体
- `work/profile_presets.py`: High/Low 形状プリセット
- `work/layout.py`: 配列、刻印、High/Low プリセット割り当て
- `work/legend_assets.py`: 刻印用 DXF 生成ヘルパ
- `work/generate.py`: High/Low の STEP/STL 一括生成
- `work/preview_high.py`: High の作業プレビュー
- `work/preview_low.py`: Low の作業プレビュー
- `docs/`: 設計メモ
- `tests/`: パラメータ制約と生成ロジックのテスト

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
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py work\generate.py work\layout.py work\legend_assets.py work\preview_high.py work\preview_low.py
```

パラメータ制約テスト:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

プレビュー寸法確認:

```powershell
.\.venv\Scripts\python.exe work\preview_high.py
.\.venv\Scripts\python.exe work\preview_low.py
```

High/Low の STEP/STL 生成:

```powershell
.\.venv\Scripts\python.exe work\generate.py --variant high
.\.venv\Scripts\python.exe work\generate.py --variant low
.\.venv\Scripts\python.exe work\generate.py --variant both
```

## Git 管理

- `.venv/`, `out/`, `__pycache__/`, `*.pyc` は生成物として扱います。
- `out/legend_dxf/` は `work/legend_assets.py` が生成する刻印用 DXF です。
- 生成した STEP/STL をコミットする場合は、意図を明確にしてください。
- `archive/` は明示指示がある場合だけ扱います。

## 刻印プレビュー手順

- `work/preview_high.py` と `work/preview_low.py` は CQ-Editor で開くと代表キーを表示します。
- PowerShell から直接実行した場合は代表キーだけを生成して寸法を表示します。
- `work/generate.py` は `out/high/` と `out/low/` に一体プレビュー STEP/STL、個別 STL、行単位 STL、manifest を出力します。
- `row_stl/mouse.stl` は中央のマウスボタン 2 キーをまとめた独立出力です。
- `opk.keycap()` は SVG を直接刻印できないため、`work/legend_assets.py` で CadQuery が読める DXF を生成してから `legend` に渡します。
- アイコンは `keyboard-svg/generate-keycap-set.js` 内の既存 Phosphor SVG path を再利用します。
- ロゴは `C:\Users\iwkno\Documents\keyboard\Logo\New\ontherock_logo_new_2_opk.dxf` を使います。パスが存在しない環境ではロゴ刻印プレビューが失敗するため、代替 DXF を用意して `work/legend_assets.py` の `LOGO_DXF` を更新してください。

## 実装上の注意

- `topConfig=None` は `opk.py` の標準形状です。
- `topConfig.surface` は `opk_spherical`, `spherical`, `cylindrical`, `flat`, `convex` のみを許可します。
- `topConfig.outline` は `opk`, `rounded_rect` のみを許可します。
- High/Low のプリセット名は `original_high_*` と `original_low_*` です。
- `unitX`, `unitY`, `base`, `top`, `topX`, `topY`, `height`, `thickness` は 0 より大きい有限数値です。派生寸法 `bx/by/tx/ty` とシェル内側寸法が正になる条件を維持してください。
- `topConfig.outerLimit=False` の場合、中間断面フィレットは `(tFillet - bFillet) / 3` なので `tFillet >= bFillet` が必要です。各フィレットは対象断面の短辺半分未満に収めてください。
- 側壁を湾曲させる場合は `topConfig.wallCurve` を使います。`0` は側壁カーブなしです。
- MX ステム穴は `stemConfig` で調整できます。十字が潰れて見える場合は `crossVerticalWidth`, `crossHorizontalWidth`, `chamfer` を優先し、ステム長が不自然な場合はプロファイル別に `baseOffset`, `lowerExtension` を見直します。
- `stemConfig.cutDepth` は `switchStemLength + socketClearance` 以上にしてください。リブやステムボスを追加した後に十字穴を切削する順序を維持してください。
- 低い行では固定の内側天面位置だけに頼らず、`baseOffset - lowerExtension + switchStemLength + socketClearance + outerRadius * abs(sin(radians(angle)))` を満たすよう内側天面を引き上げる制約を維持してください。
- CadQuery の fillet は不安定なため、半径を大きくしすぎないでください。
