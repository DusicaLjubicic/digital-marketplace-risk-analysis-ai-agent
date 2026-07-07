# Modul za obradu i analizu podataka pribavljenih sa GitHub-a. Implementira filtriranje, sumarizaciju i preprocessing pre slanja LLM-u.

import re
from datetime import datetime
from collections import Counter


class DataProcessor:
    
    #Obrada i analiza GitHub podataka pre LLM analize.

    RISK_KEYWORDS = [
        "fix", "bug", "hotfix", "revert", "broken", "error",
        "critical", "urgent", "hack", "workaround", "temp",
        "todo", "fixme", "wip", "draft", "incomplete"
    ]

    PROGRESS_KEYWORDS = [
        "implement", "add", "feature", "complete", "done",
        "finish", "refactor", "test", "deploy", "release"
    ]

    def process(self, raw_data: dict, branch_filter: str = None) -> dict:
        repository = raw_data.get("repository", {})
        branches = raw_data.get("branches", [])
        commits = raw_data.get("commits", [])
        pull_requests = raw_data.get("pull_requests", [])

        if branch_filter:
            branches = [b for b in branches if branch_filter.lower() in b["name"].lower()]

        commit_analysis = self._analyze_commits(commits)
        branch_analysis = self._analyze_branches(branches)
        pr_analysis = self._analyze_pull_requests(pull_requests)
        metrics = self._calculate_metrics(commits, branches, pull_requests)

        # Spoji JIRA kljuceve iz grana i commit poruka
        all_jira_keys = list(set(
            branch_analysis.get("jira_keys_found", []) +
            commit_analysis.get("jira_keys_in_commits", [])
        ))
        branch_analysis["jira_keys_found"] = all_jira_keys

        return {
            "repository": repository,
            "metrics": metrics,
            "commit_analysis": commit_analysis,
            "branch_analysis": branch_analysis,
            "pr_analysis": pr_analysis,
            "recent_commits": commits[:10],
            "fetched_at": raw_data.get("fetched_at", datetime.now().isoformat())
        }

    def _analyze_commits(self, commits: list) -> dict:
        if not commits:
            return {
                "total": 0, "risk_count": 0, "progress_count": 0,
                "authors": [], "risk_commits": [], "risk_ratio": 0,
                "jira_keys_in_commits": []
            }

        risk_commits = []
        progress_commits = []
        authors = Counter()
        jira_keys = []

        for commit in commits:
            message_lower = commit.get("message", "").lower()
            message_original = commit.get("message", "")
            author = commit.get("author", "Unknown")
            authors[author] += 1

            # Izvuci JIRA key-eve iz commit poruka (format: SLOVA-BROJ, npr. DMP-7)
            found_keys = re.findall(r'[A-Z]+-\d+', message_original)
            jira_keys.extend(found_keys)

            # Proveri kljucne reci rizika
            found_risk = [kw for kw in self.RISK_KEYWORDS if kw in message_lower]
            if found_risk:
                risk_commits.append({
                    "sha": commit.get("sha"),
                    "message": message_original,
                    "keywords": found_risk
                })

            # Proveri kljucne reci napretka
            found_progress = [kw for kw in self.PROGRESS_KEYWORDS if kw in message_lower]
            if found_progress:
                progress_commits.append(message_original)

        return {
            "total": len(commits),
            "risk_count": len(risk_commits),
            "progress_count": len(progress_commits),
            "risk_commits": risk_commits[:5],
            "authors": [{"name": a, "commits": c} for a, c in authors.most_common(5)],
            "risk_ratio": round(len(risk_commits) / len(commits) * 100, 1) if commits else 0,
            "jira_keys_in_commits": list(set(jira_keys))
        }

    def _analyze_branches(self, branches: list) -> dict:
        feature_branches = [b for b in branches if b["name"].startswith("feature/")]
        main_branches = [b for b in branches if b["name"] in ["main", "master", "develop"]]

        # Izvuci JIRA key-eve iz naziva grana
        jira_keys = []
        for branch in feature_branches:
            found = re.findall(r'[A-Z]+-\d+', branch["name"])
            jira_keys.extend(found)

        return {
            "total": len(branches),
            "feature_count": len(feature_branches),
            "main_branches": [b["name"] for b in main_branches],
            "feature_branches": [b["name"] for b in feature_branches],
            "jira_keys_found": list(set(jira_keys)),
            "gitflow_compliance": len(feature_branches) > 0
        }

    def _analyze_pull_requests(self, prs: list) -> dict:
        if not prs:
            return {"total": 0, "open": 0, "merged": 0, "closed": 0, "open_prs": []}

        open_prs = [pr for pr in prs if pr["state"] == "open"]
        merged_prs = [pr for pr in prs if pr.get("merged_at")]
        closed_prs = [pr for pr in prs if pr["state"] == "closed" and not pr.get("merged_at")]

        return {
            "total": len(prs),
            "open": len(open_prs),
            "merged": len(merged_prs),
            "closed_without_merge": len(closed_prs),
            "open_prs": [{"title": pr["title"], "branch": pr["branch"]} for pr in open_prs[:5]]
        }

    def _calculate_metrics(self, commits: list, branches: list, prs: list) -> dict:
        activity_days = set()
        for commit in commits:
            date_str = commit.get("date", "")
            if date_str:
                try:
                    date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    activity_days.add(date.date().isoformat())
                except ValueError:
                    pass

        return {
            "total_commits": len(commits),
            "total_branches": len(branches),
            "total_prs": len(prs),
            "active_days": len(activity_days),
            "feature_branches": len([b for b in branches if b["name"].startswith("feature/")])
        }