<a id="local-network-permission---impact"></a>

<a id="ローカルネットワーク権限---impact"></a>

# ローカルネットワーク権限 - 影響

## 結論と対応

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。

- 主分類: OPT_IN_ONLY
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- LAN access 箇所を棚卸しする。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

### 主な未確認・制約

- 当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16では明示opt-in段階。一般的な将来enforcement像と現在の検証段階を分ける。 365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。
- Android16のopt-in試験はアプリ自身の通信が対象。NsdManager等のアプリ外プロセス経由の操作は、このopt-in制限の影響を受けないという公式の範囲を維持する。

### OS更新・targetSdkVersion・Compat条件

365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- LAN access 箇所を棚卸しする。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36にはRESTRICT_LOCAL_NETWORK=365139289の定義と、確認したPermissionMonitorのUID別LAN許可処理がない。したがって、このAndroid16用compat変更によるLAN遮断経路は比較元では使えない。他のネットワーク権限・firewall制限まで存在しないという意味ではない。
- 比較先・旧target（35）の期待挙動: Android16 r4／targetSdkVersion 35では365139289は@Disabledで既定無効。25Q2以降相当の基盤で明示的にcompatを有効化・再起動し、NEARBY_WIFI_DEVICESが未許可ならUID別block mapを通じたLAN packet遮断の対象となる。
- 比較先・新target（36）の期待挙動: Android16 r4／targetSdkVersion 36でも35と同じ@Disabledで、target36化だけでは遮断を開始しない。明示opt-in時は権限付与でblock mapから除外され、ソケットの言語・HTTP libraryに関係なくUIDのpacket経路に影響し得る。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Local Network Permission](https://developer.android.com/about/versions/16/behavior-changes-16#local-network-permission)
- 検証対象の説明: raw socketやライブラリ、frameworkのLANアクセスが影響対象で、拒否時はLAN方向の通信に影響する。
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

比較元で確認した挙動: Android15 r36にはRESTRICT_LOCAL_NETWORK=365139289の定義と、確認したPermissionMonitorのUID別LAN許可処理がない。したがって、このAndroid16用compat変更によるLAN遮断経路は比較元では使えない。他のネットワーク権限・firewall制限まで存在しないという意味ではない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。」であり、分類 `OPT_IN_ONLY` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ローカルネットワーク権限 - 影響の要約](../../../summaries/target/privacy/local-network-permission-impact-summary.md)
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

Local Network Permission の Impact は、Android 16 current stage では opt-in testing impact として扱う。Android 16 / targetSdkVersion 36 だけで local network access が default で制限される evidence はない。

影響が出る current 条件は、25Q2 以降相当 build で `RESTRICT_LOCAL_NETWORK` を app に enable し、`NEARBY_WIFI_DEVICES` が grant されておらず、その app UID が local network traffic を行う場合である。AOSP では BPF packet path が UID / local address / protocol / port を見て drop するため、native / managed sockets、OkHttp、Cronet、WebView など API layer を横断して影響し得る。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

#### 最初に確認する対応候補

- LAN access 箇所を棚卸しする。

- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。

- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OPT_IN_ONLY`

理由:

- 公式 Impact section は current stage を opt-in feature と説明する。
- Android 16 r4 の current impact は `RESTRICT_LOCAL_NETWORK` force-enable に依存する。
- `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- Future enforcement は公式文書と AOSP infrastructure で方向性を確認できるが、final release / target gate / permission UX は未確定。
- `OPT_IN_ONLY` は current opt-in testing behavior を表す分類であり、future permission enforcement は別 release の計画として分ける。

Compat framework:

- 変更名: `RESTRICT_LOCAL_NETWORK`
- Change ID: `365139289L`
- AOSP state in Android 16 r4: `@EnabledAfter(targetSdkVersion = 36)`
- Android 16 / targetSdkVersion 35: default では有効化されない
- Android 16 / targetSdkVersion 36: default では有効化されない
- Force-enable / force-disable: `adb shell am compat enable|disable RESTRICT_LOCAL_NETWORK <package>` による testing が公式 guidance と一致する。
- Official Android 16 compat page: `RESTRICT_LOCAL_NETWORK` / `365139289` の掲載は確認できなかった。

Current opt-in impact conditions:

- 25Q2 Beta 3 以降相当 build / `BpfNetMaps.isAtLeast25Q2()`
- Package に `RESTRICT_LOCAL_NETWORK` compat flag enabled
- App UID が `NEARBY_WIFI_DEVICES` を grant されていない
- App process から local network address へ packet を送受信する
- DNS exception など BPF allow rule に該当しない

Future enforcement impact conditions:

- Later Android release で local network permission enforcement が有効
- App が raw sockets / framework API / library / WebView などで LAN access を行う
- User が new local network permission を deny / revoke する、または app が permission handling を実装していない

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 | default では local network restriction は無効。`RESTRICT_LOCAL_NETWORK` enabled なら opt-in 影響あり |
| Android 16 / targetSdkVersion 36 | target 35 と同様。targetSdkVersion 36 だけでは current LNP restriction は default-enabled ではない |
| Android 15 / targetSdkVersion 36 | Android 16 の `RESTRICT_LOCAL_NETWORK` / BPF local network block infrastructure は確認できない |

<a id="detailed-impact-matrix"></a>

#### 影響の詳細比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり。implicit LAN access は原則維持 |
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK enabled | `NEARBY_WIFI_DEVICES` 未許可なら LAN traffic が fail し得る |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり。target 36 化だけでは current restriction は有効化されない |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK enabled | target 35 と同様に opt-in restriction が発生し得る |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared and granted | current opt-in phase では local network access が restored される |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared but denied | app UID が block map に入り LAN traffic が fail し得る |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES not declared | grant できず、opt-in 時は LAN traffic が fail し得る |
| Android 16 / future enforcement / permission granted | outbound LAN / inbound LAN / Internet が work する想定 |
| Android 16 / future enforcement / permission not granted | outbound LAN / inbound LAN は fail、Internet は work する想定 |
| Android 15 / targetSdkVersion 36 / same app behavior | LNP BPF restriction は確認できない |
| Outbound TCP to LAN | opt-in + permission denied なら fail し得る |
| Incoming TCP from LAN | opt-in + permission denied なら fail し得る |
| UDP unicast send / receive on LAN | opt-in + permission denied なら fail し得る |
| UDP multicast send / receive | multicast prefix が local map に入り、opt-in + permission denied なら fail し得る |
| UDP broadcast send / receive | broadcast prefix が local map に入り、opt-in + permission denied なら fail し得る |
| Internet request | local network address でなければ影響しない想定 |
| DNS to local DNS server port 53 | AOSP allow rule があり exception |
| DNS over TLS to local DNS server port 853 | AOSP allow rule がある。公式 Impact section には port 53 のみ記載 |
| .local service resolution | 公式文書上 permission required。resolver-specific path は未確認 |
| mDNS | multicast / local discovery として影響対象 |
| SSDP | multicast / local discovery として影響対象 |
| NsdManager during opt-in phase | 公式 guidance 上、app process 外 operation は opt-in phase では影響なし |
| WebView local network request | host app permission state を継承。AOSP 上は host app UID packet path と整合 |
| Cronet local network request | app UID packet として BPF restriction の影響を受け得る |
| OkHttp local network request | app UID packet として BPF restriction の影響を受け得る |
| Native socket local network request | app UID packet として BPF restriction の影響を受け得る |
| Managed socket local network request | app UID packet として BPF restriction の影響を受け得る |
| Media casting discovery | 多くの scenario が影響候補。25Q4 guidance / future APIs は未確認 |
| Output Switcher in-app picker | 公式文書上、local network permission 不要 |
| Wi-Fi / Ethernet local network | local network definition に該当 |
| Cellular WWAN | 公式文書上、local network definition から除外 |
| VPN | 公式文書上、local network definition から除外 |

<a id="customer-facing-impact"></a>

#### 顧客への影響

Android 16 へ OS update しただけ:

- Current stage は opt-in であり、通常 app に default enforcement はかからない。

targetSdkVersion 36 化:

- Android 16 r4 evidence では targetSdkVersion 36 だけで current LNP restriction は有効化されない。

`RESTRICT_LOCAL_NETWORK` opt-in:

- 25Q2 Beta 3 以降相当 build で compat flag を enable し reboot すると、`NEARBY_WIFI_DEVICES` 未許可の LAN traffic が fail し得る。
- Impact の中心は raw sockets / native sockets / managed sockets / OkHttp / Cronet / WebView など host app UID から出る local network packets。

Future enforcement:

- Later Android release では new local network runtime permission により LAN access が guarded になる見込み。
- User denial / revocation を前提に、LAN-dependent features は graceful fallback と permission UX が必要になる。

<a id="impacted-app-categories"></a>

#### 影響するアプリの種類

影響対象候補:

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
- Java / Kotlin managed sockets を使うアプリ
- OkHttp / Cronet など network library 経由で LAN に接続するアプリ
- WebView から local network resource に接続するアプリ
- Output Switcher 以外の direct casting picker / discovery を持つアプリ
- VPN / cellular only と LAN access を明確に分離していないアプリ
- LAN permission denial / revocation に備える必要があるアプリ

影響が限定的な対象:

- local network access を行わないアプリ
- Internet endpoint のみへ通信するアプリ
- cellular WWAN / VPN のみを扱い LAN address へ直接通信しないアプリ
- Output Switcher in-app picker だけで casting selection が完結するアプリ

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- LAN access 箇所を棚卸しする。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の差を確認する。
- socket error `EPERM` / `ECONNABORTED` や connection failure を app feature ごとに graceful handling する。
- Future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission に備え、permission request、denied / revoked UX、Settings 導線を設計する。
- Casting は Output Switcher / future system-mediated API で permission prompt を避けられるか、direct LAN permission が必要かを分ける。

<a id="test-considerations"></a>

#### 検証観点

- Android 15 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 35
- Android 16 端末上の targetSdkVersion 36
- Android 15 端末上の targetSdkVersion 36 が検証可能な場合の比較
- 25Q2 Beta 3 以降の build
- `RESTRICT_LOCAL_NETWORK` compat flag enabled / disabled
- flag enabled 後の reboot 有無
- `NEARBY_WIFI_DEVICES` declared / not declared
- `NEARBY_WIFI_DEVICES` granted / denied / revoked
- Future new Nearby devices permission / `ACCESS_LOCAL_NETWORK` が有効な build での grant / deny / revoke
- outbound TCP LAN connection
- incoming TCP LAN connection
- UDP unicast / multicast / broadcast send / receive
- mDNS / SSDP discovery
- `.local` name resolution
- NsdManager discovery / registration / resolution
- WebView LAN resource access
- OkHttp / Cronet LAN request
- native socket LAN request
- DNS local server port 53
- DNS over TLS local server port 853
- Output Switcher
- media casting discovery and playback initiation
- Wi-Fi / Ethernet vs cellular / VPN
- `EPERM` / `ECONNABORTED` socket errors
- user denial / revocation UX
- graceful fallback / feature degradation
- existing user upgrade path
- CI / manual test with local network devices

<a id="missing-evidence--follow-up"></a>

#### 不足している根拠と追加確認

- Future release tag での final targetSdkVersion gate / default state。
- Future `ACCESS_LOCAL_NETWORK` prompt UI / permission group / revocation behavior。
- NsdManager の future enforcement path。
- WebView host app permission inheritance の個別 implementation path。
- Output Switcher exception の complete system UI / MediaRouter path。
- 25Q4 casting guidance / future APIs。

### 調査の根拠

<a id="official-documentation-review"></a>

#### 公式ドキュメント確認

2026-07-03 に公式ドキュメントの `#impact` 周辺を再確認した。対象ページは `Last updated 2026-07-01 UTC` と表示されていた。

確認した公式記述:

- Current stage では LNP は opt-in feature であり、opt in した app だけが影響を受ける。
- Opt-in phase の目的は、app が implicit local network access に依存している箇所を開発者が把握し、next release で permission guard できるよう準備すること。
- Local network address への raw sockets の direct / library use が影響対象。例として mDNS / SSDP が挙げられている。
- NsdManager など local network にアクセスする framework-level classes が影響対象。
- Local network address への traffic to / from には local network access permission が必要。
- Outgoing TCP connection、incoming TCP connection、UDP unicast / multicast / broadcast send / receive は permission required。
- 制限は networking stack の深い層に実装されるため all networking APIs に適用される。
- Native / managed sockets、Cronet、OkHttp、およびそれらの上に実装された API が含まれる。
- `.local` suffix の service resolution は local network permission が必要。
- Android WebView 由来の local network traffic は host app の permission state を継承する。
- Local network 上の DNS server への port 53 traffic は exception。
- Output Switcher を in-app picker として使う app は local network permission が不要。
- 多くの media casting scenarios は local network access に依存し、影響を受ける。
- ただし casting を提供する全 app が new permission を request する必要があるわけではなく、future APIs / guidance は 25Q4 とされている。

依頼文の Original statements / Applicability details と公式本文に実質差分はない。なお、公式 Impact section と Developer Guidance section を合わせると、current opt-in phase では NsdManager など app process 外 operation は影響されない、と説明されているため、Impact section の一般論と current opt-in testing behavior は分けて扱う。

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
- `frameworks-base` / `packages/modules/Connectivity` の両方で `android-15.0.0_r36` / `android-16.0.0_r4` tag が存在することを確認済み。
- `frameworks-base` の `ACCESS_LOCAL_NETWORK` evidence は、working tree ではなく `git show android-16.0.0_r4:<path>` で tag から直接確認した。

Compat official page:

- 公式 Android 16 compatibility framework changes ページを確認したが、`RESTRICT_LOCAL_NETWORK` / `365139289` の掲載は見つからなかった。
- AOSP `ConnectivityCompatChanges.java` を compat framework evidence の primary source として扱う。

<a id="original-statements-verification"></a>

#### 公式記述の検証

| Original statement | 検証 |
|---|---|
| "At the current stage, LNP is an opt-in feature..." | 公式文書で確認。AOSP `PermissionMonitor.shouldEnforceLocalNetRestrictions()` は `isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)` を要求する。 |
| "The goal of the opt-in phase..." | 公式文書で確認。AOSP には 25Q2 BPF infrastructure と compat force-enable path があり、dependency discovery 用の opt-in testing と整合する。 |
| "raw sockets ... mDNS or SSDP" | AOSP BPF path は socket API 名ではなく packet / UID / address / protocol / port を見るため、raw sockets や discovery protocol traffic に影響し得る。 |
| "framework level classes ... NsdManager" | 公式文書で確認。ただし Developer Guidance では current opt-in phase の app process 外 operation は影響されないとされる。AOSP evidence でも current BPF gate は app UID packet 中心である。 |
| "Traffic to and from a local network address requires..." | AOSP `local_net_access_map` と `local_net_blocked_uid_map` により local prefix への packet が drop される path を確認。 |
| "Making outgoing TCP / accepting incoming TCP / UDP send/receive..." | AOSP BPF path は ingress / egress の packet を処理し、TCP / UDP など L4 protocol と remote port を抽出する。 |
| "implemented deep in networking stack..." | AOSP `netd.c` の BPF cgroup packet path で `DROP` するため、socket API 層に依存しない説明と整合する。 |
| "native or managed code, Cronet and OkHttp..." | BPF は app UID packet を見るため、native / managed socket / libraries など API layer を横断して影響し得る。Cronet / OkHttp 個別 code path ではなく共通 packet path による根拠。 |
| ".local suffix" | 公式文書で確認。AOSP の `.local` resolver-specific path は今回未確認。mDNS / multicast local traffic は BPF local map の対象になり得る。 |
| "WebViews inherit permission state from host app" | 公式文書で確認。AOSP 個別 WebView path は未確認だが、host app UID に基づく packet enforcement と整合する。 |
| "DNS server ... port 53 exception" | AOSP `ConnectivityService.addLocalDnsesToBpfMap()` は local DNS server に UDP/TCP 53 allow rule を追加する。AOSP では TCP 853 も allow。 |
| "Output Switcher ... won't need local network permissions" | 公式文書で確認。AOSP `MediaRouter2ServiceImpl` に local network compat workaround があるが、Output Switcher UI flow の完全な exception path は今回未確認。 |
| "Many media casting scenarios..." | 公式文書で確認。AOSP MediaRouter path には `ACCESS_LOCAL_NETWORK` / `RESTRICT_LOCAL_NETWORK` compatibility handling が見えるが、25Q4 future guidance は未確認。 |

<a id="facts"></a>

#### 事実

##### Current impact gate は opt-in compat flag である

Reviewed source:

- `packages/modules/Connectivity/framework/src/android/net/connectivity/ConnectivityCompatChanges.java`
- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`

Android 16 r4 では `RESTRICT_LOCAL_NETWORK = 365139289L` が定義されている。

- `@ChangeId`
- `@EnabledAfter(targetSdkVersion = 36)`
- comment: apps targeting a release after V will require permissions to access the local network
- TODO: target SDK version が finalized されたら更新する

`PermissionMonitor.Dependencies.shouldEnforceLocalNetRestrictions(uid)` は `BpfNetMaps.isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)` の両方を要求する。

AOSP source context:

- 入口 / 呼出元: package install / permission change 時の `setLocalNetworkPermissions(uid, packageName)`。
- Why relevant: current opt-in phase でどの UID を local network block map に入れるかを決める。
- Baseline Android behavior: Android 15 r36 には `RESTRICT_LOCAL_NETWORK` と local network BPF maps は確認できない。
- Target Android behavior: Android 16 r4 には compat change と BPF infrastructure が追加されている。
- Diff kind: added behavior / opt-in gate / future target gate。
- Applicability support: targetSdkVersion 36 だけでは default-enabled ではなく、current impact は compat flag force-enable が必要。

##### Current opt-in restore access は `NEARBY_WIFI_DEVICES` grant に依存する

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`
- `frameworks-base/services/core/java/com/android/server/media/MediaRouter2ServiceImpl.java` at `android-16.0.0_r4`

`PermissionMonitor.setLocalNetworkPermissions(...)` は `NEARBY_WIFI_DEVICES` を `checkPermissionForPreflight` する。

- granted: UID を `local_net_blocked_uid_map` から削除する。
- denied / missing: UID を `local_net_blocked_uid_map` に追加する。
- SDK sandbox UID は runtime permission を持てないため block map に追加される。

`MediaRouter2ServiceImpl.permissionAllowedForAppCompat("android.permission.ACCESS_LOCAL_NETWORK")` は Change ID `365139289L` が disabled の UID では permission satisfied と扱い、enabled の UID では `NEARBY_WIFI_DEVICES` grant を確認する。この method は temporary workaround とコメントされている。

解釈:

- Android 16 current opt-in phase では、future `ACCESS_LOCAL_NETWORK` ではなく `NEARBY_WIFI_DEVICES` によって access restore が行われる。
- `NEARBY_WIFI_DEVICES` denied / missing の状態で opt-in すると、LAN traffic が fail し得る。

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

`access_local_network_permission_enabled` flag の description は、この flag が new `ACCESS_LOCAL_NETWORK` runtime permission を enable し、local network protection で `NEARBY_WIFI_DEVICES` を置き換えると説明する。

`AppOpsManager` には `OP_ACCESS_LOCAL_NETWORK` / `OPSTR_ACCESS_LOCAL_NETWORK` と AppOpInfo が追加され、flag enabled 時に `Manifest.permission.ACCESS_LOCAL_NETWORK` に紐づく。

Android 15 r36 では `ACCESS_LOCAL_NETWORK` は確認できない。

##### Networking stack 深部の enforcement は BPF packet path にある

Reviewed source:

- `packages/modules/Connectivity/bpf/progs/netd.c`

Android 16 r4 では次の BPF maps が追加されている。

- `local_net_access_map`
- `local_net_blocked_uid_map`
- both gated by `BPFLOADER_MAINLINE_25Q2_VERSION`

`should_block_local_network_packets(...)` は次を行う。

- system UID は block しない。
- UID が `local_net_blocked_uid_map` にいない場合は block しない。
- IPv4 / IPv6 packet から remote IP を取得する。
- TCP / UDP / DCCP / UDPLITE / SCTP の remote port を抽出する。
- `local_net_access_map` で local access が allowed でない場合に block 判定を返す。

`bpf_traffic_account(...)` は `SDK_LEVEL_IS_AT_LEAST(lvl, 25Q2)` かつまだ drop されていない packet について `should_block_local_network_packets(...)` を呼び、true なら `DROP` にする。

解釈:

- Enforcement point は Java/Kotlin API や native API の上位層ではなく、BPF の packet path である。
- そのため native sockets、managed sockets、OkHttp、Cronet、WebView など、host app UID から出る traffic は同じ UID / address / protocol 判定に乗り得る。

##### TCP / UDP / ingress / egress の扱い

AOSP `netd.c` は egress / ingress の両方で packet owner / remote endpoint を見ており、TCP / UDP を含む L4 protocol と remote port を抽出する。公式文書の次の影響範囲と整合する。

- outgoing TCP connection
- incoming TCP connection
- UDP unicast send / receive
- UDP multicast send / receive
- UDP broadcast send / receive

ただし、Java の `Socket.connect()` / `DatagramSocket.send()` / native `sendto()` から具体的 errno に変換される全 path は今回の AOSP evidence では完全追跡していない。公式 Errors section は `sendto failed: EPERM` と `sendto failed: ECONNABORTED` を例示している。

##### Local network definition は AOSP map population と整合する

Reviewed source:

- `packages/modules/Connectivity/staticlibs/framework/com/android/net/module/util/NetworkStackConstants.java`
- `packages/modules/Connectivity/service/src/com/android/server/ConnectivityService.java`

`IPV4_LOCAL_PREFIXES`:

- `169.254.0.0/16`
- `100.64.0.0/10`
- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`

`MULTICAST_AND_BROADCAST_PREFIXES`:

- `224.0.0.0/4`
- `ff00::/8`
- `255.255.255.255/32`

`ConnectivityService.getLocalNetworkPrefixesForAddress(...)` は、IPv6 では prefix length が 0 でなければ local prefix として扱い、IPv4 では `IPV4_LOCAL_PREFIXES` に含まれる prefix を返す。

`ConnectivityService.addLocalAddressesToBpfMap(...)` は 25Q2 以降で local prefixes を `local_net_access_map` に deny rule として追加する。

解釈:

- Wi-Fi / Ethernet 上の local address、private IPv4、CGNAT、link-local、multicast、broadcast は BPF map に入る対象になる。
- Cellular WWAN / VPN exclusion logic の完全な call path は今回深掘りしていないが、BPF map population は interface / LinkProperties に紐づくため、local network として map に入った interface / prefix が impact の中心になる。

##### DNS port 53 exception は AOSP で確認できる

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/ConnectivityService.java`
- Method: `addLocalDnsesToBpfMap(...)`

Local DNS server が local prefix 内にある場合、AOSP は次を allow rule として `local_net_access_map` に追加する。

- UDP port 53
- TCP port 53
- TCP port 853

公式 Impact section は port 53 exception を述べる。AOSP r4 では DNS over TLS の TCP 853 も allow rule として実装されている。

##### NsdManager は current opt-in phase と future enforcement で分ける

公式 Impact section は NsdManager を影響対象に挙げる。一方、Developer Guidance section は、NsdManager のように app process 外で local network operations を行う API は current opt-in phase では影響されないと述べる。

AOSP根拠:

- Current opt-in enforcement は app UID を `local_net_blocked_uid_map` に入れ、packet path の UID を見て drop する。
- app process 自身の socket traffic は直接対象になり得る。
- system service / daemon 側で local network operation が行われる場合、current opt-in phase の app UID packet block とは別扱いになり得る。

解釈:

- NsdManager は future enforcement で permission guard が必要になる影響候補として扱う。
- Current opt-in testing で NsdManager が fail しない場合でも、future enforcement の非影響を意味しない。

##### WebView / OkHttp / Cronet は host app UID による共通 enforcement と整合する

公式文書は、WebView local network traffic は host app permission state を継承し、Cronet / OkHttp など networking libraries も対象になると述べる。

AOSP根拠:

- BPF enforcement は API library 名ではなく packet / UID / remote address / protocol / port で判定する。
- Host app UID が `local_net_blocked_uid_map` に入ると、その UID から出る networking library traffic は同じ判定に乗り得る。

Limit:

- WebView 内部が host app permission state を参照する個別 code path は今回未確認。
- Cronet / OkHttp 個別実装は AOSP platform 外または library 側に属するため、AOSP evidence は共通 packet path による推論である。

<a id="output-switcher--media-casting"></a>

##### 出力先切替とメディアキャスト

公式文書は、Output Switcher を in-app picker として使う app は local network permission 不要、多くの media casting scenarios は影響を受ける、と述べる。

AOSP根拠:

- `MediaRouter2ServiceImpl.permissionAllowedForAppCompat(...)` に `android.permission.ACCESS_LOCAL_NETWORK` と Change ID `365139289L` を扱う temporary workaround がある。
- Change disabled では permission satisfied、Change enabled では `NEARBY_WIFI_DEVICES` grant を確認する。

解釈:

- Media routing / casting 周辺に Local Network Permission transition が関係していることは確認できる。
- Output Switcher exception の complete UI / system-mediated picker path と 25Q4 future guidance は Android 16 r4 evidence だけでは未確認。

<a id="observations"></a>

#### 観察

##### Current impact は "opt-in した app" に限定される

Android 16 / targetSdkVersion 35 または 36 の app が、`RESTRICT_LOCAL_NETWORK` disabled のまま通常実行される場合、AOSP evidence では current LNP restriction は有効にならない。Impact section の "only the apps that opt in will be affected" は AOSP gate と整合する。

##### targetSdkVersion 36 化だけでは current LNP impact は発生しない

`RESTRICT_LOCAL_NETWORK` は Android 16 r4 で `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。したがって、customer-facing explanation では target 36 化だけの影響として説明しない。

##### API layer ではなく packet / UID layer の影響として説明するのが実装に近い

AOSP の core enforcement は BPF packet path で、UID と local address / protocol / port に基づく。したがって、native socket / Java socket / OkHttp / Cronet / WebView という API 名は「異なる入口」だが、実装上は同じ packet-level gate に合流する可能性がある。

##### Impact section の NsdManager 記述は future enforcement と current opt-in phase で読み分ける

NsdManager は公式 Impact section では影響対象だが、current opt-in guidance では app process 外 operation は影響されないとされる。レポートでは「current opt-in では限定的、future enforcement では影響候補」と分ける。

<a id="hypotheses"></a>

#### 仮説

- Future enforcement では `ACCESS_LOCAL_NETWORK` が `NEARBY_WIFI_DEVICES` を置き換え、local network access の final runtime permission になる可能性が高い。
- Future enforcement では current opt-in phase で直接 fail しない NsdManager など framework-level APIs にも permission guard が広がる可能性がある。
- Output Switcher は system-mediated flow として direct LAN discovery permission を app に要求しない設計へ誘導される可能性がある。
- Casting app は direct discovery / control traffic を自前で行う場合と、system picker / future APIs を使う場合で permission need が分かれる可能性がある。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts-1"></a>

##### 事実

- 公式 Impact section は current stage を opt-in feature と説明する。
- Android 16 r4 AOSP には `RESTRICT_LOCAL_NETWORK = 365139289L` が存在する。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- Current opt-in gate は `isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`。
- Current opt-in restore access は `NEARBY_WIFI_DEVICES` grant で判定される。
- Android 16 r4 AOSP には BPF `local_net_access_map` / `local_net_blocked_uid_map` と packet drop path がある。
- Android 16 r4 AOSP には future `ACCESS_LOCAL_NETWORK` permission / AppOp がある。

<a id="observations-1"></a>

##### 観察

- Android 16 OS update だけ、または targetSdkVersion 36 化だけでは、current LNP impact は default で発生しない。
- Impact は app UID packet が local network address に向かうか、local network address から来るかで決まるため、API layer を横断する。
- NsdManager は current opt-in phase と future enforcement で影響の読み分けが必要。
- DNS port 53 exception は AOSP allow rule で確認でき、AOSP では TCP 853 も allow される。

<a id="hypotheses-1"></a>

##### 仮説

- Future enforcement では `ACCESS_LOCAL_NETWORK` が final runtime permission になり、`NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Future enforcement では NsdManager など framework-level local network operations にも permission gate が広がる可能性がある。
- Output Switcher / future casting APIs は、direct LAN permission を app に要求しない system-mediated path として扱われる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- Local Network Permission / Impact は、Android 16 current stage では opt-in testing impact として扱う。
- Current opt-in で影響するのは、`RESTRICT_LOCAL_NETWORK` enabled かつ `NEARBY_WIFI_DEVICES` 未許可の app が、local network traffic を行う場合である。
- BPF packet path による enforcement のため、native / managed sockets、OkHttp、Cronet、WebView など host app UID の local network traffic は横断的に影響し得る。
- Android 16 / targetSdkVersion 36 だけでは current restriction は default-enabled ではない。
- Future enforcement に備え、LAN-dependent features は permission denial / revocation を前提に設計する必要がある。

### 調査情報と参照

#### 調査メタデータ

- Androidバージョン: Android 16
- Version directory: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- Behavior Change section: Local Network Permission / Impact
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#impact
- Official documentation category: Privacy
- Report output file: `android16/behavior-changes/target/privacy/local-network-permission-impact.md`
- Summary output file: `android16/summaries/target/privacy/local-network-permission-impact-summary.md`
- 適用条件分類: `OPT_IN_ONLY`
- 信頼度: High


Classification note: Impact セクションは Android 16 targeting apps ページにあるが、本文は current stage を opt-in feature と明記している。AOSP `android-16.0.0_r4` の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。現在の影響は `RESTRICT_LOCAL_NETWORK` force-enable に依存するため、`OPT_IN_ONLY` を primary label とし、current opt-in / future enforcement / permission-gated behavior を追加条件として記録する。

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

[関連要約](../../../summaries/target/privacy/local-network-permission-impact-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Androidバージョン: Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#impact
- カテゴリ: Privacy
- Parent section: Local Network Permission
- 主レポート: `android16/behavior-changes/target/privacy/local-network-permission-impact.md`

<a id="facts-2"></a>

#### 事実

- Current opt-in gate は `isAtLeast25Q2()` と `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`。
- Current restore access は `NEARBY_WIFI_DEVICES` grant。
- Android 16 r4 には `local_net_access_map` / `local_net_blocked_uid_map` と BPF drop path がある。
- BPF path は TCP / UDP を含む L4 protocol と remote port を抽出する。
- Android 16 r4 には future `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp がある。
- DNS local server port 53 は exception。AOSP では TCP 853 も allow rule がある。

<a id="observations-2"></a>

#### 観察

- Android 16 OS update だけ、または targetSdkVersion 36 化だけでは、current impact は default で発生しない。
- raw sockets / native sockets / managed sockets / OkHttp / Cronet / WebView は、host app UID の packet として同じ BPF gate に乗り得る。
- NsdManager は Impact section では影響対象だが、current opt-in guidance では app process 外 operation は影響されないため、future enforcement と分けて説明する。
- Output Switcher は公式文書上 exception。Direct media casting discovery は影響候補。

<a id="hypotheses-2"></a>

#### 仮説

- Future enforcement では `ACCESS_LOCAL_NETWORK` が `NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Future enforcement では NsdManager など framework-level local network operations にも permission gate が広がる可能性がある。
- Casting は Output Switcher / future APIs と direct LAN discovery で permission need が分かれる可能性がある。

#### 期待挙動

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / flag disabled | 従来どおり |
| Android 16 / targetSdkVersion 36 / flag disabled | 従来どおり。target 36 固有の current enforcement はない |
| Android 16 / flag enabled / NEARBY_WIFI_DEVICES granted | local network access restored |
| Android 16 / flag enabled / NEARBY_WIFI_DEVICES denied | LAN traffic が fail し得る |
| Outbound / inbound TCP LAN | opt-in + permission denied なら fail し得る |
| UDP unicast / multicast / broadcast | opt-in + permission denied なら fail し得る |
| Internet request | local address でなければ影響しない想定 |
| DNS local server port 53 | exception |
| NsdManager during opt-in | 公式 guidance 上、app process 外 operation は影響なし |
| WebView / OkHttp / Cronet / native socket | host app UID の local traffic として影響し得る |
| Output Switcher | 公式文書上 permission 不要 |
| Future enforcement / permission denied | outbound LAN / inbound LAN は fail、Internet は work |

<a id="test-focus"></a>

#### 検証観点

- Android 16 / targetSdkVersion 35 vs 36
- `RESTRICT_LOCAL_NETWORK` enabled / disabled
- reboot 有無
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked
- outbound / inbound TCP LAN
- UDP unicast / multicast / broadcast
- mDNS / SSDP / `.local`
- NsdManager opt-in phase
- WebView / OkHttp / Cronet / native socket
- DNS port 53 / 853
- Output Switcher / media casting
- Wi-Fi / Ethernet vs cellular / VPN
- user denial / revocation UX

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](local-network-permission-impact.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

<a id="developer-action-candidates"></a>

#### 対応候補

- LAN access 箇所を棚卸しする。
- mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access を確認する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable してテストする。
- `NEARBY_WIFI_DEVICES` grant / deny / revoke の差を確認する。
- `EPERM` / `ECONNABORTED` / connection failure を graceful に扱う。
- Future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission の request / denial / revocation UX に備える。

</details>
