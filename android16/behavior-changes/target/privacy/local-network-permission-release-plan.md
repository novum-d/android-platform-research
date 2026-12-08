<a id="local-network-permission---release-plan"></a>

<a id="ローカルネットワーク権限---release-plan"></a>

# ローカルネットワーク権限 - リリース計画

## 結論と対応

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。

- 主分類: OPT_IN_ONLY
- 信頼度: High
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- implicit LAN access の棚卸しを行う。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

### 主な未確認・制約

- 将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android16時点はopt-inでありtarget36だけでは既定強制しない。 365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。
- Android16のopt-in試験はアプリ自身の通信が対象。NsdManager等のアプリ外プロセス経由の操作は、このopt-in制限の影響を受けないという公式の範囲を維持する。

### OS更新・targetSdkVersion・Compat条件

365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- implicit LAN access の棚卸しを行う。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-15.0.0_r36` の期待挙動: Android15 r36には365139289の定義がない。r4で追加された同変更は@Disabledであり、比較元・比較先の差から「target37なら自動強制される」と推定できるtargetゲートは存在しない。
- 比較先・旧target（35）の期待挙動: Android16／targetSdkVersion 35では明示opt-inの検証段階として扱う。対応基盤と権限状態を揃えた検証は可能だが、OS更新のみの既定強制とはしない。
- 比較先・新target（36）の期待挙動: Android16／targetSdkVersion 36でも@Disabledの検証段階であり、target36化だけでは強制されない。後続OSでの強制条件・権限名はその版の公式文書と実装に基づいて確認し、Android16タグから将来の適用時期を確定しない。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。
- EPERM/ECONNABORTEDは公式例で、packet dropから個別API例外まで実測していない。IPv6 Thread/multiple subnet最終意味・製品flag/OEM状態とsystem picker連携は別確認。将来target37の実装はAndroid17の別調査で確認する。
- 今回の再検証では実機・ビルド・unit testを実行していない。提示した挙動は公式/AOSPからのExpectedでありObservedではない。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Release plan](https://developer.android.com/about/versions/16/behavior-changes-16#release-plan)
- 検証対象の説明: 25Q2と26Q2にまたがる段階導入で、初期opt-in後のAndroidリリースで強制する計画を説明する。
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

比較元で確認した挙動: Android15 r36には365139289の定義がない。r4で追加された同変更は@Disabledであり、比較元・比較先の差から「target37なら自動強制される」と推定できるtargetゲートは存在しない。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「365139289 RESTRICT_LOCAL_NETWORKは@Disabled。target35/36どちらもSDK更新だけでは有効化されない。25Q2+明示compat enable+reboot+NEARBY_WIFI_DEVICES未許可時にUID block mapへ追加。」であり、分類 `OPT_IN_ONLY` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。 信頼度はHigh。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 15 → Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 要約: [ローカルネットワーク権限 - リリース計画の要約](../../../summaries/target/privacy/local-network-permission-release-plan-summary.md)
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

Local Network Permission の Release plan は、Android 16 / targetSdkVersion 36 で即時 default enforcement される変更ではなく、25Q2 opt-in testing と later Android release enforcement への移行計画として扱う。

Android 16 r4 AOSP には `RESTRICT_LOCAL_NETWORK` compat change、25Q2 BPF enforcement infrastructure、future `ACCESS_LOCAL_NETWORK` permission / AppOp が存在する。ただし `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。current stage で影響するのは `RESTRICT_LOCAL_NETWORK` を明示的に enable した app である。

- 主分類: `OPT_IN_ONLY`
- 信頼度: High

#### 最初に確認する対応候補

- implicit LAN access の棚卸しを行う。

- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。

- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- 将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。

### 対象条件と影響

<a id="applicability-classification"></a>

#### 適用条件分類

主分類: `OPT_IN_ONLY`

理由:

- Release plan は Android 16 current opt-in behavior と future release enforcement をまたぐ計画である。Android 16 current impact は `OPT_IN_ONLY` に分類し、future enforcement は別 release の再確認事項として扱う。
- Android 16 r4 の current developer testing は `RESTRICT_LOCAL_NETWORK` compat flag force-enable に依存する。
- `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` で、targetSdkVersion 36 では default-enabled ではない。
- Future permission enforcement は公式文書と AOSP infrastructure で方向性を確認できるが、final release / target gate / permission UX は未確定。

Compat framework:

- 変更名: `RESTRICT_LOCAL_NETWORK`
- Change ID: `365139289L`
- AOSP default state in Android 16 r4: `@EnabledAfter(targetSdkVersion = 36)`
- Android 16 / targetSdkVersion 36: default では有効化されない
- Android 16 / targetSdkVersion 35: default では有効化されない
- Force-enable / force-disable: `adb shell am compat enable|disable RESTRICT_LOCAL_NETWORK <package>` による opt-in testing が公式 guidance と一致する。

実質適用条件 current opt-in:

- 25Q2 Beta 3 以降相当の build / `isAtLeast25Q2()`
- package に `RESTRICT_LOCAL_NETWORK` compat flag enabled
- app UID が `NEARBY_WIFI_DEVICES` を grant されていない
- app process から local network address へ packet を送受信する

実質適用条件 future enforcement:

- later Android release で local network protection enforcement が有効
- app が implicit LAN access に依存する
- user が new local network permission を deny / revoke する、または app が permission を request / handle しない
- final permission / targetSdk / rollout gate は future evidence が必要

<a id="expected-behavior-matrix"></a>

#### 期待挙動の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 | default では local network restriction は無効。`RESTRICT_LOCAL_NETWORK` force-enable なら opt-in 影響あり |
| Android 16 / targetSdkVersion 36 | target 35 と同様。r4 evidence では targetSdkVersion 36 だけでは default enforcement されない |
| Android 15 / targetSdkVersion 36 | Android 16 の `RESTRICT_LOCAL_NETWORK` / BPF local network block infrastructure は確認できない |

<a id="release-plan-matrix"></a>

#### リリース計画の比較

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり。implicit LAN access は原則維持 |
| Android 16 / targetSdkVersion 35 / RESTRICT_LOCAL_NETWORK enabled | `NEARBY_WIFI_DEVICES` 未許可なら current opt-in restriction が発生し得る |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK disabled | 従来どおり。target 36 化だけでは current restriction は有効化されない |
| Android 16 / targetSdkVersion 36 / RESTRICT_LOCAL_NETWORK enabled | target 35 と同様に opt-in restriction が発生し得る |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared and granted | current opt-in phase では local network access が restored される |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES declared but denied | current opt-in phase では app UID の LAN traffic が fail し得る |
| Android 16 / targetSdkVersion 36 / NEARBY_WIFI_DEVICES not declared | grant できず、opt-in testing では LAN traffic が fail し得る |
| Android 16 / current 25Q2 opt-in phase | dependency discovery / feedback / migration preparation の期間 |
| Future enforcement / permission granted | outbound LAN / inbound LAN / Internet が work する想定 |
| Future enforcement / permission denied | outbound LAN / inbound LAN は fail、Internet は work する想定 |
| Future enforcement / permission revoked after initial grant | LAN-dependent features は runtime degradation / fallback が必要 |
| Android 15 / targetSdkVersion 36 | Android 16 LNP opt-in infrastructure は未確認 |
| App uses implicit LAN access | 25Q2 opt-in で依存箇所を検出し、future permission guard が必要 |
| App updates LAN scenarios to request permission | future enforcement 時の user denial / revocation handling が可能になる |
| App handles user rejection / revocation | LAN 機能を graceful degradation できる |
| App does not handle user rejection / revocation | future enforcement 時に discovery / casting / device setup などが失敗し得る |
| App uses NsdManager during opt-in phase | 公式文書上、app process 外 operation は opt-in phase では影響されない |
| App uses raw sockets during opt-in phase | app UID packet として BPF restriction の対象になり得る |
| App uses WebView / OkHttp / Cronet LAN access | host app UID / permission state による影響を受け得る |
| Media casting scenario before future guidance | 多くの casting scenario は影響候補。25Q4 guidance / future API を追跡する |
| Output Switcher in-app picker | 公式文書上、local network permission は不要 |

<a id="customer-facing-impact"></a>

#### 顧客への影響

Android 16 へ OS update しただけ:

- Release plan evidence では、current phase は opt-in であり、通常 app に default enforcement はかからない。

targetSdkVersion 36 化:

- AOSP r4 の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- target 36 化だけで local network access が失敗するとは説明しない。

25Q2 opt-in testing:

- `adb shell am compat enable RESTRICT_LOCAL_NETWORK <package>` と reboot 後、`NEARBY_WIFI_DEVICES` 未許可の app は LAN traffic が fail し得る。
- これは future enforcement に備えて implicit LAN dependency を見つけるための testing impact である。

Future enforcement:

- later Android release では new Nearby devices permission group permission により local network access が guarded になる見込み。
- user denial / revocation に備え、LAN-dependent feature は permission rationale、settings flow、fallback、feature degradation を設計する必要がある。

<a id="impacted-app-categories"></a>

#### 影響するアプリの種類

影響対象候補:

- implicit local network access に依存するアプリ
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

影響が限定的な対象:

- local network access を行わないアプリ
- Internet endpoint のみへ通信するアプリ
- cellular WWAN / VPN のみを扱い LAN address へ直接通信しないアプリ
- Output Switcher in-app picker のみで casting selection が完結するアプリ

### 対応と検証

<a id="recommended-action-candidates"></a>

#### 対応候補

- implicit LAN access の棚卸しを行う。
- mDNS / SSDP / NSD / `.local` / LAN IP literals / UDP multicast / broadcast / TCP server / WebView LAN access を検索する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable し、reboot 後に local network scenarios を実行する。
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked の状態差を確認する。
- future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission に備え、permission request、denied / revoked UX、Settings 導線を設計する。
- LAN access 失敗時の `EPERM` / `ECONNABORTED` / connection failure を feature-specific に graceful handling する。
- casting は Output Switcher / future system-mediated API で permission prompt を避けられるか、direct LAN permission が必要かを分ける。
- 25Q4 casting guidance と 26Q2 / later enforcement evidence を継続監視する。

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
- 将来 new Nearby devices permission / `ACCESS_LOCAL_NETWORK` が有効な build での grant / deny / revoke
- implicit LAN access の棚卸し結果
- user rejection / revocation UX
- permission rationale / settings flow
- graceful fallback / feature degradation
- mDNS / SSDP discovery
- NsdManager discovery / registration / resolution
- WebView LAN resource access
- OkHttp / Cronet LAN request
- native socket LAN request
- Output Switcher
- media casting discovery and playback initiation
- existing user upgrade path
- CI / manual test with local network devices

<a id="missing-evidence--follow-up"></a>

#### 不足している根拠と追加確認

- Official compat framework changes page 上の `RESTRICT_LOCAL_NETWORK` 掲載有無と default state。
- Future release tag での final targetSdkVersion gate。
- Future new permission の final group / prompt UI / revocation behavior。
- NsdManager など framework-level local network operations の future enforcement path。
- 25Q4 casting guidance / APIs。

### 調査の根拠

<a id="official-documentation-review"></a>

#### 公式ドキュメント確認

2026-07-03 に公式ドキュメントの `#release-plan` 周辺を再確認した。対象ページは `Last updated 2026-07-01 UTC` と表示されていた。

確認した公式記述:

- Local Network Protections project は、local network access を new runtime permission behind に置くことで user privacy を保護する。
- 変更は 25Q2 と 26Q2 の 2 release に分けて deploy される。
- 25Q2 guidance に従い feedback を共有することが重要である。理由は、protections が later Android release で enforced されるため。
- implicit local network access に依存する scenarios は guidance に沿って更新が必要になる。
- developers は new permission の user rejection / revocation に備える必要がある。
- current stage では LNP は opt-in feature であり、opt in した app だけが影響を受ける。
- Developer Guidance では、25Q2 Beta 3 以降 build、`adb shell am compat enable RESTRICT_LOCAL_NETWORK <package_name>`、device reboot により opt-in する。
- current opt-in phase で access restore するには `NEARBY_WIFI_DEVICES` を宣言し grant する。
- future Android release では Nearby devices permission group の new permission で guard される。

依頼文の Original statements / Applicability details と公式本文に実質差分はない。ただし、公式文書は Android 16 targeting apps ページに掲載されている一方で、Release plan 本文は current stage を opt-in と明記しているため、targetSdkVersion 36 化だけの影響として扱わない。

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

- `frameworks-base` checkout は clean であることを確認した。
- `frameworks-base` に `android-15.0.0_r36` / `android-16.0.0_r4` tag が存在することを確認した。
- `packages/modules/Connectivity` checkout は clean であることを確認した。
- `packages/modules/Connectivity` に `android-15.0.0_r36` / `android-16.0.0_r4` tag が存在することを確認した。
- `frameworks-base` working tree と tag 内容に差がある可能性を避けるため、`ACCESS_LOCAL_NETWORK` evidence は `git show android-16.0.0_r4:<path>` で tag から直接確認した。

<a id="original-statements-verification"></a>

#### 公式記述の検証

| Original statement | 検証 |
|---|---|
| "This change will be deployed between two releases, 25Q2 and 26Q2 respectively." | 公式文書で確認。AOSP では 25Q2 gate に対応する `BPFLOADER_MAINLINE_25Q2_VERSION` / `BpfNetMaps.isAtLeast25Q2()` / `SdkUtil.isAtLeast25Q2()` が確認できる。26Q2 enforcement の完成形は Android 16 r4 では未確定。 |
| "developers follow this guidance for 25Q2 and share feedback..." | 公式文書で確認。AOSP では `RESTRICT_LOCAL_NETWORK` compat change と BPF infrastructure が 25Q2 opt-in testing を可能にする根拠になる。feedback channel 自体は AOSP code path では確認対象外。 |
| "protections will be enforced at a later Android release" | 公式文書で確認。AOSP `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` かつ TODO 付きで、Android 16 target 36 ではなく future target / later release を示す evidence と整合する。 |
| "update scenarios which depend on implicit local network access" | 公式文書で確認。AOSP BPF path は app UID の local network packets を drop できるため、implicit LAN access は将来 permission guarded になる前提で棚卸しが必要。 |
| "prepare for user rejection and revocation of the new permission" | 公式文書で確認。Android 16 r4 には `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp が追加されているが、current opt-in restore は `NEARBY_WIFI_DEVICES`。future permission UX は未確定。 |
| "Local Network Protections ... new runtime permission" | 公式文書で確認。Android 16 r4 `frameworks-base` tag には flagged `ACCESS_LOCAL_NETWORK` dangerous permission と AppOp がある。 |
| "At the current stage, LNP is an opt-in feature..." | 公式文書で確認。AOSP `PermissionMonitor` は `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)` を current enforcement gate として使う。 |

<a id="facts"></a>

#### 事実

##### `RESTRICT_LOCAL_NETWORK` は Android 16 r4 に存在するが targetSdkVersion 36 では default-enabled ではない

Reviewed source:

- `packages/modules/Connectivity/framework/src/android/net/connectivity/ConnectivityCompatChanges.java`
- Symbol: `RESTRICT_LOCAL_NETWORK = 365139289L`

Android 16 `android-16.0.0_r4` では次が定義されている。

- `@ChangeId`
- `@EnabledAfter(targetSdkVersion = 36)`
- `public static final long RESTRICT_LOCAL_NETWORK = 365139289L`
- comment: apps targeting a release after V will require permissions to access the local network
- TODO: target SDK version が finalized されたら更新する

Android 15 `android-15.0.0_r36` では `RESTRICT_LOCAL_NETWORK` は確認できない。

AOSP source context:

- 入口 / 呼出元: `PermissionMonitor.Dependencies.shouldEnforceLocalNetRestrictions(uid)`
- Why relevant: current opt-in と future default enforcement の gate になる compat change。
- Baseline Android behavior: Android 15 にはこの compat change がない。
- Target Android behavior: Android 16 r4 には compat change があるが、targetSdkVersion 36 では default-enabled ではない。
- Diff kind: added behavior / future target gate / opt-in capable compat change。
- Applicability support: Android 16 / targetSdkVersion 36 の自動適用ではなく、current phase は force-enable opt-in。future release では target 36 より後の target SDK gate になる可能性がある。

##### Current opt-in gate は 25Q2 build 条件と compat flag 条件の組み合わせ

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`
- Method: `Dependencies.shouldEnforceLocalNetRestrictions(int uid)`

`shouldEnforceLocalNetRestrictions(uid)` は次の両方を要求する。

- `BpfNetMaps.isAtLeast25Q2()`
- `CompatChanges.isChangeEnabled(RESTRICT_LOCAL_NETWORK, uid)`

このため、Android 16 r4 の current testing behavior は、OS が 25Q2 相当であることに加え、package に対して `RESTRICT_LOCAL_NETWORK` が enabled であることを必要とする。

Reviewed source:

- `packages/modules/Connectivity/staticlibs/framework/com/android/net/module/util/SdkUtil.java`
- Method: `isAtLeast25Q2()`

`isAtLeast25Q2()` は `SDK_INT >= 36` または `SDK_INT == 35 && CODENAME == "Baklava"` を true とする。公式文書の 25Q2 Beta 3 以降 build 条件と整合する。

##### Current opt-in restore access は `NEARBY_WIFI_DEVICES` grant に依存する

Reviewed source:

- `packages/modules/Connectivity/service/src/com/android/server/connectivity/PermissionMonitor.java`
- Method: `setLocalNetworkPermissions(int uid, String packageName)`

`setLocalNetworkPermissions` は、local network restriction 対象 UID について `PermissionManager.checkPermissionForPreflight(NEARBY_WIFI_DEVICES, AttributionSource)` を確認する。

- `PERMISSION_GRANTED`: `removeUidFromLocalNetBlockMap(uid)`
- not granted: `addUidToLocalNetBlockMap(uid)`
- SDK sandbox UID は runtime permission を持てないため block map に追加される

Reviewed source:

- `frameworks-base/services/core/java/com/android/server/media/MediaRouter2ServiceImpl.java`
- Method: `permissionAllowedForAppCompat(String permission)`

`android.permission.ACCESS_LOCAL_NETWORK` について、Change ID `365139289L` が disabled の UID は permission satisfied と扱う。Change ID が enabled の UID では `Manifest.permission.NEARBY_WIFI_DEVICES` grant を確認する。この method には "temporary workaround" と next release で remove 希望の TODO がある。

解釈:

- Android 16 current opt-in phase では、future permission ではなく `NEARBY_WIFI_DEVICES` が restore access に使われる。
- Release plan の "new permission" は future enforcement 用の計画として扱う必要がある。

##### Android 16 r4 には future `ACCESS_LOCAL_NETWORK` permission / AppOp の基盤がある

Reviewed source:

- `frameworks-base/core/res/AndroidManifest.xml` at `android-16.0.0_r4`
- `frameworks-base/core/api/current.txt` at `android-16.0.0_r4`
- `frameworks-base/core/java/android/permission/flags.aconfig` at `android-16.0.0_r4`
- `frameworks-base/core/java/android/app/AppOpsManager.java` at `android-16.0.0_r4`

Android 16 r4 には `android.permission.ACCESS_LOCAL_NETWORK` が追加されている。

- `@FlaggedApi(android.permission.flags.Flags.FLAG_ACCESS_LOCAL_NETWORK_PERMISSION_ENABLED)`
- `android:permissionGroup="android.permission-group.UNDEFINED"`
- `android:protectionLevel="dangerous"`
- `android:featureFlag="android.permission.flags.access_local_network_permission_enabled"`

`access_local_network_permission_enabled` flag の description は、new `ACCESS_LOCAL_NETWORK` runtime permission を enable し、local network protection で `NEARBY_WIFI_DEVICES` を置き換えると説明する。

`AppOpsManager` には `OP_ACCESS_LOCAL_NETWORK` / `OPSTR_ACCESS_LOCAL_NETWORK` と AppOpInfo が追加され、flag enabled 時に `Manifest.permission.ACCESS_LOCAL_NETWORK` に紐づく。

Android 15 r36 では `ACCESS_LOCAL_NETWORK` permission / AppOp は確認できない。

解釈:

- Future permission enforcement の platform API surface / AppOp infrastructure は Android 16 r4 に入っている。
- ただし current opt-in phase の app restore path は `NEARBY_WIFI_DEVICES` であり、future permission の UI / final gate は Android 16 r4 だけでは確定しない。

##### 25Q2 以降の BPF infrastructure は local network packets を UID 単位で block できる

Reviewed source:

- `packages/modules/Connectivity/bpf/progs/netd.c`
- `packages/modules/Connectivity/service/src/com/android/server/BpfNetMaps.java`

Android 16 r4 `netd.c` では 25Q2 以降用に次の map が追加されている。

- `local_net_access_map`
- `local_net_blocked_uid_map`
- both use `BPFLOADER_MAINLINE_25Q2_VERSION`

`should_block_local_network_packets(...)` は、UID が `local_net_blocked_uid_map` に存在し、remote IP / protocol / port が `local_net_access_map` 上 disallowed なら packet を block する。

`bpf_traffic_account(...)` は `SDK_LEVEL_IS_AT_LEAST(lvl, 25Q2)` かつまだ `DROP` でない packet について `should_block_local_network_packets(...)` を実行し、true なら `DROP` にする。

Android 15 r36 では `local_net_access_map` / `local_net_blocked_uid_map` は確認できない。

解釈:

- 25Q2 opt-in phase の technical enforcement は AOSP 上確認できる。
- この path は socket API 名ではなく UID / packet / local address 判定に基づくため、native socket / managed socket / OkHttp / Cronet / WebView など app UID から出る traffic に横断的に影響し得る。

##### Local network definition と DNS exception は BPF map population に反映されている

Reviewed source:

- `packages/modules/Connectivity/staticlibs/framework/com/android/net/module/util/NetworkStackConstants.java`
- `packages/modules/Connectivity/service/src/com/android/server/ConnectivityService.java`

`IPV4_LOCAL_PREFIXES` は次を含む。

- `169.254.0.0/16`
- `100.64.0.0/10`
- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`

`ConnectivityService` は interface / link property 変化時に local prefixes、multicast / broadcast prefixes を BPF `local_net_access_map` に入れる。DNS server が local prefix 内にある場合、UDP port 53、TCP port 53、TCP port 853 は allow rule として追加される。

解釈:

- Release plan の future permission enforcement は、単なる API-level check ではなく local address definition と exception rule を BPF map に反映する設計になっている。
- 公式文書は port 53 exception を述べるが、AOSP r4 では DNS over TLS の TCP 853 も allow rule として追加される。

##### NsdManager と app process outside operations は current opt-in phase では限定的に扱う

公式文書は、NsdManager など app process 外で local network operation を実行する API は opt-in phase では影響されないと述べる。

AOSP根拠:

- Current opt-in enforcement は app UID を `local_net_blocked_uid_map` に入れ、BPF packet path で socket UID を見る。
- app process 自身の UID から出る packet は block され得る。
- system service / daemon で処理され、app UID の packet として出ない operation は、current opt-in phase の direct socket block とは別扱いになり得る。

NsdManager の full path / daemon UID / future enforcement path は今回の Release plan 調査では深掘りしていない。Release plan 上は、current opt-in と future enforcement を分けるための caveat として扱う。

<a id="observations"></a>

#### 観察

##### Release plan の中心は "Android 16 target 36 で即時 enforcement" ではない

公式文書は Android 16 targeting apps ページにあるが、Release plan 本文は 25Q2 opt-in と later release enforcement を説明している。AOSP r4 の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。

したがって、Android 16 / targetSdkVersion 36 の app が、`RESTRICT_LOCAL_NETWORK` を force-enable していない状態でただちに local network access を失う、とは結論できない。

##### 25Q2 は dependency discovery と feedback の期間

25Q2 phase の実装は、developer が compat flag を enable して local network dependency を検出するためのものと読める。`NEARBY_WIFI_DEVICES` で restore できる現在の挙動は、future permission UX の完全な再現ではなく、developer testing 用の transition mechanism である。

##### Future enforcement は Android 16 r4 evidence だけでは最終仕様として確定できない

Android 16 r4 には `ACCESS_LOCAL_NETWORK` permission / AppOp / BPF infrastructure が入っている。一方で、公式文書は future Android release の new permission と述べ、AOSP には target SDK TODO が残っている。したがって future enforcement は "確度の高い方向性" として説明できるが、final UX / permission group / targetSdk gate / rollout 条件は future tag で再確認が必要である。

##### OS update impact / targetSdk impact / opt-in testing impact / future enforcement impact を分ける必要がある

顧客向けには次を混ぜない。

- Android 16 へ OS update しただけの影響
- targetSdkVersion 36 化しただけの影響
- 25Q2 opt-in testing で `RESTRICT_LOCAL_NETWORK` を enable した時の影響
- future release で runtime permission enforcement が default になった時の影響
- user が future permission を deny / revoke した時の影響

<a id="hypotheses"></a>

#### 仮説

- Android 16 r4 の `@EnabledAfter(targetSdkVersion = 36)` は、API 37 以降など later target で default enforcement する計画を示している可能性がある。ただし TODO が残るため final gate は future tag で再確認が必要。
- `ACCESS_LOCAL_NETWORK` は future runtime permission の最終候補であり、current opt-in phase の `NEARBY_WIFI_DEVICES` は temporary substitute と考えられる。
- BPF `local_net_access_map` / `local_net_blocked_uid_map` は future enforcement でも中核 infrastructure として使われる可能性が高い。
- NsdManager など app process 外 operation は current opt-in phase では direct socket block から外れるが、future enforcement では framework API 側に permission checks が追加される可能性がある。

<a id="facts--observations--hypotheses--conclusions"></a>

#### 事実・観察・仮説・調査上の結論

<a id="facts-1"></a>

##### 事実

- 公式文書は Release plan を 25Q2 と 26Q2 の 2 release deployment と説明する。
- 公式文書は current stage を opt-in feature と説明する。
- Android 16 r4 AOSP には `RESTRICT_LOCAL_NETWORK = 365139289L` が存在する。
- Android 16 r4 AOSP の `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。
- Android 16 r4 AOSP には 25Q2 BPF maps / packet drop path がある。
- Android 16 r4 AOSP には flagged `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp がある。
- Current opt-in restore access は `NEARBY_WIFI_DEVICES` grant で判定される。

<a id="observations-1"></a>

##### 観察

- Release plan は Android 16 / targetSdkVersion 36 の即時必須対応ではなく、25Q2 opt-in testing と future enforcement preparation の説明である。
- Android 16 OS update だけ、または targetSdkVersion 36 化だけで current LNP restriction が default で有効になる evidence はない。
- Future enforcement の infrastructure は Android 16 r4 に存在するが、final permission UX / target gate / rollout は future evidence が必要。

<a id="hypotheses-1"></a>

##### 仮説

- API 37 以降など、targetSdkVersion 36 より後の target で default enforcement される可能性がある。
- `ACCESS_LOCAL_NETWORK` は future new Nearby devices permission として `NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Future enforcement では current opt-in phase で対象外の framework-level operations にも permission gate が広がる可能性がある。

<a id="conclusions"></a>

##### 調査上の結論

- Local Network Permission / Release plan は、Android 16 current stage では opt-in testing behavior として扱う。
- Android 16 / targetSdkVersion 36 だけでは current LNP restriction は default-enabled ではない。
- 25Q2 phase では `RESTRICT_LOCAL_NETWORK` を force-enable して implicit LAN access dependency を見つけ、feedback と migration preparation を行う。
- Future enforcement では user denial / revocation を前提に、LAN-dependent features を permission guarded な workflow に更新する必要がある。
- 顧客向けには「Android 16 で即時破壊」ではなく、「Android 16 で準備・検証し、later release enforcement に備える」と説明するのが適切である。

### 調査情報と参照

#### 調査メタデータ

- Androidバージョン: Android 16
- Version directory: `android16`
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- Behavior Change section: Local Network Permission / Release plan
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#release-plan
- Official documentation category: Privacy
- Report output file: `android16/behavior-changes/target/privacy/local-network-permission-release-plan.md`
- Summary output file: `android16/summaries/target/privacy/local-network-permission-release-plan-summary.md`
- 適用条件分類: `OPT_IN_ONLY`
- 信頼度: High


Classification note: Release plan セクションは、Android 16 時点の default-on behavior ではなく、25Q2 opt-in phase と later Android release enforcement への移行計画を説明している。AOSP `android-16.0.0_r4` では `RESTRICT_LOCAL_NETWORK` は `@EnabledAfter(targetSdkVersion = 36)` であり、targetSdkVersion 36 では default-enabled ではない。現在の developer testing は compat flag force-enable に依存するため、`OPT_IN_ONLY` を primary label とし、opt-in / future enforcement 条件を追加条件として記録する。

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

[関連要約](../../../summaries/target/privacy/local-network-permission-release-plan-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

#### 対象

- Androidバージョン: Android 16
- 比較元タグ: `android-15.0.0_r36`
- 比較先タグ: `android-16.0.0_r4`
- 以前のtargetSdkVersion: 35
- 対象targetSdkVersion: 36
- 公式文書URL: https://developer.android.com/about/versions/16/behavior-changes-16#release-plan
- カテゴリ: Privacy
- Parent section: Local Network Permission
- 主レポート: `android16/behavior-changes/target/privacy/local-network-permission-release-plan.md`

<a id="facts-2"></a>

#### 事実

- Release plan は 25Q2 と 26Q2 の 2 release deployment と説明されている。
- 25Q2 は guidance follow / feedback / implicit LAN dependency discovery の期間。
- Current stage は opt-in feature。
- Opt-in は `adb shell am compat enable RESTRICT_LOCAL_NETWORK <package>` と reboot。
- Current opt-in restore access は `NEARBY_WIFI_DEVICES` grant。
- Android 16 r4 には 25Q2 BPF maps / packet drop path が追加されている。
- Android 16 r4 には flagged `ACCESS_LOCAL_NETWORK` dangerous permission / AppOp が追加されている。

<a id="observations-2"></a>

#### 観察

- Android 16 OS update だけでは current LNP restriction は default で有効にならない。
- targetSdkVersion 36 化だけでも current LNP restriction は default で有効にならない。
- `RESTRICT_LOCAL_NETWORK` を opt-in した場合、`NEARBY_WIFI_DEVICES` 未許可の LAN traffic は fail し得る。
- Future enforcement では user denial / revocation に備えた runtime permission handling が必要になる。

<a id="hypotheses-2"></a>

#### 仮説

- API 37 以降など、targetSdkVersion 36 より後の target で default enforcement される可能性がある。
- `ACCESS_LOCAL_NETWORK` は future new Nearby devices permission として `NEARBY_WIFI_DEVICES` を置き換える可能性が高い。
- Future enforcement では framework-level local network operations にも permission gate が広がる可能性がある。

#### 期待挙動

| 条件 | 期待挙動 |
|---|---|
| Android 16 / targetSdkVersion 35 / flag disabled | 従来どおり |
| Android 16 / targetSdkVersion 36 / flag disabled | 従来どおり。target 36 固有の current enforcement はない |
| Android 16 / targetSdkVersion 36 / flag enabled / NEARBY_WIFI_DEVICES granted | local network access restored |
| Android 16 / targetSdkVersion 36 / flag enabled / NEARBY_WIFI_DEVICES denied | LAN traffic が fail し得る |
| Android 16 / current 25Q2 opt-in phase | dependency discovery / feedback / migration preparation |
| Future enforcement / permission granted | outbound LAN / inbound LAN / Internet が work |
| Future enforcement / permission denied or revoked | outbound LAN / inbound LAN は fail、Internet は work |
| Android 15 / targetSdkVersion 36 | Android 16 LNP BPF infrastructure は未確認 |

<a id="test-focus"></a>

#### 検証観点

- Android 16 / targetSdkVersion 35 vs 36
- `RESTRICT_LOCAL_NETWORK` enabled / disabled
- reboot 有無
- `NEARBY_WIFI_DEVICES` declared / granted / denied / revoked
- implicit LAN access の棚卸し
- mDNS / SSDP / NsdManager / `.local`
- WebView / OkHttp / Cronet / native socket
- Output Switcher / media casting
- user rejection / revocation UX
- graceful fallback / feature degradation

#### 再検証記録（2026-08-22）

- Android 16 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](local-network-permission-release-plan.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

<a id="developer-action-candidates"></a>

#### 対応候補

- implicit LAN access を棚卸しする。
- mDNS / SSDP / NSD / `.local` / LAN IP / UDP multicast / broadcast / TCP server / WebView LAN access を確認する。
- Android 16 25Q2 Beta 3 以降相当 build で `RESTRICT_LOCAL_NETWORK` を enable してテストする。
- `NEARBY_WIFI_DEVICES` grant / deny / revoke の差を確認する。
- future `ACCESS_LOCAL_NETWORK` または new Nearby devices permission の request / denial / revocation UX に備える。
- casting は Output Switcher / future API guidance と direct LAN permission 必要ケースを分ける。

</details>
