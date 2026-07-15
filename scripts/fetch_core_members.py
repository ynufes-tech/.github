#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import yaml

HEADER_COMMENT = (
    "# このファイルは GitHub Actions (`sync-core-members.yml`) が自動生成しています。\n"
    "# 手動で編集しないでください。\n"
    "# メンバーの追加・削除は `terraform/team_memberships.tf` を編集する PR で行ってください。\n"
)


TEAM_SLUG_PATTERN = re.compile(r"^core-members-(\d{4})$")
ALL_MEMBERS_SLUG = "all-members"


@dataclass
class Args:
    org: str
    out: Path


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        description=(
            "ynufes-tech org の `core-members-YYYY`（最新年度）と `all-members` の "
            "メンバー一覧を取得し YAML に書き出します"
        )
    )
    parser.add_argument("--org", default="ynufes-tech")
    parser.add_argument("--out", default="data/core_members.yaml")
    ns = parser.parse_args()
    return Args(org=ns.org, out=Path(ns.out))


def gh_api_paginate(path: str, jq: str | None = None) -> str:
    cmd = ["gh", "api", "--paginate", path]
    if jq is not None:
        cmd += ["--jq", jq]
    # stderr は capture せず CI ログにそのまま流す（gh のエラー内容を隠さない）
    result = subprocess.run(cmd, check=True, text=True, stdout=subprocess.PIPE)
    return result.stdout


def list_team_slugs(org: str) -> list[str]:
    raw = gh_api_paginate(f"/orgs/{org}/teams", jq=".[].slug")
    return [line.strip() for line in raw.splitlines() if line.strip()]


def core_member_years(slugs: list[str]) -> list[int]:
    years = {
        int(m.group(1)) for slug in slugs if (m := TEAM_SLUG_PATTERN.match(slug))
    }
    return sorted(years, reverse=True)


def fetch_team_members(org: str, slug: str) -> list[str]:
    raw = gh_api_paginate(
        f"/orgs/{org}/teams/{slug}/members",
        jq=".[].login",
    )
    logins = [line.strip() for line in raw.splitlines() if line.strip()]
    logins.sort(key=str.lower)
    return logins


def pick_core_members(org: str, years: list[int]) -> dict:
    # 次年度 team がメンバー未定のまま先行作成されても sync が止まらないよう、
    # メンバーが 1 人以上いる最新年度を採用する
    for year in years:
        slug = f"core-members-{year}"
        logins = fetch_team_members(org, slug)
        if logins:
            return {
                "team_slug": slug,
                "year": year,
                "members": logins,
            }
    raise SystemExit(
        "すべての `core-members-YYYY` team のメンバーが 0 件でした。 "
        "README 誤空化を防ぐため処理を中止します。"
    )


def main() -> None:
    args = parse_args()

    slugs = list_team_slugs(args.org)

    years = core_member_years(slugs)
    if not years:
        raise SystemExit(
            f"`core-members-YYYY` 形式の team が org `{args.org}` に見つかりません。 "
            "Terraform apply 後に再実行してください。"
        )

    if ALL_MEMBERS_SLUG not in slugs:
        raise SystemExit(
            f"team `{ALL_MEMBERS_SLUG}` が org `{args.org}` に見つかりません。"
        )

    core = pick_core_members(args.org, years)

    all_logins = fetch_team_members(args.org, ALL_MEMBERS_SLUG)
    if not all_logins:
        raise SystemExit(
            f"team `{ALL_MEMBERS_SLUG}` のメンバーが 0 件でした。 "
            "README 誤空化を防ぐため処理を中止します。"
        )

    payload = {
        "core_members": core,
        "all_members": {
            "team_slug": ALL_MEMBERS_SLUG,
            "members": all_logins,
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    body = yaml.safe_dump(
        payload,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
    args.out.write_text(HEADER_COMMENT + body, encoding="utf-8")


if __name__ == "__main__":
    main()
