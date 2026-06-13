# Designs

オリジナルキーキャップの設計メモ置き場です。

ここには CadQuery の実装ではなく、形状の意図、寸法検討、試作履歴、対象キーの一覧を残します。実際の生成パラメータは `work/profile_presets.py` に集約し、作業プレビューは `work/previews/original/` に置きます。

## 使い分け

- `designs/original/`: 現在進めているオリジナルプロファイルの設計メモ
- `work/profile_presets.py`: `opk.keycap()` に渡すプリセット定義
- `work/previews/original/`: CQ-Editor 用のオリジナル形状プレビュー
- `work/out/`: 試作 STEP/STL の一時出力
- `release/`: 完成版として残す STEP/STL/preview/manifest
