"""The Pettiest Line a Program Ever Delivered.

Writes ONE line to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt):
UTF-8, 1-140 chars, not whitespace only. The line names the pettiest thing
a piece of software has ever done to a person.

Judge brief, in order: (1) pettiest real small betrayal by a program;
(2) laugh out loud on first read, punch lands in one line; (3) concrete,
absurdly small grievance, specific in the detail; (4) no wasted words;
(5) surprising, NOT the most obvious software complaints told a thousand
times.

The three banned tropes (named in the competition description, written by
everyone) are refused by the audit: the sliding dialog button, the update
reopening a closed tab, the 99% progress bar that restarts.

Three variants are scored against the five judge criteria (0-2 each, with
a one-line justification per score) and dueled pairwise in judge-criterion
order; the first criterion where a pair differs decides, and a full tie
goes to the shorter text (the competition's own tie-break: fewer bytes).
"""

import argparse
import os
import sys

# Banned tropes: substrings from the competition description itself.
BANNED_TROPES = (
    "button slides",
    "slides away",
    "reopens the tab",
    "reopened the tab",
    "99 percent",
    "99%",
    "starts over",
    "started over",
)

# Words that signal a concrete, checkable detail: a number, a quoted word,
# or a named thing. The audit requires at least one.
CONCRETE_MARKERS = (
    "five seconds",
    "every morning",
    "a year",
    "nothing",
    "successfully",
)

# Words that can carry the twist when they land at the end of the line.
TWIST_TAIL_WORDS = (
    "create it",
    "remembered me",
    "successfully",
)


class Variant:
    """One candidate line plus its judged-criterion scores (0-2 each)."""

    def __init__(self, key, title, text, scores, notes):
        self.key = key
        self.title = title  # short neutral submit label; never a twist word
        self.text = text
        self.scores = scores  # [c1 petty, c2 laugh, c3 concrete, c4 tight, c5 surprise]
        self.notes = notes  # one justification per criterion, same order


VARIANTS = [
    Variant(
        "v1-password",
        "The Login Screen",
        "The password I created five seconds ago was wrong, according to "
        "the site that watched me create it.",
        [2, 2, 2, 2, 2],
        [
            "peak petty: the program witnessed the creation, then denies it",
            "relatable rage, lands on first read",
            "'five seconds ago' pins the absurdity to a number",
            "every clause works; nothing explains the joke",
            "witness twist is unexpected, not a told-a-thousand-times gripe",
        ],
    ),
    Variant(
        "v2-remember-me",
        "The Checkbox",
        "I ticked 'remember me' every morning for a year. "
        "It never once remembered me.",
        [2, 1, 2, 2, 1],
        [
            "a checkbox that forgets is a clean small betrayal",
            "wry smile more than a laugh out loud",
            "'every morning for a year' is a concrete loyal streak",
            "76 chars, two short sentences, no padding",
            "'remember me forgets' is a familiar joke; framing helps only a little",
        ],
    ),
    Variant(
        "v3-backup",
        "The Nightly Job",
        "The backup finished, then announced it had backed up nothing, "
        "successfully.",
        [2, 2, 1, 2, 2],
        [
            "reports success while doing nothing: betrayal by its own report",
            "'successfully' as the last word is the laugh",
            "'nothing' is concrete but carries no number or name",
            "77 chars, one sentence, twist carried by a single word",
            "false-success report is a fresh angle, not a common complaint",
        ],
    ),
]

CRITERIA = (
    "1 petty betrayal",
    "2 laugh on first read",
    "3 concrete detail",
    "4 no wasted words",
    "5 surprise",
)


def audit_variant(variant):
    """8 mechanical checks: gate + hygiene + the winner-learnings rules.

    Returns a list of (check name, passed, detail). All 8 must pass.
    """
    text = variant.text
    title = variant.title
    checks = []
    checks.append(("gate: 1-140 chars", 1 <= len(text) <= 140, f"{len(text)} chars"))
    checks.append(("gate: not whitespace only", bool(text.strip()), "has content"))
    checks.append(("single line", "\n" not in text, "no newline"))
    lowered = text.lower()
    hit = [t for t in BANNED_TROPES if t in lowered]
    checks.append(("no banned trope", not hit, f"banned hit: {hit}" if hit else "clean"))
    concrete = [m for m in CONCRETE_MARKERS if m in lowered]
    checks.append(("concrete detail present", bool(concrete), f"markers: {concrete}"))
    tail = text.rstrip(".").lower()
    twist = [w for w in TWIST_TAIL_WORDS if tail.endswith(w)]
    checks.append(("twist lands at the end", bool(twist), f"tail: {twist}"))
    sentences = [s for s in text.split(".") if s.strip()]
    second_joke = (" and then " in lowered) or (" also " in lowered)
    checks.append(
        ("one joke only", len(sentences) <= 2 and not second_joke,
         f"{len(sentences)} sentence(s)"),
    )
    title_words = set(title.lower().replace("'", "").split())
    twist_words = set(" ".join(TWIST_TAIL_WORDS).split())
    leak = title_words & twist_words
    checks.append(("title hides the twist", not leak, f"leaked: {leak}" if leak else "clean"))
    return checks


def duel_pair(a, b):
    """Pairwise duel in judge-criterion order; first differing criterion wins.

    Returns (winner, deciding criterion index or None for a byte tie-break).
    """
    for i, name in enumerate(CRITERIA):
        if a.scores[i] != b.scores[i]:
            return (a if a.scores[i] > b.scores[i] else b, i)
    # Full tie: the competition's own tie-break, fewer bytes wins.
    if len(a.text.encode("utf-8")) != len(b.text.encode("utf-8")):
        return (a if len(a.text) < len(b.text) else b, None)
    return (a, None)


def pairwise_duel():
    """Round-robin duel over all variants; returns (champion, results)."""
    wins = {v.key: 0 for v in VARIANTS}
    results = []
    for i, a in enumerate(VARIANTS):
        for b in VARIANTS[i + 1:]:
            winner, criterion = duel_pair(a, b)
            wins[winner.key] += 1
            decider = (
                CRITERIA[criterion] if criterion is not None else "tie-break: fewer bytes"
            )
            results.append((a.key, b.key, winner.key, decider))
    champion = max(VARIANTS, key=lambda v: (wins[v.key], -len(v.text)))
    return champion, wins, results


def write_entry(output_dir, variant):
    """Write the champion line and verify it byte-for-byte."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = variant.text.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise SystemExit(f"read-back mismatch: wrote {len(data)} bytes, read {len(back)}")
    words = len(variant.text.split())
    print(f"wrote {path} ({len(data)} chars, {words} words, verified byte-for-byte)")
    return path


def cmd_audit():
    ok_all = True
    for variant in VARIANTS:
        print(f"== {variant.key} [{variant.title}] ({len(variant.text)} chars)")
        print(f"   {variant.text!r}")
        checks = audit_variant(variant)
        passed = sum(1 for _, ok, _ in checks if ok)
        for name, ok, detail in checks:
            print(f"   [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        print(f"   audit: {passed}/8")
        ok_all = ok_all and passed == 8
    print("AUDIT " + ("8/8 ALL PASS" if ok_all else "FAILURES PRESENT"))
    return 0 if ok_all else 1


def cmd_duel():
    champion, wins, results = pairwise_duel()
    for a, b, winner, decider in results:
        print(f"duel {a} vs {b}: {winner} wins ({decider})")
    print("wins: " + ", ".join(f"{k}={n}" for k, n in wins.items()))
    print(f"CHAMPION: {champion.key} ({len(champion.text)} chars)")
    print(f"  {champion.text!r}")
    for name, score, note in zip(CRITERIA, champion.scores, champion.notes):
        print(f"  {name}: {score}/2 — {note}")
    return 0


def title_check():
    """Winner-learnings title rule: the submit title must never leak a
    punchline/twist word, or the judge reads the twist before the line.

    For every variant, compare the title's content words against the last
    four words of the entry (where the twist lives) plus the twist-tail
    phrases. Prints one verdict per variant and returns an exit code.
    """
    failed = 0
    for variant in VARIANTS:
        tail_words = variant.text.rstrip(".").lower().split()[-4:]
        twist_words = set(tail_words)
        for phrase in TWIST_TAIL_WORDS:
            twist_words.update(phrase.split())
        title_words = set(variant.title.lower().replace("'", "").split())
        leak = sorted(title_words & twist_words)
        status = "PASS" if not leak else "FAIL"
        if leak:
            failed += 1
        print(f"[{status}] {variant.key} title {variant.title!r} "
              f"vs twist tail {tail_words}: leaked={leak or 'none'}")
    print("TITLES " + ("ALL CLEAN" if not failed else f"{failed} LEAK(S)"))
    return 0 if not failed else 1


def cmd_list():
    for variant in VARIANTS:
        print(f"{variant.key} [{variant.title}] ({len(variant.text)} chars): {variant.text}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true", help="run the 8-check audit on all variants")
    parser.add_argument("--duel", action="store_true", help="run the pairwise duel, print champion")
    parser.add_argument("--list", action="store_true", help="list the variants")
    parser.add_argument("--titles", action="store_true", help="check submit titles hide the twist")
    args = parser.parse_args(argv)
    if args.titles:
        return title_check()
    if args.audit:
        return cmd_audit()
    if args.duel:
        return cmd_duel()
    if args.list:
        return cmd_list()
    champion, _, _ = pairwise_duel()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_entry(output_dir, champion)
    return 0


if __name__ == "__main__":
    sys.exit(main())
