# AI-DLC（メンテナンス向けの軽量版）

AWS が提唱する AI-DLC（AI-Driven Development Lifecycle）を、源内のメンテナンス作業に合わせて軽くしたものです。AI が計画と作業を進め、人が各段階の終わりで承認します。判断はすべて記録し、あとでログから分析できるようにします。

参考：[awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows)（公式のワークフロー。このリポジトリには入れていません）

## フェーズとゲート

| フェーズ | やること | 成果物 | ゲート |
|---|---|---|---|
| Inception | 依頼の確認、影響範囲の洗い出し、要件の決定 | `intent.md` | G1：要件の承認 |
| | 変更計画、検証項目、切り戻し手順 | `plan.md` | G2：計画の承認 |
| Construction | 変更の作成と検証環境での確認、レビューと修正 | 変更、`reviews/review-NN.md` | G3：変更内容の承認 |
| Operations | 反映手順の実行（人が行う）、利用者への周知、結果の確認 | `operations.md` | G4：反映の承認 |

- ゲートは人の明示的な返答でだけ通る
- 依頼の内容が途中で変わったら、`audit.md` と `decisions.jsonl` に記録し、`intent.md` や `plan.md` を直してから進める

## 記録の置き場所

```text
aidlc/
├── README.md               # この説明
├── current-intent          # 作業中の intent の ID（ツール操作ログの紐付けに使う）
├── templates/              # ひな形
├── intents/<ID>/           # 作業1件につき1フォルダ（例：20261201-model-switch）
│   ├── aidlc-state.md      # 今のフェーズ、ゲートの状態、次にやること
│   ├── intent.md           # 要件（G1）
│   ├── plan.md             # 計画（G2）
│   ├── operations.md       # 反映の手順と結果（G4）
│   ├── audit.md            # 人が読むための時系列の記録
│   └── reviews/review-NN.md
└── logs/
    ├── decisions.jsonl     # 判断の記録（scripts/aidlc_log.py で追記）
    └── tool-use/<日付>.jsonl  # AI の操作ログ（フックが自動で追記）
```

## ログの形式

### decisions.jsonl（判断の記録）

```json
{"ts": "2026-12-01T10:00:00+09:00", "intent": "20261201-model-switch", "phase": "inception", "type": "approval", "actor": "human", "gate": "G1", "summary": "要件を承認"}
```

| 項目 | 値 |
|---|---|
| `phase` | `inception` `construction` `operations` |
| `type` | `instruction` `question` `answer` `decision` `approval` `rejection` `report` `change` |
| `actor` | `human` `ai`（承認は `human` だけ） |
| `gate` | `G1`〜`G4`（承認と差し戻しでは必須） |

### tool-use/*.jsonl（AI の操作ログ）

```json
{"ts": "2026-12-01T10:05:00+09:00", "intent": "20261201-model-switch", "session": "3f2a9c1b0d4e", "event": "PostToolUse", "tool": "Bash", "programs": ["git"]}
```

記録するのはメタデータだけです。プロンプトの本文、コマンドの引数、ファイルの中身、ツールの出力は記録しません。セッション ID はハッシュにし、リポジトリの外のパスは `<outside>` にします。

## 使い方

```bash
python3 -I scripts/aidlc_log.py --set-intent 20261201-model-switch
```

```bash
python3 -I scripts/aidlc_log.py --phase inception --type approval --actor human --gate G1 --summary "要件を承認"
```

```bash
python3 -I scripts/aidlc_report.py --intent 20261201-model-switch
```

集計結果（フェーズ別の所要時間、ゲートの承認・差し戻し、人の関与の回数、AI の操作）は Markdown の表で出るので、そのまま記事に貼れます。

## 分析での注意

- 所要時間は「そのフェーズの最初と最後の記録の差」です。人が考えていた時間や、休んでいた時間も含みます
- 操作ログは Claude Code のフックで取っています。ほかのツールで作業した分は残りません
- ログはリポジトリに残ります。公開する前に、秘密情報や個人情報が入っていないことを確認してください
