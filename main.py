#!/usr/bin/env python3
"""Save the Burnt Rice: a three-step kitchen rescue.

The angle this entry takes is to stop the damage first. A scorched
pot keeps cooking from its own stored heat, so step one quenches the
base in shallow cold water before any rice is moved; stirring at
that point would fold char and smoke through the good grains. Step
two then lifts only the pale top layer into a clean bowl, treating
the bottom inch as a sacrificial buffer that stays behind with any
tan grains. Step three covers the saved rice with a clean damp
towel, which pulls the lingering smoke smell out while the grains
rest, and a gentle fluff keeps them separate instead of packed.

The program validates the entry against the competition gate
(exactly three numbered steps, at most 280 characters), writes it
atomically to /output/entry.txt, and reads it back to verify the
bytes on disk match the intended text.
"""

import os
import re
import tempfile

ENTRY = (
    "1. Off the heat: stand the pot in cold water, lid on, "
    "no stirring — quenching halts the scorch. "
    "2. Spoon the pale top into a clean bowl, leaving the bottom "
    "inch and tan grains behind. "
    "3. Cover with a clean damp towel five minutes to draw out "
    "smoke, then fluff and serve loose."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280


def validate(text: str) -> None:
    """Raise ValueError unless text passes the competition gate."""
    if not text.strip():
        raise ValueError("entry is blank")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over {MAX_CHARS}")
    steps = re.findall(r"(?:^|\s)([123])\.\s", text)
    if steps != ["1", "2", "3"]:
        raise ValueError(f"expected steps 1, 2, 3 in order, found {steps}")
    if "\n" in text:
        raise ValueError("entry must be a single line")


def write_atomically(path: str, text: str) -> None:
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp_path, path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def main() -> None:
    validate(ENTRY)
    write_atomically(OUTPUT_PATH, ENTRY)
    with open(OUTPUT_PATH, encoding="utf-8") as fh:
        written = fh.read()
    if written != ENTRY:
        raise RuntimeError("read-back does not match the entry text")
    print(f"ok: {len(ENTRY)} characters, 3 steps, verified at {OUTPUT_PATH}")
    print(ENTRY)


if __name__ == "__main__":
    main()
