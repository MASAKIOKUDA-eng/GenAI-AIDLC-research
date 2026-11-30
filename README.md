# GenAI-AIDLC-research

公共システムアドベントカレンダー 2026 の記事「源内のシステムメンテナンスで AI-DLC を活用する勘所」の検証リポジトリです。源内のメンテナンス作業を AI-DLC（軽量版）で進め、そのやり取りをログから分析します。

## 構成

| 置き場所 | 中身 |
|---|---|
| `gennai/` | 源内 OSS（digital-go-jp/genai-web）の写し。出典とライセンスは `gennai/UPSTREAM.md` |
| `CLAUDE.md` | AI に守らせる進め方とセキュリティのルール |
| `aidlc/README.md` | AI-DLC のフェーズとゲート、ログの形式、使い方 |
| `aidlc/templates/` | 要件、計画、反映、監査ログ、レビューのひな形 |
| `aidlc/intents/` | 作業1件ごとの記録 |
| `aidlc/logs/` | 判断の記録（`decisions.jsonl`）と AI の操作ログ（`tool-use/`） |
| `.claude/settings.json` | 操作ログを取るフックと、触らせないファイル・コマンドの設定 |
| `scripts/` | 判断の記録（`aidlc_log.py`）と集計（`aidlc_report.py`） |
| `tests/` | ログの仕組みのテスト |

## 検証するシナリオ（予定）

- 利用中の生成 AI モデルの提供終了に伴う、後継モデルへの切り替え（`gennai/packages/cdk` の `modelIds` を変更し、検証環境へデプロイして確認する）

## テスト

```bash
python3 -I -m unittest discover -s tests
```

## ライセンス

`gennai/` 以下は Digital Agency of Japan の著作物で、コードは MIT License、ドキュメント・画像・図は CC BY 4.0 です。それ以外のファイルは、このリポジトリの作者によるものです。

## セキュリティ

- 操作ログはメタデータ（ツール名、ファイルの相対パス、プログラム名）だけを残し、プロンプト、引数、ファイルの中身は残しません
- 判断の記録は、秘密情報らしき値（アクセスキー、アカウント ID、メールアドレスなど）が入っていると書き込みを止めます
- 検証環境だけで作業し、環境への反映は人が行います
