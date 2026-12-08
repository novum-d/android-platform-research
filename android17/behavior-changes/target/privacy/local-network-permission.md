

# Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限

## 結論と対応

Android 17でLANへ直接通信するtargetSdkVersion 37以上のアプリは、ACCESS_LOCAL_NETWORKの実行時許可、または用途を満たすシステム選択画面を確認する。r2では旧targetへの暗黙付与条件とBPFでの拒否処理を追加確認した。旧RESTRICT_LOCAL_NETWORK Change IDのannotationだけでtarget37既定有効化を説明しない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium
- 再検証日: 2026-12-08（公式文書・明示タグ間のソース比較）

### 最初に確認する対応候補

- direct access/pickerを整理し、manifest・runtime permission・拒否/取消時のUXを実装する。

### 主な未確認・制約

- 製品・OEM・Mainline構成のflag既定状態と実際の通信エラー観測は未確認。
- 旧MediaRouter参照pathの移管先全体は今回の追加検証範囲に含めず、r1側の根拠と区別する。

全条件は[対象条件と影響](#対象条件と影響)、対応候補と未実施項目は[対応と検証](#対応と検証)を参照する。

## 対象条件と影響

- Android 17・targetSdkVersion 37以上で、LAN探索・接続等の直接アクセスを行う。
- access_local_network_permission_enabled等の製品・module条件と許可状態に依存する。
- 旧targetはINTERNETからのsplit-permissionで暗黙付与される互換があるが、明示宣言・取消し状態は個別に扱う。
- USE_NSD_PICKER_WHEN_NO_LOCAL_NET_PERMISSION=490596785は@EnabledAfter(BAKLAVA)。RESTRICT_LOCAL_NETWORK=365139289は@Disabledのまま。
- 現行公式ではTCPの拒否は通常timeout、UDP等はEPERM等の失敗となる。Android16試験のerrnoを全通信へ一般化しない。NDKのandroid_getnetworkblockedreasonも検出手段候補となる。

### OS更新・targetSdkVersion・Compat条件

INTERNET split-permissionはtargetSdk=37未満へACCESS_LOCAL_NETWORKを暗黙付与（feature flag条件付き）。ConnectivityCompatChanges.RESTRICT_LOCAL_NETWORK=365139289は@Disabled。NSD pickerの490596785は@EnabledAfter(BAKLAVA)。許可bitはPermissionMonitorからBPFへ反映する。

主分類は条件を満たす場合の整理であり、全端末での発現を保証しない。権限、端末・モジュール構成、利用API、プロセス状態の条件を上記と合わせて確認する。

## 対応と検証

- direct access/pickerを整理し、manifest・runtime permission・拒否/取消時のUXを実装する。

### 検証候補と期待結果

同じアプリビルド、targetSdkVersion、端末の役割、初期状態、操作をそろえて比較する。targetSdkVersionを変更する検証はOS更新の比較と分ける。

- 比較元 `android-16.0.0_r4` の期待挙動: Android16r4はRESTRICT_LOCAL_NETWORKを明示有効化するopt-in試験と旧target互換を区別する。Android17のtarget37 runtime permissionを16の標準強制と扱わない。
- 比較先・旧target（36）の期待挙動: Android17/target36はINTERNET split-permissionの旧target互換でACCESS_LOCAL_NETWORK暗黙付与が可能。feature flag・明示宣言・取消しは個別条件。
- 比較先・新target（37）の期待挙動: Android17/target37は同じ旧target互換の対象外で、直接LANアクセスにはruntime許可または用途を満たすsystem pickerを使う。未許可のBPF拒否は通信種別とmodule/flag条件に依存する。
- 条件別確認: 上記の適用条件、例外、Compat/flag状態を記録し、成功・失敗とアプリに届く通知を区別する。
- 観測結果: 未実施。端末・アプリのビルド結果、テスト成功、出荷flagの既定状態を推定しない。

### 残る未確認

- 製品・OEM・Mainline構成のflag既定状態と実際の通信エラー観測は未確認。
- 旧MediaRouter参照pathの移管先全体は今回の追加検証範囲に含めず、r1側の根拠と区別する。
- 実機観測・対象アプリのビルド検証は未実施。以下の挙動は公式文書・AOSPからの期待結果であり、観測結果ではない。

## 調査の根拠

### 公式ドキュメント確認

- 原文の参照先: [Local network permission required for apps targeting Android 17](https://developer.android.com/about/versions/17/behavior-changes-17#local-network-protection-permission)
- 検証対象の説明: target37以上ではACCESS_LOCAL_NETWORKかシステム仲介pickerでLANへアクセスし、旧targetはINTERNET由来の暗黙許可を維持する。
- 公式ページ更新日: 2026-12-04
- 確認日: 2026-12-08。現行セクションを読み直した。過去ページの保存版との逐語差分ではなく、既存レポートの主張と現在の説明を比較した。

### 確認したソース文脈

- `platform/frameworks/base` / `core/res/AndroidManifest.xml` — `ACCESS_LOCAL_NETWORK`。LAN直接アクセス用dangerous permissionの定義。実行時拒否の本体や旧target互換付与は別sourceで確認。
- `platform/frameworks/base` / `services/core/java/com/android/server/permission/PermissionBpfMap.java` — `PermissionBpfMap.setUidsPermissionBits / removeAppId / removeUser`。UIDごとのpermission/app-op bitをBPF mapへ配布する実装向けinterface契約。実体のmap書込み・packet拒否はConnectivity側で確認する。
- `platform/frameworks/base` / `services/core/java/com/android/server/permission/PermissionManagerLocal.java` — `registerBpfMap / unregisterBpfMap`。permission名の順に対応するUID permission bit更新をBPF map実装へ登録するsystem-server内部入口。permission状態伝播とpacket判定の責務を分離する。
- `platform/frameworks/base` / `data/etc/platform.xml` — `INTERNET split-permission targetSdk="37"`。flag有効時、旧targetにはINTERNETからACCESS_LOCAL_NETWORKを暗黙付与。target37以上は同じ旧target互換を持たない。
- `platform/packages/modules/Connectivity` / `framework/src/android/net/connectivity/ConnectivityCompatChanges.java` — `RESTRICT_LOCAL_NETWORK / USE_NSD_PICKER_WHEN_NO_LOCAL_NET_PERMISSION`。365139289はr4/r2とも@Disabledのまま。490596785は@EnabledAfter(BAKLAVA)で未許可時NSD pickerを制御。
- `platform/packages/modules/Connectivity` / `service/src/com/android/server/connectivity/PermissionMonitor.java` — `convertToChunkPermissionBits / PERMISSIONS`。ACCESS_LOCAL_NETWORKの許可bitをkernel用UID permission mapへ変換する。
- `platform/packages/modules/Connectivity` / `bpf/progs/netd.c` — `should_block_local_network_packets / bpf_traffic_account`。local-prefix/host allowlistを調べ、system/rootまたは許可bitありを免除し、他の拒否対象packetをDROPする。

### 差分解釈

Android16 r4は@DisabledのCompatを明示有効化するopt-in試験。Android17 r2はACCESS_LOCAL_NETWORK許可状態をBPF mapへ反映し、旧target暗黙付与をsplit-permissionで分ける。

比較元で確認した挙動: Android16r4はRESTRICT_LOCAL_NETWORKを明示有効化するopt-in試験と旧target互換を区別する。Android17のtarget37 runtime permissionを16の標準強制と扱わない。

Android 17 r1 → r2で再確認した点: frameworks-baseだけでは未確認だったmoduleのCompat定義とBPF拒否を確認。RESTRICT_LOCAL_NETWORKは最終target gateになっておらず、split-permissionとNSD用の新しいgateを区別する。

### 事実

公式説明、上記のファイル・symbol、明示タグ比較を確認した。適用条件は「INTERNET split-permissionはtargetSdk=37未満へACCESS_LOCAL_NETWORKを暗黙付与（feature flag条件付き）。ConnectivityCompatChanges.RESTRICT_LOCAL_NETWORK=365139289は@Disabled。NSD pickerの490596785は@EnabledAfter(BAKLAVA)。許可bitはPermissionMonitorからBPFへ反映する。」であり、分類 `TARGET_SDK_37_CONDITIONAL` の根拠として用いる。

### 観察

ソース取得・比較の結果を、project別の解決済みコミットとコマンドに対応付けた。ソース上の条件分岐の観察であり、実機上のObservedではない。

### 仮説

製品・OEM・Mainline構成のflag既定状態と実際の通信エラー観測は未確認。 ソースだけでは確定できない製品挙動は、端末条件を記録した追加検証で確認する。

### 調査上の結論

Android 17でLANへ直接通信するtargetSdkVersion 37以上のアプリは、ACCESS_LOCAL_NETWORKの実行時許可、または用途を満たすシステム選択画面を確認する。r2では旧targetへの暗黙付与条件とBPFでの拒否処理を追加確認した。旧RESTRICT_LOCAL_NETWORK Change IDのannotationだけでtarget37既定有効化を説明しない。 信頼度はMedium。最終優先度、重大度、リリース可否は所有者の判断を待つ。

## 調査情報と参照

- 調査日: 2026-12-08（技術的再検証）。当初の調査日・過去の根拠は末尾の履歴に保持した。
- 調査対象: Android 16 → Android 17
- 比較元タグ: `android-16.0.0_r4`
- 比較先タグ: `android-17.0.0_r2`
- 要約: [Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限の要約](../../../summaries/target/privacy/local-network-permission-summary.md)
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
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/java/android/app/AppOpsManager.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/res/AndroidManifest.xml
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/res/AndroidManifest.xml
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/pm/permission/DefaultPermissionGrantPolicy.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/pm/permission/DefaultPermissionGrantPolicy.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/permission/PermissionBpfMap.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/permission/PermissionBpfMap.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/permission/PermissionManagerLocal.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/permission/PermissionManagerLocal.java
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- core/api/current.txt
git -C frameworks-base diff --unified=6 android-16.0.0_r4 android-17.0.0_r2 -- services/core/java/com/android/server/SystemConfig.java
git -C frameworks-base diff --unified=6 android-17.0.0_r1 android-17.0.0_r2 -- services/core/java/com/android/server/SystemConfig.java
git -C frameworks-base diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- data/etc/platform.xml
```

#### `platform/packages/modules/Connectivity`

- 公式リモートURL: https://android.googlesource.com/platform/packages/modules/Connectivity
- チェックアウト先: `tmp/aosp-checkouts/Connectivity`
- 比較元タグ・解決済みコミット: `android-16.0.0_r4` → `f930245ec39a510f37a9a7dfaded96d287491a61`
- 比較先タグ・解決済みコミット: `android-17.0.0_r2` → `0aadd7d299818ab59e0b8e231dd280e5bf214e2e`
- 旧比較先タグ・解決済みコミット: `android-17.0.0_r1` → `347fbd34b368d19f0d87e908ea101eed3601a731`
- 作業ツリーの変更リスク: 確認時clean。タグを明示し、作業ツリー差分を証拠に混ぜていない。
- 比較コマンド:

```sh
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- framework/src/android/net/connectivity/ConnectivityCompatChanges.java
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- service/src/com/android/server/connectivity/PermissionMonitor.java
git -C tmp/aosp-checkouts/Connectivity diff --no-ext-diff --no-renames android-16.0.0_r4 android-17.0.0_r2 -- bpf/progs/netd.c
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
- 今回の差分解釈: frameworks-baseだけでは未確認だったmoduleのCompat定義とBPF拒否を確認。RESTRICT_LOCAL_NETWORKは最終target gateになっておらず、split-permissionとNSD用の新しいgateを区別する。
- 実機観測と対象アプリのビルドは未実施。所有者の判断は更新していない。
- 過去の記録は以下に保持する。過去のタグ・条件・未確認は、その調査日時点の記録であり、現在の結論は冒頭から上記の再検証を参照する。

<details>
<summary>前回までの調査記録（技術的再検証前の本文）</summary>

### 結論と対応

Android 17 では、targetSdkVersion 37 以上のアプリが LAN 上の device を discover / connect する場合、新しい `ACCESS_LOCAL_NETWORK` runtime permission、または system-mediated な privacy-preserving picker が必要になる。AOSP `frameworks-base` では、この permission の API / manifest 定義、AppOps、runtime permission policy、permission state を BPF map に配布する仕組み、MediaRouter 経由の互換処理を確認できた。

この変更は local network access を dangerous runtime permission の制御下に置く privacy hardening である。smart home、IoT、casting、mDNS / NSD、`.local` resolution、local endpoint socket などを使うアプリは、targetSdkVersion 37 更新前に access path の棚卸しが必要になる。

信頼度は Medium とする。`frameworks-base` だけで permission infrastructure は十分確認できたが、packet / socket enforcement と targetSdkVersion ゲートの定義本体は connectivity module 側に残るため、High confidence にはしていない。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: Medium

#### 最初に確認する対応候補

- 必須対応候補: local network access 箇所を棚卸しし、system picker path と runtime permission path のどちらを採用するか決める。system picker を使わない direct access は manifest とコードの permission 対応を実装する。

- 対応候補: Android 17 / targetSdkVersion 37 で permission 未許可、許可、取り消し後の動作をテストする。

- 不要な可能性: local network access を行わないアプリ、または system-mediated picker だけで要件を満たすアプリ。

適用条件・例外は[対象条件と影響](#対象条件と影響)、追加の対応・検証は[対応と検証](#対応と検証)を参照する。
#### 主な未確認・制約

- packet / socket制限と`RESTRICT_LOCAL_NETWORK`の定義・既定状態・targetSdkVersionゲートの本体はConnectivity module側の追加確認が必要。
- 2026-08-22の再検証では、実機観測を新規実施していない。

### 対象条件と影響

<a id="分類スナップショットclassification-snapshot"></a>

#### 分類スナップショット

主分類:
- TARGET_SDK_37_CONDITIONAL

公式文書からの適用条件判断:
- 公式文書は、Android 17 / targetSdkVersion 37 以上のアプリでは local network access に `ACCESS_LOCAL_NETWORK` runtime permission、または system-mediated picker が必要になると説明している。
- 追加条件は、アプリが LAN / Wi-Fi / Ethernet などの local network 上の device discovery / connection / socket communication を行うこと。
- AOSP `frameworks-base` では permission 定義、API surface、AppOps、permission policy、BPF permission map への接続、MediaRouter の互換処理を確認できた。
- 一方、local network traffic を実際に拒否する packet / socket enforcement と targetSdkVersion ゲートの本体は connectivity module 側にあると考えられ、`frameworks-base` だけでは High confidence まで上げない。

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | 通常は targetSdkVersion 37 条件が主条件 | 公式文書は Android 17 target changes として説明。`frameworks-base` では MediaRouter が compat change disabled の uid には local network permission を満たした扱いにする互換処理を持つ。 |
| targetSdkVersion 37 以上が必要か | Yes と判断 | 公式文書の対象が targetSdkVersion 37 以上。`MediaRouter2ServiceImpl` の comment は connectivity module の `RESTRICT_LOCAL_NETWORK` ChangeId を参照し、compat change による target gate が存在することを示す。 |
| 追加の実行時条件があるか | ある | local network access、permission grant state、system picker 利用有無、feature flag `access_local_network_permission_enabled`。 |
| Compat Change ID が関係するか | 関係する可能性が高い | `MediaRouter2ServiceImpl` が ChangeId `365139289L` を `RESTRICT_LOCAL_NETWORK` として扱う。ただし ChangeId 定義本体は connectivity module 側で、`frameworks-base` では comment と利用箇所のみ確認。 |

<a id="適用条件分類applicability-classification"></a>

#### 適用条件分類

適用される条件:
- [ ] targetSdkVersion に関係なく Android 17 の全アプリへ適用
- [ ] Android 17 以上かつ targetSdkVersion 37 以上で適用
- [x] targetSdkVersion 37 以上かつ追加の実行時条件を満たす場合に適用
- [ ] Mainline / Google Play system update に依存
- [ ] API 追加のみであり、挙動変更ではない
- [ ] 未確認 / 追加 evidence が必要

必要な実行時条件:
- Androidバージョン: Android 17 以上。
- targetSdkVersion: 37 以上。
- Device / network condition: broadcast-capable interface を持つ local network。AOSP manifest comment は Wi-Fi / Ethernet を例示し、WWAN / VPN を除外している。
- Permission / API condition: `ACCESS_LOCAL_NETWORK` の manifest declaration と runtime grant、または system-mediated picker path。
- App state / process condition: app が local network device discovery / connection / local endpoint access を行う時点。
- Release flag condition: `android.permission.flags.access_local_network_permission_enabled` が有効であること。

Compat framework:
- Change ID: `365139289L`
- 変更名: `RESTRICT_LOCAL_NETWORK`（`MediaRouter2ServiceImpl` の comment による。定義本体は connectivity module 側）
- 既定状態: `frameworks-base` だけでは未確認
- テスト時に切り替え可能か: compat change として扱われるため可能性は高いが、定義本体未確認のため未確定

分類信頼度:
- Medium

分類根拠:
- 公式 Behavior Change 文書は targetSdkVersion 37 以上で mandatory enforcement になると説明している。
- AOSP `core/res/AndroidManifest.xml` に `ACCESS_LOCAL_NETWORK` dangerous permission が追加されている。
- AOSP `AppOpsManager` に `OPSTR_ACCESS_LOCAL_NETWORK` と permission linkage が追加されている。
- AOSP permission policy は `ACCESS_LOCAL_NETWORK` を nearby devices permission set に含める。
- AOSP permission service は `ACCESS_LOCAL_NETWORK` を BPF permission map に流せる permission として扱う。
- `MediaRouter2ServiceImpl` は `RESTRICT_LOCAL_NETWORK` compat change が disabled の uid では local network permission を満たした扱いにする互換処理を持つ。
- ただし実際の network enforcement と ChangeId 定義本体は `frameworks-base` 外の connectivity module 側確認が必要である。

<a id="変更内容what-changed"></a>

#### 変更内容

公式文書上の変更点:
- Android 17 は `ACCESS_LOCAL_NETWORK` runtime permission を導入する。
- targetSdkVersion 37 以上では local network access が default block になり、picker または runtime permission grant が必要になる。
- `ACCESS_LOCAL_NETWORK` は dangerous runtime permission である。AOSP manifest 上の formal な `permissionGroup` は `android.permission-group.UNDEFINED` だが、permission policy / migration / default grant handling では nearby devices 系 permission set に含められる。
- Android 16 では opt-in test が可能だったが、Android 17 target では mandatory enforcement になる。
- system-mediated picker は broad runtime permission prompt を避ける経路であり、`ACCESS_LOCAL_NETWORK` runtime request は direct / persistent local network access 向けの別経路として説明されている。

AOSP で確認した変更点:
- `Manifest.permission.ACCESS_LOCAL_NETWORK` が API surface に追加された。
- `core/res/AndroidManifest.xml` に dangerous permission として追加された。formal な `permissionGroup` は `android.permission-group.UNDEFINED` であり、`android.permission-group.NEARBY_DEVICES` ではない。
- `AppOpsManager` に local network access 用 app op が追加された。
- permission policy / default grant policy / upgrade path が `ACCESS_LOCAL_NETWORK` を nearby devices permission set に含める。
- `PermissionBpfMap` と `PermissionManagerLocal` が permission state を BPF map に配布するための仕組みを追加し、`ACCESS_LOCAL_NETWORK` が許可対象に含まれる。
- `MediaRouter2ServiceImpl` は target package が local network permission を持たない場合の権限補完と、`RESTRICT_LOCAL_NETWORK` compat change disabled 時の後方互換処理を持つ。

未確認として残る点:
- connectivity module 側の `RESTRICT_LOCAL_NETWORK` 定義、default state、targetSdkVersion ゲート。
- packet / socket / DNS / NSD / Cronet / OkHttp などに対する実 enforcement path。
- 旧 targetSdkVersion アプリに対する temporary implicit grant の実装詳細。

#### 開発者影響

影響を受ける可能性が高いアプリ:
- smart home / IoT device setup
- casting / media routing
- NAS / printer / camera / hub など LAN device 連携
- mDNS / NSD / `.local` resolution
- private IP address への socket / HTTP / WebSocket access
- WebView 内から local network endpoint にアクセスする host app

必要な対応候補:
- local network access 箇所を棚卸しする。
- ユーザーが接続先 device / service を明示選択する UX で要件を満たせる機能は、system-mediated picker path を優先する。この場合、アプリは LAN 全体への broad permission を持たず、picker で選択された endpoint への接続に限定される。
- system-mediated picker で要件を満たせない direct / persistent / broad access では、`ACCESS_LOCAL_NETWORK` を manifest に宣言し、コードで runtime permission request と denied / revoked handling を実装する。BLE / Nearby devices 権限と個別に request する構成でも、`ACCESS_LOCAL_NETWORK` 自体の runtime grant があれば direct local network access は許可される想定である。
- targetSdkVersion 37 で、permission 未許可時、許可後、取り消し後、旧 targetSdkVersion 互換時の挙動をテストする。
- Android 16 opt-in / compat change で事前検証できる場合は regression test を作る。

<a id="system-mediated-picker-と-runtime-permission-path-の違い"></a>

##### システム経由の選択画面と実行時権限によるアクセス経路の違い

| 観点 | System-mediated picker path | `ACCESS_LOCAL_NETWORK` runtime permission path |
| --- | --- | --- |
| 目的 | システム UI でユーザーが選択した device / service へ接続する | direct / persistent / broad local network access を許可する |
| ユーザー同意 | device / service selection として表現される | runtime permission prompt として表現される。ただし既に nearby devices 系 permission が許可済みの場合、追加 prompt が省略される可能性がある |
| アクセス範囲 | picker で選択された endpoint に限定される想定 | local network 上の raw socket、TCP / UDP、mDNS / NSD、`.local` resolution、HTTP / WebSocket など広い access に影響する |
| 適した用途 | media output / casting device selection、mDNS service picker など、ユーザーが接続先を選ぶ UX | smart home / IoT 管理、複数 device の探索・監視、独自 discovery、継続的な LAN communication |
| 未許可 / 未選択時 | picker で選択されていない endpoint への direct access は許可されない想定 | permission denied / revoked の場合、direct local network traffic は block される想定 |

解釈:
- picker path は `ACCESS_LOCAL_NETWORK` runtime permission の前提条件ではなく、broad permission を避けるための privacy-preserving alternative である。
- runtime permission path では、アプリが `ACCESS_LOCAL_NETWORK` を明示的に宣言・request する。formal な permission group は `UNDEFINED` だが、内部 permission policy では nearby devices 系 permission set として扱われるため、ユーザーに表示される prompt や追加 prompt の有無は nearby devices 系 permission state に影響される可能性がある。アプリ実装としては暗黙許可を期待せず、grant / denied / revoked を明示的に扱う必要がある。
- `INTERNET` から `ACCESS_LOCAL_NETWORK` への split permission は legacy app の移行互換を支える仕組みであり、targetSdkVersion 37 以上の direct local network access 実装で runtime request を省略できる根拠ではない。

#### サービス影響例

このセクションは、公式文書と AOSP 根拠から導いた「起こりうる影響例」を記録する。特定サービスで実際に発生確認した事実ではない。

<a id="例1example-1-google-home--philips-hue--switchbot-のようなスマートホーム設定"></a>

##### 例1: Google Home / Philips Hue / SwitchBot のようなスマートホーム設定

- 具体サービス例: Google Home、Philips Hue、SwitchBot、Nature Remo、TP-Link Tapo。
- 影響を受ける実装パターン: mDNS / NSD / `.local` / private IP へ直接アクセスして device discovery、初期設定、local control を行う実装。
- 発生条件: Android 17 / targetSdkVersion 37 で `ACCESS_LOCAL_NETWORK` が未許可、かつ system-mediated picker ではなく direct local network access を行う場合。
- ユーザーに見える症状: デバイス検出に失敗する、初期設定が進まない、同じ Wi-Fi 上の機器を操作できない可能性。
- 技術的に起きていること: broadcast-capable local network への direct access が runtime permission gate の対象になり、未許可時に socket / discovery / resolution が拒否される。
- 推奨対応シーン: IoT onboarding、LAN device discovery、local-only control、permission denied / revoked handling。
- 検証観点: permission 未許可 / 許可済み / 取り消し、Wi-Fi / Ethernet、mDNS / HTTP / WebSocket、picker path との比較。
- 根拠: 公式文書の local network permission、`ACCESS_LOCAL_NETWORK`、`RESTRICT_LOCAL_NETWORK` compat change、BPF permission map evidence。
- Confidence（信頼度）: Medium。connectivity module 側の追加確認 TODO が残る。
- 注意: 上記サービスで発生確認した事実ではない。実際の影響は discovery 方式と permission 実装に依存する。

<a id="例2example-2-sonos--spotify-connect--chromecast-built-in-のような-lan-メディア連携"></a>

##### 例2: Sonos / Spotify Connect / Chromecast built-in のような LAN メディア連携

- 具体サービス例: Sonos、Spotify Connect、Chromecast built-in 対応アプリ、Plex。
- 影響を受ける実装パターン: local network 上の speaker / TV / media server を探索し、private IP endpoint へ直接接続する実装。
- 発生条件: targetSdkVersion 37 で local network permission がない状態で、NSD / mDNS / direct socket / WebView から LAN endpoint にアクセスする場合。
- ユーザーに見える症状: キャスト先が表示されない、再生先選択に失敗する、LAN 内 media server に接続できない可能性。
- 技術的に起きていること: `INTERNET` permission だけでは direct local network access の許可として扱われず、明示 permission と runtime grant が必要になる。
- 推奨対応シーン: cast / media routing / NAS / printer / camera 連携。
- 検証観点: Android 17 targetSdkVersion 36 と 37 の差、system picker 利用時、permission revoke 後の recovery。
- 根拠: 公式文書、report の targetSdkVersion 37 conditional classification、manifest / permission / compat evidence。
- Confidence（信頼度）: Medium。
- 注意: 上記サービスで発生確認した事実ではない。Google Cast など system-mediated path は direct LAN access と分けて確認する必要がある。

### 対応と検証

<a id="テスト観点test-matrix"></a>

#### 検証観点

| 端末 OS | targetSdkVersion | Permission state | 期待挙動 |
| --- | --- | --- | --- |
| Android 16 | 36 | なし | 従来どおり local network access が許可される想定。Android 16 opt-in は別途 compat 設定確認が必要。 |
| Android 17 | 36 | なし | legacy app として temporary implicit grant / compat exemption が働く想定。ただし connectivity evidence で要確認。 |
| Android 17 | 37 | 未許可 | direct local network access は拒否される想定。picker path は許可される可能性。 |
| Android 17 | 37 | `ACCESS_LOCAL_NETWORK` granted | direct local network access が許可される想定。 |
| Android 17 | 37 | permission revoked | local network access が拒否され、アプリ側は再 request / fallback / error handling が必要。 |

### 調査の根拠

#### 公式ドキュメント確認

<a id="原文statement"></a>

##### 原文

ページタイトル:
- Behavior changes: Apps targeting Android 17 or higher

ページ URL:
- https://developer.android.com/about/versions/17/behavior-changes-17

セクションタイトル:
- Local network permission required for apps targeting Android 17

検証対象の原文:
- Android 17 は `ACCESS_LOCAL_NETWORK` runtime permission を導入する。
- Android 17 / API level 37 以上をターゲットにするアプリが local network communication を維持するには、system-mediated picker を使うか、runtime permission を request する必要がある。

<a id="解釈interpretation"></a>

##### 解釈

この変更は、targetSdkVersion 37 以上のアプリが direct local network access を行う場合に permission gate を追加する挙動変更である。アプリが system-mediated picker だけで要件を満たせる場合は broad runtime permission を避けられる。一方、持続的または広範な LAN access が必要な場合は `ACCESS_LOCAL_NETWORK` の manifest declaration、runtime request、denial / revocation handling が必要になる。

補足: system-mediated picker と `ACCESS_LOCAL_NETWORK` runtime request は、local network access を維持するための代替経路であり、picker の許可が runtime permission request の前提になるわけではない。picker path は、システムが discovery / selection を仲介し、ユーザーが選択した device / service に限定して接続させる privacy-preserving path である。`ACCESS_LOCAL_NETWORK` runtime permission path は、アプリが direct / persistent / broad local network access を必要とする場合の path であり、manifest に明示宣言して runtime request し、grant された場合に direct local network access が許可される想定である。

<a id="aosp-調査aosp-investigation"></a>

#### AOSP 調査

##### チェックアウト状態

根拠利用前に確認したコマンド:

```bash
git -C frameworks-base status --short
git -C frameworks-base tag --list android-16.0.0_r4
git -C frameworks-base tag --list android-17.0.0_r1
```

結果:
- `frameworks-base` working tree: clean at the time of investigation.
- 比較元タグ: `android-16.0.0_r4` exists.
- 比較先タグ: `android-17.0.0_r1` exists.

<a id="関連ファイルrelated-files"></a>

##### 関連ファイル

- `core/api/current.txt`
- `core/res/AndroidManifest.xml`
- `core/java/android/permission/flags.aconfig`
- `core/java/android/app/AppOpsManager.java`
- `services/permission/java/com/android/server/permission/access/permission/AppIdPermissionPolicy.kt`
- `services/permission/java/com/android/server/permission/access/permission/AppIdPermissionUpgrade.kt`
- `services/permission/java/com/android/server/permission/access/permission/PermissionService.kt`
- `services/core/java/com/android/server/permission/PermissionManagerLocal.java`
- `services/core/java/com/android/server/permission/PermissionBpfMap.java`
- `services/core/java/com/android/server/pm/permission/DefaultPermissionGrantPolicy.java`
- `services/core/java/com/android/server/SystemConfig.java`
- `services/core/java/com/android/server/media/MediaRouter2ServiceImpl.java`
- `packages/SystemUI/src/com/android/systemui/media/dialog/MediaSwitchingController.kt`

<a id="確認したソース文脈source-context-reviewed"></a>

##### 確認したソース文脈

| ファイル / シンボル | Android 16 baseline | Android 17 behavior | 関連性 |
| --- | --- | --- | --- |
| `core/api/current.txt` / `Manifest.permission.ACCESS_LOCAL_NETWORK` | permission なし | `@FlaggedApi("android.permission.flags.access_local_network_permission_enabled")` として API surface に追加 | 開発者が manifest / permission request で参照する public API。 |
| `core/res/AndroidManifest.xml` / `ACCESS_LOCAL_NETWORK` | permission なし | dangerous permission として定義。formal な `permissionGroup` は `android.permission-group.UNDEFINED`。local network を Wi-Fi / Ethernet 等の broadcast-capable interface と説明し、WWAN / VPN を除外 | Behavior Change の permission 本体。nearby devices group に直接属する permission ではないことを示す。 |
| `core/java/android/permission/flags.aconfig` / `access_local_network_permission_enabled` | flag なし | exported / fixed read-only flag として追加。説明文は local network protection 用 permission と明記 | release flag による有効化条件。 |
| `core/java/android/app/AppOpsManager.java` / `OPSTR_ACCESS_LOCAL_NETWORK` | local network 用 app op なし | `ACCESS_LOCAL_NETWORK` permission と app op を関連付け、nearby device op collection に含める | runtime permission grant と app op state を結び付ける。 |
| `AppIdPermissionPolicy.kt` / `NEARBY_DEVICES_PERMISSIONS` | local network permission なし | flag 有効時に `ACCESS_LOCAL_NETWORK` を nearby devices permission set に追加 | permission group / user flag handling の文脈。 |
| `AppIdPermissionUpgrade.kt` / `clearNearbyDevicesPermissionsUserFlags` | local network permission なし | `ACCESS_LOCAL_NETWORK` を明示 request した package の nearby devices user flags を migration 対象に含める | target update / package update 時の runtime permission migration。 |
| `PermissionService.kt` / `ALLOWED_BPF_PERMISSIONS` | local network permission なし | `ACCESS_LOCAL_NETWORK` を BPF map へ配布できる permission に追加 | networking enforcement へ permission state を渡す入口。 |
| `PermissionManagerLocal.java` / `registerPermissionStateCallback` | permission BPF map なし | BPF map に runtime permission state を反映する local API を追加 | networking stack が system_server に都度問い合わせず permission state を参照するための基盤。 |
| `PermissionBpfMap.java` | interface なし | UID ごとの granted permission bitmap を管理する interface を追加 | local network access enforcement が参照する permission state の保存先。 |
| `DefaultPermissionGrantPolicy.java` / `NEARBY_DEVICES_PERMISSIONS` | local network permission なし | `ACCESS_LOCAL_NETWORK` を default grant policy の nearby devices set に含める | permission grant policy の追加。 |
| `SystemConfig.java` / `VENDOR_ASSIGNABLE_PERMISSIONS` | vendor assignable ではない | `INTERNET` とともに `ACCESS_LOCAL_NETWORK` を vendor assignable permission に含める | system config からの permission assignment 対象。 |
| `MediaRouter2ServiceImpl.java` / `permissionAllowedForAppCompat` | local network permission check なし | `RESTRICT_LOCAL_NETWORK` compat change が disabled の uid では `ACCESS_LOCAL_NETWORK` を満たした扱いにする | targetSdkVersion ゲート / compat gate が存在することを示す frameworks-base 側 evidence。 |
| `SystemUI MediaSwitchingController` | local network permission request なし | flag 有効時に media output picker で `ACCESS_LOCAL_NETWORK` を request / check | system-mediated media routing UI の permission path。 |

Source context の補足:
- 入口 / 呼出元: app の direct local network access、media routing / picker、permission request、networking enforcement path。
- 関連性: `frameworks-base` は permission API、runtime permission state、AppOps、system UI / MediaRouter の permission check を担当する。実際の packet filtering / socket rejection は connectivity module 側が主担当と考えられる。
- Baseline Android behavior: Android 16 tag では `ACCESS_LOCAL_NETWORK` permission、関連 AppOps、BPF permission distribution、MediaRouter の local network compat branch が存在しない。
- Target Android behavior: Android 17 tag では `ACCESS_LOCAL_NETWORK` が dangerous runtime permission として追加され、permission state が AppOps / permission policy / BPF map / MediaRouter path に接続される。
- Source diff type: added behavior、changed condition、changed default。
- Excluded code paths: Contacts / Telephony / Bluetooth など local network permission と関係しない permission policy は除外した。networking stack 本体は `frameworks-base` 外のため未完了 evidence として扱う。

<a id="差分解釈diff-interpretation"></a>

##### 差分解釈

| 観測した diff | 解釈 | Behavior Change との関連 | 信頼度 |
| --- | --- | --- | --- |
| `ACCESS_LOCAL_NETWORK` permission / API の追加 | added behavior | アプリが新 runtime permission を宣言 / request できるようになる | High |
| AppOps と permission policy への追加 | added behavior | runtime grant と app op を local network access 判定に使えるようにする | High |
| BPF permission map の追加と allowlist 追加 | added behavior | networking path が UID permission state を高速参照できる基盤を追加 | Medium |
| `MediaRouter2ServiceImpl` の `RESTRICT_LOCAL_NETWORK` compat branch | changed condition | compat change disabled の uid は local network permission check を通過させ、target gate があることを示す | Medium |
| packet / socket enforcement 未確認 | evidence gap | 実際に local traffic が拒否される境界は未検証 | Low |

<a id="事実観察仮説結論"></a>

#### 事実・観察・仮説・調査上の結論

<a id="事実facts"></a>

##### 事実

- `frameworks-base` の `android-16.0.0_r4` と `android-17.0.0_r1` tag は存在し、調査時点の working tree は clean。
- Android 17 tag の API surface には `Manifest.permission.ACCESS_LOCAL_NETWORK` が存在する。
- Android 17 tag の manifest は `ACCESS_LOCAL_NETWORK` を dangerous permission として定義する。formal な `permissionGroup` は `android.permission-group.UNDEFINED` である。
- Android 17 tag の AppOps は `OPSTR_ACCESS_LOCAL_NETWORK` を定義し、flag 有効時に `Manifest.permission.ACCESS_LOCAL_NETWORK` と関連付ける。
- Android 17 tag の permission policy は `ACCESS_LOCAL_NETWORK` を nearby devices permission set に含める。
- Android 17 tag の permission service は `ACCESS_LOCAL_NETWORK` を BPF permission map に配布可能な permission として扱う。
- Android 17 tag の `MediaRouter2ServiceImpl` は `365139289L` を connectivity module の `RESTRICT_LOCAL_NETWORK` として参照し、compat change disabled の uid では local network permission を許可扱いにする。

<a id="観察observations"></a>

##### 観察

- `frameworks-base` 側は permission declaration だけでなく、AppOps、permission migration、default grant、BPF map、MediaRouter / SystemUI まで接続している。
- `MediaRouter2ServiceImpl` の互換分岐は、旧 targetSdkVersion など compat change disabled のアプリに対する後方互換を維持するための処理と読める。
- `frameworks-base` grep では `ACCESS_LOCAL_NETWORK` と targetSdkVersion を直接比較する実装は見つからなかった。

<a id="仮説hypotheses"></a>

##### 仮説

- `RESTRICT_LOCAL_NETWORK` の ChangeId 定義、default state、`targetSdkVersion >= 37` gate は connectivity module 側にある。
- packet / socket enforcement は BPF permission map の UID permission bitmap を参照して local network traffic を許可 / 拒否する。
- legacy app の temporary implicit grant も connectivity / permission upgrade path の組み合わせで実現されている可能性がある。

<a id="結論conclusions"></a>

##### 調査上の結論

- この Behavior Change は `TARGET_SDK_37_CONDITIONAL` と分類する。
- Android 17 / targetSdkVersion 37 以上で direct local network access を行うアプリは、system-mediated picker を使うか、`ACCESS_LOCAL_NETWORK` runtime permission を取得する必要がある。
- `frameworks-base` evidence は permission infrastructure と compat bridge を十分に裏付けるが、実 enforcement の最終確認には connectivity module evidence が必要である。
- 信頼度は Medium。High confidence には `RESTRICT_LOCAL_NETWORK` 定義本体と networking enforcement path の確認が必要。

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
https://developer.android.com/about/versions/17/behavior-changes-17

関連文書:
- https://developer.android.com/reference/android/Manifest.permission#ACCESS_LOCAL_NETWORK
- https://developer.android.com/privacy-and-security/local-network-permission

セクション:
- Local network permission required for apps targeting Android 17

ページ種別:
- Android 17 以上をターゲットにするアプリ

<a id="調査日investigation-date"></a>

##### 調査日

2026-06-18

<a id="信頼度confidence"></a>

##### 信頼度

- Medium

### 所有者の判断

<a id="人間の判断欄human-decision"></a>


最終優先度:
- 人間による判断が必要

判断（Decision）:
- 未判断

### 更新・再検証履歴

<a id="追加調査-todo"></a>

#### 初回調査時の追加確認項目

- connectivity module の `ConnectivityCompatChanges.java` で `RESTRICT_LOCAL_NETWORK` / `365139289L` の `@EnabledSince(targetSdkVersion = 37)` と default state を確認する。
- packet / socket enforcement path が BPF permission map の `ACCESS_LOCAL_NETWORK` bit を参照していることを確認する。
- `INTERNET` permission による legacy implicit grant の実装箇所を確認する。
- NSD / mDNS / local IP socket / WebView / Cronet / OkHttp の境界別に、どこで local network と判定されるかを確認する。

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

<a id="human-decision"></a>

##### 所有者の判断

- この再検証では最終 priority、severity、release readiness、顧客説明優先度を変更していない。
- 人間の判断は [Android 17 Decision Log](../../../decisions/DECISION_LOG.md) を正とする。

### 要約の補足記録

[関連要約](../../../summaries/target/privacy/local-network-permission-summary.md)の詳細な検証・根拠・調査履歴をここへ集約した。技術的な再検証や判断の更新は行っていない。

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
| Android 17 / targetSdkVersion 36 | legacy app として permission check が免除または implicit grant される想定。ただし final enforcement は connectivity module で要確認。 |
| Android 17 / targetSdkVersion 37 | direct local network access には system picker または `ACCESS_LOCAL_NETWORK` runtime grant が必要。 |
| Android 17 / targetSdkVersion 37 + permission denied | LAN device discovery / connection、mDNS / NSD、casting、IoT、local endpoint socket access が失敗する可能性。 |

<a id="テストマトリクス"></a>

#### 検証の比較表

| 端末 OS | targetSdkVersion | 期待挙動 |
| --- | --- | --- |
| Android 16 | 36 | 従来どおり local network access が許可される想定。 |
| Android 17 | 36 | legacy app として compat exemption / implicit grant が働く想定。 |
| Android 17 | 37 | direct local network access は `ACCESS_LOCAL_NETWORK` grant または picker path が必要。 |

<a id="根拠evidence"></a>

#### 根拠

- 公式ドキュメント: https://developer.android.com/about/versions/17/behavior-changes-17
- Permission reference: https://developer.android.com/reference/android/Manifest.permission#ACCESS_LOCAL_NETWORK
- AOSP: `core/res/AndroidManifest.xml` に `ACCESS_LOCAL_NETWORK` dangerous permission が追加。
- AOSP: `core/res/AndroidManifest.xml` 上の `ACCESS_LOCAL_NETWORK` の `permissionGroup` は `android.permission-group.UNDEFINED`。
- AOSP: `core/api/current.txt` に `Manifest.permission.ACCESS_LOCAL_NETWORK` が追加。
- AOSP: `core/java/android/app/AppOpsManager.java` に `OPSTR_ACCESS_LOCAL_NETWORK` と permission linkage が追加。
- AOSP: `AppIdPermissionPolicy.kt` / `DefaultPermissionGrantPolicy.java` が nearby devices permission set に `ACCESS_LOCAL_NETWORK` を含める。
- AOSP: `PermissionService.kt` / `PermissionManagerLocal.java` / `PermissionBpfMap.java` が permission state を BPF map へ配布する基盤を追加。
- AOSP: `MediaRouter2ServiceImpl.java` が ChangeId `365139289L` を `RESTRICT_LOCAL_NETWORK` として扱い、compat change disabled の uid では permission を満たした扱いにする。

#### 再検証記録（2026-08-22）

- Android 17 の公式 Behavior Change 一覧と最新通常AOSPタグを再確認した。
- 対応する[主レポート](local-network-permission.md)で official section、AOSP project / remote / checkout、解決済み commit、比較 command、dirty risk を再検証した。
- 主レポートの分類、confidence、未確認事項を維持し、実機未実施の項目を Observed 済みへ変更していない。
- 全件の結果は[再検証台帳](../../../analysis/REVALIDATION_2026-08-22.md)を参照する。

</details>
