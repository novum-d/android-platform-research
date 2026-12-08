# Android 16：大画面の画面向き・サイズ制限の変更

> **フォーマットの提案見本・未採用。** [既存要約](../../../android16/summaries/target/device-form-factors/adaptive-layouts-summary.md)の記載を短く再配置したもの。
> 原本の再検証記録: 2026-08-22。見本作成: 2026-12-08。今回、技術内容の最新性は再確認していない。

## 結論

Android 16でtargetSdkVersionを36以上にすると、条件を満たす大画面では、
画面向き・サイズ変更・アスペクト比の制限が既定で無視される。
これらの制限を前提にしたアプリは、レイアウトと状態保存を確認する必要がある。

**対応は条件付きで必要。** OS更新だけの場合と、targetSdkVersionを36以上へ上げる場合を分けて確認する。
分類は`TARGET_SDK_36_CONDITIONAL`。原本の信頼度はHighで、今回引き上げていない。

## 必要な対応

1. 固定方向、`resizeableActivity=false`、`minAspectRatio` / `maxAspectRatio`、
   左右の余白を含む互換表示に依存する画面を確認する。
2. 該当する画面は、ウィンドウサイズに応じた表示と、回転・リサイズ後の状態保存を確認する。
3. 大画面・分割画面・折りたたみ端末・デスクトップウィンドウで検証する。

一時回避設定は恒久対応として扱わない。具体的な設定・APIの扱いは
[本編](../../../android16/behavior-changes/target/device-form-factors/adaptive-layouts.md)と
[実装例](../../../android16/behavior-changes/implementation-examples/adaptive-layouts-implementation-examples.md)を参照する。

## 対象条件

| 条件 | 原本に記載された期待挙動 |
| --- | --- |
| Android 16・targetSdkVersion 35以下 | この変更の既定適用対象外 |
| Android 16以上・targetSdkVersion 36以上・ディスプレイの最小幅600dp以上（`sw >= 600dp`） | 追加条件と例外を満たす場合、制限が無視される |

ゲーム、一時回避設定、ユーザーのアスペクト比設定による例外がある。
完全な条件、Compat Change ID・既定状態、OSとtargetSdkVersionの比較は本編を正本とする。

## 検証と未確認

表はソース等から整理した期待挙動であり、今回の実測結果ではない。
原本で実機未実施とされる項目は未実施のままである。
対象アプリの実装を確認し、回転・リサイズ・再生成後の表示と状態保存を検証する。

## 根拠と判断状態

根拠は[主レポート](../../../android16/behavior-changes/target/device-form-factors/adaptive-layouts.md)の
公式記述・AOSPソース文脈・差分・適用条件を参照する。
再検証の対象tag・provenance・未確認事項は原本に保持する。

**所有者の判断は未判断。** 最終優先度・深刻度・リリース可否・顧客説明の優先度は、この見本では決めない。

[改善案と構成の比較へ戻る](../REPORT_FORMAT_IMPROVEMENT_PROPOSAL.md)
