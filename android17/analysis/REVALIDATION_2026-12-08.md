# Android 17 全項目の技術的再検証（2026-12-08）

主レポート25件と対応する要約を、公式Behavior Changesと最新の通常AOSPリリースタグで再確認した。実機観測・対象アプリビルドは未実施。所有者の判断は保持した。

- 比較元: `android-16.0.0_r4`
- 比較先: `android-17.0.0_r2`
- 証拠project数: 11
- 公式文書の確認日: 2026-12-08（現行ページと既存主張を比較。旧ページ保存版との逐語差分ではない）
- [機械可読の全件記録](REVALIDATION_2026-12-08.json): 全ファイルの確認結果、出力SHA-256、コマンド、適用条件、未確認、変更前後の分類・信頼度。

## 分類・信頼度の変更

- [アプリごとのKeystore利用上限](../behavior-changes/all/security/per-app-keystore-limits.md): `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`、Medium → High。Android 17のKeystore鍵数上限を、keystore2の作成・import経路まで確認した。非systemでtargetSdkVersion 37以上はUID当たり50,000鍵、その他とsystem appは200,000鍵で新規作成が拒否される。返却される公開エラーはtarget37以上でERROR_TOO_MANY_KEYS、旧targetではERROR_INCORRECT_USAGEとなる。
- [暗黙的なURIアクセス権付与の制限](../behavior-changes/all/security/restrict-implicit-uri-grants.md): `TARGET_SDK_37_CONDITIONAL` → `UNKNOWN_NEEDS_MORE_EVIDENCE`、Medium → Medium。Android 17の項目は、Android 18以降の暗黙URI grant廃止に向けた検出・移行準備である。r2ではtarget38以降を既定対象にするCompat gateを確認し、target37で即時に自動grantが停止するとは扱わない。
- [usesCleartextTrafficの非推奨化計画](../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md): `TARGET_SDK_37_CONDITIONAL` → `UNKNOWN_NEEDS_MORE_EVIDENCE`、Medium → Medium。usesCleartextTrafficは将来releaseの廃止計画であり、Android17/target37で無条件にHTTPを禁止する変更ではない。r2ではtarget38以降のCompat gateを確認し、必要な平文許可をNetwork Security Configurationへ移行する準備として扱う。
- [標準 SMS メッセージに対する OTP 保護](../behavior-changes/target/privacy/otp-protection-standard-sms.md): `TARGET_SDK_37_CONDITIONAL` → `TARGET_SDK_37_CONDITIONAL`、High → Medium。generic OTPはsubtype NONE+CONTAINS_OTPで識別され、FILTER_GENERIC_OTPが無効の旧targetへSQL許可例外を加える。target37以上ではこの例外がなく、untrusted callerの新着generic OTPを3h queryから隠す。

## 検証範囲と制約

公式セクション→関連するソースの明示タグshow/diff→適用条件→レポート→要約の順に確認した。Android 17は旧r1→r2差分も確認した。パス移管は削除と同一視せず、必要な追加projectを取得した。全ワークスペースは確認時cleanで、作業ツリーを証拠に使用していない。

Mainline/OEMの出荷構成、feature flag既定値、実機のcallback・通信エラー・画面・音声は未観測。公式文書とソースに差がある箇所は統一せず、各項目の制約として残した。Android 17のCompat公式ページは確認時HTTP404のため、ソースのannotationと呼出経路を確認した。

## 全件の確認結果

### [Bluetoothのボンド喪失時の自動再ペアリング](../behavior-changes/all/connectivity/autonomous-repairing-bluetooth-bond-losses.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: Android 17では、ボンド喪失時にシステムが利用者の同意を伴う再ペアリングを開始する。アプリが先回りしてペアリング解除する設計は見直し、PAIRING_CONTEXT_REPAIRINGと遅延するACTION_KEY_MISSINGを区別する。
- 未確認: 周辺機器とOEMのUI・セキュリティレベル別の実機検証は未実施。

### [アプリのメモリ制限](../behavior-changes/all/core-functionality/app-memory-limits.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: Android 17では一部の対応端末で、targetSdkVersionに関係なくアプリのメモリ使用量が制限される。17.0/QPR1の終了診断はREASON_OTHERとMemoryLimiter:AnonSwapを用い、公式のQPR2/API37.2向けREASON_MEMORY_LIMITERと分ける。
- 未確認: OEM構成・flagの出荷状態、実機でのlimit/終了理由/再起動は未検証。

### [ポインタキャプチャ中のタッチパッド相対イベントの既定化](../behavior-changes/all/human-input/touchpads-relative-events-pointer-capture.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: native inputflingerでRELATIVE時のgesture解釈・delta/wheel/button生成と、ABSOLUTE時のraw座標converterを確認。16r4のRELATIVE骨格/TODOから17r2でrange/scaling/scroll/button/resetが整備され、Javaの既定mode選択が実際のtouchpad入力形式へ接続する。
- 未確認: relative_capture_mode_by_default等の製品版default state/OEM設定は未確認。

### [バックグラウンド音声の制限強化](../behavior-changes/all/media/background-audio-hardening.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android17では音声フォーカスと音量操作のpartial制限が旧targetにも残る。一方、r2のnative再生制御はUID内の最高targetが37未満なら通常NONEとなるため、再生・focus・volumeを全targetで同一条件とは扱わない。
- 未確認: 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。

### [SMSのワンタイムパスワード保護](../behavior-changes/all/privacy/sms-otp-protection.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android17 r2のWebOTP拡張について、TelephonyProviderの分類と3h query filtering、verified-domain/package-hash owner/trusted例外まで裏付けた。broadcast withholdingは別producer未確認のまま。
- 未確認: SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。

### [プロファイル間ループバック通信のブロック](../behavior-changes/all/security/block-cross-profile-loopback-traffic.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android 17のプロファイル間ループバック制限について、ConnectivityのBPFで送受信UID・権限を照合して拒否する経路を追加確認した。同一プロファイルの通常通信と、権限を持つシステム等の例外を分ける。target38向けのUSE_LOOPBACK_INTERFACEによる追加保護を、17のプロファイル間制限と混同しない。
- 未確認: 製品・kernel・Mainlineの配信構成、OEMの権限設定、TCP/UDPの実機観測は未確認。

### [アプリごとのKeystore利用上限](../behavior-changes/all/security/per-app-keystore-limits.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: Android 17のKeystore鍵数上限を、keystore2の作成・import経路まで確認した。非systemでtargetSdkVersion 37以上はUID当たり50,000鍵、その他とsystem appは200,000鍵で新規作成が拒否される。返却される公開エラーはtarget37以上でERROR_TOO_MANY_KEYS、旧targetではERROR_INCORRECT_USAGEとなる。
- 未確認: 50,000/200,000鍵の実作成、例外・ストレージ・競合時の実機検証は未実施。

### [暗黙的なURIアクセス権付与の制限](../behavior-changes/all/security/restrict-implicit-uri-grants.md)

- 分類・信頼度: `UNKNOWN_NEEDS_MORE_EVIDENCE` / Medium
- 再確認結果: Android 17の項目は、Android 18以降の暗黙URI grant廃止に向けた検出・移行準備である。r2ではtarget38以降を既定対象にするCompat gateを確認し、target37で即時に自動grantが停止するとは扱わない。
- 未確認: 将来Android18の最終出荷挙動は未検証。UNKNOWNは分類体系にfuture38準備の値がないための暫定値で、future gate自体が不明という意味ではない。

### [usesCleartextTrafficの非推奨化計画](../behavior-changes/all/security/usescleartexttraffic-deprecation-plan.md)

- 分類・信頼度: `UNKNOWN_NEEDS_MORE_EVIDENCE` / Medium
- 再確認結果: usesCleartextTrafficは将来releaseの廃止計画であり、Android17/target37で無条件にHTTPを禁止する変更ではない。r2ではtarget38以降のCompat gateを確認し、必要な平文許可をNetwork Security Configurationへ移行する準備として扱う。
- 未確認: 将来release最終仕様と各network libraryのpolicy反映は別途確認。UNKNOWNはfuture条件の分類上の暫定値。

### [回転後の既定IME表示状態の復元](../behavior-changes/all/user-experience-and-system-ui/restoring-default-ime-visibility-after-rotation.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android17ではActivity再生成時、以前表示されていたことだけを理由にIMEが自動復元されないと公式文書が説明する。r2のWMSはflag有効時にwindowの明示表示要求を参照するが、TaskSnapshotのIME surfaceによる別の復元経路も残る。
- 未確認: flagの出荷既定値とsnapshot/lifecycle別の実機復元は未検証。

### [複雑な IME 物理キーボード入力のアクセシビリティ対応](../behavior-changes/target/accessibility/accessibility-ime-physical-keyboard.md)

- 分類・信頼度: `UNKNOWN_NEEDS_MORE_EVIDENCE` / Medium
- 再確認結果: Android17はCJKV IMEの変換候補選択・確定状態をaccessibility eventへ伝えるAPIを追加する。公式は標準TextViewでtarget37以上に既定有効と説明する一方、r2の確認経路はa11yTextChangeTypesApi flagのみでtarget37 gateを特定できなかった。
- 未確認: 公式target37条件に対応するsource gateは未特定。分類UNKNOWNとMediumを維持し、全target適用へ読み替えない。

### [RFCOMM における BluetoothSocket read() 挙動の一貫化](../behavior-changes/target/connectivity/consistent-bluetoothsocket-read-rfcomm.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上ではRFCOMM readがEOFを検出した時に-1を返す。r2では既にCLOSEDのsocketへのreadはIOExceptionになるため、戻り値-1とIOExceptionの両方でread loopを終了する。
- 未確認: 実機/RFCOMM周辺機器でのsocket切断テスト未実施。

### [MessageQueueの新しいロックフリー実装](../behavior-changes/target/core-functionality/messagequeue-lock-free.md)

- 分類・信頼度: `TARGET_SDK_37` / High
- 再確認結果: Android17ではtarget37以上を基本条件としてMessageQueueの新しい並行実装が選ばれる。r2は従来のuseConcurrentMessageQueueInApps overrideを削除する一方、Deli実装にはenableDeliqueueForAllApps overrideを持つため、旧targetは必ずlegacyとは断定しない。
- 未確認: OEMで採用されるqueue実装/flag既定値とSDKごとの実害は未確認。

### [static finalフィールドの変更禁止](../behavior-changes/target/core-functionality/static-final-fields.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上で、初期化済みstatic final fieldのreflection/JNI書換えが制限される。reflectionはIllegalAccessException、JNIはfatalとなり、System.setIn/out/err等の正式APIとdebug/redefinitionの例外を区別する。
- 未確認: 実機crash観測未実施。JNI debug/redefinitionは一般アプリ回避策にしない。

### [大画面で画面向き・リサイズ可否・アスペクト比制約を無視するプラットフォーム API の変更（sw >= 600dp）](../behavior-changes/target/device-form-factors/large-screen-orientation-resizability-aspect-ratio.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上では大画面のorientation・resizability・aspect ratio制約無視へのopt-outが利用できなくなる。Android16で導入されたtarget36制約無視と、17でのopt-out撤廃を分ける。
- 未確認: OEM overrideと各端末window形態の実機表示は未検証。

### [バックグラウンド音声の制限強化](../behavior-changes/target/media/background-audio-hardening.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / Medium
- 再確認結果: Android 17のバックグラウンド音声制御は、再生・フォーカス・音量でtargetSdkVersion、usage、権限、プロセス能力の判定が異なる。FGSの起動だけでは十分でないAPI・状態があるため、target37化の影響と例外をAPI別に確認する。
- 未確認: 16r4にmute infrastructureが既にあり、製品でのhardening_strict/partial flag状態は未確認。17r2をmute機構そのものの初追加とは説明しない。

### [ECH (Encrypted Client Hello) の有効化](../behavior-changes/target/privacy/ech-encrypted-client-hello.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上では、ECH対応network libraryがNSC方針を利用すると、サーバーが対応する場合にECHを交渉し、交渉できない場合はGREASEを用いる。library自体がECH非対応なら、NSCだけでECH/GREASEが追加されるとは扱わない。
- 未確認: 外部network SDKへのpolicy適用と実際のECH negotiationは未検証。

### [物理デバイス入力時のパスワード非表示](../behavior-changes/target/privacy/hiding-passwords-physical-devices.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上の標準password fieldでは物理入力とtouch入力の表示設定が分離され、物理入力は既定で非表示になる。利用者が設定を変えた場合や独自password UIは別条件として確認する。
- 未確認: 実機入力・利用者設定切替・独自Compose/SDK fieldの挙動は未検証。

### [Android 17 をターゲットにするアプリで必要になるローカルネットワーク権限](../behavior-changes/target/privacy/local-network-permission.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / Medium
- 再確認結果: Android 17でLANへ直接通信するtargetSdkVersion 37以上のアプリは、ACCESS_LOCAL_NETWORKの実行時許可、または用途を満たすシステム選択画面を確認する。r2では旧targetへの暗黙付与条件とBPFでの拒否処理を追加確認した。旧RESTRICT_LOCAL_NETWORK Change IDのannotationだけでtarget37既定有効化を説明しない。
- 未確認: 製品・OEM・Mainline構成のflag既定状態と実際の通信エラー観測は未確認。

### [標準 SMS メッセージに対する OTP 保護](../behavior-changes/target/privacy/otp-protection-standard-sms.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / Medium
- 再確認結果: generic OTPはsubtype NONE+CONTAINS_OTPで識別され、FILTER_GENERIC_OTPが無効の旧targetへSQL許可例外を加える。target37以上ではこの例外がなく、untrusted callerの新着generic OTPを3h queryから隠す。
- 未確認: SMS_RECEIVED_ACTIONのbroadcast withholding/3時間後再配信を実行するframeworks/opt/telephonyのproducerは今回未確認。query filteringと分離して残す。

### [Activity 起動のセキュリティ強化](../behavior-changes/target/security/activity-security.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上のActivity security制限に備え、PendingIntent/IntentSenderのBAL権限付与を明示的に見直す。通常はALLOW_IF_VISIBLEを検討し、ALLOW_ALWAYSは必要なケースに限定する。
- 未確認: 実機画面起動とOEM差は未検証。将来companion target38制限は現行17の要件にしない。

### [CT のデフォルト有効化](../behavior-changes/target/security/enable-ct-by-default.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上ではplatform TLSのCTが既定で有効になる。NSCでuser CAまたは@raw trust anchorを指定した構成は明示CT設定がなければ既定検証が無効になるため、private CA/PKIがCT非対応というだけで一律に接続失敗とは扱わない。
- 未確認: 実TLS handshake・CT log/DNS/時刻・独自network SDKの信頼managerは未検証。

### [CP2での厳格なSQL検証の強制](../behavior-changes/target/security/enforce-strict-sql-checks-cp2.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上ではREAD_CONTACTS相当の権限がない呼出元の対象Data URI queryにstrict columns/grammar検証が適用される。Contact Picker Sessionから転送されるqueryは別のstrict適用経路を持つ。
- 未確認: 実機provider query/exceptionは未実施。全URIをstrict適用と一般化しない。

### [CP2データビューの個人識別情報（PII）フィールドの制限](../behavior-changes/target/security/restrict-pii-fields-cp2-data-view.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上のCP2 Data viewではraw-contactのPII関連column参照が制限される。全連絡先PIIが消える変更とせず、許可projectionとRawContacts URI等の正式経路を分ける。
- 未確認: OEM/provider flag配布状態と実queryの観測は未検証。

### [ネイティブコードの動的読み込みの安全性強化（DCL-C）](../behavior-changes/target/security/safer-native-dcl-c.md)

- 分類・信頼度: `TARGET_SDK_37_CONDITIONAL` / High
- 再確認結果: Android17/target37以上ではSystem.loadでアプリから読み込む書込み可能なnative fileが拒否され、UnsatisfiedLinkErrorになる。read-only filesystem、privileged UIDの除外、System.loadLibraryの別経路を区別する。
- 未確認: 実機load/例外観測とnative dlopen別経路は未検証。

