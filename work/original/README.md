# Original High/Low Keycaps

このフォルダはオリジナルキーキャップの High/Low 生成用です。

## 主要ファイル

- `layout.py`: キー配列、刻印、High/Low のプリセット割り当て
- `legend_assets.py`: CadQuery に渡す刻印 DXF の生成
- `generate.py`: STEP/STL の一括生成
- `preview_high.py`: CQ-Editor / 寸法確認用 High プレビュー
- `preview_low.py`: CQ-Editor / 寸法確認用 Low プレビュー

## パラメータ変更

形状パラメータは `work/profile_presets.py` の `original_high_*` と `original_low_*` を変更します。
配列、刻印、キー幅、行間は `layout.py` を変更します。

## 実行

```powershell
.\.venv\Scripts\python.exe work\original\preview_high.py
.\.venv\Scripts\python.exe work\original\preview_low.py
.\.venv\Scripts\python.exe work\original\generate.py --variant high
.\.venv\Scripts\python.exe work\original\generate.py --variant low
.\.venv\Scripts\python.exe work\original\generate.py --variant both
```

出力先:

```text
out/original/high/
out/original/low/
out/legend_dxf/original/
```
