import os
import re
import json
import urllib.request
from datetime import datetime, timezone, timedelta

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "yafiazka")
TOKEN = os.environ.get("GITHUB_TOKEN")

LANG_TO_ICON = {
    "PHP": "php",
    "JavaScript": "js",
    "TypeScript": "ts",
    "HTML": "html",
    "CSS": "css",
    "Dart": "flutter",
    "Kotlin": "kotlin",
    "Java": "java",
    "Python": "py",
    "Go": "go",
    "Rust": "rust",
    "C": "c",
    "C++": "cpp",
    "C#": "cs",
    "Shell": "bash",
    "Blade": "laravel",
    "Vue": "vue",
    "SCSS": "sass",
    "Dockerfile": "docker",
    "SQL": "mysql",
    "Swift": "swift",
}

DEFAULT_ICONS = ["git", "figma", "vscode", "postman"]


def github_get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "readme-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_total_commits_this_year(username):
    wib = timezone(timedelta(hours=7))
    year = datetime.now(wib).year
    date_from = f"{year}-01-01T00:00:00+07:00"
    date_to = f"{year}-12-31T23:59:59+07:00"

    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          restrictedContributionsCount
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {"login": username, "from": date_from, "to": date_to},
    }).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "User-Agent": "readme-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers=headers,
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    coll = data["data"]["user"]["contributionsCollection"]
    total = coll["totalCommitContributions"] + coll["restrictedContributionsCount"]
    return year, total


def main():
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()

    updated = readme

    # 1. Update Total Commits Tahun Ini
    year = None
    if TOKEN:
        year, total_commits = fetch_total_commits_this_year(USERNAME)
        commits_block = (
            f"<!-- COMMITS:START --> "
            f"Total commits in {year}: **{total_commits:,}** "
            f"<!-- COMMITS:END -->"
        )
        updated = re.sub(
            r"<!-- COMMITS:START -->.*?<!-- COMMITS:END -->",
            commits_block,
            updated,
            flags=re.DOTALL,
        )

    # 2. Update Tech Stack Icons
    repos = github_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
    )
    lang_totals = {}

    for repo in repos:
        if repo.get("fork"):
            continue
        langs = github_get(repo["languages_url"])
        for lang, size in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + size

    sorted_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)

    icons = []
    for lang, _ in sorted_langs:
        icon = LANG_TO_ICON.get(lang)
        if icon and icon not in icons:
            icons.append(icon)

    for icon in DEFAULT_ICONS:
        if icon not in icons:
            icons.append(icon)

    icon_query = ",".join(icons)
    tech_block = (
        "<!-- TECH_STACK:START -->\n"
        '<p align="left">\n'
        f'  <img src="https://skillicons.dev/icons?i={icon_query}&theme=light" alt="Tech Stack" />\n'
        "</p>\n"
        "<!-- TECH_STACK:END -->"
    )
    updated = re.sub(
        r"<!-- TECH_STACK:START -->.*?<!-- TECH_STACK:END -->",
        tech_block,
        updated,
        flags=re.DOTALL,
    )

    if updated != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"README.md updated: year={year}, icons={icon_query}")
    else:
        print("No changes needed.")


if __name__ == "__main__":
    main()
