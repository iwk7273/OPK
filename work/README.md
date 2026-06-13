# Work Tree

`work` は High/Low キーキャップ生成の active 作業領域です。このプロジェクトはオリジナルキーキャップ前提なので、追加の `original` 階層は置きません。

## 主要ファイル

- `layout.py`: 配列、刻印、High/Low のプリセット割り当て
- `legend_assets.py`: CadQuery に渡す刻印 DXF の生成
- `generate.py`: STEP/STL の一括生成
- `preview_high.py`: CQ-Editor / 寸法確認用 High プレビュー
- `preview_low.py`: CQ-Editor / 寸法確認用 Low プレビュー
- `profile_presets.py`: High/Low の形状パラメータ

## パラメータ変更

形状パラメータは `profile_presets.py` の `original_high_*` と `original_low_*` を変更します。配列、刻印、キー幅、行間、キー間隔は `layout.py` を変更します。

## 実行

```powershell
.\.venv\Scripts\python.exe work\preview_high.py
.\.venv\Scripts\python.exe work\preview_low.py
.\.venv\Scripts\python.exe work\generate.py --variant high
.\.venv\Scripts\python.exe work\generate.py --variant low
.\.venv\Scripts\python.exe work\generate.py --variant both
```

出力先:

```text
out/high/
out/low/
out/legend_dxf/
```
