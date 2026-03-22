"""REPL skin minimal pour cli-anything-convertigo (équivalent fonctionnel à repl_skin complet)."""

from __future__ import annotations

import os
import sys

_RESET = "\033[0m"
_BOLD = "\033[1m"
_CYAN = "\033[38;5;80m"
_GRAY = "\033[38;5;245m"
_DARK_GRAY = "\033[38;5;240m"
_LIGHT_GRAY = "\033[38;5;250m"
_GREEN = "\033[38;5;78m"
_YELLOW = "\033[38;5;220m"
_RED = "\033[38;5;196m"
_BLUE = "\033[38;5;75m"
_ACCENT = "\033[38;5;33m"


class ReplSkin:
    """Skin REPL aligné sur l’API cli-anything (sous-ensemble)."""

    def __init__(self, software: str, version: str = "1.0.0", history_file: str | None = None):
        from pathlib import Path

        self.software = software.lower().replace("-", "_")
        self.display_name = software.replace("_", " ").title()
        self.version = version
        self.accent = _ACCENT
        if history_file is None:
            hist_dir = Path.home() / f".cli-anything-{self.software}"
            hist_dir.mkdir(parents=True, exist_ok=True)
            self.history_file = str(hist_dir / "history")
        else:
            self.history_file = history_file
        self._color = (
            not os.environ.get("NO_COLOR")
            and not os.environ.get("CLI_ANYTHING_NO_COLOR")
            and hasattr(sys.stdout, "isatty")
            and sys.stdout.isatty()
        )

    def _c(self, code: str, text: str) -> str:
        if not self._color:
            return text
        return f"{code}{text}{_RESET}"

    def print_banner(self) -> None:
        title = f" cli-anything · {self.display_name} v{self.version}"
        print(self._c(_CYAN + _BOLD, f"◆{title}"))
        print(self._c(_DARK_GRAY, "   Tapez help, quit pour quitter.\n"))

    def prompt(self, project_name: str = "", modified: bool = False, context: str = "") -> str:
        ctx = context or project_name
        mod = "*" if modified else ""
        bracket = f" [{ctx}{mod}]" if ctx else ""
        return f"{self._c(_CYAN, '◆')} {self._c(_BOLD + self.accent, self.software)}{bracket} ❯ "

    def prompt_tokens(self, project_name: str = "", modified: bool = False, context: str = ""):
        ctx = context or project_name
        mod = "*" if modified else ""
        tokens = [("class:icon", "◆ "), ("class:software", self.software)]
        if ctx:
            tokens.extend(
                [
                    ("class:bracket", " ["),
                    ("class:context", f"{ctx}{mod}"),
                    ("class:bracket", "]"),
                ]
            )
        tokens.append(("class:arrow", " ❯ "))
        return tokens

    def get_prompt_style(self):
        try:
            from prompt_toolkit.styles import Style
        except ImportError:
            return None
        return Style.from_dict(
            {
                "icon": "#5fdfdf bold",
                "software": "#0087ff bold",
                "bracket": "#585858",
                "context": "#bcbcbc",
                "arrow": "#808080",
            }
        )

    def success(self, message: str) -> None:
        print(f"  {self._c(_GREEN + _BOLD, '✓')} {self._c(_GREEN, message)}")

    def error(self, message: str) -> None:
        print(f"  {self._c(_RED + _BOLD, '✗')} {self._c(_RED, message)}", file=sys.stderr)

    def warning(self, message: str) -> None:
        print(f"  {self._c(_YELLOW + _BOLD, '⚠')} {self._c(_YELLOW, message)}")

    def info(self, message: str) -> None:
        print(f"  {self._c(_BLUE, '●')} {self._c(_LIGHT_GRAY, message)}")

    def help(self, commands: dict[str, str]) -> None:
        print()
        print(self._c(self.accent + _BOLD, "Commands"))
        for cmd, desc in commands.items():
            print(f"  {self._c(self.accent, cmd):<12} {self._c(_GRAY, desc)}")
        print()

    def print_goodbye(self) -> None:
        print(f"\n  {self._c(_GRAY, 'Au revoir.')}\n")

    def create_prompt_session(self):
        try:
            from prompt_toolkit import PromptSession
            from prompt_toolkit.history import FileHistory
            from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

            style = self.get_prompt_style()
            return PromptSession(
                history=FileHistory(self.history_file),
                auto_suggest=AutoSuggestFromHistory(),
                style=style,
                enable_history_search=True,
            )
        except ImportError:
            return None

    def get_input(self, pt_session, project_name: str = "", modified: bool = False, context: str = "") -> str:
        if pt_session is not None:
            from prompt_toolkit.formatted_text import FormattedText

            return pt_session.prompt(FormattedText(self.prompt_tokens(project_name, modified, context))).strip()
        return input(self.prompt(project_name, modified, context)).strip()
