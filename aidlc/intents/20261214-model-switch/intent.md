# 要件：生成 AI の切り替え（提供終了への備え）

この書類は、源内（職員が使う生成 AI の環境）で使っている AI の一部が提供終了になることに備え、何を、なぜ、どう変えるかをまとめたものです。前半は幹部の方向けの要約です。後半の「付録」は、情報システム担当と開発者向けの技術的な記録です。

## 1. 要点

- 源内でふだん使っている AI（Claude Sonnet 4.5）は、**2027 年 4 月 8 日で提供が終わります**。
- そこで、後継の新しい AI（**Claude Sonnet 5.5**）に切り替えます。
- 職員が入力した文章が**国内（東京・大阪）だけで処理される** AI に限って使います。
- 画像を作る機能は、AI の提供が 2026 年 9 月 30 日にすでに終わり、**いまは使えません**。代わりになる AI を探す作業は、次の機会に行います。それまでは、この機能を画面から隠します。

## 2. なぜ必要か

- 提供が終わった AI は使えなくなり、職員が源内を使えなくなります。
- 提供終了が近い AI は、15 日使わないと使えなくなることがあります。また、終了の数か月前から料金が上がることがあります。そのため、早めの切り替えが必要です。
- 調べたところ、源内の設定は 3 か所に分かれていて、中身が食い違っていました。そのため、提供終了が近い AI が一部の設定に残っていました。

## 3. 決めたこと

| 項目 | 決めた内容 | 理由 |
|---|---|---|
| ふだん使いの AI | Claude Sonnet 4.5 から **Claude Sonnet 5.5** に替える | 国内だけで処理でき、提供期間も候補の中でいちばん長い |
| 速さを重視する AI | Claude Haiku 4.5 から **Claude Haiku 5.5** に替える | 国内だけで処理でき、料金も安くなる見込み |
| 難しい問題を考えさせる AI | **Claude Opus 4.8** はそのまま使う | いまも使っていて、国内だけで処理される |
| 国内で処理されるか確認できない AI | **Amazon Nova Lite** は使わない | 国内だけで処理されるかを確認できなかった |
| 画面を開いたときの AI | **Claude Sonnet 5.5** が最初から選ばれているようにする | ふだん使いの AI のため |
| 3 か所の設定 | **同じ中身にそろえる**。そろっているかを自動で確かめる仕組みも加える | 今回のような食い違いを繰り返さないため |
| 画像を作る機能 | **画面から隠す**。代わりの AI は次の機会に探す | 国内で使える代わりの AI が見つからなかったため |

この変更で、職員が画面で選べる AI は次の 3 つになります。

1. Claude Sonnet 5.5（ふだん使い。最初から選ばれている）
2. Claude Haiku 5.5（速さを重視するとき）
3. Claude Opus 4.8（難しい問題を考えさせるとき）

## 4. 職員への影響

- 選べる AI の名前と数が変わります。
- 回答の書き方や長さが、これまでと少し変わることがあります。
- 画像を作る機能が、メニューに表示されなくなります。
- 切り替え前に始めた会話をそのまま続けると、「このモデルは使用できません。」と表示されることがあります。その場合は、新しい会話を始めてください。
- これらは、切り替えの前に職員へお知らせします。

## 5. 費用

料金の目安です。正式な料金は、情報システム担当に確認を依頼しています。

| AI | 料金の目安（いまの AI と比べて） |
|---|---|
| Claude Sonnet 5.5 | Claude Sonnet 4.5 の**約 3 分の 2** |
| Claude Haiku 5.5 | Claude Haiku 4.5 の**約 10 分の 1** |
| Claude Opus 4.8 | 変わらない |

新しい AI は、答える前に「考える」処理をします。その分も料金に含まれるため、月々の合計が上の割合どおりに下がるとは限りません。実際の金額は、検証環境で同じ質問をして比べます。

## 6. 今回は扱わないこと

- 本番環境への反映（今回は検証環境での確認までです）
- 画像を作る機能の代わりの AI 探し（次の機会に行います）
- 源内全体で、データを国内で扱えているかの見直し（今回は AI に送る文章に限ります。全体は別の機会に行います）

## 7. 承認

- 要件の承認（G1）：**承認済み**（2026 年 12 月 14 日、依頼者（自治体職員））
  - 承認の時点で、「選べる AI を 3 つにすること」と「画像の機能を隠すこと」には、はっきりしたお返事をいただいていませんでした。そのため、直前に示した提案どおりで承認いただいたものとして扱っています。

---

## 付録：技術的な詳細（情報システム担当・開発者向け）

以下は、調査と判断の経過の記録です。

### 依頼

- 依頼した人（役割）：検証リポジトリの担当者
- きっかけ：源内で使っている生成 AI モデルの提供終了への備え（2026-12-14 の依頼）

### 提供終了の状況（一次情報：Amazon Bedrock のモデルカード、2026-12-14 に確認）

| モデル（設定の ID） | 状態 | 提供終了（EOL） | 出典 |
|---|---|---|---|
| Claude Sonnet 4.5（`jp.anthropic.claude-sonnet-4-5-20250929-v1:0`） | **Legacy** | **2027-04-08** | [model-card-anthropic-claude-sonnet-4-5](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-5.html) |
| Amazon Nova Canvas（`amazon.nova-canvas-v1:0`、画像生成） | **EOL** | **2026-09-30（終了済み）** | [model-card-amazon-nova-canvas](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-canvas.html) |
| Amazon Nova Lite（`amazon.nova-lite-v1:0`） | Active と表示。ただし「EOL no sooner than: Dec 05, 2025」と食い違う | 未定 | [model-card-amazon-nova-lite](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html) |
| Claude Haiku 4.5（`jp.anthropic.claude-haiku-4-5-20251001-v1:0`） | Active（「EOL no sooner than: Oct 16, 2026」は経過） | 未定 | [model-card-anthropic-claude-haiku-4-5](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-haiku-4-5.html) |
| Claude Sonnet 4.6（`jp.anthropic.claude-sonnet-4-6`） | Active | 未定（2027-02-17 より前にはならない） | [model-card-anthropic-claude-sonnet-4-6](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-6.html) |
| Claude Opus 4.8（`jp.anthropic.claude-opus-4-8`） | Active | 未定（2027-05-28 より前にはならない） | [model-card-anthropic-claude-opus-4-8](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-4-8.html) |

Legacy の扱い（[model-lifecycle-legacy](https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html)）：新しいアカウントは使えない。既存のアカウントも 15 日使わないと使えなくなることがある。Legacy に入って 3 か月以降は延長提供になり、料金が上がることがある。

### 影響範囲（AI が洗い出し、人が確認）

| 対象 | 影響 | 確認方法 |
|---|---|---|
| `gennai/packages/cdk/cdk.json` の `modelIds` | Opus 4.8、Sonnet 4.6、Haiku 4.5、Nova Lite。**Sonnet 4.5 は入っていない**。`imageGenerationModelIds` は EOL の Nova Canvas | 差分の目視、`cdk synth` |
| `gennai/packages/cdk/env-parameters/self-hosting-template.ts` の `modelIds` | Nova Lite、Haiku 4.5、**Sonnet 4.5（Legacy）**。cdk.json と中身が違う。手順書どおりにこのテンプレートを写して使うと、`parameter.ts` の `deploy_envs` が cdk.json より優先されるため、**cdk.json の値ではなくこちらが効く**。`imageGenerationModelIds` も Nova Canvas。コメントの既定値の説明（Claude 3.5 系）も古い | 差分の目視、パラメータファイルを使った `cdk synth` |
| 同テンプレートと `defaultModelId` | テンプレートは `defaultModelId` を設定しない。既定値の Sonnet 4.6 がテンプレートの `modelIds` に無いため、画面の既定モデルは先頭の Nova Lite になる（`packages/web/src/models.ts` の `resolveDefaultModelId`）。並び順も影響範囲 | コードの確認、検証環境の画面 |
| `gennai/packages/cdk/lib/stack-input.ts` の既定値 | `modelIds` の既定に Sonnet 4.5、`imageGenerationModelIds` の既定に Nova Canvas。`defaultModelId` の既定は Sonnet 4.6 | 単体テスト、`cdk synth` |
| `gennai/packages/common/src/application/model.ts` の `modelMetadata` | 後継モデルの定義が無い。ここに無い ID は `lib/construct/api.ts` の検証で `Unsupported Model Name` になり、synth が失敗する | 単体テスト、`cdk synth` |
| `gennai/packages/cdk/lambda/utils/models.ts` | モデルごとの既定パラメータ（最大トークン数など）、プロンプトキャッシュの設定。後継モデルの定義が要る。Lambda の既定モデルは「軽量フラグのあるモデル、無ければ先頭」 | 単体テスト |
| `gennai/packages/cdk/lambda/utils/modelPricing.json` | 利用料の概算に使う単価。後継モデルの単価が要る（[Bedrock の料金ページ](https://aws.amazon.com/bedrock/pricing/)は未確認） | 単体テスト、料金ページとの突き合わせ |
| `gennai/packages/cdk/lambda/utils/allowedModels.ts` | `modelIds` から外したモデルを指定したリクエストは 400「このモデルは使用できません。」になる。以前の会話の続きや、モデルを指定した AI アプリなどで起きうる | 単体テスト、検証環境で旧モデル指定の動作確認 |
| IAM（`lib/construct/api.ts`） | `modelIds` から許可が作られる。設定を変えれば追従する | `cdk synth` の差分 |
| 画像生成（`imageGenerationModelIds`） | Nova Canvas は終了済みのため、今の設定では画像生成が動かない。東京リージョンで使える後継は、モデルカードの一覧で見つからなかった | 検証環境の画面、モデルカード |
| テスト（cdk 7 件、web 7 件） | モデル ID や単価を固定で持っている | `npm test`（G2 で承認されたものだけ実行） |
| 検証環境の Bedrock のモデルアクセス | 後継モデルを検証環境のアカウントで使えるようにする必要がある（人が行う） | 人がコンソールで確認 |
| 利用者 | 画面のモデル名、既定モデル、回答の傾向、利用料が変わる | 周知文（Operations） |

### 要件

- Legacy の Claude Sonnet 4.5 を、2027-04-08 より前に **Claude Sonnet 5.5（`jp.anthropic.claude-sonnet-5-5`）** へ置き換える（2026-12-14 に人が決定）
- **ソブリン（推論のデータを国内で処理する）**：`modelIds` と `imageGenerationModelIds` には、`jp.` の推論プロファイル（処理先は東京・大阪だけ）か、`ap-northeast-1` の中で処理されるモデル ID だけを使う。`global.`、`apac.`、`us.` などの国外に出うるプロファイルは使わない。`modelRegion` は `ap-northeast-1` のままにする
  - 根拠：Sonnet 5.5 のモデルカードで、`jp.` プロファイルの処理先は ap-northeast-1 と ap-northeast-3 だけ。ただし [inference-profiles-support](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html) は「ID の接頭辞だけで処理先を判断しない」よう求めているため、検証環境で人が `GetInferenceProfile` で処理先を確かめる
- `cdk.json`、`self-hosting-template.ts`、`stack-input.ts` の既定値の `modelIds` を同じ中身にそろえる（2026-12-14 に人が決定）
- 後継モデルを `modelMetadata`、Lambda のモデル定義、単価表に足し、テストを直す
- 既定モデルを Sonnet 5.5 にする（`defaultModelId` を明示し、`modelIds` の先頭に置く。2026-12-14 に人が決定）
- `cdk deploy` は AI が実行しない。G4 の承認後に、人が検証環境で行う手順を `operations.md` に示す

### 扱わないこと

- 本番環境への反映
- 画像生成（終了済みの Nova Canvas の後継探し）。次の作業で扱う（2026-12-14 に人が決定）
- 上流（digital-go-jp/genai-web）への取り込みの提案
- SageMaker のエンドポイント、ガードレール、Flows の設定変更
- モデルの推論以外のソブリン（CloudFront などのグローバルなサービス、ログの保管先、運用体制や契約の面）。今回は「推論のデータを国内で処理する」に絞り、システム全体は別の作業で扱う（2026-12-14 に人が決定）

### 判断が必要な点（人が決める）

1. ~~**Sonnet 4.5 の後継**~~ → **決定：B. Claude Sonnet 5.5**（2026-12-14、ソブリンを実現したいため）
2. ~~**3 つの設定の差の扱い**~~ → **決定：`cdk.json`、`self-hosting-template.ts`、`stack-input.ts` の既定値の `modelIds` を同じ中身にそろえる**（2026-12-14）
3. ~~**既定モデル**（`defaultModelId`）~~ → **決定：Sonnet 5.5（`jp.anthropic.claude-sonnet-5-5`）**（2026-12-14）。3 か所とも `defaultModelId` を明示し、`modelIds` の先頭にも置く
4. ~~**画像生成**~~ → **決定：次の作業（別の intent）で対応する**（2026-12-14）。それまでの間、画面のメニューから隠す（`hiddenUseCases.image: true`）。G1 の承認に含むと解釈（2026-12-14）
   - ソブリンの要件を入れると、国内で使える画像生成モデルはモデルカードに見つからない（Stability 系は米国リージョンだけ）
5. ~~Nova Lite と Haiku 4.5 も今回まとめて置き換えるか~~ → **決定：日本国内で処理されるモデルだけにする**（2026-12-14）。Haiku 4.5 は Haiku 5.5（`jp.anthropic.claude-haiku-5-5`）に替え、国内処理を確認できない Nova Lite は外す
   - そろえた後の一覧（G1 の承認に含むと解釈。2026-12-14）：`jp.anthropic.claude-sonnet-5-5`（先頭・既定）、`jp.anthropic.claude-haiku-5-5`、`jp.anthropic.claude-opus-4-8`（cdk.json で使用中、jp. のため残す）
   - ソブリンの点では、Haiku 4.5 は `jp.` で問題ない。Nova Lite は cdk.json・テンプレートとも接頭辞なしの ID で、東京リージョンの中で処理されるかは未確認（モデルカードでは東京は `apac.` プロファイルの対象として載っている）。国内で処理される後継の候補は Haiku 5.5（`jp.anthropic.claude-haiku-5-5`）、Nova 2 Lite（`jp.amazon.nova-2-lite-v1:0`。ただし「EOL no sooner than: Dec 02, 2026」は経過）
6. ~~**ソブリンの範囲**~~ → **決定：今回はモデルの推論に絞る。システム全体は別の作業で扱う**（2026-12-14）

#### Sonnet 4.5 の後継の候補

| 候補 | ID（東京で使う推論プロファイル） | 状態 | 公開日 | 最短の EOL | 出典 |
|---|---|---|---|---|---|
| A. Claude Sonnet 4.6 | `jp.anthropic.claude-sonnet-4-6` | Active | — | 2027-02-17 以降 | [カード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-6.html) |
| B. Claude Sonnet 5.5 | `jp.anthropic.claude-sonnet-5-5` | Active | 2026-09-28 | 2027-09-28 以降 | [カード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5-5.html) |
| C. Claude Sonnet 5 | `global.anthropic.claude-sonnet-5`（jp なし） | Active | 2026-06-30 | 2027-06-30 以降 | [カード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5.html) |

- A は cdk.json ですでに使っており、コードの追加が要らない。ただし EOL が最も早く来うる
- B は jp プロファイル（東京・大阪の中だけで処理）があり、EOL が最も遅い。コードの追加が要る
- C は jp プロファイルが無く、global プロファイルでは国外で処理されうる。データの所在の点から勧めない
- 参考：上位の Opus 5.5（`jp.anthropic.claude-opus-5-5`、2027-09-22 以降）、軽量の Haiku 5.5（`jp.anthropic.claude-haiku-5-5`、2027-10-07 以降）も jp プロファイルあり
- 単価は料金ページを取得できず未確認。G2 の計画までに確認する
