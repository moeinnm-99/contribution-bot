import os
import random
from github import Auth, Github, GithubException
from github.InputGitAuthor import InputGitAuthor

GITHUB_USERNAME = "moeinnm-99"
GITHUB_EMAIL = "moeinnm-99@users.noreply.github.com"
REPO_NAMES = [
    "Todo-List",
    "Backtest",
    "Brain-Tumor-Detection",
    "Driver-Drowsiness-Detection",
    "EDITH",
    "Medical-Chatbot",
    "contribution-bot",   # ریپوی خود بات (برای فعال ماندن)
]
TARGET_FILE = "README.md"


def append_marker(client, name):
    repo = client.get_repo(f"{GITHUB_USERNAME}/{name}")
    branch = repo.default_branch
    readme = repo.get_contents(TARGET_FILE, ref=branch)
    if readme.type != "file" or readme.path != TARGET_FILE or readme.encoding != "base64":
        raise ValueError("Expected a regular README with readable content")
    original = readme.decoded_content
    if len(original) != readme.size:
        raise ValueError("Incomplete README")
    newline = b"\r\n" if original.endswith(b"\r\n") else b"\n"
    separator = newline if original and not original.endswith(b"\n") else b""
    author = InputGitAuthor(GITHUB_USERNAME, GITHUB_EMAIL)
    repo.update_file(TARGET_FILE, "Append daily A", original + separator + b"A" + newline,
                     readme.sha, branch=branch, author=author)
    print(f"Updated {name}/{TARGET_FILE}")


def main():
    token = os.getenv("GH_TOKEN")
    if token:
        with Github(auth=Auth.Token(token)) as client:
            try:
                login = client.get_user().login
            except GithubException as exc:
                if exc.status != 401:
                    raise
            else:
                if login.lower() != GITHUB_USERNAME.lower():
                    raise RuntimeError("Unexpected GH_TOKEN owner")
                failures = []
                for name in random.sample(REPO_NAMES, 3):
                    try:
                        append_marker(client, name)
                    except GithubException as exc:
                        print(f"::error::{name} returned HTTP {exc.status}")
                        failures.append(name)
                if failures:
                    raise RuntimeError(f"Failed repositories: {failures}")
                return
    print("::warning::GH_TOKEN missing or rejected. Only contribution-bot will be updated.")
    if os.getenv("GITHUB_REPOSITORY") != f"{GITHUB_USERNAME}/contribution-bot":
        raise RuntimeError("Local fallback requires the contribution-bot workflow")
    with Github(auth=Auth.Token(os.environ["LOCAL_TOKEN"])) as client:
        append_marker(client, "contribution-bot")


if __name__ == "__main__":
    main()
