# laser-tools: notes for Claude

Test-pattern generators, per-material settings and helper tools for a Boss
LS1420 CO2 laser (14 x 20 in bed) run from RDWorks V8.
Mistakes here waste stock and time, not machines: nothing here is critical,
so make your own calls and ask only when it really matters (owner, 2026-12-21).

Conventions: betztek/dev-conventions `CONVENTIONS.md` @ `ff97ef7`. This file wins where they differ.

## Public repo

This repo is public. Nothing sensitive, copyrighted or proprietary: no
vendor manuals or vendor files, no serial numbers, names or addresses. Basic
box designs are fine. Ask the owner when unsure (owner, 2026-12-21).
Before committing any file the owner sends (RDWorks library, exports), read
all of it and strip or refuse what fails that rule.

## Designs

Use the stock, proven boxes.py generators for box designs. Change or add
geometry only when no generator option can do it, and ask the owner first
(owner, 2026-12-21). Tooling around the generators (capture, packing, 3D
viewer, checks) is fine.

## Session start

1. `git pull`. Read `docs/STATUS.md`.
2. Run `python -m pytest -q` and report the result.
3. List open PRs: `gh api 'repos/betztek/laser-tools/pulls?state=open' --jq '.[]|[.number,.title]|@tsv'`.
   Report each with its `ci-ok` state on the current head before other work.
   The owner lets Claude merge PRs as it sees fit (owner, 2026-12-21).
4. Repo hygiene: `gh api repos/betztek/laser-tools --jq
   '[.delete_branch_on_merge,.allow_squash_merge,.allow_rebase_merge]|@tsv'` should be
   `true false false`. List branches with commits not on `main` and no open PR;
   report stranded work and clutter in "Needs you". Don't touch other sessions' branches.
5. Propose the next step from STATUS.

## Commands

```
pip install -r requirements.txt       # the SessionStart hook does this
python -m pytest -q
python -m pyright                     # type check, basic mode; part of ci-ok
python -m lasertools.regen            # rewrite committed cut files after a generator change
python -m lasertools --help
python -m boxgen.regen                # rewrite cut-files/card-tray/ after a boxgen or viewer change
python -m boxgen.check <model.json>   # parts must not overlap in 3D
```

Checks pass before a PR is marked ready.

## Working rules

- The owner works from a phone. Claude runs every command and does all git work.
  Replies open with a numbered "Needs you" list when the owner must act.
- Before starting a task, state its "done when" and how it will be verified.
- Generators: red/green TDD. Expected geometry is worked by hand from the coupon
  definitions in `docs/kerf-and-fit-tests.md`, never pasted from the code's output.
- `tests/test_cut_files.py` byte-compares committed cut files with the generator.
  When it fails after an intended change, run `python -m lasertools.regen` and say
  in the PR what changed in the files and why.
- `tests/test_boxgen_files.py` does the same for `cut-files/card-tray/`
  (DXFs, model JSON, standalone `viewer.html`); fix with `python -m boxgen.regen`.
- Types: Pyright, basic mode (`pyproject.toml`), 0 errors. Fix the type before reaching for an
  ignore; an ignore names its rule. Strict only for a file where it is cheap, never repo-wide:
  boxes.py has no type information (owner, 2026-12-29).
- boxgen: a new box design needs a 3D placement for every wall in
  `boxgen/assemblies/`, and a test that `check.overlaps` is empty. The overlap
  check is what proves a placement right; a picture alone isn't enough.
- boxes.py is pinned to a commit in requirements.txt (no usable PyPI release).
  Its `burn` is kerf / 2 (boxes.py usermanual, "burn").
- DXF colours, repo-wide (owner, 2026-12-21): black (ACI 7) cut, red (ACI 1) engrave,
  blue (ACI 5) score, purple (ACI 6) operator notes that are never burned.
  RDWorks makes one layer per colour. Labels are filled outlines so a scan
  layer can engrave them. Writers: `lasertools/drawing.py`, `boxgen/build.py`.
- Notes (flute or grain direction, `lasertools/notes.py`) go below the parts and
  inside their left and right extents, never above or beside them: RDWorks counts
  them in the job bounds even with output off, and the origin is usually an
  upper corner (owner, 2026-12-22). A note takes about 0.5 in (12 mm) below the
  parts, so a full 20 x 14 in sheet must leave that free at the bottom.
- Internal units are mm (boxes.py and RDWorks use mm). Docs: imperial with metric
  in parentheses, never inside code blocks.
- RDWorks presets: edit `rdworks/presets.yaml`, never `Param.lib`; then `python -m lasertools presets-build`.
  Independent output stays off on all presets (owner, 2026-12-22).
- Test results go in `materials/<material>.yaml`: each run with the settings as entered in
  RDWorks. The settings to use live in the preset; the record only names it.
  Keep failed runs. Owner answers that matter later go in a file, marked `(owner, YYYY-MM-DD)`.
- Never guess machine or RDWorks behaviour. Cite the source or mark it assumed.
- Blocked network request: report the domain and ask the owner to allowlist it.

## Git

- Default branch `main`, protected: never push to it. One branch per session; PR into `main`.
- PR body, for a phone: one or two sentences on what and why, then "Needs you",
  then proof. The rest goes in `<details><summary>Claude's notes</summary>`.
- Claude may merge when the work is done, without asking (owner, 2026-12-21). Merge with a merge commit, through the PR
  (`gh api repos/betztek/laser-tools/pulls/<n>/merge -f merge_method=merge`),
  and only with `ci-ok` green on the PR's current head.
- Keep the `Claude-Session:` commit trailer.

## Status

`docs/STATUS.md` is the only task list. Any commit that finishes or advances an
item updates it in the same commit. Keep it under about 100 lines.

## Environment quirks

- `rectpack` fails to build with the cloud image's system Python 3.13. Use a 3.12 venv, as in CI:
  `uv venv -p /usr/bin/python3.12 /tmp/v && uv pip install -p /tmp/v/bin/python -r requirements.txt`.
  Put `/tmp/v/bin` first on `PATH`: Pyright looks up packages through the `python` it finds there.
- `gh pr …` and other GraphQL `gh` commands are refused in cloud sessions. Use `gh api` (REST).
- Python Playwright isn't installed; the Node one is (`require('playwright')`).
- cdn.jsdelivr.net is blocked, so the viewer's three.js can't load in a headless check.
  Install `three@0.187.0` from npm and serve it via Playwright `page.route`.
- The LaserUser/RDWorksLab forums and lasermeister.ee are not reachable from cloud sessions.
