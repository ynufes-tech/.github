# ynufes-tech/.github

`ynufes-tech` Org のチームの管理と、プロフィールページを管理するレポジトリです。

- `profile/README.md`: Organization プロフィールとして表示される README
- `terraform/`: Organization のチームを Terraform で管理
- `scripts/` + `.github/workflows/`: team のメンバー情報を取得し、プロフィールのメンバー一覧を自動更新するスクリプト

## 全体の流れ

メンバーは Terraform コード(`terraform/team_memberships.tf`)で管理しています。メンバー情報を更新するにはこのファイルを編集しPRを作成してください。
Mergeされるとチーム情報とプロフィール表示の両方が自動で更新されます。

```mermaid
flowchart TB
  subgraph Phase1["1. GitHub チーム情報の更新"]
    direction TB
    PR1["① Terraform コードを編集<br/>（team / メンバーの追加・削除）"]
    Review1["② Review & Merge"]
    Apply["③ GitHub Actions: Terraform apply<br/>GitHub team / メンバーシップを更新"]
    Teams[("GitHub Organization の<br/>team / 所属")]
    PR1 --> Review1 ==> Apply --> Teams
  end

  subgraph Phase2["2. Org README の更新"]
    direction TB
    Sync["④ GitHub Actions: team メンバーを取得して<br/>Org README を再生成してPRを作成"]
    Review2["⑤ 自動生成された<br/>Org README 更新PRをMerge"]
    OrgReadme[("Org README メンバー一覧")]
    Sync ==> Review2 --> OrgReadme
  end

  Teams --> Sync
```

## チームについて

| team | 用途 |
| --- | --- |
| `core-members-YYYY` | 年度ごとの現役メンバー。Organization README のメンバー一覧表示は最新年度が対象 |
| `all-members` | 技術部局に所属したことのあるメンバー |

チーム情報の変更は必ず `terraform/team_memberships.tf` を編集する PR で行ってください。

## CI/CD とローカル開発

ワークフローの詳細・必要な secrets・ローカル開発手順は [.github/README.md](.github/README.md) を参照してください。
