# GPUシステムコールの制限: FAQ：要約

## 結論

公式の対象はMali搭載Pixelの製品ビルドと、保護を採用するOEM端末であり、targetSdkVersion 36専用の一般API変更として扱わない。AOSPではIOCTL制限を構成するmacroを確認したが、公開ソースだけで個別Mali製品の実効policyや全例外を確定していない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- `/dev/mali0` を直接 open / ioctl している native code がないか確認する。
- app / SDK / middleware / anti-cheat / benchmark library が non-public Mali IOCTL に依存していないか確認する。
- Pixel 6-9 / Android 16 production build で logcat / audit log の SELinux denial を確認する。

## 対象条件

- Pixel6-9のMali搭載機、他OEMはhardening採用をopt-in。 公式はPixel Mali製品buildとOEM採用条件。macroのallowed_target引数ではSDK別例外も組めるため、呼出し未確認のままtarget gate不存在を断定しない。

公式はPixel Mali製品buildとOEM採用条件。macroのallowed_target引数ではSDK別例外も組めるため、呼出し未確認のままtarget gate不存在を断定しない。

## 検証と未確認

- 具体的なMaliベンダーポリシーとArmのIOCTL分類資料、実機の拒否結果までは確認されていない。公式説明とSELinuxマクロからの推定を、個別端末での適用確認やアプリ障害の証明としない。
- Mali IOCTL分類値/実製品vendor policy invocation、SELinux denial、性能/driver影響は引き続き未確認。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [FAQ](https://developer.android.com/about/versions/16/behavior-changes-16#faq)
- 主レポート: [GPUシステムコールの制限: FAQ](../../../behavior-changes/target/security/gpu-syscall-filtering-faq.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-15.0.0_r36` → `android-16.0.0_r4` を比較した。policy macro追加。set_xperm_filterがrestrictedとinstrumentation IOCTLをappdomain向けに制限する。macro存在のみでMali製品policy適用を証明しない。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
