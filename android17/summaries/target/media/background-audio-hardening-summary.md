# バックグラウンド音声の制限強化：要約

## 結論

Android 17のバックグラウンド音声制御は、再生・フォーカス・音量でtargetSdkVersion、usage、権限、プロセス能力の判定が異なる。FGSの起動だけでは十分でないAPI・状態があるため、target37化の影響と例外をAPI別に確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- バックグラウンドから開始するmedia FGSにWIU能力があるか確認する。
- target36/37、開始経路、alarm/通常再生、focus/volumeを分けて検証する。

## 対象条件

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

HardeningEnforcer: isPreCinnamonBun、OP_CONTROL_AUDIO/PARTIAL/TAKE_AUDIO_FOCUS、privileged/alarm条件。

## 検証と未確認

- 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。
- 公式all-appsの共通制限に対し、新native control muteはtarget<37をNONEにする。旧OP_PLAY_AUDIO等の別経路が共通制限を完全実装するかは未確認。
- nativeのBLUETOOTH_CONNECT→PARTIAL、system usage/privileged permission→NONE等、公式entrypointより細かい例外がある。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/media/background-audio-hardening.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Background audio hardening](https://developer.android.com/about/versions/17/behavior-changes-17#bg-audio)
- 主レポート: [バックグラウンド音声の制限強化](../../../behavior-changes/target/media/background-audio-hardening.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。hardeningStrict緩和branchとvolume partial flag緩和が撤去。FOREGROUND_AUDIO_CONTROLのbackground剥奪もflag依存を削除。 r2 native Tracks.cppのgetHardeningDecisionはUID最高target<37を通常NONEにし、target37以上でもUSAGE_ALARM+exact-alarm権限またはBLUETOOTH_CONNECTはPARTIALとする。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
