# programmatic-keycap

CadQuery でオリジナルキーキャップの High/Low 形状を生成・調整するための作業用リポジトリです。キーキャップ生成本体は `opk.py`、High/Low の作業ファイルは `work/` に集約しています。

## ディレクトリ構成

```text
opk.py
work/
  profile_presets.py
  layout.py
  legend_assets.py
  generate.py
  preview_high.py
  preview_low.py
  README.md
docs/
  README.md
  profile_reference.md
tests/
archive/  # 通常作業では触らない退避領域
out/      # 生成物。Git 管理対象外
```

- `opk.py`: キーキャップ生成本体
- `work/`: High/Low の配列、刻印、プレビュー、生成コマンド
- `work/profile_presets.py`: High/Low の形状パラメータ
- `docs/`: 設計メモ
- `tests/`: パラメータ制約と生成ロジックのテスト
- `archive/`: 通常作業では触らない退避領域
- `out/`: 現行生成物

## セットアップ

Windows PowerShell 前提です。

```powershell
cd C:\Users\iwkno\Documents\keyboard\meteorite40_ZMK\keycap\programmatic-keycap
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: cadquery
.\.venv\Scripts\python.exe -m pip install ezdxf fonttools
```

## プレビュー

```powershell
.\.venv\Scripts\python.exe work\preview_high.py
.\.venv\Scripts\python.exe work\preview_low.py
```

CQ-Editor で開く場合も同じファイルを使います。

## STEP/STL 生成

```powershell
.\.venv\Scripts\python.exe work\generate.py --variant high
.\.venv\Scripts\python.exe work\generate.py --variant low
.\.venv\Scripts\python.exe work\generate.py --variant both
```

出力先:

```text
out/high/preview/
out/high/stl/
out/high/row_stl/
out/low/preview/
out/low/stl/
out/low/row_stl/
out/legend_dxf/
```

`row_stl/mouse.stl` は中央のマウスボタン 2 キーをまとめた独立出力です。

## パラメータ変更

- High: `original_high_r1` から `original_high_r4`, `original_high_thumb`
- Low: `original_low_r1` から `original_low_r4`, `original_low_thumb`

High は `original_high_*`、Low は `original_low_*` を使います。

## 検証

```powershell
.\.venv\Scripts\python.exe -m py_compile opk.py work\profile_presets.py work\generate.py work\layout.py work\legend_assets.py work\preview_high.py work\preview_low.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 注意

- 生成物の `out/`、`.venv/`、`__pycache__/` は Git 管理対象外です。
