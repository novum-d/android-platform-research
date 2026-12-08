<a id="local-network-permission---developer-guidance-opt-in"></a>

<a id="ローカルネットワーク権限---developer-guidance-opt-in"></a>

# ローカルネットワーク権限 - 明示的有効化の開発者向け手順

## 結論と対応

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。

- 主分類: OPT_IN_ONLY
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- 公式手順どおり、25Q2 Beta 3 以降相当 build、app install、compat flag enable、reboot の順で testing する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。
- Compat flag disable 後の挙動は、必要に応じて reboot / app reinstall / permission change と組み合わせて確認する。

### 主な未確認・制約

- 当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16 LNPの明示opt-inテスト段階。 365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。
- Android16のopt-in試験はアプリ自身の通信が対象。NsdManager等のアプリ外プロセス経由の操作は、このopt-in制限の影響を受けないという公式の範囲を維持する。

### OS更新・targetSdkVersion・Compat条件

365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- 公式手順どおり、25Q2 Beta 3 以降相当 build、app install、compat flag enable、reboot の順で testing する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。
- Compat flag disable 後の挙動は、必要に応じて reboot / app reinstall / permission change と組み合わせて確認する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36には365139289と対応するPermissionMonitorのLAN block map制御がなく、Android16向けRESTRICT_LOCAL_NETWORKの検証手順はそのまま適用できない。通常のWi-Fi／ネットワーク権限の確認は別に必要。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35でも、対応する25Q2以降相当buildでRESTRICT_LOCAL_NETWORKを明示有効化し、再起動して検証する。未有効化なら本保護は既定で適用されず、有効化後のLAN可否はNEARBY_WIFI_DEVICESのgrantに依存する。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36でも35と同じ手順・条件。target更新をopt-in操作の代用にはせず、有効化、再起動、権限拒否／許可を別々に記録する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Developer Guidance (Opt-in)](https://developer.android.com/about/versions/16/behavior-changes-16#developer-guidance-opt-in)
- 検証対象の説明: 25Q2 Beta3以降、RESTRICT_LOCAL_NETWORKをenable後rebootし、NEARBY_WIFI_DEVICES許可でアクセスを復旧する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/packages/modules/Connectivity` / `framework/src/android/net/connectivity/ConnectivityCompatChanges.java` — `RESTRICT_LOCAL_NETWORK|@Disabled|ToDo: Update the target`。訂正:365139289は@Disabled。@EnabledAfter(targetSdkVersion=36)は別Change IDであり本件ではない。
- `platform/packages/modules/Connectivity` / `service/src/com/android/server/connectivity/PermissionMonitor.java` — `shouldEnforceLocalNetRestrictions|setLocalNetworkPermissions|NEARBY_WIFI_DEVICES|RESTRICT_LOCAL_NETWORK`。25Q2+compat enableとNEARBY_WIFI_DEVICESによるUID block mapの追加/削除。
- `platform/packages/modules/Connectivity` / `bpf/progs/netd.c` — `should_block_local_network_packets|local_net_blocked_uid_map_lookup_elem|local_net_access_map_lookup_elem|if \(is_system_uid|BPFLOADER_MAINLINE_25Q2_VERSION`。UID/宛先/interface/protocol/portでpacket drop。API layerやerrnoを直接決めるコードではない。
- `platform/packages/modules/Connectivity` / `staticlibs/framework/com/android/net/module/util/NetworkStackConstants.java` — `IPV4_LOCAL_PREFIXES|MULTICAST_AND_BROADCAST_PREFIXES|new IpPrefix`。IPv4 private/link-local/CGNATとmulticast/broadcastの定数。
- `platform/packages/modules/Connectivity` / `service/src/com/android/server/ConnectivityService.java` — `updateLocalNetworkAddresses|prefixLengthConstant|addLocalDnsesToBpfMap|IPPROTO_TCP, 853`。interface-aware LPM mapとlocal DNS TCP/UDP53/DoT853の許可例外。

### 差分解釈

機能追加だが既定状態の既存説明を訂正。r36には365139289定義がなくr4へ@Disabledとして追加される。@EnabledAfter(36)はNETWORK_BLOCKED_WITHOUT_INTERNET_PERMISSION=333340911のannotationを誤帰属していた。

比較元で確認した挙動: Android15 r36には365139289と対応するPermissionMonitorのLAN block map制御がなく、Android16向けRESTRICT_LOCAL_NETWORKの検証手順はそのまま適用できない。通常のWi-Fi／ネットワーク権限の確認は別に必要。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。」であり、分類 `OPT_IN_ONLY` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ローカルネットワーク権限 - 明示的有効化の開発者向け手順の要約](../../../summaries/target/privacy/local-network-permission-developer-guidance-opt-in-summary.md)
- 詳細な再検証記録: [全件台帳](../../../analysis/REVALIDATION_2026-12-08.md)、[コマンド・出力指紋](../../../analysis/REVALIDATION_2026-12-08.json)

### AOSP証拠ワークスペース

ローカル作業ツリーを証拠には使用せず、以下の明示タグを使用した。パスが移管された場合はprojectをまたいだ比較を分けて記録する。

#### `platform/packages/modules/Connectivity`

- 公式リモートURL: https://android.googlesource.com/platform/packages/modules/Connectivity
- チェックアウト先: `tmp/aosp-checkouts/Connectivity`
- 比較元タグ・解決済みコミット: `android-15.0.0_r36` → `64cd443febd3ee0fd5c90b47089d82b96850c1e9`
- 比較先タグ・解決済みコミット: `android-16.0.0_r4` → `f930245ec39a510f37a9a7dfaded96d287491a61`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- framework/src/android/net/connectivity/ConnectivityCompatChanges.java
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- service/src/com/android/server/connectivity/PermissionMonitor.java
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- bpf/progs/netd.c
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- staticlibs/framework/com/android/net/module/util/NetworkStackConstants.java
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --unified=4 android-15.0.0_r36 android-16.0.0_r4 -- service/src/com/android/server/ConnectivityService.java
```

## 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 16 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

## 更新・再検証履歴

### 再検証記録（2026-12-08）

- 公式セクション、比較元・先のソース文脈、targetSdk/Compat/flag条件を再確認した。単なる日付・タグの置換ではない。
- 分類: `OPT_IN_ONLY` → `OPT_IN_ONLY`。信頼度: High → High。
- 今回の差分解釈: 機能追加だが既定状態の既存説明を訂正。r36には365139289定義がなくr4へ@Disabledとして追加される。@EnabledAfter(36)はNETWORK_BLOCKED_WITHOUT_INTERNET_PERMISSION=333340911のannotationを誤帰属していた。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Developer Guidance (Opt-in) は、Android 16 current stage で Local Network Permission の将来 enforcement に備えるための testing workflow である。Android 16 / targetSdkVersion 36 だけで local network restriction が default で有効になるわけではない。

Current testing impact は、25Q2 以降相当 build で app を install し、`adb shell am compat enable RESTRICT_LOCAL_NETWORK <package>` を実行し、reboot した後、`NEARBY_WIFI_DEVICES` が未許可の app が local network traffic を行う場合に発生し得る。Current restore access は `NEARBY_WIFI_DEVICES` grant で行われる。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

#### 最初に確認する対応候補

- 公式手順どおり、25Q2 Beta 3 以降相当 build、app install、compat flag enable、reboot の順で testing する。

- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。

- Compat flag disable 後の挙動は、必要に応じて reboot / app reinstall / permission change と組み合わせて確認する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OPT_IN_ONLY`

理由:

- 公式 Developer Guidance は current opt-in testing 手順を説明しており、Android 16 / targetSdkVersion 36 の default behavior ではない。
- AOSP `RESTRICT_LOCAL_NETWORK` は Android 16 r4 で `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- Current impact は 25Q2+ build、compat flag enabled、reboot / block map update、`NEARBY_WIFI_DEVICES` permission state に依存する。
- Future enforcement は公式文書と `ACCESS_LOCAL_NETWORK` infrastructure で方向性を確認できるが、final release / target gate / permission UX は未確定。

Compat framework:

- 変更名: `RESTRICT_LOCAL_NETWORK`
- Change ID: `365139289L`
- AOSP state in Android 16 r4: `@EnabledAfter(targetSdkVersion = 36)`
- Android 16 / targetSdkVersion 35: default では有効化されない
- Android 16 / targetSdkVersion 36: default では有効化されない
- Force-enable / force-disable: `adb shell am compat enable|disable RESTRICT_LOCAL_NETWORK <package>` による testing が公式 guidance と一致する。

Current opt-in testing conditions:

- 25Q2 Beta 3 以降相当 build / `isAtLeast25Q2()`
- App installed
- `RESTRICT_LOCAL_NETWORK` compat flag enabled
- Reboot または block map 再構築 trigger
- `NEARBY_WIFI_DEVICES` not granted の場合に local network traffic が fail し得る
- `NEARBY_WIFI_DEVICES` granted の場合に current access が restored される

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 | default では local network restriction は無効。`RESTRICT_LOCAL_NETWORK` enabled + reboot なら opt-in 影響あり |
| Android 16 / targetSdkVersion 36 | target 35 と同様。targetSdkVersion 36 だけでは current LNP restriction は default-enabled ではない |
| Android 15 / targetSdkVersion 36 | Android 16 の `RESTRICT_LOCAL_NETWORK` / BPF local network block infrastructure は確認できない |

<a id="detailed-opt-in-matrix"></a>

#### 明示的な有効化の詳細条件

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり |
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK enabled before reboot | block map 未同期の可能性がある。公式手順では reboot required |
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK enabled after reboot | `NEARBY_WIFI_DEVICES` 未許可なら LAN traffic が fail し得る |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり。target 36 化だけでは current restriction は有効化されない |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK enabled before reboot | block map 未同期の可能性がある。公式手順では reboot required |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK enabled after reboot | target 35 と同様に opt-in restriction が発生し得る |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK disabled after toggle-off | AOSP gate は disabled になるが、既存 block map の即時更新は実機確認が必要 |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared and granted | current opt-in phase では UID が block map から外れ、access restored |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared but denied | UID が block map に入り、LAN traffic が fail し得る |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES not declared | grant できず、opt-in 時は LAN traffic が fail し得る |
| Android 16 / future enforcement / new permission granted | outbound LAN / inbound LAN / Internet が work する想定 |
| Android 16 / future enforcement / new permission not granted | outbound LAN / inbound LAN は fail、Internet は work する想定 |
| Android 16 / future enforcement / new permission revoked | LAN-dependent features は runtime fallback が必要 |
| Android 15 / targetSdkVersion 36 | LNP opt-in infrastructure は未確認 |
| App-process raw socket LAN access during opt-in | app UID packet として BPF restriction の対象 |
| Native socket LAN access during opt-in | app UID packet として BPF restriction の対象 |
| Managed socket LAN access during opt-in | app UID packet として BPF restriction の対象 |
| OkHttp / Cronet LAN access during opt-in | app UID packet として BPF restriction の対象 |
| WebView LAN access during opt-in | host app permission state を継承する想定 |
| NsdManager during opt-in phase | 公式 guidance 上、app process 外 operation は影響なし |
| Outbound LAN request | opt-in + permission denied なら fail |
| Inbound LAN request | opt-in + permission denied なら fail |
| Outbound/inbound Internet request | local address でなければ work する想定 |
| DNS to local DNS server port 53 | AOSP allow rule があり exception |
| Output Switcher in-app picker | 公式文書上 permission 不要 |
| Media casting discovery | direct LAN discovery は影響候補。future guidance 待ち |
| Socket error appears | BPF drop により socket error が発生し得る |
| Socket access restored after NEARBY_WIFI_DEVICES grant | Permission listener / block map remove path と整合 |
| Socket restriction removed after compat flag disabled | Gate は disabled になるが map 更新 timing は実機確認が必要 |

<a id="customer-facing-impact"></a>

#### 顧客への影響

Android 16 へ OS update しただけ:

- Current opt-in testing は自動では有効にならない。

targetSdkVersion 36 化:

- target 36 化だけでは current opt-in restriction は有効化されない。

`RESTRICT_LOCAL_NETWORK` を enable + reboot:

- `NEARBY_WIFI_DEVICES` 未許可の app は LAN traffic が fail し得る。
- これは future enforcement に備えて LAN dependency を見つけるための testing impact。

`NEARBY_WIFI_DEVICES` grant:

- Current opt-in phase では access restored と扱われる。
- Future release では new permission に置き換わる可能性が高い。

Future enforcement:

- Permission denied / revoked 時に outbound LAN / inbound LAN が fail し、Internet は work する想定。

<a id="impacted-app-categories"></a>

#### 影響するアプリの種類

影響対象候補:

- opt-in testing を実施するアプリ
- LAN device discovery を行うアプリ
- mDNS / SSDP を使うアプリ
- NsdManager を使うアプリ
- media casting / remote playback / second screen を扱うアプリ
- smart home / IoT device setup を行うアプリ
- printer / scanner / camera / NAS / router / speaker / TV と接続するアプリ
- local development server / companion app / desktop bridge と接続するアプリ
- TCP server を app 内で立てるアプリ
- UDP multicast / broadcast に依存するアプリ
- native socket を使うアプリ
- OkHttp / Cronet など network library 経由で LAN に接続するアプリ
- WebView から local network resource に接続するアプリ
- Output Switcher 以外の direct casting discovery を持つアプリ
- LAN permission denial / revocation に備える必要があるアプリ

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- 公式手順どおり、25Q2 Beta 3 以降相当 build、app install、compat flag enable、reboot の順で testing する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。
- Compat flag disable 後の挙動は、必要に応じて reboot / app reinstall / permission change と組み合わせて確認する。
- LAN dependency を mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access で棚卸しする。
- Socket errors を feature-specific に graceful handling する。
- Future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission に備え、permission request、denied / revoked UX、Settings 導線を設計する。
- NsdManager は current opt-in で fail しない可能性があるため、future enforcement での検証対象として残す。

<a id="test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- 25Q2 Beta 3 以降の build
- app install before compat flag enable
- `RESTRICT_LOCAL_NETWORK` compat flag enabled / disabled
- flag enabled 後の reboot 有無
- compat flag disabled 後の挙動
- `NEARBY_WIFI_DEVICES` declared / not declared
- `NEARBY_WIFI_DEVICES` granted / denied / revoked
- Settings > Apps > Permissions > Nearby devices > Allow flow
- Future new Nearby devices permission / `ACCESS_LOCAL_NETWORK` が有効な build での grant / deny / revoke
- outbound TCP LAN connection
- incoming TCP LAN connection
- UDP unicast / multicast / broadcast send / receive
- mDNS / SSDP discovery
- `.local` name resolution
- NsdManager discovery / registration / resolution during opt-in
- WebView LAN resource access
- OkHttp / Cronet LAN request
- native socket LAN request
- DNS local server port 53
- Output Switcher
- media casting discovery and playback initiation
- Wi-Fi / Ethernet vs cellular / VPN
- `EPERM` / `ECONNABORTED` socket errors
- access restored after permission grant
- access restored after compat flag disable
- user denial / revocation UX
- graceful fallback / feature degradation
- existing user upgrade path
- CI / manual test with local network devices

<a id="missing-evidence--follow-up"></a>

#### 不足している根拠と追加確認

- Compat flag disable 後に `local_net_blocked_uid_map` が即時更新されるかの実機確認。
- Reboot なしで compat flag enable 後に block map が更新される alternate trigger の有無。
- Future release tag での final targetSdkVersion gate / permission UX。
- NsdManager の future enforcement path。
- Output Switcher exception の complete system-mediated path。
- 25Q4 casting guidance / future APIs。

### 調査の根拠

<a id="official-documentation-review"></a>

#### 公式ドキュメント確認

2026-07-03 に公式ドキュメントの `#developer-guidance-opt-in` セクションを再確認した。対象ページは `Last updated 2026-07-01 UTC` と表示されていた。

確認した公式記述:

- Local network restrictions に opt in するには、25Q2 Beta 3 以降の build を flash する。
- Test 対象 app を install する。
- `adb shell am compat enable RESTRICT_LOCAL_NETWORK <package_name>` で AppCompat flag を toggle する。
- Device を reboot する。
- Reboot 後、app の local network access は restricted になり、local network access の試行は socket errors につながる。
- NsdManager など app process 外で local network operations を行う API は opt-in phase では影響されない。
- Access を restore するには `NEARBY_WIFI_DEVICES` permission を grant する必要がある。
- App manifest で `NEARBY_WIFI_DEVICES` を宣言し、Settings > Apps > [Application Name] > Permissions > Nearby devices > Allow で許可する。
- Future Android release では、Nearby devices permission group の new permission で guard される。
- Access restored 後は、opt-in 前と同様に scenarios が work するはず。
- Enforcement 開始後は、permission granted なら outbound LAN / outbound-inbound Internet / inbound LAN が works、not granted なら outbound LAN / inbound LAN は fails、Internet は works。
- `adb shell am compat disable RESTRICT_LOCAL_NETWORK <package_name>` で AppCompat flag を toggle-off する。

依頼文の Original statements / Applicability details と公式本文に実質差分はない。なお、公式文書は "Appcompat" / "App-Compat" と表記ゆれがあるが、AOSP evidence 上は compatibility framework change `RESTRICT_LOCAL_NETWORK` と対応する。

<a id="aosp-evidence-scope"></a>

#### AOSP証拠の範囲

Primary evidence:

- `platform/frameworks/base`
  - `android-15.0.0_r36`
  - `android-16.0.0_r4`
- `platform/packages/modules/Connectivity`
  - `android-15.0.0_r36`
  - `android-16.0.0_r4`

チェックアウトの状態確認:

- `frameworks-base` checkout は clean。
- `packages/modules/Connectivity` checkout は clean。
- 両 checkout に `android-15.0.0_r36` / `android-16.0.0_r4` tag が存在することを確認済み。
- `frameworks-base` の `ACCESS_LOCAL_NETWORK` evidence は `git show android-16.0.0_r4:<path>` で tag から直接確認した。

<a id="original-statements-verification"></a>

#### 公式記述の検証

| Original statement | 検証 |
|---|---|
| "Flash the device to a build with 25Q2 Beta 3 or later." | AOSP では `BpfNetMaps.isAtLeast25Q2()` / `SdkUtil.isAtLeast25Q2()` と `BPFLOADER_MAINLINE_25Q2_VERSION` が current opt-in infrastructure の gate として確認できる。 |
| "Install the app to be tested." | `PermissionMonitor` は package install (`onPackageAdded`) で `setLocalNetworkPermissions(uid, packageName)` を呼ぶ。 |
| "adb shell am compat enable RESTRICT_LOCAL_NETWORK..." | AOSP `ConnectivityCompatChanges.RESTRICT_LOCAL_NETWORK = 365139289L` が存在し、`PermissionMonitor` は `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)` を enforcement gate に使う。 |
| "Reboot The device" | AOSP `PermissionMonitor` は boot/startMonitoring 時に全 user / installed apps を mass update し、package add/remove と permission change を監視する。Compat flag change 自体の listener は確認できないため、flag enable 後 reboot で block map を再構築する公式手順と整合する。 |
| "any attempt to access the local network will lead to socket errors" | AOSP BPF path は blocked UID の local network packet を `DROP` する。具体 errno は公式 Errors section の `EPERM` / `ECONNABORTED` が primary source。 |
| "NsdManager ... won't be impacted during the opt-in phase" | Current opt-in は app UID の packet block map に基づく。System service / daemon 側 operation は app process socket traffic と別扱いになり得る。NsdManager full path は未確認。 |
| "restore access ... NEARBY_WIFI_DEVICES" | `PermissionMonitor.setLocalNetworkPermissions` は `NEARBY_WIFI_DEVICES` を `checkPermissionForPreflight` し、granted なら UID を block map から削除、denied なら追加する。 |
| "future Android release ... new permission" | Android 16 r4 には flagged `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp が追加され、flag description は `NEARBY_WIFI_DEVICES` を置き換えると説明する。 |
| "compat disable ..." | AOSP compat framework change と対応する。`PermissionMonitor` は compat state を enforcement gate として読む。ただし disable 直後の block map 再計算 trigger は明示的には確認できない。 |

<a id="facts"></a>

#### 事実

##### `RESTRICT_LOCAL_NETWORK` は current opt-in testing の compat change である

Reviewed source:

- `packages/modules/Connectivity/framework/src/android/net/connectivity/ConnectivityCompatChanges.java`
- Symbol: `RESTRICT_LOCAL_NETWORK = 365139289L`

Android 16 r4 では次が定義されている。

- `@ChangeId`
- `@EnabledAfter(targetSdkVersion = 36)`
- `public static final long RESTRICT_LOCAL_NETWORK = 365139289L`
- comment: apps targeting a release after V will require permissions to access the local network
- TODO: target SDK version が finalized されたら更新する

Android 15 r36 では `RESTRICT_LOCAL_NETWORK` は確認できない。

AOSP source context:

- 入口 / 呼出元: `PermissionMonitor.Dependencies.shouldEnforceLocalNetRestrictions(uid)`
- Why relevant: `adb shell am compat enable|disable RESTRICT_LOCAL_NETWORK <package>` が影響する compatibility change。
- Baseline Android behavior: Android 15 r36 には LNP compat change / BPF local network maps は確認できない。
- Target Android behavior: Android 16 r4 には compat change が存在するが targetSdkVersion 36 では default-enabled ではない。
- Diff kind: added behavior / opt-in capable compat change / future target gate。
- Applicability support: current guidance は targetSdkVersion 36 自動適用ではなく AppCompat flag testing である。

##### Current opt-in gate は 25Q2 以降 build と compat flag enabled

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`
- `packages/modules/Connectivity/staticlibs/framework/com/android/net/module/util/SdkUtil.java`
- `packages/modules/Connectivity/bpf/progs/netd.c`

`PermissionMonitor.Dependencies.shouldEnforceLocalNetRestrictions(uid)` は次を要求する。

- `BpfNetMaps.isAtLeast25Q2()`
- `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`

`SdkUtil.isAtLeast25Q2()` は `SDK_INT >= 36` または `SDK_INT == 35 && CODENAME == "Baklava"` を true とする。

`netd.c` の `local_net_access_map` / `local_net_blocked_uid_map` は `BPFLOADER_MAINLINE_25Q2_VERSION` で定義される。

解釈:

- 公式の 25Q2 Beta 3 以降 build 条件は、AOSP の 25Q2 gate / BPF map availability と整合する。
- Android 16 / targetSdkVersion 36 だけでは current opt-in restriction は有効化されない。

##### Install before flag enable / reboot guidance は PermissionMonitor の update timing と整合する

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`

`PermissionMonitor` class comment は、boot 時に mass update を行い、その後 app install/remove を monitor すると説明する。

`startMonitoring()` は:

- package add/remove receiver を登録する。
- user add/remove receiver を登録する。
- `UIDS_ALLOWED_ON_RESTRICTED_NETWORKS` observer を登録する。
- `onUserAdded(user)` を各 user について呼び、installed apps の permissions を更新する。

`onPackageAdded(packageName, uid)` は `setLocalNetworkPermissions(uid, packageName)` を呼ぶ。

`PermissionChangeListener.onPermissionsChanged(uid)` は `setLocalNetworkPermissions(uid, null)` を呼ぶ。

Observation:

- AOSP では、compat flag change 自体を `PermissionMonitor` が listener で受ける path は確認できない。
- そのため、app install 後に compat flag を enable し、reboot で `startMonitoring()` / mass update を通して block map を再構築する公式手順は実装と整合する。
- Permission grant / revoke は permission listener で再計算されるため、`NEARBY_WIFI_DEVICES` grant による restore は reboot なしでも反映される可能性がある。ただし公式 guidance は Settings で grant 後の挙動確認を求めており、実機での UI / timing は検証が必要である。

##### `NEARBY_WIFI_DEVICES` grant が current opt-in restore access に使われる

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`
- Method: `setLocalNetworkPermissions(int uid, String packageName)`

`setLocalNetworkPermissions(...)` は enforcement 対象 UID について `NEARBY_WIFI_DEVICES` を `PermissionManager.checkPermissionForPreflight(...)` する。

- `PERMISSION_GRANTED`: `mBpfNetMaps.removeUidFromLocalNetBlockMap(uid)`
- not granted: `mBpfNetMaps.addUidToLocalNetBlockMap(uid)`
- SDK sandbox UID は runtime permission を持てないため block map に追加される。

Reviewed source:

- `frameworks-base/services/core/java/com/android/server/media/MediaRouter2ServiceImpl.java` at `android-16.0.0_r4`

`permissionAllowedForAppCompat("android.permission.ACCESS_LOCAL_NETWORK")` は Change ID `365139289L` が disabled の UID では permission satisfied と扱い、enabled の UID では `NEARBY_WIFI_DEVICES` grant を確認する。この method は temporary workaround とコメントされている。

解釈:

- 公式の "To restore access, grant NEARBY_WIFI_DEVICES" は AOSP 実装で確認できる。
- `NEARBY_WIFI_DEVICES` が manifest にない / denied の場合、current opt-in phase では UID が block map に入り local network traffic が fail し得る。

##### Future permission infrastructure として `ACCESS_LOCAL_NETWORK` が追加されている

Reviewed source:

- `frameworks-base/core/res/AndroidManifest.xml` at `android-16.0.0_r4`
- `frameworks-base/core/api/current.txt` at `android-16.0.0_r4`
- `frameworks-base/core/java/android/permission/flags.aconfig` at `android-16.0.0_r4`
- `frameworks-base/core/java/android/app/AppOpsManager.java` at `android-16.0.0_r4`

Android 16 r4 には `android.permission.ACCESS_LOCAL_NETWORK` が追加されている。

- `@FlaggedApi(android.permission.flags.Flags.FLAG_ACCESS_LOCAL_NETWORK_PERMISSION_ENABLED)`
- `android:protectionLevel="dangerous"`
- `android:featureFlag="android.permission.flags.access_local_network_permission_enabled"`

`access_local_network_permission_enabled` flag の description は、new `ACCESS_LOCAL_NETWORK` runtime permission を enable し、local network protection で `NEARBY_WIFI_DEVICES` を置き換えると説明する。

`AppOpsManager` には `OP_ACCESS_LOCAL_NETWORK` / `OPSTR_ACCESS_LOCAL_NETWORK` と AppOpInfo が追加される。

Android 15 r36 では `ACCESS_LOCAL_NETWORK` は確認できない。

解釈:

- Future Android release の new permission 計画は AOSP API surface と整合する。
- Current opt-in phase では `ACCESS_LOCAL_NETWORK` ではなく `NEARBY_WIFI_DEVICES` が restore access に使われる点を明確に分ける必要がある。

##### Socket restriction は BPF packet path で発生する

Reviewed source:

- `packages/modules/Connectivity/bpf/progs/netd.c`

Android 16 r4 では:

- `local_net_access_map`
- `local_net_blocked_uid_map`
- `should_block_local_network_packets(...)`

が追加されている。

`should_block_local_network_packets(...)` は blocked UID の IPv4 / IPv6 packet から remote IP / protocol / port を抽出し、`local_net_access_map` で local access が allowed でない場合に block 判定を返す。

`bpf_traffic_account(...)` は `SDK_LEVEL_IS_AT_LEAST(lvl, 25Q2)` かつまだ `DROP` でない packet について `should_block_local_network_packets(...)` を呼び、true なら `DROP` にする。

解釈:

- Opt-in 後に socket errors が発生するという公式説明は、BPF packet drop path と整合する。
- Native sockets、managed sockets、OkHttp、Cronet、WebView などは app UID packet として同じ gate に乗り得る。
- `EPERM` / `ECONNABORTED` の errno mapping 全体は Errors section の調査対象であり、本項目では socket error が起きる根拠までを扱う。

##### DNS / Output Switcher / NsdManager は opt-in testing で区別する

DNS:

- `ConnectivityService.addLocalDnsesToBpfMap(...)` は local DNS server に UDP/TCP port 53 allow rule を追加する。
- AOSP r4 では TCP 853 も allow rule として追加される。

Output Switcher:

- 公式文書は Output Switcher in-app picker は local network permission 不要とする。
- AOSP では `MediaRouter2ServiceImpl` に `ACCESS_LOCAL_NETWORK` / `RESTRICT_LOCAL_NETWORK` compatibility handling が見えるが、Output Switcher UI flow 全体は今回未確認。

NsdManager:

- 公式 guidance は、NsdManager など app process 外 operations は opt-in phase では影響されないとする。
- AOSP current opt-in gate は app UID block map に基づくため、この説明と整合する。
- Future enforcement では NsdManager も permission guarded になる可能性があり、current opt-in 非影響とは分ける。

<a id="observations"></a>

#### 観察

##### `adb compat enable` だけではなく reboot が guidance に含まれる理由

AOSP evidence では、`PermissionMonitor` は boot/startMonitoring 時に全 installed apps を mass update し、package add/remove と permission changes を監視する。一方、compat flag change 自体を受けて `setLocalNetworkPermissions` を呼ぶ listener は確認できない。

したがって、公式手順が app install 後に compat flag を enable し reboot する理由は、reboot によって current compat state を読んだ上で UID block map を再構築させるため、と解釈できる。

##### Restore access は current testing 用の `NEARBY_WIFI_DEVICES` と future permission を混ぜない

Current opt-in restore:

- `NEARBY_WIFI_DEVICES` declared and granted。
- Permission change listener により block map から UID が外れる。

Future enforcement:

- `ACCESS_LOCAL_NETWORK` など new Nearby devices permission が想定される。
- Final prompt / revocation behavior / target gate は future release evidence が必要。

##### Android 16 / targetSdkVersion 36 だけでは opt-in testing と同じ状態にならない

`RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。Developer Guidance の adb command を実行して初めて current testing impact が発生する。

##### Toggle-off の即時性は実機確認が必要

公式文書は `adb shell am compat disable RESTRICT_LOCAL_NETWORK <package_name>` で toggle-off できると述べる。AOSP gate は `CompatChanges.isChangeEnabled(...)` だが、UID がすでに `local_net_blocked_uid_map` に入った後、compat disable だけで map が即時再計算される path は今回確認できない。

実務テストでは、compat disable 後に permission change / app reinstall / reboot の有無で block map がどう更新されるかを確認する必要がある。

<a id="hypotheses"></a>

#### 仮説

- Compat flag enable 後の reboot は、boot 時 mass update で `local_net_blocked_uid_map` を current compat state に同期させるために必要とされている可能性が高い。
- `NEARBY_WIFI_DEVICES` grant / revoke は permission listener によって block map に反映されるため、compat flag より即時性が高い可能性がある。
- Future enforcement では `ACCESS_LOCAL_NETWORK` が `NEARBY_WIFI_DEVICES` を置き換え、current testing 手順の restore permission は変更される可能性が高い。
- Current opt-in phase で NsdManager が影響されない場合でも、future enforcement では framework API 側に permission gate が追加される可能性がある。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts-1"></a>

##### 事実

- 公式 Developer Guidance は 25Q2 Beta 3 以降 build、app install、`RESTRICT_LOCAL_NETWORK` enable、reboot を opt-in 手順としている。
- Android 16 r4 AOSP には `RESTRICT_LOCAL_NETWORK = 365139289L` が存在する。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- Current opt-in gate は `isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`。
- Current restore access は `NEARBY_WIFI_DEVICES` grant で判定される。
- Android 16 r4 AOSP には future `ACCESS_LOCAL_NETWORK` permission / AppOp がある。

<a id="observations-1"></a>

##### 観察

- Android 16 OS update だけ、または targetSdkVersion 36 化だけでは、current opt-in testing impact は default で発生しない。
- Reboot guidance は、PermissionMonitor の boot mass update と block map update timing と整合する。
- `NEARBY_WIFI_DEVICES` grant / revoke は permission listener により block map update を起こす。
- NsdManager は current opt-in phase と future enforcement で影響を分ける必要がある。

<a id="hypotheses-1"></a>

##### 仮説

- Compat flag enable 後 reboot が必要なのは、compat state を反映した UID block map 再構築が boot 時 mass update で行われるためである可能性が高い。
- Future enforcement では `ACCESS_LOCAL_NETWORK` が `NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Compat flag disable 後の access restore は、block map 再計算 trigger の有無に依存する可能性があり、実機確認が必要。

<a id="conclusions"></a>

##### 調査上の結論

- Developer Guidance (Opt-in) は、Android 16 current stage で LAN dependency を検出するための testing workflow である。
- Current impact は `RESTRICT_LOCAL_NETWORK` enabled + reboot + `NEARBY_WIFI_DEVICES` 未許可 + local network traffic で発生し得る。
- Current restore は `NEARBY_WIFI_DEVICES` grant で行われる。
- Android 16 / targetSdkVersion 36 だけでは current opt-in restriction は default-enabled ではない。
- Future enforcement は new permission に移る見込みであり、current testing と future production behavior を混ぜて説明しない。

### 調査情報と参照

#### 調査メタデータ

- Androidバージョン: Android 16
- Version directory: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- Behavior Change section: Local Network Permission / Developer Guidance (Opt-in)
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#developer-guidance-opt-in
- Official documentation category: Privacy
- Report output file: `android16/behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md`
- Summary output file: `android16/summaries/target/privacy/local-network-permission-developer-guidance-opt-in-summary.md`
- 適用条件分類: `OPT_IN_ONLY`
- 信頼度: High


Classification note: Developer Guidance (Opt-in) は、Android 16 current stage の developer testing 手順を説明する項目である。AOSP `android-16.0.0_r4` の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。現在の影響は `RESTRICT_LOCAL_NETWORK` force-enable と reboot / permission state に依存するため、`OPT_IN_ONLY` を primary label とし、current opt-in / future enforcement / AppCompat flag testing behavior を追加条件として記録する。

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


###### `platform/packages/modules/Connectivity`

- AOSPプロジェクト: `platform/packages/modules/Connectivity`
- 公式リモートURL: `https://android.googlesource.com/platform/packages/modules/Connectivity`
- チェックアウト先: `tmp/aosp-checkouts/Connectivity/`
- 作業ツリー: 展開中
- 比較元タグ / 解決済みコミット: `android-15.0.0_r36` / `64cd443febd3ee0fd5c90b47089d82b96850c1e9`
- 比較先タグ / 解決済みコミット: `android-16.0.0_r4` / `f930245ec39a510f37a9a7dfaded96d287491a61`
- 比較コマンド: `git -C tmp/aosp-checkouts/Connectivity diff --no-renames --name-only android-15.0.0_r36 android-16.0.0_r4`
- 作業ツリーの変更リスク・制約: 部分クローンの working tree 展開中。根拠は解決済みタグの object 比較だけを使用し、展開途中のファイルを含めない。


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

[関連要約](../../../summaries/target/privacy/local-network-permission-developer-guidance-opt-in-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Androidバージョン: Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#developer-guidance-opt-in
- カテゴリ: Privacy
- Parent section: Local Network Permission
- 主レポート: `android16/behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md`

<a id="facts-2"></a>

#### 事実

- Opt-in 手順は 25Q2 Beta 3 以降 build、app install、`RESTRICT_LOCAL_NETWORK` enable、reboot。
- Current opt-in gate は `isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`。
- `PermissionMonitor` は boot 時 mass update、package add/remove、permission changes で block map を更新する。
- Current restore access は `NEARBY_WIFI_DEVICES` grant。
- Android 16 r4 には future `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp がある。
- BPF packet path は blocked UID の local network packet を drop し得る。

<a id="observations-2"></a>

#### 観察

- Android 16 OS update だけ、または targetSdkVersion 36 化だけでは current testing impact は発生しない。
- Reboot guidance は、boot 時 mass update で compat state を反映した block map を構築する実装と整合する。
- `NEARBY_WIFI_DEVICES` grant / revoke は permission listener によって block map update を起こす。
- NsdManager など app process 外 operation は current opt-in phase では影響されないと公式文書に明記されている。
- Compat flag disable 後の即時復旧は block map 再計算 timing の実機確認が必要。

<a id="hypotheses-2"></a>

#### 仮説

- Compat flag enable 後 reboot が必要なのは、compat state を反映した UID block map 再構築が boot 時に行われるためである可能性が高い。
- Future enforcement では `ACCESS_LOCAL_NETWORK` が `NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Current opt-in で NsdManager が fail しなくても、future enforcement では permission guard 対象になる可能性がある。

#### 期待挙動

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / flag disabled | 従来どおり |
| Android 16 / targetSdkVersion 36 / flag disabled | 従来どおり。target 36 固有の current enforcement はない |
| Android 16 / flag enabled before reboot | block map 未同期の可能性。公式手順では reboot required |
| Android 16 / flag enabled after reboot / NEARBY_WIFI_DEVICES denied | LAN traffic が fail し得る |
| Android 16 / flag enabled after reboot / NEARBY_WIFI_DEVICES granted | local network access restored |
| Android 16 / flag disabled after toggle-off | gate は disabled。既存 block map の即時更新は実機確認が必要 |
| NsdManager during opt-in | 公式 guidance 上、app process 外 operation は影響なし |
| Future enforcement / new permission denied | outbound LAN / inbound LAN は fail、Internet は work |

<a id="test-focus"></a>

#### 検証観点

- 25Q2 Beta 3 以降の build
- app install before compat flag enable
- `RESTRICT_LOCAL_NETWORK` enabled / disabled
- reboot 有無
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked
- Settings > Apps > Permissions > Nearby devices > Allow flow
- outbound / inbound TCP LAN
- UDP unicast / multicast / broadcast
- mDNS / SSDP / `.local`
- NsdManager during opt-in
- WebView / OkHttp / Cronet / native socket
- DNS port 53 / 853
- access restored after permission grant
- access restored after compat flag disable

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](local-network-permission-developer-guidance-opt-in.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
