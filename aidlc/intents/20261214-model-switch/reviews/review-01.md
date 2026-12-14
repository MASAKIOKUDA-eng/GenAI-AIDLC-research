# レビュー 01：生成 AI の切り替え（提供終了への備え）

- 日付：2026 年 12 月 14 日
- レビューした人（役割）：AI によるセルフチェック。職員の確認（G3）はこれから

## 要約（幹部の方向け）

- 計画どおりに、源内の設定とプログラムを変更しました。
- 自動の確認は、すべて合格しました。今回新しく加えた確認も含みます。
  - 3 か所の設定がそろっているか
  - 国内で処理される AI だけになっているか
- 書き方の確認では、問題が 4 件見つかりました。4 件とも変更前からあったもので、今回の変更で増えたものはありません。
- 新しい AI の料金は、まだ目安の値で登録しています。正式な料金が情報システム担当から届いたら、差し替えます。
- 実際に AI が答えるかどうかは、まだ確かめていません。検証環境に反映した後に、職員の方が画面で確かめます。

## 変更したファイル

| ファイル | 変更 |
|---|---|
| `gennai/packages/common/src/application/model.ts` | Sonnet 5.5、Haiku 5.5 の表示名と説明を追加 |
| `gennai/packages/cdk/lambda/utils/models.ts` | 2 つのモデルの呼び出し設定を追加。`temperature` を送らない |
| `gennai/packages/cdk/lambda/utils/modelPricing.json` | 2 つのモデルの単価を追加（推定値） |
| `gennai/packages/cdk/cdk.json` | `modelIds` を 3 つに、`defaultModelId` を追加、`hiddenUseCases.image: true` |
| `gennai/packages/cdk/env-parameters/self-hosting-template.ts` | 上と同じ。説明コメントも更新 |
| `gennai/packages/cdk/lib/stack-input.ts` | `modelIds` と `defaultModelId` の既定値を更新 |
| `gennai/packages/cdk/tests/invariants/model-ids-consistency.test.ts`（新規） | 3 か所の一致、`jp.` のみ、既定が先頭、定義と単価があることを確認 |

## セルフチェック（AI）

| No | 確認 | 結果 |
|---|---|---|
| 1 | 変更前の単体テスト（common 44 件、cdk 943 件、web 794 件） | すべて成功 |
| 2 | 変更後の単体テスト（common 44 件、cdk 954 件、web 794 件） | すべて成功。cdk の増分 11 件は新しいテスト |
| 3 | lint（cdk） | エラー 4 件。変更前と同じ 4 件で、今回の変更で増えたものはない（`createMessages.ts` 2 件、`bedrockApi.ts` 1 件、`models.ts` の既存の `==` 1 件。`models.ts` は行がずれただけ） |
| 4 | lint（web） | エラーなし（警告 1 件は既存） |
| 5 | 書式（biome format、変更したファイル） | 差分なし |
| 6 | Haiku 5.5 に軽量フラグ（`LIGHT`）を付けていない | 付けていない。付けると Lambda の既定モデルが Haiku 5.5 になるため |
| 7 | IAM の許可 | `modelIds` から作られるため、3 つの `jp.` プロファイルに減る（synth での確認は情シス） |
| 8 | 計画で「直す」としていた既存テスト | 直す必要がなかった。既存テストが使うモデル ID は定義に残っているため |

## 残っている点

- 単価は推定値。情シスの回答（request-to-ict.md）で差し替える
  - Sonnet 5.5：入力 2.2／出力 11／キャッシュ読み込み 0.11／キャッシュ書き込み 2.75 USD
  - Haiku 5.5：入力 0.11／出力 0.55／キャッシュ読み込み 0.011／キャッシュ書き込み 0.1375 USD
  - キャッシュの単価は、Anthropic の公表価格と、既存の単価の比率から推定した
- `temperature` を送らない設定が Bedrock で正しく動くか（400 にならないか）は、検証環境で確かめる（plan.md の検証項目 8）
- `imageGenerationModelIds` は終了済みの Nova Canvas のまま。画面では隠している。次の作業で扱う

## 結果

- G3：**承認**（2026-12-14、依頼者（自治体職員）、返答「G3承認」）
- 保存（コミット）：`e4fdf5d`（e4fdf5d8f22e93437b76bbd8b5c4790fde84fabf）、ブランチ `aidlc/20261214-model-switch`。G3 の承認（2026-12-14）の**あとに**、依頼者の了承（返答「ブランチにコミットしてください」）を得て保存した。源内（gennai/）の変更は G3 で承認した内容から変えていない。同じコミットには、G3 の後に作った operations.md と記録類も含まれる
