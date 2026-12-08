# Android 16 全項目の技術的再検証（2026-12-08）

主レポート48件と対応する要約を、公式Behavior Changesと最新の通常AOSPリリースタグで再確認した。実機観測・対象アプリビルドは未実施。所有者の判断は保持した。

- 比較元: `android-15.0.0_r36`
- 比較先: `android-16.0.0_r4`
- 証拠project数: 11
- 公式文書の確認日: 2026-12-08（現行ページと既存主張を比較。旧ページ保存版との逐語差分ではない）
- [機械可読の全件記録](REVALIDATION_2026-12-08.json): 全ファイルの確認結果、出力SHA-256、コマンド、適用条件、未確認、変更前後の分類・信頼度。

## 分類・信頼度の変更

- [16 KBページサイズの互換モード 調査レポート](../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md): `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`、High → Medium。Android 16の16KB端末では、4KB向けnative libraryを持つ一部アプリに互換モードが用意され、targetSdkVersion 36化だけが適用条件ではない。manifestでのモード制御は確認したが、公式が説明するmanifestだけでの起動警告抑止はr4の実制御経路から直接裏付けられず、実機検証を要する。
- [順序付きブロードキャストの優先度をプロセス内に限定 - 調査レポート](../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md): `OS_UPDATE_ALL_APPS` → `OS_UPDATE_ALL_APPS`、Medium-High → Medium。公式はAndroid 16でプロセスをまたぐ受信順を優先度で保証しないと説明しており、順序依存を外す対応候補は維持する。AOSPでは動的登録receiverの優先度補正とunorderedの優先度付き配送制約は確認したが、LIMIT_PRIORITY_SCOPEがordered broadcastの逐次配送を直接変更するという既存説明は訂正する。

## 検証範囲と制約

公式セクション→関連するソースの明示タグshow/diff→適用条件→レポート→要約の順に確認した。Android 17は旧r1→r2差分も確認した。パス移管は削除と同一視せず、必要な追加projectを取得した。全ワークスペースは確認時cleanで、作業ツリーを証拠に使用していない。

Mainline/OEMの出荷構成、feature flag既定値、実機のcallback・通信エラー・画面・音声は未観測。公式文書とソースに差がある箇所は統一せず、各項目の制約として残した。Android 17のCompat公式ページは確認時HTTP404のため、ソースのannotationと呼出経路を確認した。

## 全件の確認結果

### [ボンド喪失時の処理改善 調査レポート](../behavior-changes/all/connectivity/improved-bond-loss-handling.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: 再接続で認証できない既存Bluetoothボンドはリンクを切断し、ローカルのボンド情報を保持してシステムが再ペアリングを案内する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
- 未確認: 当初調査でAndroid 15のボンド自動削除とペアリング継続を確認したのはBR/EDRの着信ペアリング経路であり、LE/GATTへ同じ処理を一般化しない。OEMの通知・Settings画面はAOSPと異なる可能性がある。

### [16 KBページサイズの互換モード 調査レポート](../behavior-changes/all/core-functionality/16-kb-page-size-compatibility-mode.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android 16の16KB端末では、4KB向けnative libraryを持つ一部アプリに互換モードが用意され、targetSdkVersion 36化だけが適用条件ではない。manifestでのモード制御は確認したが、公式が説明するmanifestだけでの起動警告抑止はr4の実制御経路から直接裏付けられず、実機検証を要する。
- 未確認: 公式文書のmanifest指定による警告抑止と、16r4のPackageSetting/getPageSizeCompatWarningMessage経路の対応を確定できていない。互換実行機構と警告抑止例外の信頼度を分ける。

### [放棄された空ジョブの停止理由 調査レポート](../behavior-changes/all/core-functionality/abandoned-empty-jobs-stop-reason.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: JobParametersがGCされjobFinishedが呼ばれていないtimeoutにSTOP_REASON_TIMEOUT_ABANDONEDが割り当てられる。 条件変更。定数と基本cleanerはr36にもあり、r4では372529068による逆向き抑止と実行状態チェックを追加。単なる新定数追加ではない。
- 未確認: WorkManager・DownloadManagerの非影響に関する説明は公式文書に基づく。Jetpack側の詳細実装とAndroid 15製品ビルドの有効化状態まで確認したものではない。

### [ART内部の変更 調査レポート](../behavior-changes/all/core-functionality/art-internal-changes.md)

- 分類・信頼度: `MAINLINE_OR_PLAY_SYSTEM_UPDATE` / High
- 再確認結果: ART内部構造依存はAndroid16だけでなくARTのGoogle Play system updateを受ける旧OSでも壊れ得る。 ART内部定義・APEX構成が更新。hiddenapiの内部bit/precedenceなどを再比較したが、個別app/SDKの破損とは同一視しない。
- 未確認: ARTの実配信バージョンは端末・配信経路・Google Playシステム更新の状態に依存し、AOSPタグだけでは確定できない。個別ライブラリの影響もバージョンと利用経路ごとの確認が必要である。

### [JobInfo#setImportantWhileForegroundの全面的な非推奨化 調査レポート](../behavior-changes/all/core-functionality/fully-deprecating-jobinfo-setimportantwhileforeground.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: setImportantWhileForeground呼出しは無視され、isImportantWhileForegroundはfalseを返す。 実効処理削除。r36のignoreImportantWhileForeground flag依存API/controller経路を、r4の無条件no-op/falseと比較した。
- 未確認: 当初調査では、WorkManager内部の呼出し有無は依存バージョン別の追加確認、Android 15製品ビルドのフラグ状態は端末依存としている。保存済みジョブに旧フラグが残る場合の挙動も、実機確認候補として記録されている。

### [JobSchedulerの割当量の最適化 - テスト 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations-testing.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: quota overrideのcompat enableでtop開始job/FGS並行jobへの一部強制を外して比較できる。 条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。
- 未確認: WorkManagerの停止理由APIとDownloadManagerの詳細動作は、ライブラリの版やJobSchedulerの利用経路に依存する。Android 15製品ビルドの既定フラグ状態は、タグ上の準備コードだけでは確定できない。

### [JobSchedulerの割当量の最適化 調査レポート](../behavior-changes/all/core-functionality/jobscheduler-quota-optimizations.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: active bucket、top状態で開始後不可視になったjob、FGS並行jobにも実行時間quotaを適用する。 条件変更と既定quota調整。r36のenforceQuotaPolicyToFgsJobs/enforceQuotaPolicyToTopStartedJobs feature flagを削除し、r4ではcompat overrideだけで旧例外へ戻す。
- 未確認: WorkManagerでの停止理由の取得・対応付けはJetpackのバージョンに依存する。DownloadManagerの影響も適用除外や代理ジョブの条件によるため、当初調査の仮説を個別アプリで確認済みの結果としない。

### [順序付きブロードキャストの優先度をプロセス内に限定 - 調査レポート](../behavior-changes/all/core-functionality/ordered-broadcast-priority-scope-no-longer-global.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: 公式はAndroid 16でプロセスをまたぐ受信順を優先度で保証しないと説明しており、順序依存を外す対応候補は維持する。AOSPでは動的登録receiverの優先度補正とunorderedの優先度付き配送制約は確認したが、LIMIT_PRIORITY_SCOPEがordered broadcastの逐次配送を直接変更するという既存説明は訂正する。
- 未確認: 当初調査では、Manifestに宣言したreceiverの優先度補正を、動的登録receiverと同じ処理として直接確認できていない。Change IDはAOSPで確認したが、公式一覧への掲載と一般的な切替手段は未確認としている。

### [Common breaking changes 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-common-breaking-changes.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium-High
- 再確認結果: 縦長小画面を前提にしたレイアウトは車載・Chromebook等への投影で崩れる可能性がある。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 未確認: 関連APIとフラグはAndroid 15タグにも存在するため、タグ差分だけで完全な新規導入と断定しない。投影先ごとの有効化状態と画面・入力の挙動は、OEMや製品実装を分けて確認する必要がある。

### [Per-app overrides 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-per-app-overrides.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium-High
- 再確認結果: virtual device ownerは管理する一部仮想デバイスでアプリの向き、縦横比、リサイズ制約を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 未確認: Android 15にも関連APIとフラグが存在し、実際の有効化状態は製品ビルドや所有者実装に依存する。AOSPの一般実装だけで、PC・VR・車載・Chromebook等の個別挙動を保証しない。

### [References 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: References節はCompanion app streamingの参照先を提示する。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 未確認: この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。

### [仮想デバイス所有者による設定の上書き 調査レポート](../behavior-changes/all/device-form-factors/virtual-device-owner-overrides.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium-High
- 再確認結果: 信頼・権限を持つvirtual device ownerが端末上のアプリを外部表示へ投影し設定を上書きできる。 基礎owner API/WM分岐はr36にも存在する。r4でAndroid16固有のall-apps案内と結びつけるが、API追加時期を単純diffから断定しない。
- 未確認: 当初調査ではAOSPのframework・servicesを中心に確認しており、製品ビルドのフラグ既定値やPixel・OEMの投影UIまでは確定していない。Android 15にも関連APIがあるため、コードの存在だけで導入時点を断定しない。

### [Android 16対象アプリへの相互参照 調査レポート](../behavior-changes/all/overview/apps-targeting-android-16-cross-reference.md)

- 分類・信頼度: `UNKNOWN_NEEDS_MORE_EVIDENCE` / High for documentation role; Low for runtime applicability, because no runtime behavior exists for this item
- 再確認結果: この項目はAndroid 16のtarget専用ページへの案内であり、独立した実行時の挙動変更ではない。targetSdkVersion 36への対応要否は参照先の各調査単位で判定する。
- 未確認: 信頼度の高評価は文書の参照導線としての位置づけに対するもので、個々の実行時適用条件を保証するものではない。当初調査で指定アンカーは確認できず、最寄りの公式ページ間リンクを対象としている。

### [コンパニオンアプリへの探索タイムアウト通知の廃止 - 調査レポート](../behavior-changes/all/security/companion-apps-no-longer-notified-of-discovery-timeouts.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / High
- 再確認結果: CDMの探索タイムアウトはアプリへ専用結果を直接返さず、ダイアログ終了後RESULT_USER_REJECTEDで通知する。 runtime処理変更。r36のFINISHED_TIMEOUT→cancel(RESULT_DISCOVERY_TIMEOUT)を削除し、r4はtimeoutメッセージと手動終了へ変更。
- 未確認: 当初調査では、この挙動を直接確認するCTS・ユニットテストは検索範囲内で見つかっていない。システムUIの表示とアプリへの結果通知は、実機・エミュレーターで確認する候補として記録されている。

### [Intentリダイレクト保護の適用除外 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-opt-out.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Intentの起動保護から除外するremoveLaunchSecurityProtection()があり、使用は必要最小限に限る。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
- 未確認: Activity起動と同じ強制適用がservice・bind・broadcast経路にもあるとは確認できていない。Android 15製品上のAPI利用可否と、Intentの複製・転送を経た適用除外の挙動には追加確認が残る。

### [For applications compiling against Android 15 (API level 35) or lower 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks-targeting-before-16.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: API35以下でコンパイルしてもreflectionで除外APIへアクセスする案内があるが非推奨。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
- 未確認: 当初調査では、API 35 SDKの実物とAndroid 15端末でのreflection・直接呼出しの利用可否は別途確認としている。Activity以外の経路やビルド最適化を含め、回避策の成功を一律に保証しない。

### [Intentリダイレクト攻撃からの保護強化 調査レポート](../behavior-changes/all/security/improved-security-against-intent-redirection-attacks.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android16は外部由来のサブIntent転送攻撃への既定保護を提供する。 条件変更・補強。creator token/opt-outはr36にもあり、r4ではserver catch-all key収集などが拡張される。Activity起動時のcreator権限/URI grant確認を再読した。
- 未確認: 当初調査ではservice・bind・broadcast経路の制約をActivityStarterと同等には確認できていない。Android 15製品ビルドの既定フラグとAPI公開状態も、タグに準備コードがあるだけでは確定できない。

### [テーマに合わせたアプリアイコンの自動生成](../behavior-changes/all/user-experience-and-system-ui/automatic-themed-app-icons.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: Android 16 QPR2以降・対応launcherでの変更。monochrome layerのないアプリにもシステムがテーマ付きアイコンを自動生成する。 生成controller連携の追加。r36→r4にMonoIconThemeFactory新規追加があり、systemui-libsの生成経路と接続する。
- 未確認: 比較先のAndroid 16 r4タグと公式説明の開始点であるQPR2は同一ではない。原調査ではQPR2製品版・Pixel Launcher・OEMランチャーの有効化状態と最終表示の追加確認が必要としている。

### [Deprecating disruptive accessibility announcements 調査レポート](../behavior-changes/all/user-experience-and-system-ui/deprecating-disruptive-accessibility-announcements.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: announceForAccessibility/TYPE_ANNOUNCEMENTを非推奨とし、pane title、live region、error表現への移行を案内する。 API非推奨化・推奨利用法の変更。主要View/AccessibilityEventの該当部分はr36にも同じで、r4で一律に送出禁止/例外化されたdiffはない。
- 未確認: 当初調査ではTalkBackや他の読み上げサービスの内部挙動までは確認していない。AOSPで実行時の一律遮断は確認できておらず、「Android 16で必ず読み上げられなくなる」とは説明しない。

### [Support for 3-button navigation 調査レポート](../behavior-changes/all/user-experience-and-system-ui/support-for-3-button-navigation-predictive-back.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium-High
- 再確認結果: 予測型戻るへ正しく移行したアプリでは、3ボタンの戻る長押しで予告アニメーションを使える。 3ボタン基礎入力経路はr36にもある。r4はShell側のcallback/WM transition処理を拡張し、manifest既定trueのrollout flagを除去。
- 未確認: 当初調査では実機UIの録画を実施していない。Pixel・OEMランチャーの表示やAndroidX・Navigation・Composeの具体挙動は、AOSPのSystemUI・Shellだけでは保証できない。

### [ボンド喪失処理におけるOEM実装差への対応 調査レポート](../behavior-changes/target/connectivity/adapting-to-varying-oem-implementations-bond-loss.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: ACTION_KEY_MISSINGが来る場合はlink切断/ボンド保持、来ないOEMでは従来のbond loss処理を継続する。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
- 未確認: 公式文書の対象SDKに関する表現と、確認したAOSP経路に対象SDKゲートがないことの関係には解釈を含む。通知・切断・ボンド保持の順序はOEMやBluetooth実装に依存し、AOSPと同一とは限らない。

### [ボンド喪失・暗号化変更に対応する新しいIntent 調査レポート](../behavior-changes/target/connectivity/new-intents-to-handle-bond-loss-and-encryption-changes.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: ACTION_KEY_MISSINGとACTION_ENCRYPTION_CHANGEを使い、remote bond lossと暗号化変化を把握できる。 条件変更と通知/API追加。r36のBR/EDR incoming pairingにあったボンド削除・ペアリング継続と、r4の非暗号化bond済み検出→key missing→切断を再比較した。LE経路の前提をBR/EDRから一般化しない。
- 未確認: 公式の「Android 16対象アプリ」とする説明を実行時ゲートと同一視しない。対象SDK 35の受信可否やOEMごとの通知差は、原調査のAOSP解釈だけで実機確認済みとはしない。

### [CompanionDeviceManagerによるBluetoothボンド削除API](../behavior-changes/target/connectivity/new-way-to-remove-bluetooth-bond.md)

- 分類・信頼度: `API_ADDITION_ONLY` / Medium
- 再確認結果: CDM associationで管理しているBluetooth機器をremoveBond(int)でunpairし、bond state broadcastで監視できる。 API_ADDITION_ONLYの説明を維持するが、removeBond method/bodyはr36とr4で同じflagged準備実装。初公開時点をソース存在だけで断定しない。
- 未確認: Android 15タグにflag付き定義があっても、一般向けSDKでの公開状態は確定しない。原調査ではSDKの実物による確認を追加事項としており、非同期処理の完了も戻り値だけでは判断しない。

### [固定間隔処理のスケジューリング最適化（Fixed rate work scheduling optimization）調査レポート](../behavior-changes/target/core-functionality/fixed-rate-work-scheduling-optimization.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: lifecycle復帰後にscheduleAtFixedRate未実行分をまとめず、直ちに実行するのは最大1回になる。 該当Timer/STPE core実装のタグ差分はなし。両タグにtarget36 compat gateとmissed-period補正が存在するため、Android16での公式適用方針とMainline/module状態を分ける。
- 未確認: Android 15タグにも同じ実装があり、端末のモジュール状態や強制有効化フラグによる差は別途確認が必要である。原調査の顧客向け主範囲はAndroid 16・targetSdkVersion 36以上としている。

### [大画面に適応するレイアウト 調査レポート](../behavior-changes/target/device-form-factors/adaptive-layouts.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: target36以上の大画面では向き、resize、aspect ratio制限が既定で無視され、window全体へ適応する必要がある。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: 当初調査ではAndroid 15・targetSdkVersion 36をAndroid 16と同じ挙動とは結論していない。OEM設定・ユーザー設定による表示差と、API 37以降の適用除外無効化は、このAndroid 16の調査範囲と分けて扱う。

### [Common breaking changes 調査レポート](../behavior-changes/target/device-form-factors/common-breaking-changes-adaptive-layouts.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: 固定縦画面/比率前提は伸長や画面外配置を招き、回転による再生成では状態保存が必要になる。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: 画面再生成や状態消失の影響は、configChanges・UI構成・状態管理の実装に依存する。原調査の影響予測はOEM設定やユーザー設定の差を含むため、特定アプリでの発生確認と同一視しない。

### [Exceptions 調査レポート](../behavior-changes/target/device-form-factors/exceptions-adaptive-layouts.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: game、利用者のaspect ratio設定による既定動作選択、sw600dp未満は大画面制約無視の例外。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: ゲームの例外はカテゴリ設定、ユーザーの例外はアスペクト比設定の条件に依存する。OEM・DeviceConfigによる小画面への上書きは、標準の大画面向け適用条件と区別する。

### [Ignore orientation, resizability, and aspect ratio restrictions 調査レポート](../behavior-changes/target/device-form-factors/ignore-orientation-resizability-and-aspect-ratio-restrictions.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: target36以上/sw600dp以上で向き、resize、aspect ratio制約を無視しpillarboxingを使わない。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: 当初調査ではAndroid 15・targetSdkVersion 36の実機挙動をAndroid 16と同等とは確認していない。OEM設定・ユーザー設定と、API 37以降の適用除外無効化は別の確認範囲としている。

### [Implementation details 調査レポート](../behavior-changes/target/device-form-factors/implementation-details-adaptive-layouts.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: 大画面でmanifest/runtimeの向き、resize、aspect ratio制約が無視される対象属性/APIを列挙する。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: getRequestedOrientation()が「無視される」とする説明を、戻り値が常に書き換えられる意味へ読み替えない。原調査では戻り値・実際の向き・ウィンドウ領域を分け、端末とアプリの構成による差を確認する必要があるとしている。

### [大画面対応の一時的な適用除外 調査レポート](../behavior-changes/target/device-form-factors/temporary-opt-out-adaptive-layouts.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY=trueをactivity/applicationに設定して一時的に従来表示へ戻せる。 条件追加・opt-out追加。baselineにもuniversal resizable準備実装があるが、r4ではapplication/activity propertyとDeviceConfig追加制御を含む。実効orientation/aspect/resizability policyを判定する。
- 未確認: 一時的な適用除外で従来の互換表示側へ戻しても、端末設定やユーザー設定によって見え方は変わり得る。API 37以降への恒久策ではなく、Android 16の調査時点の回避方法として扱う。

### [健康・フィットネス権限 調査レポート](../behavior-changes/target/health-and-fitness/health-and-fitness-permissions.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High for platform permissions / Sensor.TYPE_HEART_RATE / FGS health / Health Connect permission mechanism.; Medium for Wear OS Health Services / ProtoLayout API details.
- 再確認結果: BODY_SENSORS系を粒度の細かいhealth権限へ移行し、背景アクセスはREAD_HEALTH_DATA_IN_BACKGROUNDを使う。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
- 未確認: 信頼度はplatformの権限移行とWear側の評価を分けて読む。既存のBODY_SENSORSのみを持つ場合の失敗箇所や、権限UI・バックグラウンド権限の組合せによる違いには、原調査の推定と個別検証候補が含まれる。

### [Mobile apps 調査レポート](../behavior-changes/target/health-and-fitness/mobile-apps-health-fitness-permissions.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High for mobile privacy policy / rationale activity requirement and revoke path.; Medium for Wear OS Health Services / ProtoLayout details.
- 再確認結果: granular health permissionへ移行するmobile appはprivacy policy/rationale activity宣言が必要で、欠如すると権限が取り消される。 permission API・移行条件の変更。FGS policyのBODY_SENSORSをgranular healthへ置換し、HealthFitnessは明示要求とsplit由来・watchの条件を分離する。
- 未確認: モバイルアプリとWear OSの評価範囲・信頼度を混同しない。Activityの宣言だけでなく有効状態・解決可否、権限移行による付与と明示要求による付与の違いには、原調査の推定を含む。

### [アプリが所有する写真](../behavior-changes/target/privacy/app-owned-photos.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: selected media権限でapp-owned写真が事前選択され、ユーザーが外すとアプリのアクセスが取り消される。 機能追加。r36にないFilesOwnershipUtilsとowner消去経路をr4で追加し、selected媒体のユーザー取り消しをapp-owned特権より優先する。
- 未確認: 当初調査ではPermissionControllerから選択画面を起動する全呼出し経路までは追跡していない。クラウドメディア、仕事用プロファイル、複製アプリ等の結果はローカルMediaProviderの根拠だけで断定しない。

### [ローカルネットワーク権限 - 明示的有効化の開発者向け手順](../behavior-changes/target/privacy/local-network-permission-developer-guidance-opt-in.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 当初調査では、互換性フラグを無効化した後の遮断マップ更新の即時性は実機確認事項としている。将来の権限・NsdManager・Output Switcherの経路は、当時の計画と未確認事項であり、後続版の結果と混ぜない。

### [ローカルネットワーク権限 - エラー](../behavior-changes/target/privacy/local-network-permission-errors.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 当初調査では、パケット破棄からerrnoに至る全経路と、Java・OkHttp・Cronet・WebViewで表面化する正確な例外・メッセージは未確認としている。BPFの遮断根拠だけで、アプリに必ず同じエラーが返るとは断定しない。

### [ローカルネットワーク権限 - 影響](../behavior-changes/target/privacy/local-network-permission-impact.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 当初調査で将来の適用SDK・権限UI・NsdManagerの経路は未確定、WebViewの継承経路とOutput Switcher全体も追加確認としている。これらは調査時点の計画・推定であり、Android 16の確認済み動作と分ける。

### [ローカルネットワーク権限 - ローカルネットワークの定義](../behavior-changes/target/privacy/local-network-permission-local-network-definition.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 当初調査では、携帯網・VPNの除外、broadcast対応interfaceの判定、Ethernet・Thread固有の経路は十分に確認できていない。IPv6の複数サブネットも当時の公式説明では未確定として記録されている。

### [ローカルネットワーク権限 - リリース計画](../behavior-changes/target/privacy/local-network-permission-release-plan.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 将来の最終適用SDK、権限グループ・確認UI・取消し動作、NsdManager等の経路は原調査時点の未確定事項である。Android 16の明示的有効化による検証と、将来計画に関する推定を分ける。

### [ローカルネットワーク権限](../behavior-changes/target/privacy/local-network-permission.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Android 16のローカルネットワーク保護は明示的にcompatを有効化する検証段階であり、OS更新やtargetSdkVersion 36への変更だけでは適用されない。AOSP r4のRESTRICT_LOCAL_NETWORK=365139289は@Disabledで、既存の@EnabledAfter(targetSdkVersion = 36)という説明を訂正する。
- 未確認: 将来の対象SDK・権限と、NsdManager・WebViewへの適用方法は、原調査ではコメントや計画からの推論を含む。Android 16の検証条件を説明する記録として扱い、後続リリースの確定動作へ読み替えない。

### [GPUシステムコールの制限: FAQ](../behavior-changes/target/security/gpu-syscall-filtering-faq.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: 公式の対象はMali搭載Pixelの製品ビルドと、保護を採用するOEM端末であり、targetSdkVersion 36専用の一般API変更として扱わない。AOSPではIOCTL制限を構成するmacroを確認したが、公開ソースだけで個別Mali製品の実効policyや全例外を確定していない。
- 未確認: 具体的なMaliベンダーポリシーとArmのIOCTL分類資料、実機の拒否結果までは確認されていない。公式説明とSELinuxマクロからの推定を、個別端末での適用確認やアプリ障害の証明としない。

### [GPUシステムコールの制限](../behavior-changes/target/security/gpu-syscall-filtering.md)

- 分類・信頼度: `OS_UPDATE_ALL_APPS` / Medium
- 再確認結果: 公式の対象はMali搭載Pixelの製品ビルドと、保護を採用するOEM端末であり、targetSdkVersion 36専用の一般API変更として扱わない。AOSPではIOCTL制限を構成するmacroを確認したが、公開ソースだけで個別Mali製品の実効policyや全例外を確定していない。
- 未確認: 具体的なMaliベンダーポリシー、ArmのIOCTL分類資料、実機の拒否結果による照合が原調査の追加確認事項である。拒否ログだけで、対象アプリの機能障害が発生したとは判断しない。

### [MediaStoreのバージョン固定](../behavior-changes/target/security/mediastore-version-lockdown.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: MediaStoreのversion文字列はtarget36以上かつversionLockdownフラグが有効なら、DB UUIDと呼出UIDから生成するopaqueな値になる。r36にも同じ主要実装があるため、OSタグ差による新規hash処理の追加ではなく、公式の適用方針・compat既定状態・モジュール状態を分けて説明する。
- 未確認: アプリ更新・再インストール、仕事用プロファイル、ユーザーやvolumeの違いによるトークン変化は、原調査では実装からの推論を含む。端末上での実測結果と区別する。

### [Intentの安全性強化 - 影響](../behavior-changes/target/security/safer-intents-impact.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: Safer Intentsの初期影響はmanifestで明示的に有効化したアプリへ限定し、将来既定化を計画する。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
- 未確認: 対象SDK 35で明示的に有効化した場合の適用はAOSP実装からの推定を含み、実機・SDKツールによる追加確認候補である。将来の既定強制適用は当時の計画として扱う。

### [Intentの安全性強化 - テストとデバッグ](../behavior-changes/target/security/safer-intents-testing-and-debugging.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: enforcement中にblockされたIntentはPackageManagerの警告ログで確認できる。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
- 未確認: 対象SDK 35でも明示設定が保存されれば適用されるという解釈には、実機・SDKツールでの追加確認が残る。警告検出による事前発見も原調査の検証候補であり、個別アプリの合否結果ではない。

### [Intentの安全性強化](../behavior-changes/target/security/safer-intents.md)

- 分類・信頼度: `OPT_IN_ONLY` / High
- 再確認結果: 受信アプリがmanifest intentMatchingFlagsで厳格matchingへopt-inし、明示Intentもfilter/action整合を求める。 主要matching関数はr36にも存在し該当差分なし。r4でもreceiver manifest flagを使うopt-inとresolver除去/warningの直接対応を再確認した。
- 未確認: 対象SDK 35での明示的有効化と将来の既定強制適用については、原調査の実装解釈・計画に関する推論を含む。実機・CTS・SDKツールで確認済みの結果とは区別する。

### [画面端までの描画の適用除外を廃止 - 調査レポート](../behavior-changes/target/user-experience-and-system-ui/edge-to-edge-opt-out-going-away.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / High
- 再確認結果: target36ではedge-to-edge opt-out属性が無効になるが、同じtarget36アプリでもAndroid15上では属性が引き続き機能する。 gate追加と既定変更。r36には377864165がなく、r4で@EnabledSince(BAKLAVA)とPhoneWindow/ActivityRecordへの接続が追加される。
- 未確認: 当初調査では、互換性フラグで旧挙動へ戻せる可能性は推定にとどまり、公開互換性一覧にも掲載を確認できていない。顧客向けの確実な切戻し手段として案内しない。

### [Elegant font APIの非推奨化と無効化 - 調査レポート](../behavior-changes/target/user-experience-and-system-ui/elegant-font-apis-deprecated-and-disabled.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / Medium
- 再確認結果: target36でelegantTextHeight属性は無視され、制御対象UI fontは廃止される。 主要gate/false override抑止はr36にも同じで、r4での新規追加とは断定しない。API非推奨とcompact font metricsへ戻せなくなる条件を分ける。
- 未確認: Android 15にも同じ主要ゲートがあるため、targetSdkVersion 36アプリの実行可否と既定適用は端末・SDK条件の追加確認が必要である。Composeのみの画面を含む実表示の差は、原調査のplatform根拠だけで確定しない。

### [予測型「戻る」への移行または適用除外が必要 - 調査レポート](../behavior-changes/target/user-experience-and-system-ui/migration-or-opt-out-required-for-predictive-back.md)

- 分類・信頼度: `TARGET_SDK_36_CONDITIONAL` / Medium
- 再確認結果: Android16以降/target36以上で予測型戻るのsystem animationが既定有効、onBackPressed/KEYCODE_BACK配信が変わる。 既定条件変更。r36のpredictiveBackDefaultEnableSdk36 flagを外し、r4はtarget>35でmanifest default true。ViewRootImplのKEYCODE_BACK forwarding抑止は別flag依存。
- 未確認: 当初調査ではpredictive_back_stop_keycode_back_forwardingの製品版での既定状態を、ソース検索だけでは完全に追跡できていない。公式説明と確認済みのManifest既定値の根拠を、全製品ビルドの実測保証と区別する。

