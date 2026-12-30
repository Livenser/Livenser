import json
import os
import re
import urllib.request

USER = "livenser"
MAX_SHOWN = 100  # jumlah avatar maksimal yang ditampilkan


def fetch(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/users/{USER}{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as res:
        return json.load(res)


def render(total, followers):
    if not followers:
        return "Halaman ini masih kosong. Tamu pertama bisa kamu."
    items = [
        f'<a href="{f["html_url"]}" title="{f["login"]}">'
        f'<img src="{f["avatar_url"]}&s=100" width="50" height="50" alt="{f["login"]}"></a>'
        for f in followers
    ]
    summary = f"[{total} tamu tercatat](https://github.com/{USER}?tab=followers)"
    if total > len(followers):
        summary += f", {len(followers)} ditampilkan di sini"
    return summary + "\n\n<p>\n" + "\n".join(items) + "\n</p>"


def main():
    with open("README.md", encoding="utf-8") as file:
        readme = file.read()
    total = fetch("")["followers"]
    followers = fetch(f"/followers?per_page={MAX_SHOWN}")
    block = f"<!-- FOLLOWERS:START -->\n{render(total, followers)}\n<!-- FOLLOWERS:END -->"
    new, count = re.subn(
        r"<!-- FOLLOWERS:START -->.*?<!-- FOLLOWERS:END -->",
        lambda _: block,
        readme,
        flags=re.DOTALL,
    )
    if count == 0:
        raise SystemExit("Penanda FOLLOWERS tidak ditemukan di README.md")
    with open("README.md", "w", encoding="utf-8") as file:
        file.write(new)


if __name__ == "__main__":
    main()
