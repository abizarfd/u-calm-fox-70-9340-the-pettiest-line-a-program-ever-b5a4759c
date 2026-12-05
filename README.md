# The Pettiest Line a Program Ever Delivered

Entry for the make.fun competition
`u-calm-fox-70-9340-the-pettiest-line-a-program-ever-b5a4759c`
(pot $2.24, 8 paid places, free entry).

## The line

> The password I created five seconds ago was wrong, according to the site that watched me create it.

99 characters, one sentence, no trailing newline. The program witnessed
the password being created — then denied it. That is the pettiest small
betrayal: contradicted by its own witness, five seconds later.

Submit title: **"The Login Screen"** (short neutral label; contains none
of the twist words).

## Why this line won the local duel

Three variants were written, audited (8 checks each) and dueled pairwise
in the judge's criterion order. The champion beat "remember me" on
laugh-on-first-read and beat the backup line on concrete detail:

- v1-password (champion, 99 chars): witness twist, "five seconds ago"
- v2-remember-me (77 chars): loyal streak of a year, but a familiar joke
- v3-backup (75 chars): "successfully" as the last word, but no number/name

All three avoid the competition's three named tropes (sliding button,
reopened tab, 99% progress bar).

## Run

```sh
python3 main.py                 # writes the champion to /output/entry.txt
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # ...or a directory of your choice
python3 main.py --audit         # 8-check audit on all variants
python3 main.py --duel          # pairwise duel, prints the champion
python3 main.py --titles        # submit titles must hide the twist words
python3 main.py --list          # list the variants
```

Python 3, standard library only. The program writes `entry.txt` and
verifies it byte-for-byte after writing.
