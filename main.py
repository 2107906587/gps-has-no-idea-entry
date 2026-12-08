#!/usr/bin/env python3
"""
GPS Has No Idea Where You Are — make.fun bounty entry.

This is a deliberately tiny program. It does exactly one job:
take the single competition sentence stored below, write it to
/output/entry.txt in UTF-8, and print the same sentence to the
terminal so a human can see what was submitted.

Why this program is written this way
-------------------------------------
The bounty asks for exactly one sentence, between 1 and 200
characters. The safest way to meet that rule is to keep the
sentence in exactly one place — the ENTRY constant below — and
let every other part of the program read from that one source.
There is no second copy of the sentence hiding in a print
statement or in a file path, so the text on screen and the text
in the output file can never drift apart by accident.

The program also does not read the network and does not read
any file outside this repository. It only creates one directory
(/output, if it does not already exist) and writes one file
inside it. That keeps the behaviour easy to check by eye: run
it, look at the terminal, then look at /output/entry.txt, and
the two should match character for character.

The joke itself, in brief
-------------------------
The sentence is written in the voice of a GPS device: calm,
helpful, and specific about distances and turns, exactly the
way a real navigation voice sounds. The humour does not come
from a generic technology joke, and it deliberately avoids the
overused "recalculating" gag. Instead, the joke comes from the
clash inside one sentence: the GPS gives a confident, precise
instruction ("In 400 feet, turn left at the barn") and then,
in the same breath, admits it has never seen the place it is
so sure about. A barn is also a wonderfully lost-driver
landmark — it is not a street name or a signpost, it is just
a building in the middle of nowhere — so the instruction
sounds both exact and completely unhelpful at the same time.
The machine is not panicking and it is not apologising; it
is proud of its certainty, which is exactly the wrong thing
to be proud of when you are lost. That misplaced confidence
is the whole joke, and the README explains it in more detail.
"""

import os
import tempfile


# ---------------------------------------------------------------------------
# The entry sentence
# ---------------------------------------------------------------------------
# This is the one and only sentence submitted to the bounty. It is
# stored here as a plain string constant so it can be written to a
# file and printed to the terminal from the same source of truth.
#
# Sentence, word by word:
#   "In 400 feet," — a normal GPS distance cue. It sets the calm,
#       professional navigation tone before anything funny happens.
#   "turn left at the barn" — a normal GPS turn instruction, except
#       the landmark is a barn, which tells the driver at once that
#       they are not on a normal road any more.
#   "I have never been more certain about a place I have never
#       seen." — the punchline. "Never been more certain" is peak
#       confidence; "a place I have never seen" removes every
#       reason for that confidence. The GPS is certain precisely
#       about the thing it knows nothing about.
#
# Length check: the sentence is well under the 200-character limit
# (roughly one hundred characters), it is a single sentence, and it
# is not blank. The verification step after running this script
# counts the characters in /output/entry.txt to confirm that.
ENTRY = "In 400 feet, turn left at the barn — I have never been more certain about a place I have never seen."


# ---------------------------------------------------------------------------
# Where the sentence goes
# ---------------------------------------------------------------------------
# The output location is fixed by the bounty workflow: a file called
# entry.txt inside a directory called /output. Keeping the path in a
# named constant makes it obvious where the result lands, and it
# means the main() function below reads like a short list of steps
# instead of hiding a magic string in the middle of its logic.
OUTPUT_DIR = "/output"
OUTPUT_PATH = "/output/entry.txt"


def ensure_output_dir():
    """Create the output directory if it is missing.

    exist_ok=True means "do not complain if it is already there",
    so this is safe to call on every run, including on a fresh
    machine where /output has never been created.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def write_entry_atomically(path, text):
    """Write text to path atomically, so the file is never half-written.

    The sentence is written to a temporary file in the same
    directory first (flush + fsync push the bytes to disk), and
    then os.replace() swaps it into place in one step. A reader
    that opens entry.txt at any moment therefore sees either the
    old complete file or the new complete file, never a truncated
    sentence cut off mid-write. If anything fails along the way,
    the temporary file is removed and the original error is raised,
    so the old file is left untouched.

    One detail matters for grading: tempfile.mkstemp() creates its
    file with mode 0600 (readable only by the user running the
    program), but the grader reads /output as a different user, so
    the temporary file is chmodded to 0644 before the rename. A
    file left at 0600 would be reported as not readable.
    """
    directory = os.path.dirname(path)
    fd, temp_path = tempfile.mkstemp(prefix=".entry-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            temp_file.write(text)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, path)
    except BaseException:
        try:
            os.unlink(temp_path)
        except OSError:
            pass
        raise


def main():
    """Write ENTRY to /output/entry.txt and print it to the terminal.

    The steps, in order:
    1. Make sure the /output directory exists (ensure_output_dir).
    2. Write the sentence atomically with write_entry_atomically.
       UTF-8 matters here because the sentence contains an em dash
       (—), which is not an ASCII character; writing in UTF-8 keeps
       it intact.
    3. Print the same sentence to the terminal. This is the human
       check: what you see on screen should be exactly what the
       file contains, because both come from the same ENTRY value.
    """
    ensure_output_dir()
    write_entry_atomically(OUTPUT_PATH, ENTRY)
    print(ENTRY)


# ---------------------------------------------------------------------------
# Run the program when this file is executed directly
# ---------------------------------------------------------------------------
# The guard below is the standard Python idiom for a small script:
# when someone runs "python main.py" (or "python3 main.py"), the
# __name__ variable equals "__main__" and main() is called. If this
# file were ever imported by another program instead, main() would
# not run automatically, which keeps the import side-effect free.
if __name__ == "__main__":
    main()
