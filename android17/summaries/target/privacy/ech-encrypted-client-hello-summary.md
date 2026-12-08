# ECH (Encrypted Client Hello) の有効化 - 1ページ要約

## 結論

Android 17 では、targetSdkVersion 37 以上のアプリに ECH support が導入され、TLS handshake の SNI を暗号化して接続先ドメインの露出を減らす、と公式文書は説明している。AOSP では `ENABLE_DEFAULT_ENCRYPTED_CLIENT_HELLO` が targetSdkVersion 37 以上で デフォルト有効 になり、`NetworkSecurityConfig.defaultDomainEncryptionMode()` が条件を満たす場合に `DOMAIN_ENCRYPTION_MODE_OPPORTUNISTIC` を返す。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

## 必要な対応

- 必須対応: 利用 networking library と接続先 server / CDN の ECH support を確認する。
- 対応候補: `<domainEncryption>` で global / per-domain の enabled / disabled 方針を決め、Android 17 / targetSdkVersion 37 で TLS 接続テストを行う。
- 不要: TLS connection を行わない、または ECH 非対応 library のみを使うアプリでは直接影響は限定的。

## 対象条件

### 適用条件

- 主分類: TARGET_SDK_37_CONDITIONAL
- OS アップデート / 全アプリ（OS update / all apps）: No。AOSP の compat change は targetSdkVersion 37 以上で デフォルト有効。
- targetSdkVersion 37 以上: Yes。`@EnabledAfter(targetSdkVersion = Build.VERSION_CODES.BAKLAVA)` により確認。
- その他の必須条件（Other required conditions）: TLS connection、ECH 対応 networking library、ECH 対応 server、`<domainEncryption>` mode、platform ECH configuration。
- Compat Change ID: `419020719` (`ENABLE_DEFAULT_ENCRYPTED_CLIENT_HELLO`)
- Compat既定状態: targetSdkVersion 36 では デフォルト無効、targetSdkVersion 37 以上で デフォルト有効。

### 顧客影響

- targetSdkVersion 37 更新時に、ECH 対応 networking library / server / enterprise network policy の組み合わせで TLS 接続挙動が変わる可能性がある。
- SNI を前提にした TLS inspection、domain filtering、traffic monitoring では、観測・制御の前提が変わる可能性がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- 対象アプリ: targetSdkVersion 37 へ更新する、HTTPS / TLS connection を行うアプリ。
- 対象機能: HttpEngine、WebView、OkHttp などの networking library、Network Security Configuration、enterprise network / TLS inspection / SNI-based filtering。
- 対象条件: networking library と remote server が ECH をサポートし、`<domainEncryption>` が disabled ではない場合。

## 検証と未確認

- 2026-08-22の再検証では、実機観測を新規実施していない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/target/privacy/ech-encrypted-client-hello.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/target/privacy/ech-encrypted-client-hello.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/target/privacy/ech-encrypted-client-hello.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 人間による判断が必要
