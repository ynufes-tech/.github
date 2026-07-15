#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

import yaml

START_MARKER = "<!-- members:block:start -->"
END_MARKER = "<!-- members:block:end -->"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "data/core_members.yaml から profile/README.md のメンバーアイコンを再生成します"
        )
    )
    parser.add_argument("--members-file", default="data/core_members.yaml")
    parser.add_argument("--readme-file", default="profile/README.md")
    parser.add_argument("--check", action="store_true")
    return parser.parse_args()


def load_payload(path: Path) -> dict[str, Any]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path} の形式が不正です (mapping ではありません)")
    return raw


def extract_usernames(entries: Any) -> list[str]:
    if not isinstance(entries, list):
        return []

    usernames: list[str] = []
    for entry in entries:
        if not isinstance(entry, str):
            continue
        username = entry.strip()
        if not username:
            continue
        usernames.append(username)

    usernames.sort(key=str.lower)
    return usernames


def build_icons_line(usernames: list[str]) -> str:
    if not usernames:
        return "_メンバーはまだ登録されていません。_"

    icons = [
        f'[<img src="https://github.com/{username}.png" width="60" height="60" alt="{username}">](https://github.com/{username})'
        for username in usernames
    ]
    return " ".join(icons)


def build_generated_block(payload: dict[str, Any]) -> str:
    core = payload.get("core_members", {}) or {}
    all_members = payload.get("all_members", {}) or {}

    core_slug = str(core.get("team_slug") or "core-members-YYYY")
    all_slug = str(all_members.get("team_slug") or "all-members")

    core_rows = extract_usernames(core.get("members"))
    all_rows = extract_usernames(all_members.get("members"))

    return "\n".join(
        [
            "> [!IMPORTANT]",
            "> 以下のメンバーアイコン一覧は GitHub team から自動生成しています。手動で編集しないでください。",
            "> メンバーの追加・削除は Terraform (`terraform/team_memberships.tf`) で管理しています。",
            "",
            f"### Core Members / 現役メンバー `{core_slug}`",
            "",
            build_icons_line(core_rows),
            "",
            "### Members (OB/OG含む)",
            "",
            build_icons_line(all_rows),
        ]
    )


def render(readme_text: str, generated_block: str) -> str:
    pattern = re.compile(
        rf"({re.escape(START_MARKER)}\n)(.*?)(\n{re.escape(END_MARKER)})",
        re.DOTALL,
    )
    if not pattern.search(readme_text):
        raise ValueError(
            "README にメンバーブロックのマーカーがありません: "
            f"{START_MARKER} ... {END_MARKER}"
        )
    return pattern.sub(
        lambda m: m.group(1) + generated_block + m.group(3), readme_text
    )


def main() -> None:
    args = parse_args()
    payload = load_payload(Path(args.members_file))
    generated_block = build_generated_block(payload)

    readme_path = Path(args.readme_file)
    before = readme_path.read_text(encoding="utf-8")
    after = render(before, generated_block)

    if args.check:
        if before != after:
            raise SystemExit(
                "profile/README.md が最新ではありません。 "
                "次を実行してください: uv run scripts/render_members.py"
            )
        return

    if before != after:
        readme_path.write_text(after, encoding="utf-8")


if __name__ == "__main__":
    main()
