# バックグラウンド音声の制限強化：要約

## 結論

Android17では音声フォーカスと音量操作のpartial制限が旧targetにも残る。一方、r2のnative再生制御はUID内の最高targetが37未満なら通常NONEとなるため、再生・focus・volumeを全targetで同一条件とは扱わない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- background audio開始・focus・volume操作を棚卸しし、利用者操作とlifecycleを結び付ける。
- 音声focusの失敗と無音/no-opを明示的に観測する。

## 対象条件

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

HardeningEnforcer.blockVolumeMethod()/blockFocusMethod()はAppOpsを評価。target<CINNAMON_BUNはpartial、37以上はfullを基本とする。

## 検証と未確認

- 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。
- 公式all-appsの共通制限に対し、新native control muteはtarget<37をNONEにする。旧OP_PLAY_AUDIO等の別経路が共通制限を完全実装するかは未確認。
- nativeのBLUETOOTH_CONNECT→PARTIAL、system usage/privileged permission→NONE等、公式entrypointより細かい例外がある。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/media/background-audio-hardening.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Background audio hardening](https://developer.android.com/about/versions/17/behavior-changes-all#bg-audio)
- 主レポート: [バックグラウンド音声の制限強化](../../../behavior-changes/all/media/background-audio-hardening.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。hardeningPartialVolume()/hardeningStrict()による緩和branchが撤去。OomAdjusterImplはprocState>BFGSのFOREGROUND_AUDIO_CONTROL剥奪をhardeningBfgs flagなしで行う。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
