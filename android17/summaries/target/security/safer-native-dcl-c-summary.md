# ネイティブコードの動的読み込みの安全性強化（DCL-C）：要約

## 結論

Android17/target37以上ではSystem.loadでアプリから読み込む書込み可能なnative fileが拒否され、UnsatisfiedLinkErrorになる。read-only filesystem、privileged UIDの除外、System.loadLibraryの別経路を区別する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 配布時にnative codeを同梱し、実行時download/展開が必要なら書込み不能化と改ざん防止を行う。
- fileのread-only化は書込み開始時点から行い、権限変更のraceを避ける。

## 対象条件

- Runtime.load0経由、非root/system/shell UID、書込み可能filesystem上でfile.canWriteがtrue。
- Android C以上かつTHROW_ERROR_FOR_WRITABLE_DCL Compat enabled。

libcore VMRuntime.THROW_ERROR_FOR_WRITABLE_DCL463348571/@EnabledSince(CINNAMON_BUN)。Runtime.load0→VMRuntime.isThrowErrorForWritableDclEnabled、VMRuntime.getSdkVersion>=C。

## 検証と未確認

- 実機load/例外観測とnative dlopen別経路は未検証。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/safer-native-dcl-c.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Safer Native DCL—C](https://developer.android.com/about/versions/17/behavior-changes-17#safer-dcl)
- 主レポート: [ネイティブコードの動的読み込みの安全性強化（DCL-C）](../../../behavior-changes/target/security/safer-native-dcl-c.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。r2でもSystem.loadのwritable checkとCompat/OS gateを維持。loadLibrary0からのnativeLoad経路へ同じJava load0 checkを一般化しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
