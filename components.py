"""Small rendering helpers shared by dashboard sections."""

from html import escape as escape_html

import streamlit as st

from data import PILL


# ───────────────────────────── Helpers ─────────────────────────────
def html(s: str) -> None:
    """Render HTML safely: strip per-line indentation so Markdown never treats it as a code block."""
    st.markdown("".join(line.strip() for line in s.splitlines()), unsafe_allow_html=True)


def escaped(value: object) -> str:
    return escape_html(str(value), quote=True)


def duration(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    if hours:
        return f"{hours}h {remainder:02d}m"
    return f"{remainder}m"


def pill(status: str) -> str:
    fg, bg = PILL.get(status, ("#444", "#eee"))
    return f'<span class="pill" style="color:{fg};background:{bg}">{escaped(status)}</span>'
