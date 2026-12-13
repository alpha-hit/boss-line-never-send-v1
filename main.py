#!/usr/bin/env python3
"""One Line to Your Boss You'd Never Send - make.fun entry program.

Brief: ONE line, at most 200 characters, the line you would say to your
boss if there were no consequences. Name the exact moment; a specific
moment beats a generic work joke. Judged head-to-head on humour,
specificity and relatability. Gate: /output/entry.txt is UTF-8 text of
1 to 200 characters, not only white space.

WIN METHOD - three ORIGINAL candidates drafted in-session:

A (CHOSEN): Per my last email: at Tuesday's 9:04 "quick sync" you
   renamed my Q3 plan "Phase 2" and read slide 14 aloud as yours - that's
   not leadership, that's karaoke with my lyrics.
   Why it wins: polite corporate opener ("Per my last email") cracking
   open, three concrete anchors (Tuesday 9:04, Q3 plan renamed "Phase 2",
   slide 14 read aloud), and a fresh closing metaphor - stolen credit as
   karaoke - that a judge has not seen a hundred times. Tight at 171
   characters, one sentence, twist last.

B (rejected): Thanks for Friday's 6:47 p.m. 'one tiny tweak' - I changed
   the font, every number, and the conclusion, so the only original part
   of my report is my name in the footer.
   Rejected: strong and relatable, but the "tiny tweak that rewrites
   everything" beat is a well-worn workplace arc and the footer twist
   explains itself instead of surprising.

C (rejected): Love the recurring 7:30 a.m. 'optional' standup you marked
   mandatory in the invite, moved twice, then skipped - my alarm clock
   has a better attendance record than you.
   Rejected: the optional-but-mandatory meeting is the most-told office
   joke in the field; the alarm-clock closer is cute but generic, and
   there is no honest sting about the boss himself.

The program assembles candidate A from its five beats, gates it, prints
it, and writes it byte-exact to $MAKEFUN_OUTPUT_DIR/entry.txt (fallback
./entry.txt). Standard library only, fully deterministic.
"""

import hashlib
import os
import sys

# Pinned shape of the chosen line, so any accidental drift fails loudly
# instead of silently submitting a different entry.
PINNED_TOKENS = 32
PINNED_CHARS = 171
PINNED_BYTES = 173
PINNED_SHA256 = "281eb7f4c7fa65a88b08a6705cbd1e13594294e074445760eab3418495142238"

# The five beats of the chosen line, in order. Beat 1 is the polite
# corporate surface; beat 5 is the honest twist and must come last.
BEATS = (
    "Per my last email: ",
    "at Tuesday's 9:04 \"quick sync\" ",
    "you renamed my Q3 plan \"Phase 2\" ",
    "and read slide 14 aloud as yours \u2014 ",
    "that's not leadership, that's karaoke with my lyrics.",
)

# Material from the rejected candidates and generic tropes must never
# leak into the submitted line.
BANNED = (
    "tiny tweak",
    "footer",
    "standup",
    "alarm clock",
    "attendance record",
    "I quit",
    "family",
    "final_v7",
    "nephew",
    "my boss is annoying",
)

# Concrete anchors the brief demands: a named day/time, a named artefact,
# and a numbered slide. Each must appear exactly once.
ANCHORS = ("Tuesday's 9:04", "Q3 plan", "\"Phase 2\"", "slide 14")


def build_entry() -> str:
    """Assemble the entry line from its beats, in pinned order."""
    return "".join(BEATS)


def check(entry: str) -> None:
    """Gate the entry against the brief; raise ValueError on any breach."""
    if not entry.strip():
        raise ValueError("entry is only white space")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be exactly one line")
    if not 1 <= len(entry) <= 200:
        raise ValueError(f"entry is {len(entry)} characters, gate is 1-200")
    if entry.count(".") != 1 or not entry.endswith("."):
        raise ValueError("entry must be one sentence ending in a full stop")
    if entry.count("\u2014") != 1:
        raise ValueError("entry must carry exactly one em-dash turn")
    position = -1
    for beat in BEATS:
        found = entry.find(beat, position + 1)
        if found < 0:
            raise ValueError(f"beat missing or out of order: {beat!r}")
        position = found
    if not entry.endswith(BEATS[-1]):
        raise ValueError("the karaoke twist must close the line")
    for anchor in ANCHORS:
        if entry.count(anchor) != 1:
            raise ValueError(f"anchor must appear exactly once: {anchor!r}")
    lowered = entry.lower()
    for phrase in BANNED:
        if phrase.lower() in lowered:
            raise ValueError(f"banned or rejected material present: {phrase!r}")
    payload = entry.encode("utf-8")  # gate requires UTF-8 text
    if len(entry.split()) != PINNED_TOKENS:
        raise ValueError("token count drifted from the pinned line")
    if len(entry) != PINNED_CHARS or len(payload) != PINNED_BYTES:
        raise ValueError("character/byte count drifted from the pinned line")
    if hashlib.sha256(payload).hexdigest() != PINNED_SHA256:
        raise ValueError("entry drifted from the pinned SHA-256")


def main() -> int:
    entry = build_entry()
    check(entry)
    payload = entry.encode("utf-8")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "wb") as handle:
        handle.write(payload)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        read_back = handle.read()
    if read_back != payload:
        raise ValueError("entry.txt read-back is not byte-exact")
    sys.stdout.write(entry + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
