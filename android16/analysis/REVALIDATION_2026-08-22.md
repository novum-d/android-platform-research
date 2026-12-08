# Android 16 全項目再検証台帳（2026-08-22）

## 目的

Android 16 の既存 Behavior Change 調査へ、最新のレビュー済みルールが反映されているかを全件確認した記録である。個別レポートの分類、confidence、AOSP source context、Human Decision を置き換えない。

## 公式文書とタグ

- all-apps: https://developer.android.com/about/versions/16/behavior-changes-all
- 対象: https://developer.android.com/about/versions/16/behavior-changes-16
- 比較: `android-15.0.0_r36` -> `android-16.0.0_r4`
- 公式refs確認日: 2026-08-22
- 結果: baseline / target とも、各利用AOSP projectで上記が最新通常リリースタグ。
- Android 16 の公式ページ最終更新: all-apps 2026-08-14 UTC、target 2026-08-17 UTC、compat 2026-08-14 UTC。

## AOSP workspace と再実行結果

`git status --short` または展開中の index lock、official remote、タグ存在、解決済みcommitを確認し、working tree に依存しない次の比較を各projectで再実行した。

```bash
git -C <checkout> diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4
```


### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- From commit: `396d32905ded85c082232bc510b525c9e372e585`
- To commit: `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- Changed paths: 21487
- Inventory SHA-256: `daeb27f27074f12dcca433f9d0952fbc02ac1c57e0c1fa06c1c689c3970d77b2`
- 作業ツリー: Clean


### `platform/packages/modules/Bluetooth`

- AOSPプロジェクト: `platform/packages/modules/Bluetooth`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Bluetooth`
- チェックアウト先: `tmp/aosp-checkouts/Bluetooth/`
- From commit: `810eacb8454c957255fec9328e6e41b30a054033`
- To commit: `5323f31677c7dfa04de2e6e9fce1012ef4edaff2`
- Changed paths: 4692
- Inventory SHA-256: `aebe39956220159f3dc5a0f405250b41b78806f61aaac13664bb21c4edba63ec`
- 作業ツリー: 展開中


### `platform/packages/apps/Settings`

- AOSPプロジェクト: `platform/packages/apps/Settings`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/apps/Settings`
- チェックアウト先: `tmp/aosp-checkouts/Settings/`
- From commit: `d56148b315549a7f9759e32565cff83cc9bcc3c1`
- To commit: `f6ec09afb00fb635e247687e032c39ed0c1ec21b`
- Changed paths: 4487
- Inventory SHA-256: `0128e79690afaeb9d425d5326fcbadd1ba9d0d54a28a5234743d6851db58686c`
- 作業ツリー: 展開中


### `platform/packages/apps/Launcher3`

- AOSPプロジェクト: `platform/packages/apps/Launcher3`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/apps/Launcher3`
- チェックアウト先: `tmp/aosp-checkouts/Launcher3/`
- From commit: `5a7ed4b586cf4c17e5e5712be68f08283c8e03ae`
- To commit: `bbd0e27be08cf2f957b62f5af95669b3203b92a0`
- Changed paths: 2203
- Inventory SHA-256: `dc66c20ff9c8926fdbf4e970beaaa40dd79fc94f869407b18f310020fe2773ea`
- 作業ツリー: 展開中


### `platform/frameworks/libs/systemui`

- AOSPプロジェクト: `platform/frameworks/libs/systemui`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/libs/systemui`
- チェックアウト先: `tmp/aosp-checkouts/systemui-libs/`
- From commit: `5fddbfb7e009894264b76a1354eac5e2a3cf44df`
- To commit: `ca0ae237ed2d67f5b05f2572ddbcc6e10b550b92`
- Changed paths: 441
- Inventory SHA-256: `e8a204041a3d0d9415ea0ccd1d72be445a7da64e0ce06de8d25c8ed868e4d00e`
- 作業ツリー: Clean


### `platform/packages/modules/Connectivity`

- AOSPプロジェクト: `platform/packages/modules/Connectivity`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Connectivity`
- チェックアウト先: `tmp/aosp-checkouts/Connectivity/`
- From commit: `64cd443febd3ee0fd5c90b47089d82b96850c1e9`
- To commit: `f930245ec39a510f37a9a7dfaded96d287491a61`
- Changed paths: 955
- Inventory SHA-256: `10ad914503b5396412a0402618cf3183ac6e06dd84f5a6b11893b27c3170729b`
- 作業ツリー: 展開中


### `platform/packages/providers/MediaProvider`

- AOSPプロジェクト: `platform/packages/providers/MediaProvider`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/providers/MediaProvider`
- チェックアウト先: `tmp/aosp-checkouts/MediaProvider/`
- From commit: `6c6fe3157b6e54d27e8c199ed062fecb7f2707d9`
- To commit: `217515852d78543d1d7da39bd69d4e03957ee118`
- Changed paths: 1217
- Inventory SHA-256: `fccba377d00a2a6e95141edaf0326ee86503fe6ac0acd545c889dc04b161b6ed`
- 作業ツリー: 展開中


### `platform/packages/modules/HealthFitness`

- AOSPプロジェクト: `platform/packages/modules/HealthFitness`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/HealthFitness`
- チェックアウト先: `tmp/aosp-checkouts/HealthFitness/`
- From commit: `99359dc599434b1f00118ab1b701b12afc75cb30`
- To commit: `894d57b85aff1a3a854f95397654a1cf0d6a9451`
- Changed paths: 2971
- Inventory SHA-256: `1c2b35586f9bc18d65d14fc978d1c66e9a11b1f90d5a714c296a6499119fb5e2`
- 作業ツリー: 展開中


### `platform/system/sepolicy`

- AOSPプロジェクト: `platform/system/sepolicy`
- 公式リモートURL: `https://android.googlesource.com/platform/system/sepolicy`
- チェックアウト先: `tmp/aosp-checkouts/sepolicy/`
- From commit: `e4a36f4174b17bbab9dc043f4a65dc8d87377290`
- To commit: `43e4494a5a78317819dcc2766a11927c12ef3dfd`
- Changed paths: 802
- Inventory SHA-256: `92e9f63dffef8a3909dd59811a74dcc27aeb26547815da674299d3660105d603`
- 作業ツリー: Clean


### `platform/art`

- AOSPプロジェクト: `platform/art`
- 公式リモートURL: `https://android.googlesource.com/platform/art`
- チェックアウト先: `tmp/aosp-checkouts/art/`
- From commit: `795d594fd825385562da6b089ea9b2033f3abf5a`
- To commit: `1690c6912a7972c9e62c39b48c706de9b8b18b4a`
- Changed paths: 1302
- Inventory SHA-256: `434febd44b2a2e1add8805e7d1ebe6f7277156a66e22bf8cdb5d648ddbe02c94`
- 作業ツリー: 展開中


### `platform/libcore`

- AOSPプロジェクト: `platform/libcore`
- 公式リモートURL: `https://android.googlesource.com/platform/libcore`
- チェックアウト先: `tmp/aosp-checkouts/libcore/`
- From commit: `89a6322812dc8573315e60046e7959c50dad91d4`
- To commit: `1c599b67bcd3de5c50c79d0622e40b6de99b4cb4`
- Changed paths: 457
- Inventory SHA-256: `c014f934874ca94c873bfa99b7c5f13312772d8f0349a0819b85a333b5ae600e`
- 作業ツリー: 展開中


## 項目別結果

全レポートで、公式 section、OS / targetSdkVersion の分離、AOSP project provenance、source context、diff interpretation、Facts / Observations / Hypotheses / Conclusions、Human Decision の参照を確認した。タグが同一だったため、既存の結論や confidence は機械的に引き上げず、未確認事項を維持した。


<a id="improved-bond-loss-handling-調査レポートbehavior-changesallconnectivityimproved-bond-loss-handlingmd"></a>

### [ボンド喪失時の処理改善 調査レポート](../behavior-changes/all/connectivity/improved-bond-loss-handling.md)

- レポート: [Improved bond loss handling 調査レポート](../behavior-changes/all/connectivity/improved-bond-loss-handling.md)
- 1ページ要約: [要約](../summaries/all/connectivity/improved-bond-loss-handling-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Bluetooth`<br>`platform/packages/apps/Settings`
- 結果: 再検証済み


### [16 KB page size compatibility mode 調査レポート](../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md)

- レポート: [16 KB page size compatibility mode 調査レポート](../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/16-kb-page-size-compatibility-mode-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Abandoned empty jobs stop reason 調査レポート](../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md)

- レポート: [Abandoned empty jobs stop reason 調査レポート](../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/abandoned-empty-jobs-stop-reason-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [ART internal changes 調査レポート](../behavior-changes/all/core-functionality/art-internal-changes.md)

- レポート: [ART internal changes 調査レポート](../behavior-changes/all/core-functionality/art-internal-changes.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/art-internal-changes-summary.md)
- 主分類: `MAINLINE_OR_PLAY_SYSTEM_UPDATE`
- AOSPプロジェクト: `platform/art`<br>`platform/libcore`
- 結果: 再検証済み


<a id="fully-deprecating-jobinfosetimportantwhileforeground-調査レポートbehavior-changesallcore-functionalityfully-deprecating-jobinfo-setimportantwhileforegroundmd"></a>

### [JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポート](../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)

- レポート: [Fully deprecating JobInfo#setImportantWhileForeground 調査レポート](../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [JobScheduler quota optimizations - Testing 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md)

- レポート: [JobScheduler quota optimizations - Testing 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/jobscheduler-quota-optimizations-testing-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [JobScheduler quota optimizations 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md)

- レポート: [JobScheduler quota optimizations 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/jobscheduler-quota-optimizations-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Ordered broadcast priority scope no longer global 調査レポート](../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)

- レポート: [Ordered broadcast priority scope no longer global 調査レポート](../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)
- 1ページ要約: [要約](../summaries/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Common breaking changes 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md)

- レポート: [Common breaking changes 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md)
- 1ページ要約: [要約](../summaries/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Per-app overrides 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides.md)

- レポート: [Per-app overrides 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides.md)
- 1ページ要約: [要約](../summaries/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [References 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md)

- レポート: [References 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md)
- 1ページ要約: [要約](../summaries/all/device-form-factors/virtual-device-owner-overrides-references-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Virtual device owner overrides 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md)

- レポート: [Virtual device owner overrides 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md)
- 1ページ要約: [要約](../summaries/all/device-form-factors/virtual-device-owner-overrides-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="apps-targeting-android-16-cross-reference-調査レポートbehavior-changesalloverviewapps-targeting-android-16-cross-referencemd"></a>

### [Android 16対象アプリへの相互参照 調査レポート](../behavior-changes/all/overview/apps-targeting-android-16-cross-reference.md)

- レポート: [Apps targeting Android 16 cross-reference 調査レポート](../behavior-changes/all/overview/apps-targeting-android-16-cross-reference.md)
- 1ページ要約: [要約](../summaries/all/overview/apps-targeting-android-16-cross-reference-summary.md)
- 主分類: `UNKNOWN_NEEDS_MORE_EVIDENCE`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Companion apps no longer notified of discovery timeouts 調査レポート](../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md)

- レポート: [Companion apps no longer notified of discovery timeouts 調査レポート](../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md)
- 1ページ要約: [要約](../summaries/all/security/companion-apps-no-longer-notified-of-discovery-timeouts-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="opt-out-of-intent-redirection-handling-調査レポートbehavior-changesallsecurityimproved-security-against-intent-redirection-attacks-opt-outmd"></a>

### [Intentリダイレクト保護の適用除外 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md)

- レポート: [Opt out of Intent redirection handling 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md)
- 1ページ要約: [要約](../summaries/all/security/improved-security-against-intent-redirection-attacks-opt-out-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [For applications compiling against Android 15 (API level 35) or lower 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md)

- レポート: [For applications compiling against Android 15 (API level 35) or lower 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md)
- 1ページ要約: [要約](../summaries/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="improved-security-against-intent-redirection-attacks-調査レポートbehavior-changesallsecurityimproved-security-against-intent-redirection-attacksmd"></a>

### [Intentリダイレクト攻撃からの保護強化 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md)

- レポート: [Improved security against Intent redirection attacks 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md)
- 1ページ要約: [要約](../summaries/all/security/improved-security-against-intent-redirection-attacks-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Automatic themed app icons](../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md)

- レポート: [Automatic themed app icons](../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md)
- 1ページ要約: [要約](../summaries/all/user-experience-and-system-ui/automatic-themed-app-icons-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/apps/Launcher3`<br>`platform/frameworks/libs/systemui`
- 結果: 再検証済み


### [Deprecating disruptive accessibility announcements 調査レポート](../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md)

- レポート: [Deprecating disruptive accessibility announcements 調査レポート](../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md)
- 1ページ要約: [要約](../summaries/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Support for 3-button navigation 調査レポート](../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md)

- レポート: [Support for 3-button navigation 調査レポート](../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md)
- 1ページ要約: [要約](../summaries/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="adapting-to-varying-oem-implementations-調査レポートbehavior-changestargetconnectivityadapting-to-varying-oem-implementations-bond-lossmd"></a>

### [ボンド喪失処理におけるOEM実装差への対応 調査レポート](../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md)

- レポート: [Adapting to varying OEM implementations 調査レポート](../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md)
- 1ページ要約: [要約](../summaries/target/connectivity/adapting-to-varying-oem-implementations-bond-loss-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Bluetooth`
- 結果: 再検証済み


<a id="new-intents-to-handle-bond-loss-and-encryption-changes-調査レポートbehavior-changestargetconnectivitynew-intents-to-handle-bond-loss-and-encryption-changesmd"></a>

### [ボンド喪失・暗号化変更に対応する新しいIntent 調査レポート](../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)

- レポート: [New intents to handle bond loss and encryption changes 調査レポート](../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)
- 1ページ要約: [要約](../summaries/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Bluetooth`
- 結果: 再検証済み


<a id="companiondevicemanager-による-bluetooth-bond-削除-apibehavior-changestargetconnectivitynew-way-to-remove-bluetooth-bondmd"></a>

### [CompanionDeviceManagerによるBluetoothボンド削除API](../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md)

- レポート: [CompanionDeviceManager による Bluetooth bond 削除 API](../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md)
- 1ページ要約: [要約](../summaries/target/connectivity/new-way-to-remove-bluetooth-bond-summary.md)
- 主分類: `API_ADDITION_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）調査レポート](../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md)

- レポート: [固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）調査レポート](../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md)
- 1ページ要約: [要約](../summaries/target/core-functionality/fixed-rate-work-scheduling-optimization-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/libcore`
- 結果: 再検証済み


### [Adaptive layouts 調査レポート](../behavior-changes/target/device-form-factors/adaptive-layouts.md)

- レポート: [Adaptive layouts 調査レポート](../behavior-changes/target/device-form-factors/adaptive-layouts.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/adaptive-layouts-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Common breaking changes 調査レポート](../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md)

- レポート: [Common breaking changes 調査レポート](../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/common-breaking-changes-adaptive-layouts-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Exceptions 調査レポート](../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md)

- レポート: [Exceptions 調査レポート](../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/exceptions-adaptive-layouts-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Ignore orientation, resizability, and aspect ratio restrictions 調査レポート](../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md)

- レポート: [Ignore orientation, resizability, and aspect ratio restrictions 調査レポート](../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Implementation details 調査レポート](../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md)

- レポート: [Implementation details 調査レポート](../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/implementation-details-adaptive-layouts-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


<a id="temporary-opt-out-調査レポートbehavior-changestargetdevice-form-factorstemporary-opt-out-adaptive-layoutsmd"></a>

### [大画面対応の一時的な適用除外 調査レポート](../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md)

- レポート: [Temporary opt-out 調査レポート](../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md)
- 1ページ要約: [要約](../summaries/target/device-form-factors/temporary-opt-out-adaptive-layouts-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Health and fitness permissions 調査レポート](../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md)

- レポート: [Health and fitness permissions 調査レポート](../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md)
- 1ページ要約: [要約](../summaries/target/health-and-fitness/health-and-fitness-permissions-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/HealthFitness`
- 結果: 再検証済み


### [Mobile apps 調査レポート](../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md)

- レポート: [Mobile apps 調査レポート](../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md)
- 1ページ要約: [要約](../summaries/target/health-and-fitness/mobile-apps-health-fitness-permissions-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/HealthFitness`
- 結果: 再検証済み


### [App-owned photos](../behavior-changes/target/privacy/app-owned-photos.md)

- レポート: [App-owned photos](../behavior-changes/target/privacy/app-owned-photos.md)
- 1ページ要約: [要約](../summaries/target/privacy/app-owned-photos-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/providers/MediaProvider`
- 結果: 再検証済み


### [Local Network Permission - Developer Guidance (Opt-in)](../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md)

- レポート: [Local Network Permission - Developer Guidance (Opt-in)](../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-developer-guidance-opt-in-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [Local Network Permission - Errors](../behavior-changes/target/privacy/local-network-permission-errors.md)

- レポート: [Local Network Permission - Errors](../behavior-changes/target/privacy/local-network-permission-errors.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-errors-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [Local Network Permission - Impact](../behavior-changes/target/privacy/local-network-permission-impact.md)

- レポート: [Local Network Permission - Impact](../behavior-changes/target/privacy/local-network-permission-impact.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-impact-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [Local Network Permission - Local Network Definition](../behavior-changes/target/privacy/local-network-permission-local-network-definition.md)

- レポート: [Local Network Permission - Local Network Definition](../behavior-changes/target/privacy/local-network-permission-local-network-definition.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-local-network-definition-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [Local Network Permission - Release plan](../behavior-changes/target/privacy/local-network-permission-release-plan.md)

- レポート: [Local Network Permission - Release plan](../behavior-changes/target/privacy/local-network-permission-release-plan.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-release-plan-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [Local Network Permission](../behavior-changes/target/privacy/local-network-permission.md)

- レポート: [Local Network Permission](../behavior-changes/target/privacy/local-network-permission.md)
- 1ページ要約: [要約](../summaries/target/privacy/local-network-permission-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/modules/Connectivity`
- 結果: 再検証済み


### [GPU syscall filtering: FAQ](../behavior-changes/target/security/gpu-syscall-filtering-faq.md)

- レポート: [GPU syscall filtering: FAQ](../behavior-changes/target/security/gpu-syscall-filtering-faq.md)
- 1ページ要約: [要約](../summaries/target/security/gpu-syscall-filtering-faq-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/system/sepolicy`
- 結果: 再検証済み


### [GPU syscall filtering](../behavior-changes/target/security/gpu-syscall-filtering.md)

- レポート: [GPU syscall filtering](../behavior-changes/target/security/gpu-syscall-filtering.md)
- 1ページ要約: [要約](../summaries/target/security/gpu-syscall-filtering-summary.md)
- 主分類: `OS_UPDATE_ALL_APPS`
- AOSPプロジェクト: `platform/system/sepolicy`
- 結果: 再検証済み


### [MediaStore version lockdown](../behavior-changes/target/security/mediastore-version-lockdown.md)

- レポート: [MediaStore version lockdown](../behavior-changes/target/security/mediastore-version-lockdown.md)
- 1ページ要約: [要約](../summaries/target/security/mediastore-version-lockdown-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`<br>`platform/packages/providers/MediaProvider`
- 結果: 再検証済み


### [Safer Intents: Impact](../behavior-changes/target/security/safer-intents-impact.md)

- レポート: [Safer Intents: Impact](../behavior-changes/target/security/safer-intents-impact.md)
- 1ページ要約: [要約](../summaries/target/security/safer-intents-impact-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Safer Intents: Testing and debugging](../behavior-changes/target/security/safer-intents-testing-and-debugging.md)

- レポート: [Safer Intents: Testing and debugging](../behavior-changes/target/security/safer-intents-testing-and-debugging.md)
- 1ページ要約: [要約](../summaries/target/security/safer-intents-testing-and-debugging-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Safer Intents](../behavior-changes/target/security/safer-intents.md)

- レポート: [Safer Intents](../behavior-changes/target/security/safer-intents.md)
- 1ページ要約: [要約](../summaries/target/security/safer-intents-summary.md)
- 主分類: `OPT_IN_ONLY`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Edge to edge opt-out going away 調査レポート](../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)

- レポート: [Edge to edge opt-out going away 調査レポート](../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)
- 1ページ要約: [要約](../summaries/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Elegant font APIs deprecated and disabled 調査レポート](../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md)

- レポート: [Elegant font APIs deprecated and disabled 調査レポート](../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md)
- 1ページ要約: [要約](../summaries/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


### [Predictive Back への移行または opt-out が必要 - 調査レポート](../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md)

- レポート: [Predictive Back への移行または opt-out が必要 - 調査レポート](../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md)
- 1ページ要約: [要約](../summaries/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back-summary.md)
- 主分類: `TARGET_SDK_36_CONDITIONAL`
- AOSPプロジェクト: `platform/frameworks/base`
- 結果: 再検証済み


## 変更点と制約

- 公式 section inventory との照合により、未収録だった `New way to remove bluetooth bond` の主レポートと1ページ要約を追加した。
- 実機試験は今回実施していない。Expected と Observed を混同せず、未実施状態を維持した。
- 最終判断は [`DECISION_LOG.md`](../decisions/DECISION_LOG.md) のみが正本である。
