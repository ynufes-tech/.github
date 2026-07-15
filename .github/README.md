# CI/CD と開発者向けドキュメント

この `.github/` ディレクトリには、チーム情報とプロフィール表示を自動で同期するためのワークフローが置かれています。リポジトリ全体の概要は [リポジトリ root の README](../README.md) を参照してください。

## Workflow 一覧

| Workflow | Trigger | 役割 |
| --- | --- | --- |
| `.github/workflows/tf-plan.yaml` | `terraform/**` を含む PR | `terraform plan` を実行し差分を PR コメントに投稿 |
| `.github/workflows/tf-apply.yaml` | main への push（`terraform/**`） / 手動 | `terraform apply` → 続けて `sync-core-members` を起動 |
| `.github/workflows/sync-core-members.yml` | `tf-apply` からの起動 / 6時間ごとの cron / 手動 / `repository_dispatch` | 最新年度の `core-members-YYYY` team を取得し `data/core_members.yaml` と `profile/README.md` を再生成する PR を自動作成 |
| `.github/workflows/validate-profile.yml` | `data/core_members.yaml` や `profile/README.md` を含む PR | `render_members.py --check` で README の再生成漏れを検出 |

## 認証

- **GitHub API (team / membership の書込)**: GitHub App (`Organization → Members: Read & Write`) の installation token を `actions/create-github-app-token@v2` で発行し Terraform provider に渡します。tfcmt の PR コメント投稿や `sync-core-members` の起動 (`gh workflow run`) には App token ではなく Actions 標準の `GITHUB_TOKEN` を使います（App には repo 権限がないため）。
- **自動生成 PR (`sync-core-members`)**: 別の GitHub App から発行した token で署名付き commit を作成し PR を出します。`peter-evans/create-pull-request` の `sign-commits: true` を利用するため、App installation token 経由の GraphQL 署名になり、GitHub 上で "Verified" バッジが付きます。App 側の必要権限:
  - Organization → Members: Read
  - Repository → Contents: Read & Write
  - Repository → Pull requests: Read & Write
- **Terraform state**: Google Cloud Storage bucket `ynufes-tech-gh-tf-state` に保存します。GitHub Actions から Workload Identity Federation で SA `gh-actions@ynufes-tech-gh.iam.gserviceaccount.com` に impersonate してアクセスします。

### 必要なリポジトリ secrets

| 名前 | 用途 |
| --- | --- |
| `TF_GH_APP_ID`, `TF_GH_APP_PRIVATE_KEY` | `tf-plan` / `tf-apply` |
| `SYNC_GH_APP_ID`, `SYNC_GH_APP_PRIVATE_KEY` | `sync-core-members`（署名付き PR 作成） |

## ローカル開発

ツールは [aqua](https://aquaproj.github.io/) で管理しています。

```bash
aqua i -l
```

Python の依存は [uv](https://docs.astral.sh/uv/) で管理しています。

```bash
uv sync
```

### プロフィール README の再生成チェック

```bash
uv run scripts/render_members.py --check
```

### 現在の Core Members を取得して YAML を更新 (要 `gh` ログイン)

```bash
uv run scripts/fetch_core_members.py --org ynufes-tech --out data/core_members.yaml
uv run scripts/render_members.py
```

### Terraform

```bash
cd terraform
terraform init
terraform plan
```

state backend は GCS です。ローカルから叩く場合は `gcloud auth application-default login` の後、SA への impersonate を許可するか、同 SA の鍵で認証してください。
