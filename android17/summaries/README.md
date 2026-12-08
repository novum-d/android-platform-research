<a id="android-17-1ページ要約one-page-summaries"></a>

# Android 17 1ページ要約

顧客説明・社内共有に使える1ページ要約を配置する。

<a id="公式カテゴリ別索引official-category-index"></a>

## 公式カテゴリ別索引

1ページ要約は、公式 Behavior Change 文書のページ種別（All apps / Apps targeting Android 17）とカテゴリに合わせて配置する。

<a id="all-apps"></a>

### 全アプリ向け

| カテゴリ | 要約（Summaries） |
| --- | --- |
| Core functionality | [App memory limits](all/core-functionality/app-memory-limits-summary.md) |
| Privacy | [SMS OTP protection](all/privacy/sms-otp-protection-summary.md) |
| Security | [usesClearTraffic deprecation plan](all/security/usescleartexttraffic-deprecation-plan-summary.md), [Restrict implicit URI grants](all/security/restrict-implicit-uri-grants-summary.md), [Per-app keystore limits](all/security/per-app-keystore-limits-summary.md), [Block cross profile loopback traffic](all/security/block-cross-profile-loopback-traffic-summary.md) |
| User experience and system UI | [Restoring default IME visibility after rotation](all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation-summary.md) |
| Human input | [Touchpads deliver relative events by default during pointer capture](all/human-input/touchpads-relative-events-pointer-capture-summary.md) |
| Media | [Background audio hardening](all/media/background-audio-hardening-summary.md) |
| Connectivity | [Autonomous re-pairing for Bluetooth bond losses](all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md) |

<a id="apps-targeting-android-17"></a>

### Android 17を対象にするアプリ向け

| カテゴリ | 要約（Summaries） |
| --- | --- |
| Core functionality | [New lock-free implementation of MessageQueue](target/core-functionality/messagequeue-lock-free-summary.md), [Static final fields are now unmodifiable](target/core-functionality/static-final-fields-summary.md) |
| Accessibility | [Accessibility support of complex IME physical keyboard typing](target/accessibility/accessibility-ime-physical-keyboard-summary.md) |
| Privacy | [ECH enabled](target/privacy/ech-encrypted-client-hello-summary.md), [Local network permission required for apps targeting Android 17](target/privacy/local-network-permission-summary.md), [Hiding passwords from physical devices](target/privacy/hiding-passwords-physical-devices-summary.md), [OTP protection for standard SMS messages](target/privacy/otp-protection-standard-sms-summary.md) |
| Security | [Activity Security](target/security/activity-security-summary.md), [Enable CT by default](target/security/enable-ct-by-default-summary.md), [Safer Native DCL-C](target/security/safer-native-dcl-c-summary.md), [Restrict PII fields in CP2 data view](target/security/restrict-pii-fields-cp2-data-view-summary.md), [Enforce strict SQL checks in CP2](target/security/enforce-strict-sql-checks-cp2-summary.md) |
| Media | [Background audio hardening - targetSdkVersion 37 additional restrictions](target/media/background-audio-hardening-summary.md) |
| Device form factors | [Platform API changes to ignore orientation, resizability and aspect ratio constraints on large screens](target/device-form-factors/large-screen-orientation-resizability-aspect-ratio-summary.md) |
| Connectivity | [Consistent BluetoothSocket read() behavior for RFCOMM](target/connectivity/consistent-bluetoothsocket-read-rfcomm-summary.md) |

<a id="命名規則naming"></a>

## 命名規則

```text
target/core-functionality/messagequeue-lock-free-summary.md
all/core-functionality/app-memory-limits-summary.md
all/media/background-audio-hardening-summary.md
```

<a id="テンプレートtemplate"></a>

## テンプレート

Use:

```text
android17/templates/one-page-summary-template.md
```

## 調査資料の読み方

結論・対応候補・対象条件・信頼度と未確認を先に確認する。詳細な根拠と検証条件は主レポート、
最初の判断材料は要約から読む。[共通書式](../../docs/workflow/REPORT_FORMAT.md)に従い、書式更新と技術的な再検証は区別する。

- [全項目の技術的再検証（2026-12-08）](../analysis/REVALIDATION_2026-12-08.md)
