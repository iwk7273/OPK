# programmatic-keycap

CadQuery でオリジナルキーキャップの High/Low 形状を生成する作業用リポジトリです。
元の OPK 実装は `opk.py` に残し、`opk.keycap()` のデフォルト挙動は維持します。

## 使う場所

```text
opk.py
work/profile_presets.py
work/original/
docs/original/
tests/
archive/
out/
```

- `work/profile_presets.py`: High/Low の形状パラメータ
- `work/original/layout.py`: オリジナル配列、刻印、High/Low のプリセット割り当て
- `work/original/legend_assets.py`: 刻印 DXF 生成
- `work/original/generate.py`: STEP/STL 一括生成
- `work/original/preview_high.py`: High の代表キー寸法確認 / CQ-Editor プレビュー
- `work/original/preview_low.py`: Low の代表キー寸法確認 / CQ-Editor プレビュー
- `docs/original/`: 設計メモ
- `archive/`: 元 OPK サンプル、汎用プロファイル検証、旧プレビューの退避先
- `out/`: 生成物。Git 管理対象外

## セットアップ

Windows PowerShell 前提です。

```powershell
cd C:\Users\iwkno\Documents\keyboard\meteorite40_ZMK\keycap\programmatic-keycap
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: cadquery
```

刻印 DXF 生成には `ezdxf` と `fontTools` も使います。環境にない場合:

```powershell
.\.venv\Scripts\python.exe -m pip install ezdxf fonttools
```

## プレビュー

```powershell
.\.venv\Scripts\python.exe work\original\preview_high.py
.\.venv\Scripts\python.exe work\original\preview_low.py
```

CQ-Editor で開く場合も同じファイルを使います。

## STEP/STL 生成

```powershell
.\.venv\Scripts\python.exe work\original\generate.py --variant high
.\.venv\Scripts\python.exe work\original\generate.py --variant low
.\.venv\Scripts\python.exe work\original\generate.py --variant both
```

出力先:

```text
out/original/high/preview/
out/original/high/stl/
out/original/high/row_stl/
out/original/low/preview/
out/original/low/stl/
out/original/low/row_stl/
out/legend_dxf/original/
```

完成版として残す STEP/STL だけ、意図を明確にして `release/` へコピーします。

## パラメータ変更

- High: `original_high_r1` から `original_high_r4`, `original_high_thumb`
- Low: `original_low_r1` から `original_low_r4`, `original_low_thumb`

旧名 `original_cherry_r1` から `original_cherry_r4` と `original_thumb` は互換 alias として残しています。
新しい変更では `original_high_*` を使います。

## 検証

```powershell
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py work\original\generate.py work\original\layout.py work\original\legend_assets.py work\original\preview_high.py work\original\preview_low.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 注意

- `topConfig=None` は従来の OPK 互換形状です。
- 商用キーキャッププロファイルの近似検証や元 OPK サンプルは `archive/` に退避しています。
- 生成物の `out/`、`.venv/`、`__pycache__/` は Git 管理対象外です。
