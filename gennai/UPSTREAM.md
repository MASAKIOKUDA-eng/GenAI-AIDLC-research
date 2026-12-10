# 源内 OSS（genai-web）の写し

検証のために、デジタル庁が公開している源内 OSS をそのまま写したものです。メンテナンスの検証（AI-DLC）はこのフォルダに対して行います。

| 項目 | 内容 |
|---|---|
| 元のリポジトリ | https://github.com/digital-go-jp/genai-web |
| 写したコミット | `f2f288ce8d6643dde1bfffc4a14015b6c102ae25`（2026-10-30、package.json の version 1.3.12） |
| 写した日 | 2026-11-30 |
| ライセンス | コードは MIT License（`LICENSE`）、ドキュメント・画像・図は CC BY 4.0（`LICENSE-CC-BY`）。著作権は Digital Agency of Japan |

## 注意

- このフォルダの `.github/` はリポジトリの直下ではないため、GitHub Actions や Dependabot としては動きません
- 元のリポジトリの更新は自動では反映されません。追従するときは、写したコミットを更新し、その作業も AI-DLC で記録します
- 実際の環境へのデプロイは、このリポジトリの外の検証環境で人が行います
