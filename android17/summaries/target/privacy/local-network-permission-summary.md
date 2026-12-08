# Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限：要約

## 結論

Android 17でLANへ直接通信するtargetSdkVersion 37以上のアプリは、ACCESS_LOCAL_NETWORKの実行時許可、または用途を満たすシステム選択画面を確認する。r2では旧targetへの暗黙付与条件とBPFでの拒否処理を追加確認した。旧RESTRICT_LOCAL_NETWORK Change IDのannotationだけでtarget37既定有効化を説明しない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

## 必要な対応

- direct access/pickerを整理し、manifest・runtime permission・拒否/取消時のUXを実装する。

## 対象条件

- Android 17・targetSdkVersion 37以上で、LAN探索・接続等の直接アクセスを行う。
- access_local_network_permission_enabled等の製品・module条件と許可状態に依存する。
- 旧targetはINTERNETからのsplit-permissionで暗黙付与される互換があるが、明示宣言・取消し状態は個別に扱う。
- USE_NSD_PICKER_WHEN_NO_LOCAL_NET_PERMISSION=490596785は@EnabledAfter(BAKLAVA)。RESTRICT_LOCAL_NETWORK=365139289は@Disabledのまま。
- 現行公式ではTCPの拒否は通常timeout、UDP等はEPERM等の失敗となる。Android16試験のerrnoを全通信へ一般化しない。NDKのandroid_getnetworkblockedreasonも検出手段候補となる。

INTERNET split-permissionはtargetSdk=37未満へACCESS_LOCAL_NETWORKを暗黙付与（feature flag条件付き）。ConnectivityCompatChanges.RESTRICT_LOCAL_NETWORK=365139289は@Disabled。NSD pickerの490596785は@EnabledAfter(BAKLAVA)。許可bitはPermissionMonitorからBPFへ反映する。

## 検証と未確認

- 製品・OEM・Mainline構成のflag既定状態と実際の通信エラー観測は未確認。
- 旧MediaRouter参照pathの移管先全体は今回の追加検証範囲に含めず、r1側の根拠と区別する。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/target/privacy/local-network-permission.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Local network permission required for apps targeting Android 17](https://developer.android.com/about/versions/17/behavior-changes-17#local-network-protection-permission)
- 主レポート: [Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限](../../../behavior-changes/target/privacy/local-network-permission.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。frameworks-baseだけでは未確認だったmoduleのCompat定義とBPF拒否を確認。RESTRICT_LOCAL_NETWORKは最終target gateになっておらず、split-permissionとNSD用の新しいgateを区別する。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
