from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Iterator, TypedDict


GRAPHQL_URL = "https://api.github.com/graphql"
PUBLIC_API_URL = "https://github-contributions-api.jogruber.de/v4/{username}?y=last"
LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}
COLORS = ["#243959", "#2e6477", "#339895", "#69d5bd", "#ceffe0"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SKY_START = "<!-- CALENDAR_START -->"
SKY_END = "<!-- CALENDAR_END -->"


class Day(TypedDict):
    date: dt.date
    count: int
    level: int


Weeks = list[list[Day | None]]


def fetch_json(request: urllib.request.Request) -> object:
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Request failed: {exc.code} {details}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Request failed: {exc.reason}") from exc


def fetch_from_github(username: str, token: str) -> list[dict[str, object]]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                contributionCount
                contributionLevel
                date
                weekday
              }
            }
          }
        }
      }
    }
    """
    body = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "GitHub-Profile-Contribution-Graph",
        },
    )
    payload = fetch_json(request)
    if not isinstance(payload, dict):
        raise RuntimeError("GitHub GraphQL returned an unexpected response.")
    if payload.get("errors"):
        raise RuntimeError(f"GitHub GraphQL returned errors: {payload['errors']}")

    try:
        weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    except (KeyError, TypeError) as exc:
        raise RuntimeError("GitHub GraphQL response did not include a contribution calendar.") from exc

    days: list[dict[str, object]] = []
    for week in weeks:
        for day in week.get("contributionDays", []):
            level = LEVELS.get(str(day.get("contributionLevel", "NONE")), 0)
            days.append(
                {
                    "date": day.get("date"),
                    "count": day.get("contributionCount", 0),
                    "level": level,
                }
            )
    return days


def fetch_from_public_api(username: str) -> list[dict[str, object]]:
    url = PUBLIC_API_URL.format(username=urllib.parse.quote(username, safe=""))
    request = urllib.request.Request(url, headers={"User-Agent": "GitHub-Profile-Contribution-Graph"})
    payload = fetch_json(request)
    if not isinstance(payload, dict) or not isinstance(payload.get("contributions"), list):
        raise RuntimeError("The public contribution API returned an unexpected response.")
    return payload["contributions"]


def fetch_contributions(username: str, token: str | None) -> list[dict[str, object]]:
    if token:
        try:
            return fetch_from_github(username, token)
        except RuntimeError as exc:
            print(f"GitHub GraphQL request failed; using the public fallback: {exc}")
    return fetch_from_public_api(username)


def normalize_days(raw_days: list[dict[str, object]]) -> tuple[Weeks, int]:
    parsed: dict[dt.date, Day] = {}
    for raw_day in raw_days:
        try:
            date = dt.date.fromisoformat(str(raw_day["date"]))
            count = max(0, int(raw_day.get("count", 0)))
            level = min(4, max(0, int(raw_day.get("level", 0))))
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        parsed[date] = {"date": date, "count": count, "level": level}

    if not parsed:
        raise RuntimeError("No valid contribution days were returned.")

    latest = max(parsed)
    end = latest + dt.timedelta(days=(5 - latest.weekday()) % 7)
    start = end - dt.timedelta(weeks=53) + dt.timedelta(days=1)
    weeks: Weeks = []
    total = 0

    for week_index in range(53):
        week: list[Day | None] = []
        sunday = start + dt.timedelta(weeks=week_index)
        for weekday in range(7):
            date = sunday + dt.timedelta(days=weekday)
            day = parsed.get(date)
            week.append(day)
            if day is not None:
                total += int(day["count"])
        weeks.append(week)

    return weeks, total


def month_columns(weeks: Weeks) -> Iterator[tuple[int, int]]:
    """Place each month in the first visible week that contains its first seven days."""
    seen = set()
    for column, week in enumerate(weeks):
        for day in week:
            if day is None:
                continue
            date = day["date"]
            key = (date.year, date.month)
            if date.day <= 7 and key not in seen:
                seen.add(key)
                yield column, date.month
                break


def render_grid(username: str, weeks: Weeks, total: int) -> str:
    width = 900
    height = 232
    cell = 11
    gap = 4
    grid_x = 73
    grid_y = 82
    safe_username = html.escape(username)
    cells: list[str] = []

    for week_index, week in enumerate(weeks):
        for weekday, day in enumerate(week):
            if day is None:
                continue
            date = day["date"]
            count = int(day["count"])
            level = int(day["level"])
            x = grid_x + week_index * (cell + gap)
            y = grid_y + weekday * (cell + gap)
            label = f"{count} contribution{'s' if count != 1 else ''} on {date.isoformat()}"
            cells.append(
                f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{COLORS[level]}">'
                f"<title>{html.escape(label)}</title></rect>"
            )

    month_labels = [
        f'  <text x="{grid_x + col * (cell + gap)}" y="72" class="muted" font-size="14">{MONTHS[month - 1]}</text>'
        for col, month in month_columns(weeks)
    ]

    legend = []
    legend_x = width - 157
    for level, color in enumerate(COLORS):
        x = legend_x + level * (cell + gap)
        legend.append(f'  <rect x="{x}" y="200" width="{cell}" height="{cell}" rx="2" fill="{color}"/>')

    return f"""<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">{safe_username}'s contribution graph</title>
  <desc id="desc">{total} contributions in the last year.</desc>
  <style>
    text {{ font-family: "Segoe UI", Arial, sans-serif; }}
    .muted {{ fill: #bbcee5; }}
  </style>
  <defs>
    <radialGradient id="twilight" cx=".08" cy="0" r=".7">
      <stop stop-color="#274572"/><stop offset="1" stop-color="#122342"/>
    </radialGradient>
  </defs>
  <rect width="{width}" height="{height}" rx="6" fill="url(#twilight)"/>
  <path d="M48 17Q50 33 61 35Q50 36 48 53Q46 36 35 35Q46 33 48 17M62 16L64 22 69 24 64 25 62 31 60 25 55 24 60 22Z" fill="#93efdf"/>
  <text x="80" y="44" fill="#eff6ff" font-size="25" font-weight="600">Contributions</text>
  <text x="864" y="42" class="muted" font-size="20" text-anchor="end">{total:,} in the past year</text>
{chr(10).join(month_labels)}
  <text x="35" y="107" class="muted" font-size="13">Mon</text>
  <text x="35" y="137" class="muted" font-size="13">Wed</text>
  <text x="35" y="167" class="muted" font-size="13">Fri</text>
{chr(10).join(cells)}
  <text x="{legend_x - 41}" y="210" class="muted" font-size="14">Less</text>
{chr(10).join(legend)}
  <text x="{legend_x + 85}" y="210" class="muted" font-size="14">More</text>
</svg>
"""


def render_svg(username: str, raw_days: list[dict[str, object]]) -> str:
    return render_grid(username, *normalize_days(raw_days))


def render_sky(template: str, weeks: Weeks, total: int) -> str:
    """Replace only the stars and labels, keeping the hand-drawn skyline intact."""
    if template.count(SKY_START) != 1 or template.count(SKY_END) != 1:
        raise ValueError("Missing or duplicate calendar markers in the skyline SVG.")
    header, _, rest = template.partition(SKY_START)
    _, end, footer = rest.partition(SKY_END)
    if not end:
        raise ValueError("Calendar markers are out of order in the skyline SVG.")

    latest = max(day["date"] for week in weeks for day in week if day)
    noun = "contribution" if total == 1 else "contributions"
    labels = [
        '<g fill="#eff6ff">',
        f'  <text class="total" x="54" y="43" font-size="29" font-weight="600">{total:,} {noun}'
        '<tspan class="wide"> this past year</tspan></text>',
        '  <text class="city" x="930" y="42" text-anchor="end" font-size="21" fill="#ccdaf6">'
        f'Guangzhou<tspan class="wide"> · {latest:%Y.%m.%d}</tspan></text>',
        '</g>',
        '<g class="months" fill="#c8d8ef" font-size="17" text-anchor="middle">',
    ]
    for col, month in month_columns(weeks):
        # On narrow screens only the quarter labels fit above the stars.
        visibility = '' if month in (1, 4, 7, 10) else ' class="wide"'
        labels.append(f'  <text x="{58 + col * 16.7:g}" y="76"{visibility}>{MONTHS[month - 1]}</text>')
    labels.append('</g>')

    colors = ("#a7c4e4", "#62c7cf", "#9ef5da", "#efffcd", "#fff5d3")
    halos, stars, glints = [], [], []
    for col, week in enumerate(weeks):
        for row, day in enumerate(week):
            if day is None:
                continue
            x, y = 58 + col * 16.7, 98 + row * 18
            count, date = day["count"], day["date"]
            level = sum(count >= threshold for threshold in (1, 2, 4, 8))
            radius = min(5.3, 1.42 + count ** 0.5 * 1.08) if count else 1.25
            opacity = '' if count else ' opacity=".37"'
            stars.append(
                f'  <circle cx="{x:g}" cy="{y}" r="{radius:.2f}" fill="{colors[level]}"{opacity}>'
                f'<title>{date} · {count} 次贡献</title></circle>'
            )
            if count >= 2:
                halos.append(
                    f'  <circle cx="{x:g}" cy="{y}" r="{5 + radius * 1.85:.1f}" '
                    f'fill="url(#aura)" opacity="{.19 + .14 * level:.2f}"/>'
                )
            if count >= 5:
                # Keep the phase stable when the calendar rolls over to a new week.
                delay = date.toordinal() % 56 / 10
                scale = min(1.18, .36 + .055 * count)
                glints.append(
                    f'  <g transform="translate({x:g} {y}) scale({scale:.2f})">'
                    f'<use xlink:href="#wish" class="breath" style="animation-delay:-{delay:.1f}s"/></g>'
                )
    data = "\n".join([*labels, *halos, '<g id="days">', *stars, '</g>', *glints])
    return f"{header}{SKY_START}\n{data}\n{SKY_END}{footer}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "blademaster679"))
    parser.add_argument("--output", default="images/contribution-graph.svg")
    parser.add_argument("--sky", type=Path, help="Update the calendar layer of this existing skyline SVG.")
    parser.add_argument("--input", help="Read contribution JSON from a file instead of the network.")
    args = parser.parse_args()

    if args.input:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        raw_days = payload.get("contributions", payload) if isinstance(payload, dict) else payload
        if not isinstance(raw_days, list):
            raise RuntimeError("Input must be a contribution array or an object containing one.")
    else:
        raw_days = fetch_contributions(args.username, os.environ.get("GITHUB_TOKEN"))

    weeks, total = normalize_days(raw_days)
    outputs = {Path(args.output): render_grid(args.username, weeks, total)}
    if args.sky:
        outputs[args.sky] = render_sky(args.sky.read_text(encoding="utf-8"), weeks, total)
    for output, content in outputs.items():
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
