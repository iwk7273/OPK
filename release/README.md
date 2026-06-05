# Release Outputs

完成版として残す STEP/STL/preview/manifest を置く場所です。

一時出力は `out/` または `work/out/` を使い、コミット対象にする完成データだけをここへコピーします。バージョンごとにディレクトリを分けると、生成条件と成果物の対応を追いやすくなります。

```text
release/
└─ original/
   └─ v0.1/
      ├─ STEP/
      ├─ STL/
      ├─ preview/
      └─ manifest.json
```
