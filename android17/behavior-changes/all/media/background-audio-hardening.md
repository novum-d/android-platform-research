<a id="background-audio-hardening"></a>

# バックグラウンド音声の制限強化

## 結論と対応

Android17では音声フォーカスと音量操作のpartial制限が旧targetにも残る。一方、r2のnative再生制御はUID内の最高targetが37未満なら通常NONEとなるため、再生・focus・volumeを全targetで同一条件とは扱わない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- background audio開始・focus・volume操作を棚卸しし、利用者操作とlifecycleを結び付ける。
- 音声focusの失敗と無音/no-opを明示的に観測する。

### 主な未確認・制約

- 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。
- 公式all-appsの共通制限に対し、新native control muteはtarget<37をNONEにする。旧OP_PLAY_AUDIO等の別経路が共通制限を完全実装するかは未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- 共通focus/volumeのlifecycle・AppOps制限と、target37以上のstrict条件を分ける。
- 再生はnative UID最高target<37の通常免除、system/privileged・exact-alarm・Bluetooth・overrideをAPI別に確認する。
- 対象アプリtrackはAfPlaybackCommonを使用し、通常patch/internal redirectionではなく、skipOpsForUid対象でない。
- Hardening overrideが通常の場合、highestTargetSdkForUid>=37で新native control制限へ進む。
- FULLならOP_CONTROL_AUDIO、PARTIALならOP_CONTROL_AUDIO_PARTIALが拒否されるとrestricted。
- mixer/fast/direct/offload経路はrestricted trackをvolume0、MMAPはactive track全件がcontrol-restrictedならvolume0。
- ENABLE/THROW強制はFULL、DISABLEはNONEでtarget/permission免除より先に評価。
- system usage/virtual source、MODIFY_AUDIO_ROUTINGまたはMODIFY_PHONE_STATE権限はNONE。
- target<37はNONE、USAGE_ALARM かつ（SCHEDULE_EXACT_ALARM または USE_EXACT_ALARM）はPARTIAL、BLUETOOTH_CONNECTありもPARTIAL。
- 新control制限がNONEでも既存OP_PLAY_AUDIO等の別制限はあり得る。

### OS更新・targetSdkVersion・Compat条件

HardeningEnforcer.blockVolumeMethod()/blockFocusMethod()はAppOpsを評価。target<CINNAMON_BUNはpartial、37以上はfullを基本とする。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- background audio開始・focus・volume操作を棚卸しし、利用者操作とlifecycleを結び付ける。
- 音声focusの失敗と無音/no-opを明示的に観測する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にもaudio control AppOps・partial/fullとmute基盤が存在する。製品の当時のhardening_strict/partial flag状態を未確認のため、全てのバックグラウンド音声操作が従来許可されたとは断定しない。
- 比較先・旧target（36）の期待挙動: Android17/target36ではfocus/volumeのpartial制限が基本。native再生の新control制限はUID最高target<37なら通常NONE。ただし既存OP_PLAY_AUDIO等は別に制限し得る。
- 比較先・新target（37）の期待挙動: Android17/target37ではfocus/volumeはfullが基本、native再生もUID最高target>=37ならfullが基本。権限・alarm用途・Bluetooth・system/privileged・override例外をAPI別に確認する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。
- 公式all-appsの共通制限に対し、新native control muteはtarget<37をNONEにする。旧OP_PLAY_AUDIO等の別経路が共通制限を完全実装するかは未確認。
- nativeのBLUETOOTH_CONNECT→PARTIAL、system usage/privileged permission→NONE等、公式entrypointより細かい例外がある。
- shared UIDではhighest target SDKを用いる。各製品permission/appop/flags、audioserverと実デバイスHALの観測は未実施。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Background audio hardening](https://developer.android.com/about/versions/17/behavior-changes-all#bg-audio)
- 検証対象の説明: background audioは有効lifecycle条件が必要で、playback/volumeはsilent fail、focusはAUDIOFOCUS_REQUEST_FAILEDになる。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `services/core/java/com/android/server/audio/HardeningEnforcer.java` — `blockVolumeMethod / blockFocusMethod`。AppOps拒否状態からAPIごとのno-op/focus failureを決める本体。target<37はpartial基本、alarm・Bluetooth・privileged・override等の例外を個別に評価する。
- `platform/frameworks/base` / `services/core/java/com/android/server/audio/AudioService.java` — `mHardeningEnforcer / playbackHardeningEvent`。公開audio操作からHardeningEnforcerへ渡すservice callerと、native再生制限通知の受口。ログ通知だけを最終muteの証拠にしない。
- `platform/frameworks/base` / `core/java/android/app/AppOpsManager.java` — `OP_CONTROL_AUDIO / OP_CONTROL_AUDIO_PARTIAL / OP_TAKE_AUDIO_FOCUS`。strict/partial controlとfocusの別app-opを定義する。一般permissionの有無と実行時AppOps拒否を区別。
- `platform/frameworks/base` / `core/java/android/app/ActivityManager.java` — `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL`。音声制御能力bitの定義。FGSが存在することだけでWIU由来の能力を持つとは扱わない。
- `platform/frameworks/base` / `services/core/java/com/android/server/am/psc/CapabilityController.java` — `evaluateAudioPolicy / revokeCapabilitiesAboveBfgs`。binding先process stateに応じてforeground audio control capabilityの伝播を制限する。新native muteのtarget判定とは別のlifecycle条件。
- `platform/frameworks/base` / `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java` — `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL剥奪`。procState>BFGSでcapabilityを落とす。r1のhardeningBfgs flag条件撤去を確認し、バックグラウンドの制御条件へ結び付ける。
- `platform/frameworks/av` / `services/audioflinger/Tracks.cpp` — `getHardeningDecision/AfPlaybackCommon/startPlaybackDelivery`。native playbackのhardeningレベルを選びAppOps拒否状態を追跡する本体。
- `platform/frameworks/av` / `services/audioflinger/IAfTrack.h` — `AfPlaybackCommon::isPlaybackRestrictedControl`。AppOpsからnative muteへ渡すbooleanの意味。
- `platform/frameworks/av` / `services/audioflinger/PlaybackTracks.h` — `Track::isPlaybackRestricted`。新hardeningと既存play audio appopの別経路を区別。
- `platform/frameworks/av` / `services/audioflinger/Threads.cpp` — `MixerThread/DirectOutputThread/MmapPlaybackThread: isPlaybackRestricted/isPlaybackRestrictedControl`。Java/frameworkの説明だけだったplayback抑制をnative最終出力まで接続。

### 差分解釈

Android 16側の該当pathを明示diffし、Android 17で追加または更新された条件と比較した。

比較元で確認した挙動: Android16r4にもaudio control AppOps・partial/fullとmute基盤が存在する。製品の当時のhardening_strict/partial flag状態を未確認のため、全てのバックグラウンド音声操作が従来許可されたとは断定しない。

Android 17 r1 → r2で再確認した点: hardeningPartialVolume()/hardeningStrict()による緩和branchが撤去。OomAdjusterImplはprocState>BFGSのFOREGROUND_AUDIO_CONTROL剥奪をhardeningBfgs flagなしで行う。

- AudioFlinger trackのAppOps control拒否からmixer/direct/offload/MMAPでのvolume=0までの最終mute経路を確認した。ただしnativeのtarget<37免除と追加permission例外を公式一般説明から分ける必要がある。
- `getHardeningDecision/AfPlaybackCommon/startPlaybackDelivery`: 比較元は16r4にもcontrol appopsとmute本体はある。getOpControlEnforcementLevelがoverride bool/usage/hardening_strict/partial flagsでNONE/PARTIAL/FULLを選ぶ。 比較先はoverride ENABLE/THROW→FULL、DISABLE→NONE。system usage/privileged permission→NONE、highest target<37→NONE、ALARM+exact permission/BLUETOOTH_CONNECT→PARTIAL、他FULL。OP_CONTROL_AUDIO[_PARTIAL]のsessionでstate更新。 差分種別: changed target/permission/override conditions; existing mute mechanism。native playbackのhardeningレベルを選びAppOps拒否状態を追跡する本体。
- `AfPlaybackCommon::isPlaybackRestrictedControl`: 比較元は16r4にも同じNONE/PARTIAL/FULL別の拒否判定が存在。 比較先はNONEはfalse、PARTIALは!hasOpControlPartial、FULLは!hasOpControlFullを返す。 差分種別: predicate unchanged; caller policy changed in Tracks.cpp。AppOpsからnative muteへ渡すbooleanの意味。
- `Track::isPlaybackRestricted`: 比較元は16r4にもOP_PLAY_AUDIO制限とcontrol制限のORが存在。 比較先は既存OP_PLAY_AUDIO制限または新control制限のOR。 差分種別: composition unchanged; enforcement policy revalidated。新hardeningと既存play audio appopの別経路を区別。
- `MixerThread/DirectOutputThread/MmapPlaybackThread: isPlaybackRestricted/isPlaybackRestrictedControl`: 比較元は16r4にもmixer/fast/direct/offloadのvolume0、MMAPのall-active-track restricted時volume0が存在。 比較先はmixer/fast/direct/offload等のrestricted track volumeを0へ。MMAPはactive track全件control-restrictedならvolume0。THROW overrideはrestricted trackをpoison。 差分種別: existing final mute confirmed / added THROW poison diagnostics。Java/frameworkの説明だけだったplayback抑制をnative最終出力まで接続。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「HardeningEnforcer.blockVolumeMethod()/blockFocusMethod()はAppOpsを評価。target<CINNAMON_BUNはpartial、37以上はfullを基本とする。」であり、分類 `OS_UPDATE_ALL_APPS` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android17では音声フォーカスと音量操作のpartial制限が旧targetにも残る。一方、r2のnative再生制御はUID内の最高targetが37未満なら通常NONEとなるため、再生・focus・volumeを全targetで同一条件とは扱わない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [バックグラウンド音声の制限強化の要約](../../../summaries/all/media/background-audio-hardening-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/frameworks/base`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/base
- チェックアウト先: `frameworks-base`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `008444ab4b0b846a884dcbe6de97d8d5cd4e7451`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/am/psc/CapabilityController.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/am/psc/CapabilityController.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/PlaybackActivityMonitor.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/PlaybackActivityMonitor.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/ActivityManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/ActivityManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- media/java/android/media/AudioManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- media/java/android/media/AudioManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/HardeningEnforcer.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/HardeningEnforcer.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioService.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- media/java/android/media/AudioPlaybackConfiguration.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- media/java/android/media/AudioPlaybackConfiguration.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/am/psc/OomAdjusterImpl.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/am/psc/OomAdjusterImpl.java
```

#### `platform/frameworks/av`

- 公式リモートURL: https://android.googlesource.com/platform/frameworks/av
- チェックアウト先: `tmp/aosp-checkouts/frameworks-av`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `22fd1c5d895e45a49df5582a4b345d8e3b75e46b`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `358ba8a2ab5cfa9316d24bce62fe5f3fd42dc50e`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/frameworks-av diff android-16.0.0_r4 android-17.0.0_r2 -- services/audioflinger/Tracks.cpp
git -C tmp/aosp-checkouts/frameworks-av diff android-16.0.0_r4 android-17.0.0_r2 -- services/audioflinger/IAfTrack.h
git -C tmp/aosp-checkouts/frameworks-av diff android-16.0.0_r4 android-17.0.0_r2 -- services/audioflinger/PlaybackTracks.h
git -C tmp/aosp-checkouts/frameworks-av diff android-16.0.0_r4 android-17.0.0_r2 -- services/audioflinger/Threads.cpp
```

## 所有者の判断

最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`。信頼度: Medium → Medium。
- 今回の差分解釈: hardeningPartialVolume()/hardeningStrict()による緩和branchが撤去。OomAdjusterImplはprocState>BFGSのFOREGROUND_AUDIO_CONTROL剥奪をhardeningBfgs flagなしで行う。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

> 役割メモ:
> このファイルは Background audio hardening のうち、Android 17 上の全アプリに関係する共通制限を中心に扱う。
> targetSdkVersion 37 以上で強まる追加条件は [target/media/background-audio-hardening.md](../../target/media/background-audio-hardening.md) も参照する。

### 結論と対応

Android 17 では、background からの audio playback、audio focus request、volume / ringer mode API に対して audio hardening が強化される。AOSP では、`HardeningEnforcer` が AppOps の audio restriction を見て、volume API を no-op 化し、audio focus request を `AUDIOFOCUS_REQUEST_FAILED` にする経路が確認できた。playback については audioserver から `AudioService` へ `playbackHardeningEvent()` が通知され、`AudioHardening background playback ... muted` として記録される。

全アプリ共通の観点では、targetSdkVersion 37 は必須条件ではない。Android 17 の実装は、pre-CINNAMON_BUN app には partial level の緩和を残しつつ、background audio interaction が AppOps / process capability で制限される構造になっている。targetSdkVersion 37 以上で strict level へ進む追加条件は target 側レポートで扱う。

信頼度は Medium とする。Java framework 側では focus / volume / logging / process capability の証跡を確認できたが、actual playback mute の最終判定は native AudioPolicy / audioserver 側にもまたがるため、この checkout だけでは全条件を完全には閉じられない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

#### 最初に確認する対応候補

- 必須対応: playback、audio focus、volume / ringer mode API の background 利用箇所を棚卸しする。

- 対応候補: Media3 `MediaSessionService` または user-initiated な `mediaPlayback` FGS flow を使う。

- 実装確認: audio focus result code、`AudioHardening` log、`dumpsys audio` を確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Java framework側は確認済みだが、native AudioPolicy / audioserver側にもまたがる再生ミュートの最終条件は、このcheckoutだけでは完全には確認できていない。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- OS_UPDATE_ALL_APPS

公式文書からの初期適用条件判断:
- 公式文書は Android 17 の `Behavior changes: all apps` ページにこの項目を掲載している。
- 詳細ページは、Android 17 上で対象の background audio interaction を行うすべての app は、visible activity を持つか、`SHORT_SERVICE` ではない foreground service を実行している必要があり、これは target API level 37 かどうかに関係なく適用されると説明している。
- targetSdkVersion 37 以上で強まる追加条件は別項目として [target/media/background-audio-hardening.md](../../target/media/background-audio-hardening.md) に整理する。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | Yes / Conditional | all apps 文書に掲載。AOSP では AppOps と process capability に基づく audio hardening path が Android 17 tag に存在する。 |
| targetSdkVersion 37 以上が必要か | 共通制限には不要 | Android 17 の `HardeningEnforcer` は pre-CINNAMON_BUN に partial level の緩和を残す一方、background audio interaction の AppOps 判定自体は targetSdkVersion だけで無効化されない。 |
| 追加の実行時条件があるか | ある | background audio interaction、AppOps の audio restriction、visible / FGS / process capability、privileged caller、alarm exception、feature flag / override に依存する。 |
| Compat Change ID が関係するか | 未確認 | `frameworks-base` では compat ChangeId ではなく audio flags、AppOps、process capability、AudioPolicy hardening override が主要 gate として確認された。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [x] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [ ] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 (`android-17.0.0_r1`)。
- targetSdkVersion: 共通制限は targetSdkVersion 37 を必須条件にしない。ただし targetSdkVersion 37 以上では strict level へ進む追加条件がある。
- 端末・形態: Android audio framework / audioserver が動作する端末。Automotive では volume API hardening が別途 `autoPublicVolumeApiHardening()` と privileged permission に依存する。
- 権限・API・コンポーネント条件: audio playback、`AudioManager.requestAudioFocus()`、`AudioManager.setStreamVolume()`、`adjustStreamVolume()`、`adjustVolume()`、`adjustSuggestedStreamVolume()`、`setRingerMode()`、AppOps `OP_PLAY_AUDIO` / `OP_TAKE_AUDIO_FOCUS` / `OP_CONTROL_AUDIO` / `OP_CONTROL_AUDIO_PARTIAL`。
- アプリ・プロセス状態の条件: app が background audio interaction を行い、AppOps / process state / FGS capability により audio operation が許可されない場合。

Compat framework:
- Change ID: 確認できず
- 変更名: 確認できず
- 既定状態: audio flags / AppOps / native AudioPolicy 側の default に依存
- テスト時に切り替え可能か: `AudioManager.setHardeningOverride()` / `adb shell cmd audio set-enable-hardening` の privileged override path は存在する

分類信頼度:
- Medium

分類根拠:
- `services/core/java/com/android/server/audio/HardeningEnforcer.java`
- `services/core/java/com/android/server/audio/AudioService.java`
- `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
- `services/core/java/com/android/server/am/psc/CapabilityController.java`
- `core/java/android/app/ActivityManager.java`
- `core/java/android/app/AppOpsManager.java`

<a id="変更内容what-changed"></a>

#### 変更内容

AOSP で確認した変更点:
- `HardeningEnforcer` が Android 17 で `mShouldEnableAllHardening` から `mHardeningOverride` に変わり、default / enable / disable / throw の hardening override を扱う。
- Volume API では `OP_CONTROL_AUDIO_PARTIAL` と `OP_CONTROL_AUDIO` を確認し、許可されない場合は `setStreamVolume()` / `adjustStreamVolume()` などを return で no-op 化する。
- Audio focus では `OP_TAKE_AUDIO_FOCUS` と `OP_CONTROL_AUDIO` を確認し、hardening により block される場合は `AudioService.requestAudioFocus()` が `AUDIOFOCUS_REQUEST_FAILED` を返す。
- Playback では audioserver から `AudioService.playbackHardeningEvent()` へ hardening event が通知され、partial / full、reason、usage が `AudioHardening background playback ... muted` としてログ・metrics に記録される。
- ActivityManager の process capability に `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` が使われ、`OomAdjusterImpl` は process state が `PROCESS_STATE_BOUND_FOREGROUND_SERVICE` より低い場合に `hardeningBfgs()` 条件で foreground audio control capability を落とす。

##### 適用条件

<a id="os-アップデート時の挙動os-update-behavior"></a>

###### OS アップデート時の挙動

- Android 17 に OS アップデートしただけで適用されるか: Yes / Conditional。
- targetSdkVersion に依存しない根拠: `HardeningEnforcer` は AppOps の partial / full restriction を先に判定し、pre-CINNAMON_BUN でも partial level までの enforcement は残す。公式詳細ページも共通制限は target API level 37 に依存しないと説明している。
- Android 16 以前での挙動: Android 16 tag にも `HardeningEnforcer` は存在するが、Android 17 では alarm exception、usage/reason logging、hardening override、CINNAMON_BUN 分岐、foreground audio control capability との結合が強化されている。

<a id="targetsdkversion-37-以上での挙動targetsdkversion-37-behavior"></a>

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: 共通制限は targetSdkVersion 37 を必須にしない。
- Android 17 / targetSdkVersion 36 と Android 17 / targetSdkVersion 37 の差分: targetSdkVersion 36 では partial level の緩和が残る。targetSdkVersion 37 以上では strict level の制限へ進みうる。詳細は target 側レポートを参照。
- opt-out / exception: privileged audio permission、hardening override、feature flag、exact alarm / `USAGE_ALARM` exception がある。

<a id="その他の条件other-conditions"></a>

###### その他の条件

- privileged caller: `MODIFY_AUDIO_SETTINGS_PRIVILEGED`、`MODIFY_AUDIO_ROUTING`、`MODIFY_PHONE_STATE`、または app UID 未満の system UID は許可される。
- alarm exception: exact alarm permission または cached exact alarm eligibility があり、focus では `USAGE_ALARM` の場合に partial level まで緩和される。volume では exact alarm eligibility が partial level 緩和に使われる。
- foreground state: `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` は FGS / process state と結びつき、BFGS より下の procstate では `hardeningBfgs()` により落とされる。

#### 顧客影響

影響しやすいアプリ:
- 音楽、podcast、radio、audiobook、video streaming、alarm、timer、reminder、background sound、通話・ナビゲーションなど、background で audio interaction を行うアプリ。

影響しやすい実装:
- background worker / receiver / boot flow から audio focus を取得する。
- visible activity や適切な FGS なしに playback を開始または継続する。
- background から volume / ringer mode を変更する。

想定される症状:
- audio focus request が `AUDIOFOCUS_REQUEST_FAILED` を返す。
- volume / ringer mode API が例外なしで効かない。
- playback が mute / silent suppression され、`AudioHardening` log に記録される。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-spotify--youtube-music--audible-の-background-playback"></a>

##### 例1: Spotify / YouTube Music / Audible のバックグラウンド再生

- 具体サービス例: Spotify、YouTube Music、Audible、radiko。
- 影響を受ける実装パターン: visible activity や適切な foreground service なしに、background worker / receiver から audio focus を取得し再生を開始・継続する実装。
- 発生条件: Android 17 上で background audio interaction が AppOps / process capability により許可されない場合。
- ユーザーに見える症状: 再生が始まらない、途中で無音になる、再生ボタンを押しても音が出ない可能性。
- 技術的に起きていること: audio focus は `AUDIOFOCUS_REQUEST_FAILED`、playback は hardening event により mute、volume API は silent no-op になる。
- 推奨対応シーン: media playback service、notification playback control、boot / receiver 起点の再生。
- 検証観点: visible activity 有無、`mediaPlayback` FGS、Media3 `MediaSessionService`、focus request return value、`AudioHardening` log。
- 根拠: 公式文書、`HardeningEnforcer`、`AudioService.requestAudioFocus()`、`playbackHardeningEvent()`、foreground audio control capability evidence。
- Confidence（信頼度）: Medium。playback mute の最終判定は native AudioPolicy 側にもまたがる。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は再生開始経路と FGS / MediaSession 実装に依存する。

<a id="例2example-2-google-maps--waze--uber-driver-のナビ通知音"></a>

##### 例2: Google Maps / Waze / Uber Driver のナビ・通知音

- 具体サービス例: Google Maps、Waze、Uber Driver、DoorDash Dasher。
- 影響を受ける実装パターン: background または画面非表示状態で音声案内、通知音、volume control、audio focus を扱う実装。
- 発生条件: Android 17 で app が valid lifecycle / FGS / foreground audio control capability を満たさず audio API を呼ぶ場合。
- ユーザーに見える症状: 音声案内や通知音が鳴らない、volume 調整が効かない、focus 取得に失敗する可能性。
- 技術的に起きていること: AppOps と process state により background audio interaction が制限され、例外なしの silent failure として見えることがある。
- 推奨対応シーン: navigation、driver / delivery、timer / reminder、background notification sound。
- 検証観点: foreground service type、process state、screen off / app background、exact alarm 例外との違い。
- 根拠: 公式文書と report の OS_UPDATE_ALL_APPS classification / AppOps / PSC evidence。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。ナビ・配達アプリは user-visible flow で FGS を使うことが多く、実装ごとの確認が必要。

<a id="推奨アクション候補recommended-action-candidates"></a>

#### 推奨アクション候補

- background audio API 呼び出し箇所を棚卸しし、呼び出し時点の visible / FGS / process state をテストする。
- 継続再生は Media3 `MediaSessionService` または user-initiated な `mediaPlayback` foreground service flow に寄せる。
- audio focus request の戻り値を必ず確認し、`AUDIOFOCUS_REQUEST_FAILED` 時に再試行・UI 誘導・silent fallback を設計する。
- volume / ringer mode 変更は background で成功すると仮定しない。
- alarm use case では exact alarm permission と `AudioAttributes.USAGE_ALARM` の利用条件を target 37 側の追加条件と合わせて確認する。

### 対応と検証

<a id="検証計画testing"></a>

#### 検証計画

##### 実行時条件の比較

| Android / targetSdkVersion | Activity / service の状態 | 期待結果 |
| --- | --- | --- |
| Android 17 / 36 | ユーザーに表示されている Activity がある | 音声操作が許可されることを確認する。 |
| Android 17 / 36 | バックグラウンド、FGS なし | 共通制限として、再生のミュート、audio focus の取得失敗、音量 / 着信モードの変更が反映されないことを確認する。 |
| Android 17 / 36 | バックグラウンド、`SHORT_SERVICE` 以外の FGS が実行中 | 全アプリ共通のライフサイクル条件を満たすことを確認する。 |
| Android 17 / 37 | ユーザーに見える操作、またはユーザー操作を起点に開始した、WIU capability を持つ FGS | 音声操作が許可されることを確認する。 |
| Android 17 / 37 | バックグラウンドから開始された、WIU capability を持たない FGS | strict / full level の制限を確認する。 |
| Android 17 / 37 | FGS + exact alarm permission + `USAGE_ALARM` | アラーム用途の例外を確認する。permission または usage の一方を外した失敗ケースも実施する。 |

API ごとの観測項目:
- 音声再生: 実際に音が出るか確認する。制限された場合は、API から例外が発生せず、音声がミュートされることを確認する。
- audio focus: `requestAudioFocus()` の戻り値が `AUDIOFOCUS_REQUEST_FAILED` になることを確認する。
- 音量 / 着信モード: 呼び出し前後の値を比較し、制限された場合は、例外が発生せず値も変更されないことを確認する。
- 診断情報: `adb shell dumpsys audio` と `logcat` で、パッケージ名を含む `AudioHardening` の記録を確認する。`level: partial` は FGS がない状態、`level: full` は FGS があっても WIU capability が不足している状態を識別する手掛かりになる。

<a id="adb-による-hardening-の強制設定"></a>

##### ADBによる音声制限の強制設定

公式の強制テスト用コマンド:

```bash
adb shell cmd audio set-enable-hardening enable
adb shell cmd audio set-enable-hardening disable
adb shell cmd audio set-enable-hardening throw
```

- `enable`: すべてのアプリに hardening の制限を強制し、targetSdkVersion にかかわらず WIU の要件を適用する。強制テスト中は、exact alarm + `USAGE_ALARM` の例外も適用されない。
- `disable`: hardening の制限を無効化し、症状が hardening に起因するかを比較する。
- `throw`: `enable` と同じ条件を強制したうえで、音量 / audio focus では `IllegalStateException`、明示的な書き込みによる音声再生ではエラーコードを返すなど、表面化しにくい失敗を検出しやすい形に変える。

`enable` / `throw` は targetSdkVersion 37 の適用条件とアラーム用途の例外を上書きするため、targetSdkVersion 36 / 37 の正式な比較や、アラーム用途の例外の確認には使用しない。これらは、hardening override を強制していない既定状態の Android 17 端末で別途確認する。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: all apps

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-all

ページ種別:
- all apps

セクションタイトル:
- Background audio hardening

検証対象の原文:
- Android 17 から、audio framework は audio playback、audio focus request、volume change API を含む background audio interaction を制限する。
- app が valid lifecycle ではない状態で対象 audio API を呼ぶと、audio playback と volume change API は例外や failure message なしで silently fail する。
- audio focus API は `AUDIOFOCUS_REQUEST_FAILED` を返す。
- targetSdkVersion 37 以上の app では制限がより厳しく、background で動作する場合は foreground service が WIU capability を持つ必要がある。ただし exact alarm permission があり、`USAGE_ALARM` audio stream を扱う場合は例外である。

<a id="解釈interpretation"></a>

##### 解釈

この変更は単一の targetSdkVersion ゲートではなく、二層の適用条件を持つ。第一層は Android 17 上の all apps に対する background audio hardening で、AppOps / process state / foreground service capability により audio interaction が許可されない場合に制限される。第二層は targetSdkVersion 37 以上の app に対する追加制限で、CINNAMON_BUN 以降の targetSdkVersion が strict level の判定に使われる。

同じ `Background audio hardening` が、公式の `Behavior changes: all apps` と `Behavior changes: Apps targeting Android 17 or higher` の両方に掲載されている。これは独立した二つの変更ではなく、全アプリ共通の制限を土台として、targetSdkVersion 37 以上のアプリに追加条件が重なる構造である。

一般的なアプリに対する概念上の判定は、次のように整理できる。実際の実装には AppOps、privileged caller、feature flag などの追加条件があるため、以下は AOSP の適用条件を完全に表したものではない。

```text
background audio interaction を許可
  = visible activity
    または
    (
      SHORT_SERVICE 以外の foreground service が running
      かつ
      (
        targetSdkVersion < 37
        または foreground service が WIU capability を持つ
        または exact alarm permission + USAGE_ALARM exception
      )
    )
```

このため、Android 17 / targetSdkVersion 36 でも、foreground service を使わずにバックグラウンドから音声を扱う場合は共通制限の対象になる。一方、targetSdkVersion 37 以上では、foreground service が実行中でも、バックグラウンドから開始され、WIU capability を持たない場合は追加制限の対象になりうる。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

確認コマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` の `status --short` は空で、未コミット変更 は確認されなかった。
- `android-16.0.0_r4` tag は存在する。
- `android-17.0.0_r1` tag は存在する。

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `services/core/java/com/android/server/audio/HardeningEnforcer.java`
- `services/core/java/com/android/server/audio/AudioService.java`
- `services/core/java/com/android/server/audio/PlaybackActivityMonitor.java`
- `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
- `services/core/java/com/android/server/am/psc/CapabilityController.java`
- `core/java/android/app/ActivityManager.java`
- `core/java/android/app/AppOpsManager.java`
- `media/java/android/media/AudioManager.java`
- `media/java/android/media/AudioPlaybackConfiguration.java`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 の基準挙動 | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `HardeningEnforcer.blockVolumeMethod()` | AppOps による partial / full 判定と global enable 相当の制御 | `mHardeningOverride`、CINNAMON_BUN target check、exact alarm cache、reason / metrics logging を使って block level を決める | volume API が silent no-op になる直接の Java framework gate |
| `AudioService.setStreamVolumeWithAttribution()` / `adjustStreamVolumeWithAttribution()` | volume path から hardening check | hardening block 時は `return` し、volume 変更を行わない | 公式文書の volume change API silently fail に対応 |
| `HardeningEnforcer.blockFocusMethod()` | pre-VIC などの緩和を持つ focus hardening | `OP_TAKE_AUDIO_FOCUS` / `OP_CONTROL_AUDIO`、usage、alarm exception、CINNAMON_BUN target check、strict flag で block を決める | audio focus request の failure mode を決める gate |
| `AudioService.requestAudioFocus()` | focus hardening block 時に failure | Android 17 でも block 時に `AUDIOFOCUS_REQUEST_FAILED` を返す | developer-visible result code の根拠 |
| `AudioService.playbackHardeningEvent()` | playback hardening event を受ける | Android 17 では reason と usage を受け取り、AudioAtomsLog にも記録する | playback mute は native 側判定を含むが、framework 側で公式挙動のイベントが確認できる |
| `OomAdjusterImpl` / `CapabilityController` | 従来の OOM adjuster path | `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` を FGS / process state と結びつけ、BFGS より下では capability を落とす | background / foreground service state と audio control permission の接続点 |
| `AppOpsManager` | audio appops は存在 | `OP_PLAY_AUDIO` / `OP_TAKE_AUDIO_FOCUS` / `OP_CONTROL_AUDIO` / `OP_CONTROL_AUDIO_PARTIAL` が audio restriction の key として使われる | audio operation ごとの許可判定の基礎 |

必須記入項目:
- 入口 / 呼出元: `AudioManager.setStreamVolume()` / `adjustStreamVolume()` -> `AudioService` -> `HardeningEnforcer.blockVolumeMethod()`、`AudioManager.requestAudioFocus()` -> `AudioService.requestAudioFocus()` -> `HardeningEnforcer.blockFocusMethod()`、playback native path -> `IAudioManagerNative.playbackHardeningEvent()` -> `AudioService`。
- 関連クラス・サービスの責務: `AudioService` は public audio API の service-side enforcement、`HardeningEnforcer` は AppOps / targetSdk / exception 判定、ActivityManager PSC は foreground audio control capability の付与・剥奪を担当する。
- アプリAPI・システムイベントから変更箇所への経路: app が background で audio API を呼ぶ -> AppOps / process capability により operation が disallowed になる -> volume は no-op、focus は failure、playback は native AudioPolicy 側で mute され framework event が記録される。
- 関連しない経路を除外した理由: audio route / Bluetooth / mixer / TV extension / media metadata の差分は background audio hardening の適用条件や developer-visible failure mode を直接説明しないため除外した。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 確認した差分 | 解釈 | Behavior Change との関係 | 信頼度 |
| --- | --- | --- | --- |
| `HardeningEnforcer` が `mShouldEnableAllHardening` から `mHardeningOverride` と feature flags / targetSdk / exceptions に再構成 | changed condition / changed default control | enforcement の段階的適用、override、target 37 追加条件の根拠 | Medium |
| Volume API path が hardening block 時に return | added / changed enforcement | volume change API の silent failure に対応 | High |
| Focus path が hardening block 時に `AUDIOFOCUS_REQUEST_FAILED` | changed condition | audio focus request failure の根拠 | High |
| Playback hardening event が reason / usage 付きで framework に通知 | changed condition / observability improvement | playback mute の framework-visible 証跡 | Medium |
| foreground audio control capability が process state / FGS と結合 | changed condition | visible / FGS lifecycle 条件の実装側根拠 | Medium |

#### 事実 / 観察 / 仮説 / 結論

<a id="事実facts"></a>

##### 事実

- `android-17.0.0_r1` の `HardeningEnforcer.blockVolumeMethod()` は `OP_CONTROL_AUDIO_PARTIAL` と `OP_CONTROL_AUDIO` を確認する。
- `AudioService.setStreamVolumeWithAttribution()` と `adjustStreamVolumeWithAttribution()` は `blockVolumeMethod()` が true の場合に `return` する。
- `AudioService.requestAudioFocus()` は `blockFocusMethod()` が true の場合に `AudioManager.AUDIOFOCUS_REQUEST_FAILED` を返す。
- `AudioService.playbackHardeningEvent()` は audioserver UID からの event のみを受け、partial / full、reason、usage をログ・metrics に記録する。
- `OomAdjusterImpl` は `procState > PROCESS_STATE_BOUND_FOREGROUND_SERVICE` で `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` を落とす path を持つ。

<a id="観察observations"></a>

##### 観察

- Android 16 にも hardening の土台はあるが、Android 17 では targetSdkVersion 37、exact alarm exception、usage/reason logging、foreground audio control capability との結合が強化されている。
- Compat framework ChangeId はこの checkout では主要 gate として確認できない。
- Playback の実際の mute 判定は native AudioPolicy / audioserver 側にもあるため、`frameworks-base` だけでは mute 条件を完全には説明できない。

<a id="仮説hypotheses"></a>

##### 仮説

- all apps 共通制限は AppOps / process capability / audio policy の デフォルト ポリシー により有効化され、targetSdkVersion 37 は strict level の追加条件に使われる。
- Media3 `MediaSessionService` や適切な `mediaPlayback` FGS は foreground audio control capability を得ることで、通常の継続再生を維持できる可能性が高い。

<a id="結論conclusions"></a>

##### 調査上の結論

- この all-apps 項目は `OS_UPDATE_ALL_APPS` と分類する。
- ただし実際の影響は「Android 17 上で background audio interaction を行い、AppOps / lifecycle / FGS capability 条件を満たせない場合」に限定される。
- targetSdkVersion 37 以上での追加 strict 条件は target 側レポートで扱う。

### 調査情報と参照

<a id="基本情報metadata"></a>

#### 基本情報

<a id="調査対象-android-バージョンandroid-versions"></a>

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書behavior-change-source"></a>

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-all

関連文書:
- https://developer.android.com/about/versions/17/changes/bg-audio
- https://developer.android.com/reference/android/media/AudioManager
- https://developer.android.com/media/optimize/audio-focus
- https://developer.android.com/develop/background-work/services/fgs
- https://developer.android.com/reference/android/media/AudioAttributes#USAGE_ALARM

セクション:
- Background audio hardening

ページ種別:
- Behavior changes: all apps

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

<a id="one-page-summary"></a>

#### 関連要約

- [summary](../../../summaries/all/media/background-audio-hardening-summary.md)

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date-1"></a>

##### 調査日

- 2026-08-22

<a id="公式ドキュメント再確認original-documentation-recheck"></a>

##### 公式ドキュメント再確認

- Android 17 の all-apps / target Behavior Change ページを再取得し、このレポートが参照する公式 section の掲載と適用範囲を再確認した。
- 公式ページの最終更新表示: all-apps / target: 2026-08-14 UTC。
- Android 17 compat framework 一覧は 2026-08-22 時点でも HTTP 404 のため、公式 Behavior Change 文書と AOSP annotation / gate を正とした。
- 既存の引用は短い要約として扱い、適用条件は公式ページ種別と AOSP gate の両方で再評価した。

<a id="aosp-証拠ワークスペースaosp-evidence-workspaces"></a>

##### AOSP 証拠ワークスペース


###### `platform/frameworks/base`

- AOSPプロジェクト: `platform/frameworks/base`
- 公式リモートURL: `https://android.googlesource.com/platform/frameworks/base`
- チェックアウト先: `frameworks-base/`
- 作業ツリー: Clean
- 比較元タグ / 解決済みコミット: `android-16.0.0_r4` / `45034f0663f960d9ee5fb0a101a4732b71f6e2f4`
- 比較先タグ / 解決済みコミット: `android-17.0.0_r1` / `94b4c163b7dfe5ce3607f7bb8456f9573f7de57d`
- 比較コマンド: `git -C frameworks-base diff --no-renames --name-only android-16.0.0_r4 android-17.0.0_r1`
- 作業ツリーの変更リスク・制約: なし。明示タグ比較のため working tree の内容は根拠に含めない。


<a id="ソース文脈差分解釈の再確認source-context-reviewed--diff-interpretation"></a>

##### ソース文脈・差分解釈の再確認

- 各 official remote で Android 16 / 17 の最新通常リリースタグが `android-16.0.0_r4` / `android-17.0.0_r1` のままであることを確認した。
- 上表の project-level `--name-only` 比較を再実行し、既存本文の path / symbol 別 source context、gate、追加・削除・条件変更・既定値変更・差分なしの解釈を再確認した。
- タグと解決済み commit が既存調査の比較対象から変わっていないため、本文の evidence record を別タグへ機械的に置換していない。
- 実機 Observed は新規実施していない。既存の「未実施」「未確認」および不足根拠はそのまま維持した。

<a id="事実facts-1"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
- 上表に再検証時の working tree 状態を記録し、official remote、両タグ、解決済み commit を確認した。展開中または dirty の working tree は根拠に使用していない。
- 公式 section と AOSP evidence の比較 pair は一致している。

<a id="観察observations-1"></a>

##### 観察

- 最新タグが変わっていないため、今回の再検証で既存の source diff 解釈を変更する新しい AOSP tag evidence は生じなかった。
- report 内に残る Medium / Low confidence、OEM / Mainline / QPR 条件、未確認の module enforcement は解消したものとして扱わない。

<a id="仮説hypotheses-1"></a>

##### 仮説

- 新しい仮説は追加しない。既存本文で仮説または可能性として記載した事項は、実機・製品 build・未確認 module の evidence が得られるまで事実へ昇格しない。

<a id="結論conclusions-1"></a>

##### 調査上の結論

- 既存本文の主分類、confidence、対応候補を維持する。既存の不足根拠がある場合はその制約も維持する。
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/all/media/background-audio-hardening-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

Android 17 Behavior Change

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="早見マトリクス"></a>

#### 早見表

| シナリオ | 影響 |
| --- | --- |
| Android 16 / targetSdkVersion 36 | baseline。hardening の土台はあるが、Android 17 の CINNAMON_BUN 分岐・alarm exception・capability 連携はない。 |
| Android 17 / targetSdkVersion 36 | 共通制限の対象。partial level の緩和は残るが、AppOps / process capability 次第で focus / volume / playback が制限される。 |
| Android 17 / targetSdkVersion 37 | 共通制限に加え、strict level の追加条件が入る。詳細は target 側要約を参照。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline を確認。 |
| Android 17 | 36 | background 条件次第で playback mute、volume no-op、focus failure。 |
| Android 17 | 37 | 上記に加えて strict level の追加条件を確認。 |

追加ケースとして、ユーザーに表示されている Activity、FGS なし、targetSdkVersion 36 + FGS、targetSdkVersion 37 + ユーザー操作から開始した WIU capability ありの FGS、targetSdkVersion 37 + バックグラウンドから開始した WIU capability なしの FGS、targetSdkVersion 37 + exact alarm / `USAGE_ALARM` を比較する。`AudioHardening` ログの `partial` は FGS がない状態、`full` は FGS があっても WIU capability が不足している状態を識別する手掛かりになる。

`adb shell cmd audio set-enable-hardening enable|disable|throw` は、強制的な再現に利用できる。ただし、`enable` / `throw` はすべてのアプリに WIU の要件を強制し、アラーム用途の例外も無効化する。そのため、targetSdkVersion 36 / 37 とアラーム用途の例外は、hardening override を強制していない既定状態で比較する。

#### 顧客向け説明

Android 17 では、ユーザーが意図しない background audio operation を防ぐため、background audio interaction が制限されます。background で音声再生、audio focus request、volume / ringer mode change を行う場合は、visible activity または適切な foreground service flow から実行してください。

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-all
- Detail documentation: https://developer.android.com/about/versions/17/changes/bg-audio
- AOSP ファイル:
  - `services/core/java/com/android/server/audio/HardeningEnforcer.java`
  - `services/core/java/com/android/server/audio/AudioService.java`
  - `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
  - `services/core/java/com/android/server/am/psc/CapabilityController.java`
  - `core/java/android/app/AppOpsManager.java`
- 差分解釈: Android 17 では audio hardening の条件が AppOps、targetSdkVersion、alarm exception、foreground audio control capability、AudioPolicy override と結合されている。
- ゲート結論: all-apps 共通制限は Android 17 OS 条件。targetSdkVersion 37 は追加 strict 条件。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](background-audio-hardening.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
