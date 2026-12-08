# CT のデフォルト有効化 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリで certificate transparency (CT) がデフォルト有効になる、と公式文書は説明している。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応: HTTPS 接続先の証明書チェーンが CT 要件を満たすか棚卸しする。
- 対応候補: Android 16 の opt-in または Android 17 / targetSdkVersion 37 環境で CT 有効時の接続テストを行う。
- 不要: ネットワーク通信を行わないアプリ、または全接続先が CT 要件を満たすことを確認済みのアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ: いいえ。AOSP の Change ID は targetSdkVersion 37 以上でデフォルト有効。
- targetSdkVersion 37 以上: はい。`@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` で確認。
- その他の必須条件: TLS / HTTPS 通信、certificate transparency policy、Network Security Config、証明書チェーン。
- Compat Change ID: `407952621` / `DEFAULT_ENABLE_CERTIFICATE_TRANSPARENCY`
- Compat既定状態: targetSdkVersion 36 ではデフォルト無効、targetSdkVersion 37 以上でデフォルト有効

### 顧客影響

- 要確認

### 影響対象

- 対象アプリ: targetSdkVersion 37 へ更新し、platform TLS / HTTPS 通信を行うアプリ。
- 対象機能: API 通信、ログイン、決済、コンテンツ取得、staging / internal endpoint への接続。
- 対象条件: CT 要件を満たさない証明書チェーン、Network Security Config の CT 設定、証明書 pinning / private PKI との組み合わせ。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/security/enable-ct-by-default.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/security/enable-ct-by-default.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/security/enable-ct-by-default.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
