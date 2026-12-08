<a id="automatic-themed-app-icons"></a>

# テーマに合わせたアプリアイコンの自動生成

## 結論と対応

Android 16 QPR2以降・対応launcherでの変更。monochrome layerのないアプリにもシステムがテーマ付きアイコンを自動生成する。 生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 全 launcher icon resource を棚卸しし、`<adaptive-icon>` に `<monochrome>` layer があるか確認する。
- 複数 activity / activity-alias / dynamic icon を使う場合は、表示されるすべての icon resource を対象にする。
- Android Studio の themed app icon preview で基本形を確認する。

### 主な未確認・制約

- 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。
- 通常r4タグにコードが存在してもQPR2製品の既定配信状態/launcher見た目は確定しない。全OEM保証はしない。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- 公式開始条件はAndroid16 QPR2以降。対象launcherでテーマ付きアイコンを利用。 公式開始条件Android16 QPR2以降、launcherのtheme選択、forceMonochromeAppIconsとcontroller要求。target36 gateなし。

### OS更新・targetSdkVersion・Compat条件

公式開始条件Android16 QPR2以降、launcherのtheme選択、forceMonochromeAppIconsとcontroller要求。target36 gateなし。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 全 launcher icon resource を棚卸しし、`<adaptive-icon>` に `<monochrome>` layer があるか確認する。
- 複数 activity / activity-alias / dynamic icon を使う場合は、表示されるすべての icon resource を対象にする。
- Android Studio の themed app icon preview で基本形を確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android 15 r36のMonoIconThemeControllerにも、monochrome layerを優先し、欠落時はforceMonochromeAppIconsが有効ならMonochromeIconFactoryで生成する処理がある。r4で加わるMonoIconThemeFactoryはr36に存在せず、製品ランチャーでの既定提供状態は未確認。
- 比較先・旧target（35）の期待挙動: 公式の開始条件であるAndroid16 QPR2以降と対応ランチャーのテーマ設定を前提に、targetSdkVersion 35でも欠落したmonochrome layerを自動生成する対象になり得る。r4のコードではforceMonochromeAppIconsとshouldForceThemeIconが両方必要で、通常タグだけからQPR2製品での有効化状態は確定しない。
- 比較先・新target（36）の期待挙動: 同じOS／QPR・ランチャー・フラグ・テーマ設定ならtargetSdkVersion 36でも35と同じ生成条件。target36化を機能の開始条件とはせず、製品ランチャーの表示は別に確認する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。
- 通常r4タグにコードが存在してもQPR2製品の既定配信状態/launcher見た目は確定しない。全OEM保証はしない。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Automatic themed app icons](https://developer.android.com/about/versions/16/behavior-changes-all#themed-app-icons)
- 検証対象の説明: monochrome layerのないアプリにもシステムがテーマ付きアイコンを自動生成する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/apps/Launcher3` / `src/com/android/launcher3/graphics/theme/MonoIconThemeFactory.kt` — `shouldForceThemeIcon = true|createController`。テーマ付きアイコンのcontrollerが自動生成を要求する。
- `platform/frameworks/libs/systemui` / `iconloaderlib/src/com/android/launcher3/icons/mono/MonoIconThemeController.kt` — `icon.monochrome|forceMonochromeAppIcons|shouldForceThemeIcon|MonochromeIconFactory`。既存monochromeを優先、flag+要求時のみmissing layerを生成。

### 差分解釈

生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。

比較元で確認した挙動: Android 15 r36のMonoIconThemeControllerにも、monochrome layerを優先し、欠落時はforceMonochromeAppIconsが有効ならMonochromeIconFactoryで生成する処理がある。r4で加わるMonoIconThemeFactoryはr36に存在せず、製品ランチャーでの既定提供状態は未確認。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「公式開始条件Android16 QPR2以降、launcherのtheme選択、forceMonochromeAppIconsとcontroller要求。target36 gateなし。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 16 QPR2以降・対応launcherでの変更。monochrome layerのないアプリにもシステムがテーマ付きアイコンを自動生成する。 生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [テーマに合わせたアプリアイコンの自動生成の要約](../../../summaries/all/user-experience-and-system-ui/automatic-themed-app-icons-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/packages/apps/Launcher3`

- 公式リモートURL: https://android.googlesource.com/platform/packages/apps/Launcher3
- チェックアウト先: `tmp/aosp-checkouts/Launcher3`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `5a7ed4b586cf4c17e5e5712be68f08283c8e03ae`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `bbd0e27be08cf2f957b62f5af95669b3203b92a0`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Launcher3 diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- src/com/android/launcher3/graphics/theme/MonoIconThemeFactory.kt
```

#### `platform/frameworks/libs/systemui`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/libs/systemui
- チェックアウト先: `tmp/aosp-checkouts/systemui-libs`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `5fddbfb7e009894264b76a1354eac5e2a3cf44df`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `ca0ae237ed2d67f5b05f2572ddbcc6e10b550b92`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/systemui-libs diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- iconloaderlib/src/com/android/launcher3/icons/mono/MonoIconThemeController.kt
```

## 所有者の判断

- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- Release readiness impact: 未判断
- 顧客説明の優先度: 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: 生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

- この変更は targetSdkVersion 36 化の影響ではなく、Android 16 QPR2 以降の launcher/system UI 表示変更である。
- Android 16 base release へ OS アップデートしただけでは、公式上の “Automatic themed app icons” 開始条件とは扱わない。Android 16 QPR2 以降、かつ themed icons が有効な launcher で確認する。
- `monochrome` layer を提供していないアプリは、launcher が自動生成した themed icon により、ホーム画面上のブランド色・ロゴ認識性・コントラストが変わる可能性がある。
- アプリ側が見た目を制御したい場合は、adaptive icon に明示的な `<monochrome>` layer を追加し、Android Studio preview と実機 launcher screenshot で確認するのが推奨される。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

#### 最初に確認する対応候補

- 全 launcher icon resource を棚卸しし、`<adaptive-icon>` に `<monochrome>` layer があるか確認する。

- 複数 activity / activity-alias / dynamic icon を使う場合は、表示されるすべての icon resource を対象にする。

- Android Studio の themed app icon preview で基本形を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OS_UPDATE_ALL_APPS`

追加条件:

- Android 16 QPR2 以降であること。
- launcher / system UI 側の themed icons feature が有効であること。
- 対象 launcher が automatic themed icon generation を実装していること。
- アプリが自前の themed app icon、具体的には adaptive icon の `monochrome` layer を提供していないこと。
- targetSdkVersion 35 / 36 の差ではなく、OS/QPR/launcher 側の表示挙動であること。

targetSdkVersionによる適用条件: 見つからなかった。公式 all apps ページは “regardless of targetSdkVersion” と説明しており、Android 16 compat framework changes ページで themed icon / monochrome / launcher に対応する app compat Change ID は確認できなかった。

信頼度: Medium

理由:

- 公式文書は明確に Android 16 QPR2 開始と説明している。
- AOSP `android-16.0.0_r4` の Launcher3 / iconloaderlib に fallback 生成経路、feature flag、テストがある。
- ただし QPR2 専用 feature のため、`android-16.0.0_r4` が QPR2 製品 tag そのものではない場合、最終的な有効化条件や Pixel Launcher 固有挙動は QPR2 branch/tag またはデバイス実機で追加確認が必要。

#### 対象アプリ種別

- monochrome adaptive icon layer を提供していないアプリ。
- adaptive icon はあるが themed icon を未対応のアプリ。
- legacy launcher icon のみを提供するアプリ。
- brand color / logo shape / icon recognizability を重視するアプリ。
- 複数 launcher icon / activity-alias / dynamic icon を使うアプリ。
- white-label / multi-brand icon を持つアプリ。
- OEM launcher / Pixel Launcher / AOSP Launcher3 で見た目差を検証する必要があるアプリ。
- Android Studio preview で themed icon を確認する必要があるアプリ。
- Play Store / marketing asset と launcher icon の一貫性を重視するアプリ。

<a id="期待挙動マトリクス"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 | targetSdkVersion 36 化の影響 |
|---|---|---|
| Android 15 / targetSdkVersion 36 | Android 16 QPR2 automatic themed icon は対象外。Android 13+ baseline の themed icon は launcher / monochrome layer 次第。 | なし |
| Android 16 base / targetSdkVersion 35 | 公式上の QPR2 automatic themed icon 開始条件ではない。 | なし |
| Android 16 QPR2 / targetSdkVersion 35 | themed icons 有効、launcher 対応、monochrome layer なしなら自動 themed 表示され得る。 | なし |
| Android 16 QPR2 / targetSdkVersion 36 | targetSdk 35 と同じ。 | なし |
| themed icons setting enabled | launcher が `FLAG_THEMED` 相当で themed drawable を要求し得る。 | なし |
| themed icons setting disabled | standard / adaptive icon 表示。automatic themed icon の影響なし。 | なし |
| adaptive icon with monochrome layer | app-provided monochrome layer が優先され、見た目を制御しやすい。 | なし |
| adaptive icon without monochrome layer | QPR2 以降、launcher が自動生成 themed icon を使う可能性。 | なし |
| legacy bitmap launcher icon | launcher の adaptive wrapping / fallback 実装依存。実機確認が必要。 | なし |
| roundIcon only | circular icon を選ぶ launcher では roundIcon 経路も確認が必要。 | なし |
| application icon | launcher activity が icon override を持たなければ app icon が使われる。 | なし |
| activity icon override | activity icon resource ごとに monochrome layer / fallback を確認。 | なし |
| activity-alias icon | alias icon resource ごとに確認。dynamic icon switch では cache invalidation も確認。 | なし |
| AOSP Launcher3 | AOSP evidence あり。theme preference / iconloaderlib 経路で説明可能。 | なし |
| Pixel Launcher | AOSP Launcher3 由来の可能性はあるが、Pixel 固有挙動は実機または Pixel source evidence が必要。 | なし |
| OEM launcher with support | OEM 実装次第で自動 themed icon が適用される。 | なし |
| OEM launcher without support | automatic themed icon は表示されない。 | なし |
| app updates to add monochrome layer | 自動生成ではなく developer-provided themed icon に寄せられる。 | なし |
| app does not update icon resources | QPR2 以降の launcher が生成した見た目に依存。 | なし |
| Android Studio preview matches device | preview を出荷判断に使いやすいが、launcher 差は残る。 | なし |
| Android Studio preview differs from device | device launcher / OEM / cache / wallpaper palette を優先して判断。 | なし |

#### 詳細マトリクス

| ケース | 期待される確認結果 |
|---|---|
| Android 16 base / targetSdkVersion 35 / no monochrome layer | 公式 QPR2 feature としては対象外。既存 themed icon support は launcher 実装依存。 |
| Android 16 QPR2 / targetSdkVersion 35 / no monochrome layer | themed icons が有効なら自動生成 themed icon が表示され得る。 |
| Android 16 QPR2 / targetSdkVersion 36 / no monochrome layer | targetSdk 35 と同じ。 |
| Android 16 QPR2 / targetSdkVersion 35 / monochrome layer provided | app-provided monochrome layer が使われる。 |
| Android 16 QPR2 / targetSdkVersion 36 / monochrome layer provided | targetSdk 35 と同じ。 |
| Android 16 QPR2 / themed icons setting enabled | icon theme controller / themed drawable 経路が有効になり得る。 |
| Android 16 QPR2 / themed icons setting disabled | automatic themed icon の表示影響なし。 |
| Android 16 QPR2 / adaptive icon with monochrome layer | 推奨パス。ブランド制御可能。 |
| Android 16 QPR2 / adaptive icon without monochrome layer | automatic fallback generation の主要対象。 |
| Android 16 QPR2 / legacy bitmap launcher icon | launcher の wrapping / generation 対応を実機確認。 |
| Android 16 QPR2 / roundIcon only | circular launcher / icon shape 設定で見た目確認。 |
| Android 16 QPR2 / application icon | app-level icon resource の monochrome layer を確認。 |
| Android 16 QPR2 / activity icon override | activity-level icon resource を個別確認。 |
| Android 16 QPR2 / activity-alias icon | alias icon resource と dynamic switch 後の cache を確認。 |
| Android 16 QPR2 / dynamic launcher icon switching | switch 前後で themed icon / cache invalidation を確認。 |
| Android 16 QPR2 / AOSP Launcher3 | AOSP evidence あり。 |
| Android 16 QPR2 / Pixel Launcher | 実機 evidence が必要。 |
| Android 16 QPR2 / OEM launcher with automatic themed icon support | OEM 実装依存で適用。 |
| Android 16 QPR2 / OEM launcher without automatic themed icon support | 非適用。 |
| Android 15 / targetSdkVersion 36 | QPR2 automatic feature は対象外。 |

### 対応と検証

<a id="テスト観点"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35。
- Android 16 base 端末上の targetSdkVersion 35。
- Android 16 QPR2 端末上の targetSdkVersion 35。
- Android 16 QPR2 端末上の targetSdkVersion 36。
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較。
- themed icons setting enabled / disabled。
- adaptive icon with monochrome layer。
- adaptive icon without monochrome layer。
- legacy icon only。
- `roundIcon` / `icon` の違い。
- activity / activity-alias icon override。
- dynamic launcher icon switching。
- app update before / after adding monochrome layer。
- light / dark wallpaper theme variation。
- different wallpaper colors / Material You palette。
- AOSP Launcher3 / Pixel Launcher / OEM launcher comparison。
- Android Studio preview。
- actual device screenshot comparison。
- icon recognizability / contrast / brand compliance。
- launcher icon cache invalidation after app update。
- work profile / secondary user / cloned app, if relevant。
- regression testing for launcher shortcuts and pinned shortcuts, if icon path is shared。

<a id="recommended-action-candidates"></a>

#### 対応候補

- 全 launcher icon resource を棚卸しし、`<adaptive-icon>` に `<monochrome>` layer があるか確認する。
- 複数 activity / activity-alias / dynamic icon を使う場合は、表示されるすべての icon resource を対象にする。
- Android Studio の themed app icon preview で基本形を確認する。
- Android 16 QPR2 以降の実機または emulator で themed icons setting enabled / disabled、複数 wallpaper palette、light/dark の screenshot を取得する。
- 自動生成結果がブランド要件を満たさない場合は、専用の monochrome layer を追加する。
- Pixel Launcher / AOSP Launcher3 / 主要 OEM launcher で見た目差を QA 対象にする。

<a id="evidence-gaps"></a>

#### 不足している根拠

- `android-16.0.0_r4` は依頼された To tag だが、公式文の開始点は Android 16 QPR2 である。QPR2 final branch/tag、Pixel Launcher 実機、OEM launcher 実機での有効化状態は追加確認が必要。
- Android Studio preview は公式 tooling docs として確認したが、device launcher rendering と完全一致する保証はない。
- legacy bitmap icon / pinned shortcut / work profile / cloned app の細部は launcher 実装依存で、AOSP source だけでは customer device の最終表示を断定できない。

### 調査の根拠

<a id="original-statements"></a>

#### 検証する公式記述

| 公式文 | 検証結果 |
|---|---|
| Beginning with Android 16 QPR 2, Android automatically applies themes to app icons to create a cohesive home screen experience. | 公式本文と一致。AOSP では Launcher3 / iconloaderlib に、monochrome layer がない adaptive icon から themed bitmap を生成する経路と aconfig flag がある。QPR2 の製品有効化状態は `android-16.0.0_r4` だけでは完全には確定できない。 |
| This occurs if an app does not provide its own themed app icon. | 公式本文と一致。`AdaptiveIconDrawable#getMonochrome()` が null の場合に、`forceMonochromeAppIcons()` と theme controller 条件で `MonochromeIconFactory.wrap()` を使う fallback が確認できる。 |
| Apps can control the design of their themed app icon by including a monochrome layer within their adaptive icon and previewing what their app icon will look like in Android Studio. | 公式本文と一致。framework は `<monochrome>` child と `getMonochrome()` を持ち、公式 adaptive icon docs / Android Studio docs は monochrome layer と preview を案内している。 |

公式ページ最終更新は 2026-06-24 UTC。関連 adaptive icon docs は、Android 13 以降の themed icons baseline、Android 16 QPR2 以降の自動 theme、`<monochrome>` layer、Android Studio preview を説明している。

<a id="facts"></a>

#### 事実

- Android 16 all apps 公式ページは、Android 16 QPR2 から、アプリが自前の themed app icon を提供しない場合に Android が app icon に自動で theme を適用すると説明している。
- 同じ公式文は、アプリが adaptive icon に monochrome layer を含めることで themed icon の見た目を制御でき、Android Studio で preview できると説明している。
- `frameworks-base` は `AdaptiveIconDrawable` に `<monochrome>` child を扱う実装と `getMonochrome()` public API を持つ。`core/api/current.txt` でも `AdaptiveIconDrawable(Drawable, Drawable, Drawable)` と `getMonochrome()` が public API として公開されている。
- `packages/apps/Launcher3` の `aconfig/launcher.aconfig` には `force_monochrome_app_icons` があり、説明は “app が提供しない場合に monochromatic icons を生成する能力を有効化する” という内容である。`force_monochrome_app_icons_adapt_colors` は生成 monochrome icon の色適応を示す。
- Launcher3 の `MonoIconThemeFactory` は `MonoIconThemeController(shouldForceThemeIcon = true)` を提供し、theme が有効なときに mono icon theme controller を作る。
- `frameworks/libs/systemui` の iconloaderlib では、`BaseIconFactory` が `themeController` を受け取り、adaptive icon の場合に `themeController.createThemedBitmap()` で `BitmapInfo.themedBitmap` を作る。
- `MonoIconThemeController` は、アプリが `monochrome` layer を提供する場合はそれを使う。提供しない場合でも `Flags.forceMonochromeAppIcons()` かつ `shouldForceThemeIcon` が true なら `MonochromeIconFactory.wrap(icon)` で monochrome bitmap を生成する。
- `BitmapInfo.newIcon()` は `FLAG_THEMED` が指定され、`themedBitmap` が `NOT_SUPPORTED` でない場合に themed drawable delegate を使う。
- Launcher3 の `ThemeManager` / `ThemePreference` は launcher preference の theme value から `themeController` を解決し、theme が無効なら `themeController == null` になる。
- Android Studio docs は Image Asset Studio の Monochrome Layer tab と themed app icon preview を案内している。

<a id="observations"></a>

#### 観察

- Android 13 以降の baseline は “アプリが monochrome layer を提供していれば themed icons に使える” というモデルであり、Android 16 QPR2 の差分は “提供していない場合も launcher/system UI が自動生成して theme を適用し得る” ことにある。
- AOSP Launcher3 / iconloaderlib は themed icon の一般部品であり、Pixel Launcher や OEM launcher は同じ実装を使う場合も独自実装を持つ場合もある。したがって customer-facing impact は launcher-dependent として扱うべきである。
- `android:icon` / `android:roundIcon` / activity / activity-alias icon のどれが使われるかは launcher の icon 解決経路に依存する。アプリが複数 launcher activity や activity-alias に別 icon を持つ場合、各 icon resource ごとに monochrome layer / fallback 生成を確認する必要がある。
- `android-16.0.0_r4` には実装・flag・テストが存在するが、公式の開始条件は Android 16 QPR2 である。Android 16 base release で同じ見た目になるとは扱わない。
- compat framework の app-level Change ID は確認できないため、`targetSdkVersion 36` 化だけで発火する変更とは分類しない。

<a id="hypotheses"></a>

#### 仮説

- QPR2 製品 build では、Launcher3/Pixel Launcher 側で `force_monochrome_app_icons` 相当の flag と themed icons setting が有効な場合、monochrome layer のない adaptive icon も自動生成 monochrome bitmap により themed 表示される。
- OEM launcher は AOSP Launcher3 と異なる icon cache / rendering 実装を持つ可能性があるため、Android 16 QPR2 以降でも自動 themed icon の見た目、適用範囲、cache invalidation は端末依存になる可能性がある。
- legacy bitmap icon や roundIcon only の扱いは launcher の adaptive wrapping / icon normalization に依存するため、adaptive icon with no monochrome layer よりも見た目差が出やすい。

<a id="aosp-evidence"></a>

#### AOSP根拠

<a id="framework-adaptive-icon--monochrome-layer"></a>

##### フレームワーク：アダプティブアイコンと単色レイヤー

出典:

- `frameworks-base` tag `android-16.0.0_r4`
- `graphics/java/android/graphics/drawable/AdaptiveIconDrawable.java`
- `core/api/current.txt`

Reviewed context:

- `AdaptiveIconDrawable` class documentation states that an alternate drawable can be specified with `<monochrome>` and tinted according to device or surface theme.
- `MONOCHROME_ID` is a child layer id.
- XML inflation handles the `"monochrome"` child.
- Public constructor accepts background / foreground / monochrome drawables.
- `getMonochrome()` returns the monochrome drawable.
- `current.txt` exposes the 3-argument constructor and `getMonochrome()`.

差分解釈:

- This is public API / resource model evidence, not the QPR2 automatic fallback itself.
- It supports the conclusion that developer-provided monochrome layer is the controlled path.

<a id="launcher3-feature-flag-and-launcher-theme-state"></a>

##### Launcher3：機能フラグとランチャーのテーマ状態

出典:

- `tmp/aosp-checkouts/Launcher3`
- Tags `android-15.0.0_r36` and `android-16.0.0_r4`
- `aconfig/launcher.aconfig`
- `src/com/android/launcher3/graphics/ThemeManager.kt`
- `src/com/android/launcher3/graphics/theme/ThemePreference.kt`
- `src/com/android/launcher3/graphics/theme/MonoIconThemeFactory.kt`

Reviewed context:

- `force_monochrome_app_icons` description: app が提供しない場合に monochromatic icons を生成する能力を有効化する。
- `force_monochrome_app_icons_adapt_colors` description: generated monochromatic icons の色適応。
- `ThemeManager.isIconThemeEnabled` は `themeController != null`。
- `ThemePreference` は `icon_theme_id` と legacy `themed_icons` preference を管理し、`MONO_THEME_VALUE` を `MonoIconThemeFactory` に結びつける。
- `MonoIconThemeFactory` は `MonoIconThemeController(shouldForceThemeIcon = true)` を返す。

差分解釈:

- `android-15.0.0_r36` から `android-16.0.0_r4` で `ThemeManager.kt`, `ThemePreference.kt`, `MonoIconThemeFactory.kt` などが追加・変更されている。
- ただし Android 15 側にも iconloaderlib の mono controller / monochrome generation 部品は存在するため、差分は “monochrome 生成アルゴリズムの初出” ではなく、QPR2 公式挙動に向けた launcher theme 管理・有効化・fallback 適用条件として読む。

<a id="iconloaderlib-automatic-fallback-generation"></a>

##### iconloaderlib：代替アイコンの自動生成

出典:

- `tmp/aosp-checkouts/systemui-libs`
- Tags `android-15.0.0_r36` and `android-16.0.0_r4`
- `iconloaderlib/src/com/android/launcher3/icons/BaseIconFactory.kt`
- `iconloaderlib/src/com/android/launcher3/icons/BitmapInfo.kt`
- `iconloaderlib/src/com/android/launcher3/icons/mono/MonoIconThemeController.kt`
- `iconloaderlib/src/com/android/launcher3/icons/mono/MonoThemedBitmap.kt`

Reviewed context:

- `BaseIconFactory` constructor accepts `themeController`.
- `createBadgedIconBitmap()` creates `themedBitmap` for `AdaptiveIconDrawable` when `themeController` is non-null.
- `MonoIconThemeController.createThemedBitmap()` first uses `icon.monochrome` if present.
- If monochrome is absent and `Flags.forceMonochromeAppIcons()` plus `shouldForceThemeIcon` are true, it uses `MonochromeIconFactory.wrap(icon)` and stores generated mono bitmap.
- `createThemedAdaptiveIcon()` uses app-provided monochrome layer first; otherwise it can inject previously generated `MonoThemedBitmap`.
- `BitmapInfo.newIcon()` uses themed delegate only when `FLAG_THEMED` is requested and the themed bitmap is supported.

差分解釈:

- Added/changed behavior: Android 16 r4 path explicitly separates app-provided monochrome from force-generated monochrome and uses `ThemedBitmap.NOT_SUPPORTED` for unsupported cases.
- This supports the official statement that an app without its own themed icon can still be automatically themed, provided launcher feature state requests themed rendering.

<a id="tests"></a>

##### テスト

出典:

- `tmp/aosp-checkouts/Launcher3`
- `tests/multivalentTests/src/com/android/launcher3/icons/mono/MonoIconThemeControllerTest.kt`
- `tests/multivalentTests/src/com/android/launcher3/icons/mono/MonoThemedBitmapTest.kt`

Reviewed context:

- Test with app-provided monochrome drawable expects themed bitmap support.
- Test with mono generation disabled expects `ThemedBitmap.NOT_SUPPORTED`.
- Test with `Flags.FLAG_FORCE_MONOCHROME_APP_ICONS` enabled and `shouldForceThemeIcon = true` expects themed bitmap support even with no monochrome drawable.
- Test verifies `createThemedAdaptiveIcon()` can use app-provided monochrome or generated `BitmapInfo`.

差分解釈:

- Test evidence directly validates the enabled/disabled behavior of automatic monochrome generation and the fallback path.

### 調査情報と参照

#### 調査メタデータ

| 項目 | 内容 |
|---|---|
| Android version | Android 16 QPR2 |
| Version directory | `android16` |
| From tag | `android-15.0.0_r36` |
| To tag | `android-16.0.0_r4` |
| Previous targetSdkVersion | 35 |
| Target targetSdkVersion | 36 |
| 公式ドキュメント | https://developer.android.com/about/versions/16/behavior-changes-all#themed-app-icons |
| 公式カテゴリ | User experience and system UI |
| Page type | Behavior changes: all apps |
| 出力 | `android16/behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md` |

注意: 公式本文は “Beginning with Android 16 QPR 2” としており、`android-16.0.0_r4` で見える実装部品と、QPR2 リリースで実際に有効化される挙動は分けて扱う。

### 所有者の判断

<a id="human-decision-placeholder"></a>


- 所有者の判断: 未判断
- 優先度: 未判断
- 深刻度: 未判断
- Release readiness impact: 未判断
- 顧客説明の優先度: 未判断

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 16 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps: 2026-08-14 UTC / target: 2026-08-17 UTC。
- Android 16 compat framework 一覧も 2026-08-22 に再取得した。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `396d32905ded85c082232bc510b525c9e372e585`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


###### `platform/packages/apps/Launcher3`

- AOSPプロジェクト: `platform/packages/apps/Launcher3`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/apps/Launcher3`
- チェックアウト先: `tmp/aosp-checkouts/Launcher3/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `5a7ed4b586cf4c17e5e5712be68f08283c8e03ae`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `bbd0e27be08cf2f957b62f5af95669b3203b92a0`
- 比較コマンド: `git -C tmp/aosp-checkouts/Launcher3 diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


###### `platform/frameworks/libs/systemui`

- AOSPプロジェクト: `platform/frameworks/libs/systemui`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/libs/systemui`
- チェックアウト先: `tmp/aosp-checkouts/systemui-libs/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `5fddbfb7e009894264b76a1354eac5e2a3cf44df`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `ca0ae237ed2d67f5b05f2572ddbcc6e10b550b92`
- 比較コマンド: `git -C tmp/aosp-checkouts/systemui-libs diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 15 / 16 の最新通常リリースタグが `android-15.0.0_r36` / `android-16.0.0_r4` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts"></a>

##### 事実

- `android-15.0.0_r36` と `android-16.0.0_r4` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android16/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/user-experience-and-system-ui/automatic-themed-app-icons-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

<a id="facts-1"></a>

#### 事実

- 公式ドキュメントは Android 16 QPR2 から automatic themed app icons が始まると説明している。
- `AdaptiveIconDrawable` は `<monochrome>` layer と `getMonochrome()` を public API として持つ。
- Launcher3 / iconloaderlib には、monochrome layer がある場合はそれを使い、ない場合は `force_monochrome_app_icons` と theme controller 条件で generated monochrome bitmap を使う経路がある。
- Launcher3 tests は mono generation disabled では unsupported、enabled では supported になることを検証している。
- compat framework Change ID / targetSdkVersion gate は確認できなかった。

<a id="observations-1"></a>

#### 観察

- Android 13 以降の baseline は「monochrome layer を提供したアプリが themed icons に対応できる」モデル。
- Android 16 QPR2 の差分は「提供していないアプリにも launcher が自動生成 themed icon を適用し得る」点。
- Pixel Launcher / OEM launcher の最終表示は実装依存なので、AOSP evidence だけで全端末の見た目は断定しない。

<a id="hypotheses-1"></a>

#### 仮説

- QPR2 製品 build では、themed icons が有効な launcher が `force_monochrome_app_icons` 相当を有効にし、monochrome layer のない icon も自動生成で themed 表示する。
- legacy bitmap icon、roundIcon only、activity-alias icon は launcher の icon 解決・cache 実装によって見た目差が出る可能性がある。

<a id="conclusions"></a>

#### 調査上の結論

- Android 16 base への OS アップデート、targetSdkVersion 36 化、Android 16 QPR2 へのアップデート、monochrome layer の有無を混ぜて説明しない。
- ブランド制御が必要なアプリは、automatic generation に任せず adaptive icon に明示的な `<monochrome>` layer を追加するべき。
- Android Studio preview は有用だが、最終確認は Android 16 QPR2 以降の実機 launcher screenshot で行う。

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 base / targetSdkVersion 35 / no monochrome layer | 公式 QPR2 feature としては対象外。 |
| Android 16 QPR2 / targetSdkVersion 35 / no monochrome layer | themed icons 有効なら自動 themed 表示され得る。 |
| Android 16 QPR2 / targetSdkVersion 36 / no monochrome layer | targetSdk 35 と同じ。 |
| Android 16 QPR2 / monochrome layer provided | app-provided icon が優先され、見た目を制御可能。 |
| themed icons setting disabled | 影響なし。 |
| Android 15 / targetSdkVersion 36 | QPR2 automatic feature は対象外。 |

<a id="test-focus"></a>

#### 検証観点

- Android 16 QPR2 / targetSdkVersion 35 と 36 の比較。
- themed icons setting enabled / disabled。
- adaptive icon with / without monochrome layer。
- legacy icon、roundIcon、activity-alias、dynamic icon。
- Pixel Launcher / AOSP Launcher3 / OEM launcher screenshot。
- wallpaper palette / light-dark variation。
- app update 後の launcher icon cache invalidation。

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](automatic-themed-app-icons.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
