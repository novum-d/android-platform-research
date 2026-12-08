

# バックグラウンド音声の制限強化

## 結論と対応

Android 17のバックグラウンド音声制御は、再生・フォーカス・音量でtargetSdkVersion、usage、権限、プロセス能力の判定が異なる。FGSの起動だけでは十分でないAPI・状態があるため、target37化の影響と例外をAPI別に確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- バックグラウンドから開始するmedia FGSにWIU能力があるか確認する。
- target36/37、開始経路、alarm/通常再生、focus/volumeを分けて検証する。

### 主な未確認・制約

- 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。
- 公式all-appsの共通制限に対し、新native control muteはtarget<37をNONEにする。旧OP_PLAY_AUDIO等の別経路が共通制限を完全実装するかは未確認。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- targetSdkVersion 37以上、バックグラウンドでの音声操作。
- API別AppOps、WIU能力、audio usage、privileged/alarm等の例外を区別。
- native再生はgetHighestTargetSdkForUid(uid)で評価し、Java各APIのcalling package targetと区別する。
- 対象アプリtrackはAfPlaybackCommonを使用し、通常patch/internal redirectionではなく、skipOpsForUid対象でない。
- Hardening overrideが通常の場合、highestTargetSdkForUid>=37で新native control制限へ進む。
- FULLならOP_CONTROL_AUDIO、PARTIALならOP_CONTROL_AUDIO_PARTIALが拒否されるとrestricted。
- mixer/fast/direct/offload経路はrestricted trackをvolume0、MMAPはactive track全件がcontrol-restrictedならvolume0。
- ENABLE/THROW強制はFULL、DISABLEはNONEでtarget/permission免除より先に評価。
- system usage/virtual source、MODIFY_AUDIO_ROUTINGまたはMODIFY_PHONE_STATE権限はNONE。
- target<37はNONE、USAGE_ALARM かつ（SCHEDULE_EXACT_ALARM または USE_EXACT_ALARM）はPARTIAL、BLUETOOTH_CONNECTありもPARTIAL。
- 新control制限がNONEでも既存OP_PLAY_AUDIO等の別制限はあり得る。

### OS更新・targetSdkVersion・Compat条件

HardeningEnforcer: isPreCinnamonBun、OP_CONTROL_AUDIO/PARTIAL/TAKE_AUDIO_FOCUS、privileged/alarm条件。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- バックグラウンドから開始するmedia FGSにWIU能力があるか確認する。
- target36/37、開始経路、alarm/通常再生、focus/volumeを分けて検証する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4にもcontrol AppOpsとmute経路はあるが、17のUID最高target37判定・permission/override条件とは異なる。端末の旧flag構成が不明なため一律に旧再生許可を期待しない。
- 比較先・旧target（36）の期待挙動: Android17/target36のnative再生controlは通常NONE、Java focus/volumeはpartialを基本とする。FGS/AppOps等の既存条件は残る。
- 比較先・新target（37）の期待挙動: Android17/target37ではFGSがあるだけでfull許可とは限らない。WIU能力由来AppOps、alarm+exact権限、Bluetooth/privileged、override等をAPI別に評価する。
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

- 原文の参照先: [Background audio hardening](https://developer.android.com/about/versions/17/behavior-changes-17#bg-audio)
- 検証対象の説明: target37以上のbackground audioはFGSが必要で、WIU capabilityかexact alarm+USAGE_ALARMの条件を満たす必要がある。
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

比較元で確認した挙動: Android16r4にもcontrol AppOpsとmute経路はあるが、17のUID最高target37判定・permission/override条件とは異なる。端末の旧flag構成が不明なため一律に旧再生許可を期待しない。

Android 17 r1 → r2で再確認した点: hardeningStrict緩和branchとvolume partial flag緩和が撤去。FOREGROUND_AUDIO_CONTROLのbackground剥奪もflag依存を削除。 r2 native Tracks.cppのgetHardeningDecisionはUID最高target<37を通常NONEにし、target37以上でもUSAGE_ALARM+exact-alarm権限またはBLUETOOTH_CONNECTはPARTIALとする。

- AudioFlinger trackのAppOps control拒否からmixer/direct/offload/MMAPでのvolume=0までの最終mute経路を確認した。ただしnativeのtarget<37免除と追加permission例外を公式一般説明から分ける必要がある。
- `getHardeningDecision/AfPlaybackCommon/startPlaybackDelivery`: 比較元は16r4にもcontrol appopsとmute本体はある。getOpControlEnforcementLevelがoverride bool/usage/hardening_strict/partial flagsでNONE/PARTIAL/FULLを選ぶ。 比較先はoverride ENABLE/THROW→FULL、DISABLE→NONE。system usage/privileged permission→NONE、highest target<37→NONE、ALARM+exact permission/BLUETOOTH_CONNECT→PARTIAL、他FULL。OP_CONTROL_AUDIO[_PARTIAL]のsessionでstate更新。 差分種別: changed target/permission/override conditions; existing mute mechanism。native playbackのhardeningレベルを選びAppOps拒否状態を追跡する本体。
- `AfPlaybackCommon::isPlaybackRestrictedControl`: 比較元は16r4にも同じNONE/PARTIAL/FULL別の拒否判定が存在。 比較先はNONEはfalse、PARTIALは!hasOpControlPartial、FULLは!hasOpControlFullを返す。 差分種別: predicate unchanged; caller policy changed in Tracks.cpp。AppOpsからnative muteへ渡すbooleanの意味。
- `Track::isPlaybackRestricted`: 比較元は16r4にもOP_PLAY_AUDIO制限とcontrol制限のORが存在。 比較先は既存OP_PLAY_AUDIO制限または新control制限のOR。 差分種別: composition unchanged; enforcement policy revalidated。新hardeningと既存play audio appopの別経路を区別。
- `MixerThread/DirectOutputThread/MmapPlaybackThread: isPlaybackRestricted/isPlaybackRestrictedControl`: 比較元は16r4にもmixer/fast/direct/offloadのvolume0、MMAPのall-active-track restricted時volume0が存在。 比較先はmixer/fast/direct/offload等のrestricted track volumeを0へ。MMAPはactive track全件control-restrictedならvolume0。THROW overrideはrestricted trackをpoison。 差分種別: existing final mute confirmed / added THROW poison diagnostics。Java/frameworkの説明だけだったplayback抑制をnative最終出力まで接続。

| API | target 36の期待条件 | target 37の期待条件 |
| --- | --- | --- |
| 再生 native | UID最高target<37なら通常NONE | FULLが基本、alarm+exact/BTはPARTIAL、特権/system使用等はNONE |
| 音量 Java | PARTIAL | FULLが基本、exact-alarm権限等はPARTIAL |
| focus Java | PARTIAL、target<35かつ!hardeningPartialはNONE | FULLが基本、alarm+exact/BT等はPARTIAL |

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「HardeningEnforcer: isPreCinnamonBun、OP_CONTROL_AUDIO/PARTIAL/TAKE_AUDIO_FOCUS、privileged/alarm条件。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 17のバックグラウンド音声制御は、再生・フォーカス・音量でtargetSdkVersion、usage、権限、プロセス能力の判定が異なる。FGSの起動だけでは十分でないAPI・状態があるため、target37化の影響と例外をAPI別に確認する。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [バックグラウンド音声の制限強化の要約](../../../summaries/target/media/background-audio-hardening-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- media/java/android/media/IAudioService.aidl
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- media/java/android/media/IAudioService.aidl
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/ActivityManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/ActivityManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- media/java/android/media/AudioManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- media/java/android/media/AudioManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/HardeningEnforcer.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/HardeningEnforcer.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioService.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioService.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioManagerShellCommand.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/audio/AudioManagerShellCommand.java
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
- 分類: `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`。信頼度: Medium → Medium。
- 今回の差分解釈: hardeningStrict緩和branchとvolume partial flag緩和が撤去。FOREGROUND_AUDIO_CONTROLのbackground剥奪もflag依存を削除。 r2 native Tracks.cppのgetHardeningDecisionはUID最高target<37を通常NONEにし、target37以上でもUSAGE_ALARM+exact-alarm権限またはBLUETOOTH_CONNECTはPARTIALとする。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

> 役割メモ:
> このファイルは、バックグラウンド音声の制限強化のうち、targetSdkVersion 37 以上で強まる追加条件を中心に扱う。
> Android 17 上の全アプリに関係する共通制限は [all/media/background-audio-hardening.md](../../all/media/background-audio-hardening.md) を参照する。

### 結論と対応

Android 17 では、background からの audio playback、audio focus request、volume change APIs などに制限が入り、targetSdkVersion 37 以上ではより厳格になる。AOSP では、`HardeningEnforcer` が `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を緩和条件として扱い、CINNAMON_BUN 以上では strict level の制限へ進むことを確認した。

具体的には、audio focus は `OP_TAKE_AUDIO_FOCUS` と `OP_CONTROL_AUDIO`、volume は `OP_CONTROL_AUDIO_PARTIAL` と `OP_CONTROL_AUDIO` の AppOps 結果を見て partial / full の block state を作る。targetSdkVersion が 37 未満の場合は partial level まで緩和されるが、37 以上では strict flag や exception によっては full level の block になる。

信頼度は Medium とする。Java framework 側では targetSdkVersion ゲート、alarm exception、focus / volume の failure mode を確認できたが、playback mute の最終判定は native AudioPolicy / audioserver 側にもまたがる。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

#### 最初に確認する対応候補

- 必須対応: targetSdkVersion 37 へ上げる前に background audio API 呼び出し箇所を棚卸しする。

- 対応候補: Media3 `MediaSessionService` または user-initiated な `mediaPlayback` FGS flow を使う。

- alarm 対応: exact alarm permission と `AudioAttributes.USAGE_ALARM` を明確にする。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- Java framework側のtargetSdkVersionゲート、アラーム例外、focus / volumeの失敗条件は確認済みだが、再生ミュートの最終判定はnative AudioPolicy / audioserver側にもまたがる。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの初期適用条件判断:
- 公式文書は、Android 17 以降、audio playback、audio focus requests、volume change APIs などの background audio interactions に制限を適用すると説明している。
- 一部の audio restrictions は all apps に適用される一方、targetSdkVersion 37 以上のアプリではより厳格になる。
- targetSdkVersion 37 以上のアプリが background で audio と interaction する場合、foreground service が running である必要があり、さらに foreground service が while-in-use (WIU) capabilities を持つか、exact alarm permission を持ち `USAGE_ALARM` audio streams と interaction している必要がある。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 共通制限は Yes / 追加制限は No | all-apps 共通制限は別ファイル。ここで扱う strict 条件は targetSdkVersion 37 以上で強まる。 |
| targetSdkVersion 37 以上が必要か | Yes | `HardeningEnforcer` が `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を緩和条件として扱い、CINNAMON_BUN 以上では strict level へ進む。 |
| 追加の実行時条件があるか | ある | background audio interaction、AppOps denial、FGS / foreground audio control capability、alarm exception、usage が関係する。 |
| Compat Change ID が関係するか | 確認できず | `frameworks-base` では compat ChangeId ではなく feature flags / AppOps / AudioPolicy hardening override が主要 gate。 |

#### 適用条件分類

適用される条件:
- [ ] Android 17 上の全アプリ（targetSdkVersion に依存しない）
- [ ] Android 17 以上で targetSdkVersion >= 37
- [x] targetSdkVersion >= 37, with additional runtime conditions
- [ ] Mainline / Google Play system update dependent
- [ ] API addition only, not a behavior change
- [ ] 未確認 / 追加根拠が必要

必要な実行時条件:
- Androidバージョン: Android 17 (`android-17.0.0_r1`)。
- targetSdkVersion: 37 以上。AOSP 上は `Build.VERSION_CODES.CINNAMON_BUN` 以上。
- 端末・形態: Android audio framework / audioserver が動作する端末。
- 権限・API・コンポーネント条件: audio playback、audio focus request、volume change APIs、foreground service、WIU / foreground audio control capability、exact alarm permission、`AudioAttributes.USAGE_ALARM`。
- アプリ・プロセス状態の条件: アプリが background にいて、audio AppOps / process capability により operation が許可されない状態。

Compat framework:
- Change ID: 確認できず
- 変更名: 確認できず
- 既定状態: audio flags / AppOps / AudioPolicy hardening override に依存
- テスト時の切り替え可否: privileged `AudioManager.setHardeningOverride()` / `adb shell cmd audio set-enable-hardening` path が存在

分類信頼度:
- Medium

分類根拠:
- `services/core/java/com/android/server/audio/HardeningEnforcer.java`
- `services/core/java/com/android/server/audio/AudioService.java`
- `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
- `services/core/java/com/android/server/am/psc/CapabilityController.java`
- `core/java/android/app/ActivityManager.java`

#### 変更内容

AOSP で確認した変更点:
- `HardeningEnforcer.blockFocusMethod()` は `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を確認し、pre-CINNAMON_BUN では `DENIED_IF_PARTIAL` と `TARGET_SDK` exemption に緩和する。
- CINNAMON_BUN 以上では、`hardeningStrict()` が無効でない限り `DENIED_IF_FULL` に進み、`OP_TAKE_AUDIO_FOCUS` または `OP_CONTROL_AUDIO` の denial に応じて focus request が block される。
- `HardeningEnforcer.blockVolumeMethod()` も `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を確認し、pre-CINNAMON_BUN では partial level に緩和する。CINNAMON_BUN 以上では `DENIED_IF_FULL` に進む。
- focus の `USAGE_ALARM` では exact alarm permission または cached exact alarm eligibility がある場合に partial level に緩和される。
- volume でも exact alarm permission / eligibility が partial level 緩和に使われる。
- ActivityManager 側では `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` が FGS / process state と結びつき、BFGS より低い procstate では capability が剥がされる。

##### 適用条件

###### OS アップデート時の挙動

- Android 17 にアップデートしただけで適用されるか: 共通制限は Yes / この target 37 追加制限は No。
- targetSdkVersion に依存しない根拠: all-apps 共通制限は別ファイル参照。
- Android 16 以前での挙動: Android 16 にも hardening の土台はあるが、Android 17 では CINNAMON_BUN target 分岐、alarm exception、foreground audio control capability 連携、reason / usage logging が強化される。

###### targetSdkVersion 37 以上での挙動

- targetSdkVersion 37 以上で適用されるか: Yes / Conditional。
- Android 17 / targetSdkVersion 36 と Android 17 / targetSdkVersion 37 の差分: targetSdkVersion 36 は partial level まで緩和される。targetSdkVersion 37 以上は strict level の制限に進みうる。
- opt-out / temporary override: privileged hardening override、feature flag、privileged audio permissions、exact alarm + `USAGE_ALARM` exception がある。一般アプリ向けの compat ChangeId opt-out は確認できない。

###### その他の条件

- AppOps: `OP_TAKE_AUDIO_FOCUS`、`OP_CONTROL_AUDIO`、`OP_CONTROL_AUDIO_PARTIAL`、playback 側では `OP_PLAY_AUDIO` が関係する。
- Permission: exact alarm permission、`MODIFY_AUDIO_SETTINGS_PRIVILEGED`、`MODIFY_AUDIO_ROUTING`、`MODIFY_PHONE_STATE`、`BLUETOOTH_CONNECT`。
- Audio usage: focus では `AudioAttributes.USAGE_ALARM` が exact alarm exception の条件になる。
- Process state / FGS: foreground audio control capability は FGS / process state に依存し、background state では剥がされる。

#### 顧客影響

影響しやすいアプリ:
- background で audio playback、audio focus request、volume change APIs を使うアプリ。

影響しやすい条件:
- targetSdkVersion 37 以上。
- background state で audio interaction を行う。
- FGS / foreground audio control capability を持たない。
- alarm use case なのに exact alarm permission または `USAGE_ALARM` を満たさない。

想定される症状:
- audio focus request が失敗する。
- volume / ringer mode API が効かない。
- playback が mute される。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-spotify--pocket-casts--audible-の-targetsdkversion-37-更新"></a>

##### 例1: Spotify / Pocket Casts / Audible の targetSdkVersion 37 更新

- 具体サービス例: Spotify、Pocket Casts、Audible、YouTube Music。
- 影響を受ける実装パターン: targetSdkVersion 37 へ更新後、background state で audio focus / playback / volume API を使うが、foreground audio control capability を満たさない実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上、background audio interaction、`mediaPlayback` FGS や MediaSessionService などの条件が不足する場合。
- ユーザーに見える症状: targetSdkVersion 更新後だけ、バックグラウンド再生開始や再開が失敗する、無音になる、focus を取れない可能性。
- 技術的に起きていること: pre-CINNAMON_BUN 向けの partial 緩和から外れ、strict level の hardening 判定に進む。
- 推奨対応シーン: targetSdkVersion 37 への移行前の media playback regression test。
- 検証観点: targetSdkVersion 36 / 37 比較、FGS 開始タイミング、audio focus return value、hardening override を使った再現。
- 根拠: `HardeningEnforcer.blockFocusMethod()` / `blockVolumeMethod()` の `targetSdk < CINNAMON_BUN` 分岐、公式 target-side statement。
- Confidence（信頼度）: High for Java focus / volume path、Medium for playback mute。
- 注意: 上記サービスで発生確認した事実ではない。適切な media FGS / MediaSession を使う実装では影響しない可能性が高い。

<a id="例2example-2-google-clock--todoist--医療リマインダーの-alarm-音"></a>

##### 例2: Google Clock / Todoist / 医療リマインダーのアラーム音

- 具体サービス例: Google Clock、Todoist、Medisafe のような medication reminder、カレンダー / reminder アプリ。
- 影響を受ける実装パターン: alarm / reminder 用の音を background から鳴らすが、exact alarm permission または `AudioAttributes.USAGE_ALARM` を満たさない実装。
- 発生条件: Android 17 / targetSdkVersion 37 以上で background audio interaction が strict 判定になり、alarm exception に入らない場合。
- ユーザーに見える症状: reminder 音が鳴らない、volume 変更が効かない、通知だけ表示され音が出ない可能性。
- 技術的に起きていること: focus path では exact alarm eligibility と `USAGE_ALARM` が partial 緩和条件になり、不足すると full block に進みうる。
- 推奨対応シーン: alarm、timer、medication reminder、calendar reminder の target 37 対応。
- 検証観点: exact alarm permission、`USAGE_ALARM`、notification channel sound、FGS / visible state、targetSdkVersion 36 / 37 比較。
- 根拠: `HardeningEnforcer.blockFocusMethod()` の alarm exception、official bg-audio guidance。
- Confidence（信頼度）: High for focus exception evidence。
- 注意: 上記サービスで発生確認した事実ではない。Google Clock など platform / privileged 実装は一般アプリと条件が異なる可能性がある。

#### 推奨アクション候補

- targetSdkVersion 37 へ上げる前に、background audio interaction をすべて棚卸しする。
- background 再生は user-initiated flow から `mediaPlayback` FGS / Media3 `MediaSessionService` を開始する。
- FGS 開始時点が user visible / user initiated か確認する。
- alarm use case は exact alarm permission と `AudioAttributes.USAGE_ALARM` を合わせて確認する。
- audio focus request の戻り値を必ず処理する。

### 対応と検証

#### 検証計画

- 同一コードを targetSdkVersion 36 / 37 でビルドし、ユーザーに表示されている Activity、FGS なし、ユーザー操作から開始した FGS、バックグラウンドから開始した FGS の各条件を比較する。
- targetSdkVersion 37 でバックグラウンドから FGS を開始した場合は、FGS が実行中でも、WIU capability の不足により full level の制限へ進むことを確認する。
- アラーム用途では、FGS + exact alarm permission + `USAGE_ALARM` を成功ケースとし、permission なし / usage 不一致を失敗ケースとする。
- 実際に音が出るか、audio focus が `AUDIOFOCUS_REQUEST_FAILED` になるか、音量 / 着信モードの値が呼び出し前後で変わるかを確認し、`AudioHardening` ログの `partial` / `full` とともに記録する。
- `adb shell cmd audio set-enable-hardening enable|disable|throw` は、強制的な再現と原因の切り分けに使う。ただし、`enable` / `throw` は targetSdkVersion にかかわらず WIU の要件を強制し、アラーム用途の例外も無効化する。targetSdkVersion 36 / 37 の適用条件と例外を正式に比較する場合は、hardening override を強制していない既定状態で実施する。

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

Page title:
- Behavior changes: Apps targeting Android 17 or higher

Page URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

ページ種別:
- apps targeting Android 17

Section title:
- Background audio hardening

検証対象の原文:
- Android 17 では audio framework が background audio interactions を制限する。
- 一部の audio restrictions は all apps に適用される。
- Android 17 / API level 37 を対象とするアプリでは制限がより厳しくなる。
- targetSdkVersion 37 以上のアプリが background audio interaction を行うには running foreground service が必要であり、さらに WIU capabilities、または exact alarm permission と `USAGE_ALARM` audio streams の操作が必要になる。

##### 解釈

targetSdkVersion 37 追加条件は、全アプリ共通制限の上に重なる strict level の制限である。顧客向けには、Android 17 OS アップデートで発生しうる共通制限と、targetSdkVersion 37 へ更新した時に発生しうる追加制限を分けて説明する必要がある。

公式文書でも、同じ `Background audio hardening` が全アプリ向けページと targetSdkVersion 37 向けページの両方に掲載されている。全アプリ向けの共通条件は、ユーザーに表示されている Activity があること、または `SHORT_SERVICE` 以外の FGS が実行中であることである。targetSdkVersion 37 向けの追加条件では、バックグラウンドの FGS に WIU capability があること、または exact alarm permission と `USAGE_ALARM` の例外を満たすことが求められる。

#### AOSP 調査

<a id="checkout-状態"></a>

##### チェックアウト状態

根拠を採用する前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: 調査時点で clean。
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

##### 関連ファイル

- `services/core/java/com/android/server/audio/HardeningEnforcer.java`
- `services/core/java/com/android/server/audio/AudioService.java`
- `services/core/java/com/android/server/audio/AudioManagerShellCommand.java`
- `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
- `services/core/java/com/android/server/am/psc/CapabilityController.java`
- `core/java/android/app/ActivityManager.java`
- `core/java/android/app/AppOpsManager.java`
- `media/java/android/media/AudioManager.java`
- `media/java/android/media/IAudioService.aidl`

##### 確認したソース文脈

| ファイル / シンボル | Android 16 基準挙動 | Android 17 挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `HardeningEnforcer.blockFocusMethod()` | pre-VIC などの targetSdk 緩和と global hardening enable に近い制御 | `isPreCinnamonBun`、`hardeningPartial()`、`hardeningStrict()`、alarm exception、BT permission、privileged caller を見て partial / full enforcement を決める | targetSdkVersion 37 追加制限の中心 gate |
| `HardeningEnforcer.blockVolumeMethod()` | partial / full AppOps と global enable に近い制御 | `isPreCinnamonBun` と `hardeningPartialVolume()`、exact alarm eligibility を見て block level を決める | target 37 で volume API がより厳しくなる根拠 |
| `AudioService.requestAudioFocus()` | hardening block 時に focus request failed | Android 17 でも block 時に `AUDIOFOCUS_REQUEST_FAILED` を返す | developer-visible failure mode |
| `AudioManager.setHardeningOverride()` / `IAudioService.setHardeningOverride()` | `setEnableHardening(boolean)` 相当 | default / enable / disable / throw の override mode | テスト・debug 用 override の根拠 |
| `OomAdjusterImpl` / `CapabilityController` | 従来 OOM adjuster path | foreground audio control capability を FGS / procstate と結びつける | WIU / foreground service 条件の framework 側接続点 |

必須記入項目:
- 入口 / 呼出元: `AudioManager.requestAudioFocus()` -> `AudioService.requestAudioFocus()` -> `HardeningEnforcer.blockFocusMethod()`、`AudioManager.setStreamVolume()` / `adjustStreamVolume()` -> `AudioService` -> `HardeningEnforcer.blockVolumeMethod()`。
- 関連クラス・サービスの責務: `HardeningEnforcer` は targetSdk / AppOps / exception 判定、`AudioService` は API failure mode、ActivityManager PSC は foreground audio control capability を担当する。
- アプリAPI・システムイベントから変更箇所への経路: targetSdkVersion 37 app が background で audio API を呼ぶ -> AppOps / process capability が denial を返す -> `HardeningEnforcer` が CINNAMON_BUN 以上として strict level を適用 -> focus は failed、volume は no-op、playback は native 側で mute。
- 除外した無関係なコードパス: audio route、Bluetooth device switching、volume group persistence、TV extension などは targetSdkVersion 37 gate の説明に直接関係しないため除外した。

##### 差分解釈

| 確認した差分 | 解釈 | 挙動変更との関係 | 信頼度 |
| --- | --- | --- | --- |
| `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` の緩和分岐 | changed condition / targetSdk gate | targetSdkVersion 37 以上で strict level に進む根拠 | High |
| `hardeningStrict()` / `hardeningPartial()` / `hardeningPartialVolume()` による段階制御 | changed default / feature gated enforcement | rollout / flag state によって enforcement level が変わる | Medium |
| exact alarm + `USAGE_ALARM` exception | added exception | alarm use case の緩和根拠 | High for Java focus path |
| `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` | added / changed condition | foreground service / WIU 相当条件との接続 | Medium |
| `AudioManager.setHardeningOverride()` | debug / privileged override | testability / temporary override の根拠 | High |

#### 事実 / 観察 / 仮説 / 結論

##### 事実

- `HardeningEnforcer.blockFocusMethod()` は `isPreCinnamonBun = targetSdk < Build.VERSION_CODES.CINNAMON_BUN` を計算する。
- pre-CINNAMON_BUN では focus / volume とも partial level の enforcement に緩和される。
- CINNAMON_BUN 以上では strict flag が無効でない限り full level の enforcement に進む。
- focus では `USAGE_ALARM` かつ exact alarm eligibility がある場合、partial level に緩和される。
- privileged permission や system UID は hardening を bypass できる。

##### 観察

- AOSP では Compat ChangeId ではなく、feature flags / AppOps / AudioPolicy hardening override による gate が中心である。
- targetSdkVersion 37 追加条件は all-apps 共通制限の置き換えではなく、同じ hardening framework 内の strict level として実装されている。
- playback mute の最終判断は framework Java だけでは完結しない。

##### 仮説

- 公式文書の WIU capability は、framework 実装上 `PROCESS_CAPABILITY_FOREGROUND_AUDIO_CONTROL` と AppOps foreground capability の組み合わせとして表現されている可能性が高い。

##### 結論

- この target item は `TARGET_SDK_37_CONDITIONAL` と分類する。
- Android 17 / targetSdkVersion 37 以上で background audio interaction を行い、foreground audio control capability または alarm exception を満たせない場合に影響する。

### 調査情報と参照

#### 基本情報

##### 調査対象 Android バージョン

比較元:
- android-16.0.0_r4

比較先:
- android-17.0.0_r1

以前の targetSdkVersion:
- 36

対象 targetSdkVersion:
- 37

<a id="behavior-change-文書"></a>

##### 挙動変更の公式文書

文書:
- https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/about/versions/17/behavior-changes-all
- https://developer.android.com/about/versions/17/changes/bg-audio
- https://developer.android.com/develop/background-work/services/alarms#exact
- https://developer.android.com/reference/android/media/AudioAttributes#USAGE_ALARM

セクション:
- Background audio hardening

ページ種別:
- Apps targeting Android 17 or higher

##### 調査日

2026-06-18

##### 信頼度

- Medium

<a id="one-page-summary"></a>

#### 関連要約

- [summary](../../../summaries/target/media/background-audio-hardening-summary.md)

### 所有者の判断

<a id="human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

#### 再検証記録（2026-08-22）

<a id="調査日investigation-date"></a>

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

<a id="事実facts"></a>

##### 事実

- `android-16.0.0_r4` と `android-17.0.0_r1` は 2026-08-22 時点の最新通常リリースタグである。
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
- 全件再検証の横断記録は [`android17/analysis/REVALIDATION_2026-08-22.md`](../../../analysis/REVALIDATION_2026-08-22.md) を参照する。

<a id="human-decision-1"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/media/background-audio-hardening-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | all-apps 共通制限の対象。pre-CINNAMON_BUN として partial level まで緩和される。 |
| Android 17 / targetSdkVersion 37 | strict level の追加制限に進みうる。 |
| Android 17 / targetSdkVersion 37 + exact alarm + `USAGE_ALARM` | focus path では partial level に緩和される。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | baseline。 |
| Android 17 | 36 | partial level の共通制限を確認。 |
| Android 17 | 37 | strict level の追加制限、focus failure、volume no-op、playback mute を確認。 |

targetSdkVersion 37 では、ユーザー操作から開始した WIU capability ありの FGS と、バックグラウンドから開始した WIU capability なしの FGS を分けて確認する。アラーム用途では、FGS + exact alarm permission + `USAGE_ALARM` を成功ケースとし、permission または usage を外した失敗ケースも確認する。`set-enable-hardening enable|throw` は targetSdkVersion の適用条件とアラーム用途の例外を上書きするため、正式な比較は hardening override を強制していない既定状態で実施する。

#### 顧客向け説明

Android 17 で targetSdkVersion 37 以上にすると、background audio interaction の条件がより厳しくなります。background で音声再生や audio focus request、volume change を行う場合は、適切な foreground service / foreground audio control capability を満たす設計にしてください。alarm use case は exact alarm permission と `USAGE_ALARM` の組み合わせを確認してください。

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- AOSP ファイル:
  - `services/core/java/com/android/server/audio/HardeningEnforcer.java`
  - `services/core/java/com/android/server/audio/AudioService.java`
  - `services/core/java/com/android/server/am/psc/OomAdjusterImpl.java`
  - `services/core/java/com/android/server/am/psc/CapabilityController.java`
  - `core/java/android/app/ActivityManager.java`
- 差分解釈: `targetSdk < Build.VERSION_CODES.CINNAMON_BUN` の緩和分岐があり、targetSdkVersion 37 以上では strict level へ進みうる。
- 適用ゲートの結論: Android 17 + targetSdkVersion 37 以上 + background audio runtime condition。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](background-audio-hardening.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
