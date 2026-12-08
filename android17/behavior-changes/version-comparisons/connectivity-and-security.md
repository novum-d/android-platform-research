<a id="android-16--17-connectivity-and-security-挙動比較"></a>

# Android 16 → 17 接続とセキュリティ 挙動比較

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。

## 先に結論

Android 16のBluetooth bond lossは「local bondを保持してuser-driven recovery」だったが、
Android 17ではsystemがautonomous re-pairingを先に試す。Securityでは、target 37で
CT、native DCL、Activity起動、Contacts queryなどのdefaultが厳格化される。
一方、cleartext trafficとimplicit URI grantは将来変更に向けたguidanceであり、
Android 17で直ちに削除されるruntime behaviorとして扱わない。

## 比較範囲

- [比較一覧](README.md)
- [Android 17対応例](../implementation-examples/connectivity-and-security.md)
- 比較元: Android 16 / `android-16.0.0_r4`
- 対象: Android 17 / `android-17.0.0_r2`
- 観測結果: peripheral、profile、TLS endpoint、work profile、Contacts Providerとも未実施

## 項目別比較

<a id="autonomous-re-pairing-for-bluetooth-bond-losses"></a>

### Bluetoothのボンド喪失時の自動再ペアリング

- [主レポート](../all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)
- [要約](../../summaries/all/connectivity/autonomous-repairing-bluetooth-bond-losses-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| System behavior | key missingを通知し、local bondを保持してuser-driven re-pairへ | systemがbackgroundでautonomous re-pairを試行 |
| Pairing signal |通常pairing request | `ACTION_PAIRING_REQUEST`に`EXTRA_PAIRING_CONTEXT`を付加 |
| Key missing timing | bond loss検出時のprimary signal | autonomous repairが失敗した場合にbroadcast |
| Recovery | userがSettingsでunpair / re-pair | security levelを維持できる場合のみkey更新。system UIで確認 |

状態差:

```text
Android 16: bond loss -> ACTION_KEY_MISSING -> disconnect -> user re-pair
Android 17: bond loss -> autonomous re-pair -> success
                                      \-> failure -> ACTION_KEY_MISSING -> user recovery
```

app独自の即時`removeBond()` / pairing UIがsystem recoveryと競合しないようにする。

<a id="consistent-rfcomm-bluetoothsocketread"></a>

### RFCOMMにおける`BluetoothSocket.read()`の挙動の一貫化

- [主レポート](../target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)
- [要約](../../summaries/target/connectivity/consistent-bluetoothsocket-read-rfcomm-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 / target36 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | RFCOMM close / dropをread exceptionとして扱うlegacy path | 開いたsocketの最初のEOFは`-1`。既にCLOSEDの再readは`IOException` |
| App signal | `IOException`中心 | 最初のEOFの`read() == -1`、または既にCLOSED等の`IOException` |
| 対応 | exceptionだけでloop終了する実装を検出 | `-1`を明示的にdisconnectとして処理 |

<a id="usescleartexttraffic-deprecation-plan"></a>

### `usesCleartextTraffic`の非推奨化計画

- [主レポート](../all/security/usescleartexttraffic-deprecation-plan.md)
- [要約](../../summaries/all/security/usescleartexttraffic-deprecation-plan-summary.md)

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| Runtime | `usesCleartextTraffic`が機能 |属性は引き続き機能。将来deprecation planを告知 |
| Developer action | manifest attributeだけに依存し得る | API 24+ではNetwork Security Configへdomain単位policyを移行 |

Android 17でHTTPが一律blockされる変更ではない。minSdk < 24では互換manifest属性も必要。

<a id="restrict-implicit-uri-grants"></a>

### 暗黙的なURIアクセス権付与の制限

- [主レポート](../all/security/restrict-implicit-uri-grants.md)
- [要約](../../summaries/all/security/restrict-implicit-uri-grants-summary.md)

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| Runtime | `ACTION_SEND` / `SEND_MULTIPLE` / `IMAGE_CAPTURE`でsystem implicit grantに依存可能 | automatic grantは現時点で残るが、Android 18 removalに向けStrictMode / logで検出 |
| 対応 | grant flagがなくても動く場合がある | read / write URI grant flagをactionに応じて明示 |

<a id="per-app-keystore-limits"></a>

### アプリごとのKeystore利用上限

- [主レポート](../all/security/per-app-keystore-limits.md)
- [要約](../../summaries/all/security/per-app-keystore-limits-summary.md)
- 適用: Android 17 all apps。limit値とerror codeはtarget依存

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| System behavior | Android 17のper-app ownership hard limitなし | non-system target37は50,000 keys、その他は200,000 |
| App signal | excessive creationのfailureはresource / implementation依存 | `KeyStoreException`。target37は`ERROR_TOO_MANY_KEYS`、他は`ERROR_INCORRECT_USAGE` |
| 対応 | key lifecycleを計測 | alias reuse、rotation時delete、orphan cleanup、limit error handling |

<a id="block-cross-profile-loopback-traffic"></a>

### プロファイル間ループバック通信のブロック

- [主レポート](../all/security/block-cross-profile-loopback-traffic.md)
- [要約](../../summaries/all/security/block-cross-profile-loopback-traffic-summary.md)
- 適用: `OS_UPDATE_ALL_APPS`

| 観点 | Android 16 | Android 17 |
| --- | --- | --- |
| System behavior | personal / work profile間でloopback serviceへ到達し得る | cross-profile loopbackをdefault block |
| App signal | `127.0.0.1` / `::1`接続がprofile境界を越えて成立し得る | connect failure / timeout |
| 対応 | profile境界を越えるlocalhost IPCを検出 | supported cross-profile API、binder、explicit network endpointへ |

同一profile内loopbackは対象外。

<a id="activity-security"></a>

### Activity起動のセキュリティ強化

- [主レポート](../target/security/activity-security.md)
- [要約](../../summaries/target/security/activity-security-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | broad `MODE_BACKGROUND_ACTIVITY_START_ALLOWED` opt-inが利用可能 | `IntentSender`を含むBAL hardening。visible条件などgranular modeを要求 |
| App signal | background / trampoline launchが成功し得る | launch block、StrictMode / lint signal |
| 対応 | PendingIntent / IntentSender producer・senderを棚卸し |通常は`ALLOW_IF_VISIBLE`。`ALLOW_ALWAYS`は限定用途だけ |

<a id="certificate-transparency-default-enabled"></a>

### CTのデフォルト有効化

- [主レポート](../target/security/enable-ct-by-default.md)
- [要約](../../summaries/target/security/enable-ct-by-default-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | CTはNetwork Security Config等でopt-in | target37以上のplatform TLSで既定有効。明示CT設定優先、user/@raw trust-anchorは既定無効 |
| App signal | opt-inしない接続はCT要件外 | CT非対応certificate chainでTLS failureになり得る |
| 対応 | production / staging / private PKIをinventory | 実効NSC・anchor種別・明示CT設定を確定後、必要な接続のchain/CTを検証 |

<a id="safer-native-dcl-c"></a>

### ネイティブコードの動的読み込みの安全性強化（DCL-C）

- [主レポート](../target/security/safer-native-dcl-c.md)
- [要約](../../summaries/target/security/safer-native-dcl-c-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | DEX / JAR向けDCL protectionはあるがnative `System.load()`のtarget37 readonly強制なし | writable native fileの`System.load()`を拒否 |
| App signal | downloaded / extracted `.so`をloadできる場合がある | `UnsatisfiedLinkError` |
| 対応 | native download / generate / update pathを検出 | load前にread-only化し、その後書換不能を保証。可能ならDCL廃止 |

<a id="restrict-pii-fields-in-cp2-data-view"></a>

### CP2データビューの個人識別情報（PII）フィールドの制限

- [主レポート](../target/security/restrict-pii-fields-cp2-data-view.md)
- [要約](../../summaries/target/security/restrict-pii-fields-cp2-data-view-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL`

| 観点 | Android 16 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | `ContactsContract.Data` projectionでaccount PII columnsを取得可能 | `ACCOUNT_NAME`、`ACCOUNT_TYPE`、`ACCOUNT_TYPE_AND_DATA_SET`をdata viewから制限 |
| App signal | cursorにcolumnsあり | missing / restricted projection |
| 対応 | Data query projectionを検索 | `RAW_CONTACT_ID`で`RawContacts`から必要情報を取得 |

<a id="enforce-strict-sql-checks-in-cp2"></a>

### CP2での厳格なSQL検証の強制

- [主レポート](../target/security/enforce-strict-sql-checks-cp2.md)
- [要約](../../summaries/target/security/enforce-strict-sql-checks-cp2-summary.md)
- 適用: `TARGET_SDK_37_CONDITIONAL` + `READ_CONTACTS`なし

| 観点 | Android 16 | Android 17 / target37 |
| --- | --- | --- |
| System behavior | permissionなしData queryにlegacy SQL validation | `StrictColumns` / `StrictGrammar`を強制 |
| App signal |非標準projection / selectionが通る場合がある | incompatible queryでexception |
| 対応 | raw SQL fragment、alias、projectionを検出 | documented columns / grammarに限定し、permissionなしcaseを試験 |

## OS / targetSdk マトリクス

| 項目 | Android 16 / target36 | Android 17 / target36 | Android 17 / target37 |
| --- | --- | --- | --- |
| Bluetooth re-pair | user-driven | autonomous repair | target36と同じ |
| RFCOMM EOF | exception path | legacy | first EOF `-1`、既にCLOSEDの再readは`IOException` |
| Cleartext / URI grant | legacy | guidance / detection | target36と同じ |
| Keystore limit |新limitなし | 200k | non-system 50k |
| Cross-profile loopback |到達し得る | default block | target36と同じ |
| Activity Security | legacy BAL | compatibility | granular hardening |
| CT | 明示CT・anchor条件 | 明示CT・anchor条件 | 既定有効。ただしuser/@raw anchorの既定無効と明示設定優先を確認 |
| Native DCL | writable load可能性 | compatibility | readonly必須 |
| CP2 PII / SQL | legacy | compatibility | restriction / strict validation |

## 比較試験

| ケース | Trigger | Expected Android 16 | Expected Android 17 | 観測結果 |
| --- | --- | --- | --- | --- |
| S1 | peripheral remote bond loss | key-missing後user recovery | autonomous repairを先行 | 未実施 |
| S2a | 開いたRFCOMM socketでpeer close | exception中心 | target37の最初のEOFは`-1` | 未実施 |
| S2b | local close後の再read | `IOException` | `IOException` | 未実施 |
| S3 | URI intent without grant flags | implicit grant | log / future warning、現状grant | 未実施 |
| S4 | profile跨ぎloopback |接続し得る | block | 未実施 |
| S5 | background PendingIntent launch | broad opt-in可能 | target37でvisible条件 | 未実施 |
| S6 | CT不適合TLS chain | opt-in時のみfailure | target37 defaultでfailure | 未実施 |
| S7 | writable `.so` load | loadし得る | `UnsatisfiedLinkError` | 未実施 |
| S8 | CP2 legacy query | data / queryが通る | target37で制限 / exception | 未実施 |

<a id="evidence--human-decision"></a>

## 根拠と所有者の判断

Facts、AOSP gate、compat Change ID、role / permission / device exception、confidenceは各主レポートを正とする。
この資料ではObserved resultとHuman Decisionを確定しない。
