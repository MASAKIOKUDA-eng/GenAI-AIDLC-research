# GenAI-AIDLC-research

源内（生成 AI 利用環境）のメンテナンスを AI-DLC で進め、そのやり取りをログから分析するための検証リポジトリです。公共システムアドベントカレンダー 2026 の記事で使います。

## 進め方（AI-DLC 軽量版）

- 作業は `aidlc/README.md` の手順に従う。AI が提案し、人が各ゲート（G1〜G4）で承認する
- 承認はユーザの明示的な返答でだけ通す。AI は自分で承認しない
- 作業を始めたら、最初に `python3 -I scripts/aidlc_log.py --set-intent <ID>` で作業中の intent を切り替える
- 指示、質問、回答、承認、差し戻しのたびに `scripts/aidlc_log.py` で `aidlc/logs/decisions.jsonl` に記録し、要旨を `aidlc/intents/<ID>/audit.md` にも残す
- AI の操作（ツール名、ファイルの相対パス、プログラム名）は `.claude/hooks/log_event.py` が自動で記録する。フックを外したり、ログを書き換えたりしない

## セキュリティ（最優先）

- 作業は検証環境だけで行う。本番環境の認証情報を使わない、聞かない、受け取らない
- 検証では検証環境へのデプロイまで行う。ただし `cdk deploy` などの反映は AI が実行しない。AI は手順を示し、人が G4 の承認後にこのリポジトリの外の検証環境で実行し、結果を `operations.md` に記録する
- `gennai/` は源内 OSS（digital-go-jp/genai-web）の写し。出典とライセンスは `gennai/UPSTREAM.md`。`gennai/` の中のスクリプトや npm の操作は、計画（G2）で承認されたものだけを行う
- 認証情報、アカウント ID、メールアドレス、職員や住民の個人情報、庁内の URL をリポジトリ、記録、プロンプトに書かない
- 外部のツールやスクリプトを入れるときは、理由と確認した内容を `audit.md` に残してから入れる
- スクリプトは Python の標準ライブラリだけを使い、`python3 -I` で実行する
