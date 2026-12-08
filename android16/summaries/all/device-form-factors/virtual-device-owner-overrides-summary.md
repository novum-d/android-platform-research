<a id="virtual-device-owner-overrides---1ページ要約one-page-summary"></a>

# 仮想デバイス所有者による設定の上書き - 1ページ要約

## 結論

Android 16 では、virtual device owner がアプリを virtual device 上で実行し remote / external display に投影する場合、select virtual device 上で app settings を override できる。代表例は orientation、aspect ratio、resizability restrictions の無視である。

これは targetSdkVersion 36 化の影響ではなく、Android 16 OS 上で trusted / privileged virtual device owner projection 経路に乗った場合の条件付き影響である。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

## 必要な対応

- 必須確認: projection / external display use case の有無を棚卸しする。
- 必須確認: `screenOrientation`、`resizeableActivity`、minAspectRatio / maxAspectRatio、fixed-size layout への依存を確認する。
- 対応候補: WindowMetrics / adaptive layout / responsive UI へ移行する。
- 対応候補: large screen、landscape、desktop-class bounds、keyboard / mouse / touch / controller input で QA する。
- 対応候補: virtual device owner / privileged companion app と連携する場合、どの virtual display で override が有効か仕様確認する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- Android 16 OS update: Conditional Yes。virtual device owner projection 条件を満たす場合に影響し得る。
- targetSdkVersion 36 以上: No。本件の主要 gate ではない。
- local physical display: 原則影響なし。
- 必須条件: trusted / privileged virtual device owner が管理する selected virtual device / trusted virtual display で、orientation / aspect ratio / resizability restrictions を無視する override が有効。
- Compat Change ID: 本件そのものを直接 toggle する Change ID は確認できない。
- Aconfig / API: `vdm_force_app_universal_resizable_api`、`VirtualDisplayConfig.Builder#setIgnoreActivitySizeRestrictions(boolean)`。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 影響あり / 要確認。
- phone portrait専用UI、固定方向、aspect ratio制限、`resizeableActivity=false`に依存するアプリは、large screen / landscape / external display上でUIが崩れる可能性がある。
- local phone display の通常実行と混同しない。
- PC、VR、car infotainment、Chromebook などへの projection / companion app streaming use case があるアプリは優先的に確認する。

<a id="影響対象who-is-affected"></a>

### 影響対象

- companion app streaming / virtual device projection で利用されるアプリ。
- phone portrait 専用 UI のアプリ。
- 固定方向 / 固定aspect ratio / サイズ変更不可を前提とするアプリ。
- large screen / external display / desktop mode / Chromebook / car display / VR display で利用され得るアプリ。
- camera / media / map / game / productivity / document editing など window size / orientation / input modality に敏感なアプリ。
- WindowMetrics / DisplayMetrics / resources qualifier 前提が強い custom layout を持つアプリ。

## 検証と未確認

- 当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
