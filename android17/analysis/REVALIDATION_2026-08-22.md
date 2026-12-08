# Android 17 全項目再検証台帳（2026-08-22）

## 目的

Android 17 の既存 Behavior Change 調査へ、最新のレビュー済みルールが反映されているかを全件確認した記録である。個別レポートの分類、confidence、AOSP source context、Human Decision を置き換えない。

## 公式文書とタグ

- all-apps: https://developer.android.com/about/versions/17/behavior-changes-all
- 対象: https://developer.android.com/about/versions/17/behavior-changes-17
- 比較: `android-16.0.0_r4` -> `android-17.0.0_r1`
- 公式refs確認日: 2026-08-22
- 結果: baseline / target とも、各利用AOSP projectで上記が最新通常リリースタグ。
- Android 17 の公式ページ最終更新: all-apps / target 2026-08-14 UTC。compat framework URL は 2026-08-22 時点で HTTP 404。

<a id="aosp-workspace-と再実行結果"></a>

## AOSP証拠ワークスペースと再実行結果

`git status --short` または展開中の index lock、official remote、タグ存在、解決済みcommitを確認し、working tree に依存しない次の比較を各projectで再実行した。

```bash
git -C <checkout> diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1
```


### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- From commit: `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- To commit: `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- Changed paths: 18434
- Inventory SHA-256: `6768dd7bc470438c3111d2e4944db0706387bb9e1a341f3be5b4aea95cd6e5d0`
- 作業ツリー: Clean


### `platform/packages/modules/Bluetooth`

- AOSPプロジェクト: `platform/packages/modules/Bluetooth`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Bluetooth`
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth/`
- From commit: `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- To commit: `c77db469de80f86660bc053bec4dee0c5d4b947c`
- Changed paths: 4103
- Inventory SHA-256: `977fb7a22fb6df08f3489863101568fae14cccf64da43875c7b4165e221c839e`
- 作業ツリー: 展開中


### `platform/art`

- AOSPプロジェクト: `platform/art`
- 公式リモートURL: `https://android.googlesource.com/platform/art`
- チェックアウト先: `tmp/aosp-checkouts/art/`
- From commit: `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- To commit: `b753cf97923c3695338d21466fa14c57b480a59a`
- Changed paths: 2066
- Inventory SHA-256: `c7003190d3bee2fe0cce8e34429cc74a1e6c6685127f6b1bb0bf96153ea37916`
- 作業ツリー: 展開中


### `platform/libcore`

- AOSPプロジェクト: `platform/libcore`
- 公式リモートURL: `https://android.googlesource.com/platform/libcore`
- チェックアウト先: `tmp/aosp-checkouts/libcore/`
- From commit: `1c599b67bcd3de5c50c79d0622e40b6de99b4cb4`
- To commit: `4ebfb391ee0109d16abe6e2bc965724b940928c5`
- Changed paths: 412
- Inventory SHA-256: `f14e3aab100872da0cc86af2d9ca7bcc786646c17d0d4b24040ea1aa07072ea3`
- 作業ツリー: 展開中


### `platform/packages/providers/ContactsProvider`

- AOSPプロジェクト: `platform/packages/providers/ContactsProvider`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/providers/ContactsProvider`
- チェックアウト先: `tmp/aosp-checkouts/ContactsProvider/`
- From commit: `5821e66694f1075d15e48f9a7d073bddd7b34aa8`
- To commit: `3788ede92ad2ab5f69d7d5da740c1e449980949c`
- Changed paths: 42
- Inventory SHA-256: `2390a3512fd2b8f2fb17ac8648547bb8dbda1ecff7da42bfabbb4217b030f9d5`
- 作業ツリー: Clean


## 項目別結果

全レポートで、公式 section、OS / targetSdkVersion の分離、AOSP project provenance、source context、diff interpretation、Facts / Observations / Hypotheses / Conclusions、Human Decision の参照を確認した。タグが同一だったため、既存の結論や confidence は機械的に引き上げず、未確認事項を維持した。


### [Autonomous re-pairing for Bluetooth bond losses](../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)

- レポート: [Autonomous re-pairing for Bluetooth bond losses](../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)
- 1ページ要約: [要約](../summaries/all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Bluetooth`
- 結果: 再検証済み


### [App memory limits](../behavior-changes/all/core-functionality/app-memory-limits.md)

- レポート: [App memory limits](../behavior-changes/all/core-functionality/app-memory-limits.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/app-memory-limits-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Touchpads deliver relative events by default during pointer capture](../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md)

- レポート: [Touchpads deliver relative events by default during pointer capture](../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md)
- 1ページ要約: [要約](../summaries/all/human-input/touchpads-relative-events-pointer-capture-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Background audio hardening](../behavior-changes/all/media/background-audio-hardening.md)

- レポート: [Background audio hardening](../behavior-changes/all/media/background-audio-hardening.md)
- 1ページ要約: [要約](../summaries/all/media/background-audio-hardening-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [SMS OTP protection](../behavior-changes/all/privacy/sms-otp-protection.md)

- レポート: [SMS OTP protection](../behavior-changes/all/privacy/sms-otp-protection.md)
- 1ページ要約: [要約](../summaries/all/privacy/sms-otp-protection-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Block cross profile loopback traffic](../behavior-changes/all/security/block-cross-profile-loopback-traffic.md)

- レポート: [Block cross profile loopback traffic](../behavior-changes/all/security/block-cross-profile-loopback-traffic.md)
- 1ページ要約: [要約](../summaries/all/security/block-cross-profile-loopback-traffic-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Per-app keystore limits](../behavior-changes/all/security/per-app-keystore-limits.md)

- レポート: [Per-app keystore limits](../behavior-changes/all/security/per-app-keystore-limits.md)
- 1ページ要約: [要約](../summaries/all/security/per-app-keystore-limits-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="implicit-uri-grants-の制限behavior-changesallsecurityrestrict-implicit-uri-grantsmd"></a>

### [暗黙的なURIアクセス権付与の制限](../behavior-changes/all/security/restrict-implicit-uri-grants.md)

- レポート: [Implicit URI grants の制限](../behavior-changes/all/security/restrict-implicit-uri-grants.md)
- 1ページ要約: [要約](../summaries/all/security/restrict-implicit-uri-grants-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="usescleartexttraffic-の-deprecation-planbehavior-changesallsecurityusescleartexttraffic-deprecation-planmd"></a>

### [usesCleartextTrafficの非推奨化計画](../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md)

- レポート: [usesCleartextTraffic の deprecation plan](../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md)
- 1ページ要約: [要約](../summaries/all/security/usescleartexttraffic-deprecation-plan-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="rotation-後の-default-ime-visibility-復元behavior-changesalluser-experience-and-system-uirestoring-default-ime-visibility-after-rotationmd"></a>

### [回転後の既定IME表示状態の復元](../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md)

- レポート: [Rotation 後の default IME visibility 復元](../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md)
- 1ページ要約: [要約](../summaries/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [複雑な IME 物理キーボード入力のアクセシビリティ対応](../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md)

- レポート: [複雑な IME 物理キーボード入力のアクセシビリティ対応](../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md)
- 1ページ要約: [要約](../summaries/target/accessibility/accessibility-ime-physical-keyboard-summary.md)
- 主分類: `UNKNOWN_NEEDS_MORE_EVIDENCE`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [RFCOMM における BluetoothSocket read() 挙動の一貫化](../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)

- レポート: [RFCOMM における BluetoothSocket read() 挙動の一貫化](../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)
- 1ページ要約: [要約](../summaries/target/connectivity/consistent-bluetoothsocket-read-rfcomm-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Bluetooth`
- 結果: 再検証済み


<a id="messagequeue-の新しい-lock-free-実装behavior-changestargetcore-functionalitymessagequeue-lock-freemd"></a>

### [MessageQueueの新しいロックフリー実装](../behavior-changes/target/core-functionality/messagequeue-lock-free.md)

- レポート: [MessageQueue の新しい lock-free 実装](../behavior-changes/target/core-functionality/messagequeue-lock-free.md)
- 1ページ要約: [要約](../summaries/target/core-functionality/messagequeue-lock-free-summary.md)
- 主分類: `TARGET_SDK_37`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="static-final-field-が変更不可にbehavior-changestargetcore-functionalitystatic-final-fieldsmd"></a>

### [static finalフィールドの変更禁止](../behavior-changes/target/core-functionality/static-final-fields.md)

- レポート: [static final field が変更不可に](../behavior-changes/target/core-functionality/static-final-fields.md)
- 1ページ要約: [要約](../summaries/target/core-functionality/static-final-fields-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/art`<br>`platform/libcore`
- 結果: 再検証済み


### [大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）](../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md)

- レポート: [大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）](../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [バックグラウンド音声の制限強化](../behavior-changes/target/media/background-audio-hardening.md)

- レポート: [バックグラウンド音声の制限強化](../behavior-changes/target/media/background-audio-hardening.md)
- 1ページ要約: [要約](../summaries/target/media/background-audio-hardening-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [ECH (Encrypted Client Hello) の有効化](../behavior-changes/target/privacy/ech-encrypted-client-hello.md)

- レポート: [ECH (Encrypted Client Hello) の有効化](../behavior-changes/target/privacy/ech-encrypted-client-hello.md)
- 1ページ要約: [要約](../summaries/target/privacy/ech-encrypted-client-hello-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [物理デバイス入力時のパスワード非表示](../behavior-changes/target/privacy/hiding-passwords-physical-devices.md)

- レポート: [物理デバイス入力時のパスワード非表示](../behavior-changes/target/privacy/hiding-passwords-physical-devices.md)
- 1ページ要約: [要約](../summaries/target/privacy/hiding-passwords-physical-devices-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限](../behavior-changes/target/privacy/local-network-permission.md)

- レポート: [Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限](../behavior-changes/target/privacy/local-network-permission.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [標準 SMS メッセージに対する OTP 保護](../behavior-changes/target/privacy/otp-protection-standard-sms.md)

- レポート: [標準 SMS メッセージに対する OTP 保護](../behavior-changes/target/privacy/otp-protection-standard-sms.md)
- 1ページ要約: [要約](../summaries/target/privacy/otp-protection-standard-sms-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Activity 起動のセキュリティ強化](../behavior-changes/target/security/activity-security.md)

- レポート: [Activity 起動のセキュリティ強化](../behavior-changes/target/security/activity-security.md)
- 1ページ要約: [要約](../summaries/target/security/activity-security-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [CT のデフォルト有効化](../behavior-changes/target/security/enable-ct-by-default.md)

- レポート: [CT のデフォルト有効化](../behavior-changes/target/security/enable-ct-by-default.md)
- 1ページ要約: [要約](../summaries/target/security/enable-ct-by-default-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="cp2-での-strict-sql-checks-の強制behavior-changestargetsecurityenforce-strict-sql-checks-cp2md"></a>

### [CP2での厳格なSQL検証の強制](../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md)

- レポート: [CP2 での strict SQL checks の強制](../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md)
- 1ページ要約: [要約](../summaries/target/security/enforce-strict-sql-checks-cp2-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/providers/ContactsProvider`
- 結果: 再検証済み


<a id="cp2-data-view-における-pii-fields-の制限behavior-changestargetsecurityrestrict-pii-fields-cp2-data-viewmd"></a>

### [CP2データビューの個人識別情報（PII）フィールドの制限](../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md)

- レポート: [CP2 data view における PII fields の制限](../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md)
- 1ページ要約: [要約](../summaries/target/security/restrict-pii-fields-cp2-data-view-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/providers/ContactsProvider`
- 結果: 再検証済み


### [Safer Native DCL-C](../behavior-changes/target/security/safer-native-dcl-c.md)

- レポート: [Safer Native DCL-C](../behavior-changes/target/security/safer-native-dcl-c.md)
- 1ページ要約: [要約](../summaries/target/security/safer-native-dcl-c-summary.md)
- 主分類: `TARGET_SDK_37_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/libcore`
- 結果: 再検証済み


## 変更点と制約

- Behavior Change section inventory は既存25件と一致し、未収録の section はなかった。
- Android 17 summary page にだけ掲載される追加調査待ち項目は、[`latest-documentation-gaps.md`](../behavior-changes/version-comparisons/latest-documentation-gaps.md) に引き続き分離する。
- 実機試験は今回実施していない。Expected と Observed を混同せず、未実施状態を維持した。
- 最終判断は [`DECISION_LOG.md`](../decisions/DECISION_LOG.md) のみが正本である。
