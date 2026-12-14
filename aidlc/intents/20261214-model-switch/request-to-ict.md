# 源内の検証環境における事前確認のお願い

| 項目 | 内容 |
|---|---|
| 宛先 | 情報システム担当　（お名前は送付時に記入） 様 |
| 差出人 | （所属・氏名は送付時に記入） |
| 依頼日 | 2026 年 12 月 14 日 |
| 回答期限 | （送付時に記入。目安：依頼日から 1 週間） |
| 件名 | 生成 AI モデル切り替えに伴う検証環境での事前確認 |

いつもお世話になっております。

源内（生成 AI 利用環境）で利用している AI モデルの一部が、提供終了となる予定です。現在、後継モデルへの切り替えを準備しております。

つきましては、切り替え作業に先立ち、検証環境で下記 3 点をご確認いただけますでしょうか。ご多用のところ恐縮ですが、よろしくお願いいたします。

## 1. 依頼の趣旨

切り替え後のモデルについて、次の 3 点を事前に確認させてください。いずれも検証環境での確認で、本番環境での作業はございません。

1. 利用料金
2. 検証環境で利用できるか
3. 処理されるリージョン（国内で処理されるか）

## 2. 背景

| 項目 | 内容 |
|---|---|
| 提供終了となるモデル | Claude Sonnet 4.5（`jp.anthropic.claude-sonnet-4-5-20250929-v1:0`）<br>Amazon Bedrock 上は Legacy 扱いで、提供終了日は 2027 年 4 月 8 日です（出典：[モデルカード](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-4-5.html)） |
| 切り替え後のモデル | ・`jp.anthropic.claude-sonnet-5-5`（既定のモデル）<br>・`jp.anthropic.claude-haiku-5-5`<br>・`jp.anthropic.claude-opus-4-8`（現在も利用中） |
| 方針 | AI に送る文章を国内で処理するため、`jp.` の推論プロファイルのみを利用します。リージョンは `ap-northeast-1`（東京）から変更しません |
| その他の変更 | 画像生成で使っている Nova Canvas は、2026 年 9 月 30 日に提供が終了しています。後継が決まるまで、画像生成の機能は画面に表示しないようにします |

## 3. ご確認いただきたい事項

### 3-1. 利用料金

[Amazon Bedrock の料金ページ](https://aws.amazon.com/bedrock/pricing/)（公開ページ）で、Claude Sonnet 5.5 と Claude Haiku 5.5 の Japan 地域内推論（`jp.` プロファイル）の料金をご確認ください。

次の 4 点を、100 万トークンあたりの金額でお知らせください。

- 入力
- 出力
- キャッシュ読み込み
- キャッシュ書き込み

Haiku 5.5 は、10 万トークンを超える長い入力に別の料金が設定されている見込みです。設定されている場合は、その料金もあわせてお知らせください。

参考として、こちらで算出した推定値を記載します。Anthropic 社の公表価格に、現在利用中のモデルにおける「`jp.` の料金と公表価格の比」（1.1 倍）を掛けて求めたものです。

| モデル | 入力 | 出力 |
|---|---|---|
| Sonnet 5.5 | 2.2 USD | 11 USD |
| Haiku 5.5 | 0.11 USD | 0.55 USD |

### 3-2. 検証環境で利用できるか

検証環境のアカウントの東京リージョン（`ap-northeast-1`）で、Claude Sonnet 5.5 と Claude Haiku 5.5 を利用できるかご確認ください。Anthropic 社のモデルは、アカウントで初めて利用する際に、利用目的の申請が必要な場合があります。利用できない状態でしたら、申請をお願いいたします。

次のコマンドを実行して短い応答が返れば、利用できる状態です。送信する文章は、テスト用の固定文です。

```bash
aws bedrock-runtime converse --region ap-northeast-1 \
  --model-id jp.anthropic.claude-sonnet-5-5 \
  --messages '[{"role":"user","content":[{"text":"テストです。「OK」とだけ返してください。"}]}]'
```

Haiku 5.5 も、`--model-id` を `jp.anthropic.claude-haiku-5-5` に替えて同様にご確認ください。

### 3-3. 処理されるリージョン

次のコマンドを実行し、表示されるリージョンをお知らせください。

```bash
aws bedrock get-inference-profile --region ap-northeast-1 \
  --inference-profile-identifier jp.anthropic.claude-sonnet-5-5 \
  --query 'models[].modelArn' --output text
```

`--inference-profile-identifier` を `jp.anthropic.claude-haiku-5-5`、`jp.anthropic.claude-opus-4-8` に替えて、計 3 モデルについてご確認ください。

表示されるリージョンが `ap-northeast-1`（東京）と `ap-northeast-3`（大阪）のみであれば、問題ありません。

この確認をお願いするのは、AWS のドキュメントが、推論プロファイルの ID の接頭辞だけで処理先を判断しないよう求めているためです（出典：[inference-profiles-support](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html)）。

## 4. ご回答の方法

- 末尾の回答欄にご記入のうえ、ご返送ください。
- 認証情報、アカウント ID、画面のスクリーンショットはお送りいただかなくて結構です。
- 表示結果にアカウント ID が含まれる場合は、その部分を伏せ、リージョンのみをご記入ください。

## 5. 今後の予定

変更内容が確定しましたら、検証環境への反映（`cdk deploy`）の手順書を改めてお送りいたします。反映作業は、情報システム担当の方にお願いする予定です。本番環境への反映は、今回の依頼には含まれません。

## 回答欄

| No | 確認事項 | 結果 | 確認日 |
|---|---|---|---|
| 3-1 | 料金：Sonnet 5.5（入力／出力／キャッシュ読み込み／キャッシュ書き込み） | | |
| 3-1 | 料金：Haiku 5.5（同上。長い入力の料金があればそれも） | | |
| 3-2 | Sonnet 5.5 を利用できるか | | |
| 3-2 | Haiku 5.5 を利用できるか | | |
| 3-3 | 処理されるリージョン：Sonnet 5.5 | | |
| 3-3 | 処理されるリージョン：Haiku 5.5 | | |
| 3-3 | 処理されるリージョン：Opus 4.8 | | |

以上
