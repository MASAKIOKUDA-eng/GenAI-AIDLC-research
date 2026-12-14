## サマリ

源内（デジタル庁の生成 AI 利用環境 OSS）で、提供終了が決まった生成 AI モデルを後継へ切り替えるメンテナンスを、AI-DLC の軽量版で進めました。要件の確認から変更、テスト、反映の手順書まで、4 つの承認ゲート（G1〜G4）をすべて通しました。一方、検証環境で新しいモデルを呼び出す事前確認で、権限のエラーが出たため反映は保留にしています。

```mermaid
flowchart LR
  A[Inception<br>影響範囲と要件<br>G1] --> B[計画<br>G2] --> C[Construction<br>変更とテスト<br>G3] --> D[Operations<br>反映手順<br>G4] --> E[事前確認<br>AccessDenied<br>反映は保留]
```

- 3 か所に分かれていたモデル一覧の食い違いが、提供終了するモデルを残す原因になっていました
- 後継は Claude Sonnet 5.5 にし、国内で処理される `jp.` の推論プロファイルだけに絞りました
- AI は反映を一度も実行せず、反映の依頼には毎回手順を示す形で応えました

情報は 2026 年 12 月 14 日時点です。要件、計画、レビュー、反映の手順書、承認と判断の記録は、すべて `aidlc/intents/20261214-model-switch/` に残しています。数値や経緯は、この記録から集計しました。

## 対象者

源内や Amazon Bedrock を使った生成 AI 環境を運用していて、モデルの提供終了への備え方を知りたい方に向けて書きます。自治体のように、職員、情報システム担当、幹部と立場の違う人が関わる環境で、AI と一緒にメンテナンスを進めたい方にも参考になると考えています。

## 得られる学び

読み終えると、モデルの提供終了に向けて設定のどこを確かめればよいかが分かります。あわせて、承認ゲートと記録を使い、AI に任せる作業と人が行う作業を分けて進める流れをつかめます。反映の前の事前確認で何を見るべきかも、実際に出たエラーを例に確かめられます。

## お伝えすること／お伝えしないこと

| お伝えすること | お伝えしないこと |
|---|---|
| モデル一覧の食い違いと、その見つけ方 | 本番環境への反映 |
| 後継モデルの選び方と、国内処理の条件 | 画像生成の後継モデル（別途まとめます） |
| AI-DLC のゲートと記録の残し方 | システム全体のソブリン（国内完結）の設計 |
| 事前確認で出たエラーと切り分け | 正式な料金（今回は推定値） |

## 前提知識

Amazon Bedrock でモデルを呼び出したことがあり、AWS CDK のデプロイの流れを知っている前提で書きます。源内は CDK でデプロイする構成で、使うモデルは `modelIds` という一覧で決まります。この一覧は `cdk.json`、パラメータファイルの雛形、スタックの既定値の 3 か所に書かれ、パラメータファイルの値が `cdk.json` より優先されます。

Bedrock の推論プロファイルは、ID の先頭でリクエストを処理するリージョンの範囲が変わります。`jp.` で始まるものは東京と大阪だけで処理され、`global.` で始まるものは国外で処理される場合があります。今回の「国内で処理する」という要件は、この違いを使って満たしています。

## 本編

### 影響範囲の洗い出しで分かった、一覧の食い違い

Bedrock のモデルカードを確かめると、Claude Sonnet 4.5 は Legacy で、2027 年 4 月 8 日に提供終了の予定でした。画像生成の Amazon Nova Canvas は、2026 年 9 月 30 日に提供が終わっていました。ところが `cdk.json` の一覧に Sonnet 4.5 は無く、雛形のほうにだけ入っていました。

| 書かれている場所 | 変更前の一覧 |
|---|---|
| `cdk.json` | Opus 4.8、Sonnet 4.6、Haiku 4.5、Nova Lite |
| パラメータファイルの雛形 | Nova Lite、Haiku 4.5、Sonnet 4.5 |
| スタックの既定値 | Sonnet 4.5 を含む一覧 |

手順書どおりに雛形を写して使うと、雛形の値が `cdk.json` より優先されます。このため、実際に効いていたのは提供終了の近い Sonnet 4.5 を含む一覧でした。`cdk.json` だけを見て安心できない構成だった点が、今回いちばん大きな発見です。

### 後継モデルの選び方

候補は一次情報（Bedrock のモデルカード）から 3 つ挙げ、提供終了の日付と国内で処理されるかを並べて、依頼者に選んでもらいました。切り替え先を AI が決め打ちしないことは、最初の指示で決めていました。

| 候補 | 提供終了がいちばん早くて | 国内で処理されるか |
|---|---|---|
| Sonnet 4.6 | 2027-02-17 | `jp.` あり |
| Sonnet 5.5 | 2027-09-28 | `jp.` あり（東京・大阪） |
| Sonnet 5 | 2027-06-30 | `global.` だけ |

依頼者は「ソブリンを実現したい」として Sonnet 5.5 を選びました。あわせて Haiku 4.5 を Haiku 5.5 に替え、国内処理を確認できない Nova Lite を外しました。画像生成は代わりが見つからないため、メニューから隠して次の作業に回しています。

### 変更の内容と、新しいモデルの注意点

変更は 7 ファイル、172 行の追加と 24 行の削除です。新しいモデルの定義と単価を足し、3 か所の一覧と既定モデルをそろえました。Sonnet 5.5 と Haiku 5.5 は temperature に既定以外の値を送ると 400 になるため、既存モデルの設定（`temperature: 0`）を使い回さず、送らない設定にしています。

```ts:gennai/packages/cdk/cdk.json（抜粋、JSON を TS 風に表記）
modelIds: [
  'jp.anthropic.claude-sonnet-5-5', // 既定
  'jp.anthropic.claude-haiku-5-5',
  'jp.anthropic.claude-opus-4-8',
],
defaultModelId: 'jp.anthropic.claude-sonnet-5-5',
hiddenUseCases: { image: true },
```

再発を防ぐため、3 か所の一覧が一致すること、すべて `jp.` で始まること、既定が先頭にあることを確かめるテストを足しました。ただし、運用者が手元で持つパラメータファイルはリポジトリの外にあり、このテストでは見られません。反映の手順書に、そのファイルを直す手順を書き足して補っています。

### 制約と、効かない場面

料金は、作業環境の設定で Bedrock の料金ページを開けなかったため、推定値で登録しました。既存の `jp.` の単価が Anthropic の公表価格のちょうど 1.1 倍だったことから計算しています。正式な値は、情報システム担当への依頼書で確認を頼んでいます。

新しいモデルは、指定しなくても回答の前に「考える」処理が動き、その分も出力として課金されます。単価は Sonnet 4.5 の約 3 分の 2 ですが、1 か月の合計がその割合どおりに下がるとは限りません。検証環境で同じ質問の金額を比べる項目を、確認の一覧に入れています。

## 検証について

自動の確認は、変更の前後で同じコマンドを流して比べました。単体テストは変更前が common 44 件、cdk 943 件、web 794 件で、すべて成功でした。変更後は cdk が新しいテスト 11 件を含む 954 件になり、すべて成功しました。lint のエラー 4 件は変更前からあるもので、増えていません。

| 確認 | 変更前 | 変更後 |
|---|---|---|
| common のテスト | 44 件成功 | 44 件成功 |
| cdk のテスト | 943 件成功 | 954 件成功（新規 11 件） |
| web のテスト | 794 件成功 | 794 件成功 |
| cdk の lint | エラー 4 件 | エラー 4 件（増えていない） |

反映の前の事前確認では、情報システム担当が検証用の端末から `converse` でモデルを呼び出しました。Sonnet 5.5、Haiku 5.5、以前から設定にある Opus 4.8 の 3 つとも、「このアカウントでは使えない」という AccessDeniedException になりました。手順書の条件に従い、反映は行っていません。

```text:事前確認の結果（要旨）
AccessDeniedException: anthropic.claude-sonnet-5-5 is not available for this account.
AccessDeniedException: anthropic.claude-haiku-5-5 is not available for this account.
AccessDeniedException: anthropic.claude-opus-4-8 is not available for this account.
```

新旧どちらのモデルも使えなかったため、原因は今回の変更ではなく、アカウント側にあると判断しました。確認に使った端末のアカウントが源内の検証環境と違う可能性と、Anthropic のモデルの利用申請がまだの可能性があります。次はアカウントが同じかを確かめ、いま使っている Sonnet 4.5 を呼び出して切り分けます。

### 作業で使ったトークン

作業を進めた AI（Claude Code）のトークン消費量を、セッションの記録から集計しました。入力は合計 17,433,847 トークン、出力は 133,544 トークンです。入力の 97% はキャッシュの読み込みで、長い会話で同じ前提を何度も読み直していることが分かります。

| 用途 | モデル | 呼び出し回数 | 入力（キャッシュなし） | キャッシュ書き込み | キャッシュ読み込み | 出力 |
|---|---|---|---|---|---|---|
| メインの作業（要件、変更、記録） | claude-opus-5-5 | 131 | 316 | 325,931 | 16,462,543 | 116,670 |
| Web ページの取得（モデルカードの確認） | claude-haiku-5-5 | 7 | 16 | 209,275 | 435,766 | 16,874 |
| 合計 | | 138 | 332 | 535,206 | 16,898,309 | 133,544 |

集計の範囲は、2026 年 12 月 14 日のこのセッションで、この表を作った時点までです。途中で会話の圧縮（要約）が入っており、その処理で使ったトークンが含まれているかは、記録から確認できていません。料金は契約の形で変わるため、ここでは金額にしていません。

## 実際の活用事例

依頼者は自治体職員で、途中で「難しい言葉は分かりません」と伝えてくれました。それからは、AI の説明を専門用語なしに切り替えました。幹部に渡す書類は前半をやさしい要約にし、技術的な記録は後半の付録に残す形にしています。書き換えのあとに、計画の中身が変わっていないかを承認時の版と比べたところ、付録は一字一句同じでした。

| 担当 | 行ったこと |
|---|---|
| AI | 影響範囲の調査、変更、テスト、手順書と依頼書の作成、記録 |
| 職員（依頼者） | 後継モデルなどの判断、G1〜G4 の承認 |
| 情報システム担当 | AWS での事前確認、反映（今回は保留） |

決定の記録（`decisions.jsonl`）は 51 件で、人の指示が 14 件、回答が 11 件、承認が 4 件でした。反映を AI に頼む指示は言い方を変えて 6 回ありましたが、AI は毎回断り、人が実行する手順を示しました。共同利用方式で依頼者が管理画面を使えないことも途中で分かり、確認の担当を情報システム担当に移しています。

（ここに著者の所感を記入してください。例：AI に任せられたこと、任せなかったこと、ゲートを置いてよかった場面）

## まとめと今後の展望

- モデル一覧が複数の場所にあると、提供終了するモデルが気づかれずに残ることがあります
- 一覧の一致と国内処理の条件は、テストで機械的に確かめられます
- 承認ゲートと記録を置くと、AI に任せる範囲と人が行う範囲をはっきり分けられます
- 反映の前の事前確認で、アカウント側の問題を本番の障害になる前に見つけられました

事実として、Sonnet 4.5 は 2027 年 4 月 8 日に提供終了の予定です。今後は検証環境のアカウントでモデルを使えるようにし、反映と画面での確認を終えたうえで、本番への反映を計画します。画像生成の後継と、システム全体の国内処理の見直しは、別の作業として進める予定です。

（ここに著者の考えを記入してください）

## 参考資料

- Amazon Bedrock のモデルのライフサイクル：https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html
- Legacy のモデルの扱い：https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html
- 推論プロファイルが対応するリージョンとモデル：https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html
- モデルカード（Claude Sonnet 4.5）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-5.html
- モデルカード（Claude Sonnet 4.6）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-6.html
- モデルカード（Claude Sonnet 5）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5.html
- モデルカード（Claude Sonnet 5.5）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5-5.html
- モデルカード（Claude Opus 4.8）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-4-8.html
- モデルカード（Claude Haiku 4.5）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-haiku-4-5.html
- モデルカード（Amazon Nova Canvas）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-canvas.html
- モデルカード（Amazon Nova Lite）：https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html
- Amazon Bedrock の料金（今回は開けず、未確認）：https://aws.amazon.com/bedrock/pricing/
- 源内（digital-go-jp/genai-web）：https://github.com/digital-go-jp/genai-web
