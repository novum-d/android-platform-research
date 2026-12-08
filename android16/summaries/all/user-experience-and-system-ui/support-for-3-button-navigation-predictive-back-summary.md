<a id="support-for-3-button-navigation---1ページ要約one-page-summary"></a>

# Support for 3-button navigation - 1ページ要約

## 結論

Android 16 では 3-button navigation mode でも Back button 長押しにより predictive back animation が開始され、Back の遷移先を preview できる。対象は「Android 16 に OS アップデートした端末」だが、実際に表示されるにはアプリが predictive back に対応している必要がある。

targetSdkVersion 36 化そのものが 3-button support を作るわけではない。ただし Android 16 r4 の AOSP では target 36 以上で `enableOnBackInvokedCallback` が既定 true になるため、target 36 化により predictive back animation の露出が増える可能性がある。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium-High

## 必要な対応

- Android 16 の QA に 3-button navigation mode を追加する。

- short press Back と long press Back を分けて検証する。

- targetSdkVersion 36 化時に `android:enableOnBackInvokedCallback` の default / override を確認する。

追加の対応は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md#要約の補足記録)を参照する。

## 対象条件

<a id="適用条件applicability"></a>

### 適用条件

- 主分類: `OS_UPDATE_ALL_APPS`
- Android 16 OS update: 3-button navigation の Back 長押しで predictive back preview / animation が利用可能になる。
- targetSdkVersion 36: 3-button support 自体の必須条件ではない。ただし Android 16 r4 では app-level `enableOnBackInvokedCallback` が target 36 以上で既定 true になる。
- 実行時条件: Android 16、3-button navigation mode、Back button long press、predictive back 移行済み / 有効化済みの app/activity、animatable destination。
- Compat Change ID: 確認できない。

<a id="顧客影響customer-impact"></a>

### 顧客影響

- 3-button navigation ユーザーにも predictive back preview が見えるようになる。
- gesture navigation だけを QA している場合、3-button long-press 固有の UX regression を見落とす。
- custom back handling、multi-activity、deep link、task affinity、custom transition は preview destination / callback timing の確認が必要。
- target 36 化時は manifest の `enableOnBackInvokedCallback` effective value を確認する必要がある。

<a id="影響対象who-is-affected"></a>

### 影響対象

- predictive back に移行済みのアプリ。
- targetSdkVersion 36 化で predictive back が既定有効になるアプリ。
- `OnBackInvokedCallback` / AndroidX `OnBackPressedDispatcher` を使うアプリ。
- Jetpack Navigation / Navigation Compose / Compose `BackHandler` を使うアプリ。
- custom back handling、multi-activity、custom activity transition、deep link / notification entry を持つアプリ。
- 3-button navigation を QA 対象にしていないアプリ。

## 検証と未確認

- 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md#要約の補足記録)を参照する。

<a id="人間の判断欄human-decision"></a>

### 所有者の判断

最終優先度:
- Critical / High / Medium / Low

判断（Decision）:
- Explain / Monitor / Ignore / Further investigation required

補足:
- 最終優先度、顧客通知要否、release readiness は repository owner が判断する。
