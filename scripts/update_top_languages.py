from __future__ import annotations

import argparse
import html
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


DEFAULT_COLORS = [
    "#7cead6",
    "#aabfff",
    "#ffce9e",
    "#f5b7ce",
    "#8ecbf8",
    "#c5b4f4",
]


def github_request(url: str, token: str | None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-README-Top-Languages",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API request failed for {url}: {exc.code} {details}") from exc


def fetch_owner_repositories(username: str, token: str | None) -> list[dict[str, object]]:
    repos: list[dict[str, object]] = []
    page = 1

    while True:
        query = urllib.parse.urlencode(
            {
                "type": "owner",
                "sort": "updated",
                "per_page": "100",
                "page": str(page),
            }
        )
        payload = github_request(f"https://api.github.com/users/{username}/repos?{query}", token)
        if not isinstance(payload, list):
            raise RuntimeError("GitHub API returned an unexpected repository payload.")
        if not payload:
            break

        repos.extend(repo for repo in payload if isinstance(repo, dict))
        if len(payload) < 100:
            break
        page += 1

    return repos


def fetch_language_totals(username: str, token: str | None, include_forks: bool) -> dict[str, int]:
    totals: dict[str, int] = {}
    repos = fetch_owner_repositories(username, token)

    for repo in repos:
        if repo.get("archived"):
            continue
        if repo.get("fork") and not include_forks:
            continue

        name = repo.get("name")
        if not isinstance(name, str) or not name:
            continue

        payload = github_request(f"https://api.github.com/repos/{username}/{name}/languages", token)
        if not isinstance(payload, dict):
            continue

        for language, byte_count in payload.items():
            if language == "Makefile":
                continue
            if isinstance(language, str) and isinstance(byte_count, int) and byte_count > 0:
                totals[language] = totals.get(language, 0) + byte_count

    return totals


def format_percent(value: float) -> str:
    if value >= 10:
        return f"{value:.1f}%"
    return f"{value:.2f}%"


def render_svg(language_totals: dict[str, int], max_languages: int) -> str:
    ordered = sorted(language_totals.items(), key=lambda item: item[1], reverse=True)
    shown = ordered[:max_languages]
    total = max(sum(language_totals.values()), 1)
    height = 115 + 42 * max(1, (len(shown) + 2) // 3)
    bars: list[str] = []
    labels: list[str] = []
    offset = 0
    for index, (language, byte_count) in enumerate(shown):
        color = DEFAULT_COLORS[index % len(DEFAULT_COLORS)]
        percent = 100 * byte_count / total
        x = 42 + 282 * (index % 3)
        y = 121 + 42 * (index // 3)
        name = html.escape(language if len(language) <= 14 else language[:13] + "…")
        # Leave the unlisted languages' share of the track unfilled.
        start = 36 + 828 * offset / total
        offset += byte_count
        bars.append(
            f'    <rect x="{start:.2f}" y="68" width="{828 * byte_count / total:.2f}" '
            f'height="12" fill="{color}"/>'
        )
        labels.append(f"""  <g transform="translate({x} {y})">
    <title>{html.escape(language)} · {format_percent(percent)}</title>
    <circle cy="-6" r="6" fill="{color}"/>
    <text x="17" font-weight="600">{name}</text>
    <text x="248" text-anchor="end" fill="#bbcee5">{format_percent(percent)}</text>
  </g>""")

    if not labels:
        labels.append('  <text x="36" y="121" fill="#bbcee5">No language data available.</text>')

    return f"""<svg width="900" height="{height}" viewBox="0 0 900 {height}" fill="#eff6ff" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">Top languages</title>
  <desc id="desc">Language shares by code size in public repositories.</desc>
  <style>
    text {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 20px; }}
  </style>
  <defs>
    <clipPath id="track"><rect x="36" y="68" width="828" height="12" rx="6"/></clipPath>
    <radialGradient id="twilight" cx="0.92" cy="0" r=".7">
      <stop stop-color="#274572"/><stop offset="1" stop-color="#122342"/>
    </radialGradient>
  </defs>
  <rect width="900" height="{height}" rx="6" fill="url(#twilight)"/>
  <path d="M48 17Q50 33 61 35Q50 36 48 53Q46 36 35 35Q46 33 48 17M62 16L64 22 69 24 64 25 62 31 60 25 55 24 60 22Z" fill="#93efdf"/>
  <text x="80" y="44" style="font-size:25px;font-weight:600">Top languages</text>
  <path d="M493 43Q649 60 781 18Q671 60 493 43M724 45L826 19 760 39" fill="#b9d7fd" opacity=".6"/>
  <path d="M763 12Q765 24 775 25Q765 26 763 38Q761 26 751 25Q761 24 763 12M643 39L647 44 643 49 639 44Z" fill="#ffebc1"/>
  <circle cx="598" cy="23" r="1.6"/><circle cx="841" cy="41" r="2"/><circle cx="677" cy="25" r="1.2"/>
  <rect x="36" y="68" width="828" height="12" rx="6" fill="#304565"/>
  <g clip-path="url(#track)">
{chr(10).join(bars)}
  </g>
{chr(10).join(labels)}
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "blademaster679"))
    parser.add_argument("--output", default="images/top-languages.svg")
    parser.add_argument("--max-languages", type=int, default=6)
    parser.add_argument("--include-forks", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN")
    totals = fetch_language_totals(args.username, token, args.include_forks)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_svg(totals, args.max_languages), encoding="utf-8")


if __name__ == "__main__":
    main()
