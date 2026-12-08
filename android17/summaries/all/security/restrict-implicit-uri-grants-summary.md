<a id="implicit-uri-grants-の制限---1ページ要約"></a>

# 暗黙的なURIアクセス権付与の制限 - 1ページ要約

## 結論

Android 17 の all apps ページは、URI 付き `ACTION_SEND`、`ACTION_SEND_MULTIPLE`、`ACTION_IMAGE_CAPTURE` に対する implicit URI permission grants の将来制限を案内している。自動 grant 停止は Android 18 starting と説明されており、Android 17 では StrictMode / logcat で検出し、explicit grant flag へ移行する準備項目として扱う。

AOSP では `StrictMode.VmPolicy.Builder.detectImplicitUriPermissionGrant()` が追加され、`Intent` の対象 action path が missing grant flag を検出して warning / StrictMode violation / stats を出す。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- 必須対応: URI 付き `ACTION_SEND`、`ACTION_SEND_MULTIPLE`、`ACTION_IMAGE_CAPTURE` の call site を棚卸しする。
- 対応候補: `ACTION_SEND` / `ACTION_SEND_MULTIPLE` には read grant、`ACTION_IMAGE_CAPTURE` には read / write grant を明示する。
- 不要: URI を他アプリへ渡さないアプリ、または grant flags をすでに明示している flow では直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: Android 17 では自動 grant 停止ではなく、StrictMode / logcat による検出と移行支援が中心。
- targetSdkVersion 37 以上: StrictMode `detectAll()` による自動検出は `@EnabledAfter(targetSdkVersion = BAKLAVA)` の compat change に依存する。
- その他の必須条件（Other required conditions）: URI を含む `ACTION_SEND`、`ACTION_SEND_MULTIPLE`、`ACTION_IMAGE_CAPTURE` intent を使い、明示 grant flags が欠けていること。
- Compat Change ID: `DETECT_IMPLICIT_URI_PERMISSION_GRANT`
- Compat既定状態: `@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)`
- 信頼度: Medium

### 顧客影響

- Android 17 では主にテスト時の StrictMode violation や logcat warning として見える。
- Android 18 以降では、明示 grant がない share / capture flow で target app が URI を読めない、または書き込めない可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: content URI を他アプリへ共有するアプリ、camera app に output URI を渡すアプリ。
- 対象機能: share sheet、画像 / document 共有、camera capture、添付ファイル送信。
- 対象条件: URI 付き intent に `FLAG_GRANT_READ_URI_PERMISSION` / `FLAG_GRANT_WRITE_URI_PERMISSION` を明示していない場合。

## 検証と未確認

- 制限用flagのリリース時の既定値とAndroid 18側の最終ゲートは未確認。Android 17で自動URIアクセス権付与が直ちに停止する変更としては扱わない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/security/restrict-implicit-uri-grants.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/security/restrict-implicit-uri-grants.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/security/restrict-implicit-uri-grants.md#要約の補足記録)を参照する。

<a id="人間の判断欄"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断
