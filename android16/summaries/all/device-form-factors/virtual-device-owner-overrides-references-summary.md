<a id="references-one-page-summary"></a>

# References 要約

## 結論

主分類:
- `OS_UPDATE_ALL_APPS`

ただし、`References` section 自体は independent runtime behavior change ではない。公式本文は `Companion app streaming` への参照リンクのみである。正式分類に documentation-reference-only がないため、親項目 `Virtual device owner overrides` に合わせて `OS_UPDATE_ALL_APPS` を使う。

実際の互換性影響は、親項目の `Per-app overrides` と `Common breaking changes` に属する。trusted / privileged virtual device owner が selected virtual display 上で orientation、aspect ratio、resizability restrictions を無視できる場合、large screen / external display 上で phone portrait 前提 UI が崩れ得る。

- 主分類: `OS_UPDATE_ALL_APPS`
- 信頼度: Medium

## 必要な対応

- `References` を独立 breaking change として扱わない。
- 実際の migration / QA は親項目 `Per-app overrides` と `Common breaking changes` に紐付ける。
- projection 対象になり得る app は adaptive layout / large screen / external input QA を行う。
- source.android の正しい参照先 `https://source.android.com/docs/core/permissions/app-streaming` を継続確認する。

## 対象条件

### 影響対象

- companion app streaming / virtual device projection で利用されるアプリ。
- virtual device owner / privileged companion app と連携するアプリ。
- phone portrait 専用 UI のアプリ。
- 固定方向 / aspect ratio / `resizeableActivity=false`に依存するアプリ。
- large screen / external display / desktop mode / Chromebook / car display / VR display で利用され得るアプリ。
- adaptive layout / responsive UI へ移行すべきアプリ。
- References / companion app streaming documentation を確認すべきアプリ。

## 検証と未確認

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。

- この参照節自体は独立した実行時変更ではなく、実装根拠は親項目に属する。関連コードのAndroid 15への存在と、OEM・製品ごとの投影挙動を分けて扱う。

<a id="evidence-gaps"></a>

### 不足している根拠

- 正しい参照先は `https://source.android.com/docs/core/permissions/app-streaming`。参照先 path を取り違えないように注意が必要。
- Android 15 tag にも関連 API / aconfig flag が存在するため、AOSP diff だけで導入時点は断定しない。
- OEM / product-specific projection behavior は framework evidence と分けて確認する。

詳細な条件別の期待挙動、検証項目、根拠、調査履歴は[主レポートの補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md#要約の補足記録)を参照する。

## 根拠と判断状態

[主レポート](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md)の公式記述・AOSP根拠・適用条件と、[補足記録](../../../behavior-changes/all/device-form-factors/virtual-device-owner-overrides-references.md#要約の補足記録)を参照する。

<a id="human-decision-placeholder"></a>

### 所有者の判断

- 最終優先度:
- Final severity:
- 顧客説明の優先度:
- リリース可否:
- Required documentation follow-up:
- Required app-side migration:
- Required QA scope:
