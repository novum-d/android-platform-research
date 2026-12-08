# プロファイル間ループバック通信のブロック：要約

## 結論

Android 17のプロファイル間ループバック制限について、ConnectivityのBPFで送受信UID・権限を照合して拒否する経路を追加確認した。同一プロファイルの通常通信と、権限を持つシステム等の例外を分ける。target38向けのUSE_LOOPBACK_INTERFACEによる追加保護を、17のプロファイル間制限と混同しない。

- 主分類: OS_UPDATE_ALL_APPS
- 信頼度: Medium

## 必要な対応

- profileをまたぐlocalhost連携を棚卸しし、管理対象profile向け正式連携手段へ移行する。

## 対象条件

- 公式対象はAndroid17上の全target。送受信プロセスが別user/profileのループバックTCP/UDP通信である。
- 同UIDを除外し、同profileは通常許可、cross-profileは同appIdならINTERACT_ACROSS_USERS_OR_PROFILES等、別appIdならINTERACT_ACROSS_USERS_FULLを確認する。
- system/root・FORCE_USE_LOOPBACK_INTERFACE等の例外がある。製品BPF/permission mapの有効化状態は端末別確認が必要。

Connectivity BPFのlookup_local_socketでprofile/userId・UID・INTERACT_ACROSS_*権限を評価。同UIDを除外し、同一profileとcross-profileを分ける。target38の追加USE_LOOPBACK_INTERFACE/ENFORCE_LOOPBACK_RESTRICTIONS条件は別の将来制限。

## 検証と未確認

- 製品・kernel・Mainlineの配信構成、OEMの権限設定、TCP/UDPの実機観測は未確認。
- 後続のfull loopback permission flagとtarget38条件は17の基本制限から分離する。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

期待結果と検証候補は[主レポートの対応と検証](../../../behavior-changes/all/security/block-cross-profile-loopback-traffic.md#対応と検証)を参照する。

## 根拠と判断状態

- 公式説明: [Block cross profile loopback traffic](https://developer.android.com/about/versions/17/behavior-changes-all#block-cross-profile-loopback)
- 主レポート: [プロファイル間ループバック通信のブロック](../../../behavior-changes/all/security/block-cross-profile-loopback-traffic.md)
- 所有者の判断: 主レポートの判断記録を保持。今回の技術再検証で最終優先度・重大度・リリース可否を決めていない。

### 再検証記録（2026-12-08）

`android-16.0.0_r4` → `android-17.0.0_r2` を比較した。frameworks-baseの権限定義だけでなく、ConnectivityでBPF egress、受信socket lookup、profile別permission判定まで追跡した。
詳細なソース文脈、project別hash、比較コマンド、過去の調査記録は主レポートへ記載した。
