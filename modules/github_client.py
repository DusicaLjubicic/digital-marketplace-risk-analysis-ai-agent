# Modul za komunikaciju sa GitHub API-jem. Pribavlja podatke o commit-ovima, granama i pull request-ovima.

import json
import requests
from datetime import datetime


class GitHubClient:
    # Klijent za GitHub REST API v3.

    BASE_URL = "https://api.github.com"

    def __init__(self, token: str = None, owner: str = None, repo: str = None):
        self.token = token
        self.owner = owner
        self.repo = repo
        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def _get(self, endpoint: str, params: dict = None) -> dict | list:
        # Generički GET zahtev ka GitHub API-ju.
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Nije moguće povezati se sa GitHub API-jem. Proverite internet konekciju.")
        except requests.exceptions.Timeout:
            raise TimeoutError("GitHub API zahtev je istekao. Pokušajte ponovo.")
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                raise ValueError("Neispravan GitHub token. Proverite GITHUB_TOKEN u .env fajlu.")
            elif response.status_code == 404:
                raise ValueError(f"Repozitorijum '{self.owner}/{self.repo}' nije pronađen ili nije dostupan.")
            elif response.status_code == 403:
                raise PermissionError("Prekoračen API limit ili nedovoljne privilegije.")
            else:
                raise Exception(f"GitHub API greška: {e}")

    def fetch_repository_data(self) -> dict:
        # Pribavlja sve relevantne podatke o repozitorijumu.
        print(f"[GitHub] Pribavljam podatke za {self.owner}/{self.repo}...")

        data = {
            "repository": self._fetch_repo_info(),
            "branches": self._fetch_branches(),
            "commits": self._fetch_commits(),
            "pull_requests": self._fetch_pull_requests(),
            "fetched_at": datetime.now().isoformat()
        }

        print(f"[GitHub] Pribavljeno: {len(data['branches'])} grana, "
              f"{len(data['commits'])} commit-ova, "
              f"{len(data['pull_requests'])} PR-ova")

        return data

    def _fetch_repo_info(self) -> dict:
        # Pribavlja osnovne informacije o repozitorijumu.
        data = self._get(f"/repos/{self.owner}/{self.repo}")
        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "default_branch": data.get("default_branch"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "open_issues_count": data.get("open_issues_count", 0),
            "language": data.get("language")
        }

    def _fetch_branches(self) -> list:
        # Pribavlja listu grana repozitorijuma.
        data = self._get(f"/repos/{self.owner}/{self.repo}/branches", params={"per_page": 100})
        return [
            {
                "name": branch.get("name"),
                "protected": branch.get("protected", False)
            }
            for branch in data
        ]

    def _fetch_commits(self, per_page: int = 100) -> list:
        # Pribavlja poslednjih N commit-ova.
        data = self._get(
            f"/repos/{self.owner}/{self.repo}/commits",
            params={"per_page": per_page}
        )
        commits = []
        for commit in data:
            commits.append({
                "sha": commit.get("sha", "")[:7],
                "message": commit.get("commit", {}).get("message", "").split("\n")[0],
                "author": commit.get("commit", {}).get("author", {}).get("name", "Unknown"),
                "date": commit.get("commit", {}).get("author", {}).get("date", ""),
                "url": commit.get("html_url", "")
            })
        return commits

    def _fetch_pull_requests(self, state: str = "all") -> list:
        # Pribavlja pull request-ove (otvorene i zatvorene).
        data = self._get(
            f"/repos/{self.owner}/{self.repo}/pulls",
            params={"state": state, "per_page": 30}
        )
        prs = []
        for pr in data:
            prs.append({
                "number": pr.get("number"),
                "title": pr.get("title"),
                "state": pr.get("state"),
                "author": pr.get("user", {}).get("login", "Unknown"),
                "created_at": pr.get("created_at"),
                "merged_at": pr.get("merged_at"),
                "branch": pr.get("head", {}).get("ref")
            })
        return prs

    def load_from_file(self, filepath: str) -> dict:
        # Učitava podatke iz lokalnog JSON fajla (za testiranje bez API-ja).
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"[GitHub] Podaci učitani iz fajla: {filepath}")
            return data
        except FileNotFoundError:
            raise FileNotFoundError(f"Fajl '{filepath}' nije pronađen.")
        except json.JSONDecodeError:
            raise ValueError(f"Fajl '{filepath}' nije validan JSON.")
