"""Ascendance d'un commit dans le dépôt du banc, par ``git`` en sous-processus (AD-9).

Le résultat ne donne qu'un avertissement, jamais un refus.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

_COMMIT_RE = re.compile(r"^[0-9a-fA-F]{4,64}$")
GIT_TIMEOUT_S = 30


class GitAncestry:
    """``CommitAncestry`` sur un clone local du banc (``--bench-repo``)."""

    def __init__(self, repository: Path, git: str = "git") -> None:
        self.repository = repository
        self.git = git

    def ancestry_problem(self, code_commit: str, bench_commit: str) -> str | None:
        for commit in (code_commit, bench_commit):
            if not _COMMIT_RE.match(commit):
                return f"commit illisible : {commit!r}, ascendance non vérifiée"
        command = [
            self.git,
            "-C",
            str(self.repository),
            "merge-base",
            "--is-ancestor",
            code_commit,
            bench_commit,
        ]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                timeout=GIT_TIMEOUT_S,
            )
        except FileNotFoundError:
            return "git introuvable : ascendance de code_commit non vérifiée"
        except subprocess.TimeoutExpired:
            return "git ne répond pas : ascendance de code_commit non vérifiée"
        if result.returncode == 0:
            return None
        if result.returncode == 1:
            return f"code_commit {code_commit} n'est pas un ancêtre de bench_commit {bench_commit}"
        detail = (result.stderr or result.stdout).strip().splitlines()
        reason = detail[0] if detail else f"code de sortie {result.returncode}"
        return f"ascendance de code_commit {code_commit} non vérifiée : {reason}"
