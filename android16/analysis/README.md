<a id="android-16-analysis-files"></a>

# Android 16の分析資料

このディレクトリは、AOSP tag 間の差分から生成した調査候補ファイルを置く場所です。

<a id="source"></a>

## 生成元

Generated from:

```text
From: android-15.0.0_r36
To:   android-16.0.0_r4
```

Using:

```bash
VERSION_DIR=android16 scripts/generate_target.sh
```

Tag、codename、出力先は [`research-scope.json`](../research-scope.json) から読み込む。生成時の remote、working tree、resolved commit、比較 command は [`metadata.json`](metadata.json) に保存する。

<a id="rule"></a>

## 利用上のルール

Files in this directory are generated analysis aids.

Do not treat them as final findings.
Do not hand-edit generated `.txt` files as research conclusions.

If the AOSP checkout or tag pair changes, regenerate these files instead of manually patching them.

<a id="how-to-use"></a>

## 使い方

Use these files to narrow investigation candidates before reading AOSP source.

The investigation still must start from official Behavior Change documentation.

```text
Behavior Change Documentation
-> AOSP Evidence
-> Customer-facing Investigation Report
-> One Page Summary
-> Human Decision
```

<a id="important"></a>

## 注意事項

`frameworks-base/` is a local temporary AOSP checkout and is not tracked by this repository.
Use explicit tag comparisons when collecting evidence.

```bash
git -C frameworks-base diff <from-tag> <to-tag> -- <path>
```

## 再検証台帳

- [全項目再検証台帳（2026-08-22）](REVALIDATION_2026-08-22.md)

- [全項目の技術的再検証（2026-12-08）](REVALIDATION_2026-12-08.md)
