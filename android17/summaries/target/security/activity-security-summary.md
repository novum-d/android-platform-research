<a id="activity-security---1ページ要約"></a>

# Activity起動のセキュリティ強化 - 1ページ要約

## 結論

Android 17 では、PendingIntent / IntentSender 経由の Background Activity Launch がより厳格になり、legacy `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` から `MODE_BACKGROUND_ACTIVITY_START_ALLOW_IF_VISIBLE` または `MODE_BACKGROUND_ACTIVITY_START_ALLOW_ALWAYS` への移行が必要になる。

AOSP では `BackgroundActivityStartController.ASM_RESTRICTIONS = 230590090L` が `@EnabledAfter(BAKLAVA)` として定義され、targetSdkVersion 37 以上で Activity Security rules が enabled になることを確認した。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応候補: `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` と PendingIntent / IntentSender 経由の Activity 起動箇所を棚卸しする。
- 対応候補: `ALLOW_IF_VISIBLE` へ移行し、background 状態では通知タップなど user-mediated path にする。通知経由の場合は Activity PendingIntent を直接使っているか、broadcast / service trampoline を挟んでいないか確認する。
- テスト: targetSdkVersion 36 / 37、caller visible / background、`ALLOW_IF_VISIBLE` / `ALLOW_ALWAYS` を分けて検証する。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: 主条件ではない。`ASM_RESTRICTIONS` は targetSdkVersion 37 以上で enabled。
- targetSdkVersion 37 以上: 該当。
- その他の必須条件（Other required conditions）: PendingIntent / IntentSender 経由の background activity start、ActivityOptions BAL mode、caller / real caller の visible state。
- Compat Change ID: `230590090L`
- Compat既定状態: `@EnabledAfter(targetSdkVersion = BAKLAVA)`。Android 17 / targetSdkVersion 37 以上で enabled。
- 参考 URL: https://developer.android.com/guide/components/activities/secure-bal

### 顧客影響

- 通知、アラーム、認証、決済、デバイス連携、外部アプリ連携などで background から画面を起動する設計に影響する。
- 通常用途では `ALLOW_IF_VISIBLE` を使い、visible でない状態からの起動は通知など user-mediated path に寄せる必要がある。
- 通知タップ、表示中 popup、表示中 Activity のボタン押下など、ユーザーが明示的に操作する flow では影響は限定的と考えられる。Foreground Service からユーザー操作なしで Activity を直接前面表示する flow は制限対象になり得る。
- 公式 Activity security guide は、system が送信した notification `PendingIntent` からの Activity 起動を BAL exception として説明している。そのため、他アプリ操作中でも、ユーザーが Foreground Service notification や push notification をタップし、通知の Activity PendingIntent が直接起動される flow は通常 user-mediated launch として扱える。一方、通知タップ後に broadcast / service を挟んで Activity を起動する notification trampoline 型や、tap 後の非同期 background 起動は要確認。
- 常時起動が必要な特殊用途だけ `ALLOW_ALWAYS` を検討する。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/activity-security.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/activity-security.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/activity-security.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
