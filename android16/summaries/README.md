<a id="android-16-one-page-summaries"></a>

# Android 16の1ページ要約

顧客説明・社内共有に使える 1 ページ要約を配置する。

<a id="classification-index"></a>

## 分類別索引

1ページ要約は、分類ごとにここから辿れるようにする。

| 適用分類 | Summaries |
| --- | --- |
| [OS update / all apps](../behavior-changes/README.md#os-update--all-apps) | [Improved bond loss handling](all/connectivity/improved-bond-loss-handling-summary.md), [16 KB page size compatibility mode](all/core-functionality/16-kb-page-size-compatibility-mode-summary.md), [Abandoned empty jobs stop reason](all/core-functionality/abandoned-empty-jobs-stop-reason-summary.md), [Fully deprecating JobInfo#setImportantWhileForeground](all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground-summary.md), [JobScheduler quota optimizations](all/core-functionality/jobscheduler-quota-optimizations-summary.md), [JobScheduler quota optimizations testing](all/core-functionality/jobscheduler-quota-optimizations-testing-summary.md), [Ordered broadcast priority scope no longer global](all/core-functionality/ordered-broadcast-priority-scope-no-longer-global-summary.md), [Virtual device owner overrides](all/device-form-factors/virtual-device-owner-overrides-summary.md), [Virtual device owner overrides - Per-app overrides](all/device-form-factors/virtual-device-owner-overrides-per-app-overrides-summary.md), [Virtual device owner overrides - Common breaking changes](all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes-summary.md), [Virtual device owner overrides - References](all/device-form-factors/virtual-device-owner-overrides-references-summary.md), [Companion apps no longer notified of discovery timeouts](all/security/companion-apps-no-longer-notified-of-discovery-timeouts-summary.md), [Improved security against Intent redirection attacks](all/security/improved-security-against-intent-redirection-attacks-summary.md), [Intent redirection opt-out](all/security/improved-security-against-intent-redirection-attacks-opt-out-summary.md), [Intent redirection reflection fallback](all/security/improved-security-against-intent-redirection-attacks-targeting-before-16-summary.md), [Deprecating disruptive accessibility announcements](all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements-summary.md), [Support for 3-button navigation](all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back-summary.md), [Automatic themed app icons](all/user-experience-and-system-ui/automatic-themed-app-icons-summary.md), [New intents to handle bond loss and encryption changes](target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes-summary.md), [Adapting to varying OEM implementations of bond loss](target/connectivity/adapting-to-varying-oem-implementations-bond-loss-summary.md), [GPU syscall filtering](target/security/gpu-syscall-filtering-summary.md), [GPU syscall filtering FAQ](target/security/gpu-syscall-filtering-faq-summary.md) |
| [targetSdkVersion 36](../behavior-changes/README.md#targetsdkversion-36) | 現在、primary label が `TARGET_SDK_36` の tracked summary はありません |
| [targetSdkVersion 36 + conditions](../behavior-changes/README.md#targetsdkversion-36--conditions) | [Fixed rate work scheduling optimization](target/core-functionality/fixed-rate-work-scheduling-optimization-summary.md), [Adaptive layouts](target/device-form-factors/adaptive-layouts-summary.md), [Adaptive layouts - Implementation details](target/device-form-factors/implementation-details-adaptive-layouts-summary.md), [Adaptive layouts - Common breaking changes](target/device-form-factors/common-breaking-changes-adaptive-layouts-summary.md), [Adaptive layouts - Ignore orientation / resizability / aspect ratio restrictions](target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions-summary.md), [Adaptive layouts - Exceptions](target/device-form-factors/exceptions-adaptive-layouts-summary.md), [Adaptive layouts - Temporary opt-out](target/device-form-factors/temporary-opt-out-adaptive-layouts-summary.md), [Health and fitness permissions](target/health-and-fitness/health-and-fitness-permissions-summary.md), [Mobile apps health and fitness permissions](target/health-and-fitness/mobile-apps-health-fitness-permissions-summary.md), [App-owned photos](target/privacy/app-owned-photos-summary.md), [MediaStore version lockdown](target/security/mediastore-version-lockdown-summary.md), [Edge to edge opt-out going away](target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away-summary.md), [Migration or opt-out required for predictive back](target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back-summary.md), [Elegant font APIs deprecated and disabled](target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled-summary.md) |
| [Opt-in only](../behavior-changes/README.md#opt-in-only) | [Safer Intents](target/security/safer-intents-summary.md), [Safer Intents - Impact](target/security/safer-intents-impact-summary.md), [Safer Intents - Testing and debugging](target/security/safer-intents-testing-and-debugging-summary.md), [Local Network Permission](target/privacy/local-network-permission-summary.md), [Local Network Permission - Release plan](target/privacy/local-network-permission-release-plan-summary.md), [Local Network Permission - Impact](target/privacy/local-network-permission-impact-summary.md), [Local Network Permission - Developer guidance opt-in](target/privacy/local-network-permission-developer-guidance-opt-in-summary.md), [Local Network Permission - Errors](target/privacy/local-network-permission-errors-summary.md), [Local Network Permission - Local network definition](target/privacy/local-network-permission-local-network-definition-summary.md) |
| [Mainline / Play system update](../behavior-changes/README.md#mainline--play-system-update) | [ART internal changes](all/core-functionality/art-internal-changes-summary.md) |
| [API addition only](../behavior-changes/README.md#api-addition-only) | [CompanionDeviceManager による Bluetooth bond 削除 API](target/connectivity/new-way-to-remove-bluetooth-bond-summary.md) |
| [Unknown / needs evidence](../behavior-changes/README.md#unknown--needs-evidence) | [Apps targeting Android 16 cross-reference](all/overview/apps-targeting-android-16-cross-reference-summary.md) |

<a id="app-specific-summaries"></a>

## アプリ別要約

| 主レポート | 補足 |
| --- | --- |
| [Wireless camera companion](../app-reports/wireless-camera-companion/investigation-report.md) | アプリ種別横断 report。個別 summary ではなく app report 本体を参照する。 |

<a id="template"></a>

## テンプレート

Use:

```text
android16/templates/one-page-summary-template.md
```

## 調査資料の読み方

結論・対応候補・対象条件・信頼度と未確認を先に確認する。詳細な根拠と検証条件は主レポート、
最初の判断材料は要約から読む。[共通書式](../../docs/workflow/REPORT_FORMAT.md)に従い、書式更新と技術的な再検証は区別する。

- [全項目の技術的再検証（2026-12-08）](../analysis/REVALIDATION_2026-12-08.md)
