import os
import re
import json
import urllib.request
from datetime import datetime, timezone, timedelta

# Mengambil username dari environment GitHub Actions (fallback ke 'yafiazka')
USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "yafiazka")
TOKEN = os.environ.get("GITHUB_TOKEN")

# Pemetaan nama bahasa dari GitHub API ke ID ikon skillicons.dev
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

# Ikon tambahan (framework/tools) yang tidak terdeteksi dari bahasa file
# Kamu bisa menambah/menghapus sesuai kebutuhan (misal: "laravel", "tailwind", "mysql")
DEFAULT_ICONS = ["git", "figma", "vscode", "postman"]


def github_get(url):
    """Mengambil data JSON dari GitHub REST API."""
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
    """Menghitung total commit pada tahun berjalan berdasarkan zona waktu WIB (UTC+7)."""
    wib = timezone(timedelta(hours=7))
    year = datetime.now(wib).year
    date_from = f"{year}-01-01T00:00:00+07:00"
    date_to = f"{year}-12-31T23:59:59+07:00"

    query = """
    query($login: String!, $from: DateTime!,$to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to:$to) {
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
