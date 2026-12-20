# Snippets. Copyright (c) 2026 Vinay Prasad. Released under the MIT Licence.
"""Standalone text-only utilities extracted from the Snippets desktop app."""
import re


def _find_duplicate_trigger(snippets):
    """Exact/case-sensitive, mirroring the runtime matcher (_buffer.endswith)
    exactly -- authoritative gate, mirrors the same check in editor_ui.html's
    findDuplicateTrigger() so the two can't disagree."""
    seen={}
    for s in snippets:
        for raw in (s.get("triggers") or []):
            t=(raw or "").strip()
            if not t: continue
            if t in seen: return t, seen[t]
            seen[t]=s.get("label") or "Untitled"
    return None, None


_FIELD_RE=re.compile(r"\{\{([^{}|]+)(?:\|([^{}]*))?\}\}")


def extract_field_specs(text):
    """Ordered, de-duplicated placeholders as (label, choices).

    Two forms, both double-brace so they can never collide with the
    single-brace {date}/{time}/{clip} dynamic values:
        {{Name}}                        -- free text box
        {{Status|Open,Blocked,Done}}    -- dropdown, first option preselected
    An empty or malformed option list degrades to a free text box rather
    than erroring, so a typo in a snippet can't block an expansion."""
    out=[]; seen=set()
    for m in _FIELD_RE.finditer(text or ""):
        label=m.group(1).strip()
        if not label or label in seen: continue
        seen.add(label)
        raw=m.group(2)
        choices=[c.strip() for c in raw.split(",")] if raw is not None else []
        out.append((label,[c for c in choices if c]))
    return out


def extract_fields(text):
    """Just the placeholder names, in order."""
    return [label for label,_ in extract_field_specs(text)]


def apply_fields(text, values):
    """Substitute chosen values back in. Matches on the LABEL, so it replaces
    the whole placeholder including any |options list."""
    def sub(m):
        label=m.group(1).strip()
        return values.get(label, m.group(0)) if values else m.group(0)
    return _FIELD_RE.sub(sub, text or "")


def _squash(s):
    """Reduce text to its alphanumeric characters for comparison.

    Deliberately tolerant: the same content differs between the markdown
    source and what UI Automation reports for the rendered result -- HTML
    collapses and re-wraps whitespace, non-breaking spaces appear, and a
    bulleted item reads as "- x" in the source but "• x" in the
    document. Dropping every non-alphanumeric character makes those
    equivalent while still requiring the actual WORDS to match, in order.
    Used only to confirm a range really holds what was pasted before
    undo-expansion deletes it."""
    return "".join(ch for ch in (s or "") if ch.isalnum())


def matches_pasted(got, want, slack=3):
    """Does `got` look like `want` with at most a few characters missing?

    Not a prefix test: the caret ends up at the $| marker, which is in the
    MIDDLE of the inserted text, so the backspace that triggers an undo
    removes a character from the middle, not the end. `got` is therefore
    `want` minus a character somewhere inside it. A subsequence test with a
    tight length bound accepts that while still requiring every remaining
    character to appear in the right order."""
    if not got or not want: return False
    if not (0 <= len(want)-len(got) <= slack): return False
    i=0
    for ch in want:
        if i<len(got) and got[i]==ch: i+=1
    return i==len(got)


def _close_span(b, a, mark):
    """Close an unterminated inline span at the end of `b`, and drop the
    now-orphaned closing marker from the start of `a`."""
    ws=re.search(r"[ 	]*$", b).group(0)          # keep trailing space OUTSIDE
    b=b[:len(b)-len(ws)]+mark+ws                  # the span -- see _balance_split
    i=a.find(mark)
    a=(a[:i]+a[i+len(mark):]) if i>=0 else (mark+a)
    return b,a


def _balance_split(before, after):
    """Splitting at $| can cut an inline span in half, leaving each side
    invalid markdown -- e.g. "**I know, $|**" gives before="**I know, "
    and after="**...", which render as LITERAL asterisks in the pasted
    result. Close the span in `before` and remove its orphaned closer from
    `after` so both halves render exactly as the unsplit text would.

    The closing marker goes before any trailing space rather than after it:
    Browser layout normalizes whitespace at the end of an inline element, and
    closing after the space ("**I know, **") made the space reappear as a
    stray bold <b>&nbsp;</b> at the very END of the pasted block."""
    b,a=before,after
    if b.count("`")%2: b,a=_close_span(b,a,"`")
    if b.count("**")%2: b,a=_close_span(b,a,"**")
    if b.replace("**","").count("*")%2: b,a=_close_span(b,a,"*")
    return b,a
