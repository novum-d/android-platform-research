<a id="bc-003-consistent-bluetoothsocket-read-behavior-for-rfcomm"></a>

# BC-003: RFCOMMにおけるBluetoothSocket read()の挙動の一貫化

## 再検証に伴う確認（2026-12-08）

[主レポート全件の再検証記録](../../../analysis/REVALIDATION_2026-12-08.md)と照合し、今回の条件訂正がこの資料へ影響する箇所を確認した。対象アプリの実装監査・ビルド・実機試験は未実施。個別の適用条件・証拠・信頼度はリンク先の主レポートを正とする。 主レポートは`android-16.0.0_r4` → `android-17.0.0_r2`で再検証した。以下に記載した当初のアプリ調査タグ・調査日は保持し、今回はその条件訂正を反映した。

## 結論と対応

- 切断時に read loop が終了しない、または disconnect UI に遷移しない可能性。

### 最初に確認する対応候補

- `bytesRead == -1` を EOF / disconnect として処理する修正が必要。

- `BluetoothSocket.getInputStream().read()` の戻り値 check。

- `IOException` catch だけで終了していないか。

この影響は既存調査の条件に基づく候補である。対象アプリの確認範囲と信頼度を以下で確認する。

- 主分類: TARGET_SDK_37_CONDITIONAL
- 信頼度: High

<a id="アプリ影響app-impact"></a>

## アプリ影響

想定される影響:
- 切断時に read loop が終了しない、または disconnect UI に遷移しない可能性。

ユーザー影響:
- カメラ切断後も接続中表示が残る、再接続できない、転送中 UI が止まる可能性。

開発者影響:
- `bytesRead == -1` を EOF / disconnect として処理する修正が必要。

既存実装で確認すべき点:
- `BluetoothSocket.getInputStream().read()` の戻り値 check。
- `IOException` catch だけで終了していないか。

対応候補:

- 最初のEOFの`-1`と`IOException`をともに切断処理へ収束させ、以後readしない。既にlocal close済みのsocketへの再readは別ケースとして試験する。
- `-1` handling を追加する。
- remote disconnect、local close、Bluetooth off、range out をテストする。

<a id="対象アプリとの関係relevance-to-target-app"></a>

## 対象アプリとの関係

関連するアプリ機能:
- Bluetooth Classic / RFCOMM / SPP 相当の通信。
- カメラとの制御チャネル、ステータス取得、接続維持。

関連する API / permission / component:
- `BluetoothSocket`
- `InputStream.read()`
- RFCOMM socket

アプリが該当する可能性:
- Unknown / Conditional。Bluetooth Low Energy のみなら直接影響は限定的。Bluetooth Classic / RFCOMM を使う場合は該当。

判断理由:
- カメラ連携アプリが Classic Bluetooth RFCOMM を利用するか未確認。利用している場合、切断処理の read loop に直接影響する。

<a id="適用条件分類applicability-classification"></a>

## 適用条件分類

主分類:
- TARGET_SDK_37_CONDITIONAL

早見表:

| 確認項目 | 回答 | 根拠 |
| --- | --- | --- |
| Android 17 に OS アップデートしただけで適用されるか | No | Android 17 / targetSdkVersion 36 では旧挙動。 |
| targetSdkVersion 37 以上が必要か | Yes | Change ID `383671392` が targetSdkVersion 37 で enabled。 |
| 追加の実行時条件があるか | Yes | RFCOMM `BluetoothSocket`、read loop、socket close / disconnect。 |
| Compat Change ID が関係するか | Yes | `MAKE_SOCKET_READ_BEHAVIOR_CONSISTENT`。 |

必要な実行時条件:
- Androidバージョン: Android 17。
- targetSdkVersion: 37 以上。
- 端末・形態: 条件なし。
- 権限・API・コンポーネント条件: RFCOMM-based `BluetoothSocket`。
- アプリ・プロセス状態の条件: 開いたRFCOMM socketがEOFに達した場合（target37で`-1`）と、既にlocal close済みのsocketを再readした場合（`IOException`）を分ける。

Compat framework:
- Change ID: `383671392`
- 変更名: `MAKE_SOCKET_READ_BEHAVIOR_CONSISTENT`
- 既定状態: `@EnabledSince(targetSdkVersion = Build.VERSION_CODES.CINNAMON_BUN)`
- テスト時の切替可否: compat change として確認候補。

<a id="confidence"></a>

## 信頼度

信頼度:
- High

Confidence の根拠:
- Bluetooth module の Change ID、targetSdkVersion gate、EOF handling を確認済み。

不足している根拠:
- 対象アプリが RFCOMM を使うか未確認。

<a id="aosp-調査aosp-investigation"></a>

## AOSP 調査

関連ファイル:
- `tmp/aosp-checkouts/Bluetooth/framework/java/android/bluetooth/BluetoothSocket.java`

確認したソース文脈:

| ファイル / シンボル | Android 16 の基準挙動（baseline） | Android 17 の挙動 | このコードパスを根拠にする理由 |
| --- | --- | --- | --- |
| `BluetoothSocket.java` / read EOF path | EOF 時に `IOException` path | targetSdkVersion 37 以上の最初のEOFは `-1`。既にCLOSEDの場合は `IOException` | アプリの read loop が直接呼ぶ API の挙動差分。 |

必須記入項目:
- 入口 / 呼出元: app read loop -> `BluetoothSocket` input stream -> RFCOMM socket。
- 関連クラス・サービスの責務: Bluetooth socket read / EOF handling。
- アプリAPIからの経路: 開いたsocketでremote EOF → target37は`-1`。既にCLOSEDのsocketを再read → `IOException`。双方を同じ切断処理へ収束させる。
- 関連しない経路を除外した理由: BLE GATT は RFCOMM `BluetoothSocket` ではないため除外。

差分解釈:
- Changed condition / gate: targetSdkVersion 37 以上で EOF が `-1`。
- Removed behavior: targetSdkVersion 37 以上では EOF を `IOException` だけで扱う旧挙動から変わる。

適用ゲート根拠:
- targetSdkVersionによる適用条件: targetSdkVersion 37。
- CompatChanges.isChangeEnabled / ChangeId: `383671392`。
- @EnabledAfter / @EnabledSince / default state: targetSdkVersion 37 以上で enabled。
- Gate conclusion: Android 17 / targetSdkVersion 37 / RFCOMM `BluetoothSocket` read loop に適用。

<a id="事実観察仮説結論facts--observations--hypotheses--conclusion"></a>

## 事実・観察・仮説・結論

事実:
- Android 17 / targetSdkVersion 37 では RFCOMM read EOF が `-1` を返す。

観察:
- `IOException` catch だけで切断処理をしている実装は影響を受ける。

仮説:
- 対象アプリが RFCOMM を使う場合、切断時の loop 終了、UI 更新、再接続 trigger が変わる可能性がある。

結論:
- RFCOMM 利用有無と read loop 実装を確認する。該当する場合は対応必須候補。

<a id="基本情報basic-information"></a>

## 基本情報

Behavior Change 文書:
- URL: https://developer.android.com/about/versions/17/behavior-changes-17
- セクション: Consistent BluetoothSocket read() behavior for RFCOMM

Original statement:
> targetSdkVersion 37 のアプリでは、RFCOMM-based `BluetoothSocket` の `InputStream.read()` が socket closed / connection dropped 時に `-1` を返す、という趣旨の公式説明。

調査対象 Android バージョン:
- 比較元: android-16.0.0_r4
- 比較先: android-17.0.0_r1
