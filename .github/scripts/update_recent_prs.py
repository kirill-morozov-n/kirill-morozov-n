"""Rewrite the "Recently merged" block of README.md with my latest merged pull requests.

Uses the GitHub search API. Only pull requests to repositories owned by someone else are listed.
"""

import datetime
import json
import os
import re
import urllib.parse
import urllib.request

USER = "kirill-morozov-n"
COUNT = 8
README = "README.md"
START = "<!-- recent-prs:start -->"
END = "<!-- recent-prs:end -->"


def search_merged_prs():
    query = f"author:{USER} type:pr is:merged is:public -user:{USER}"
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "updated", "order": "desc", "per_page": 50}
    )
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request) as response:
        return json.load(response)["items"]


def format_line(item):
    repo = item["repository_url"].split("/repos/", 1)[1]
    merged = datetime.date.fromisoformat(item["pull_request"]["merged_at"][:10])
    title = item["title"].replace("[", "(").replace("]", ")")
    title = re.sub(r"([*_`])", r"\\\1", title)
    return f"- [{repo}#{item['number']}]({item['html_url']}): {title} ({merged:%b %Y})"


def main():
    items = [i for i in search_merged_prs() if (i.get("pull_request") or {}).get("merged_at")]
    items.sort(key=lambda i: i["pull_request"]["merged_at"], reverse=True)
    block = "\n".join(format_line(i) for i in items[:COUNT])

    with open(README, encoding="utf-8") as f:
        text = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    new_text = pattern.sub(f"{START}\n{block}\n{END}", text)
    if new_text != text:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new_text)


if __name__ == "__main__":
    main()
