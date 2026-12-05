# Maintainers: updating the starter, the solution and the checkpoints

The repository keeps the starter and the reference solution on two branches:

| Ref | Holds |
|---|---|
| `main` | The starter for every workshop (plumbing, `TODO(Mx)` stubs, tests as the spec) and all guides |
| `solution` | `main` plus one commit per module with the reference code, in module order |
| `w1-m1` … `w1-m7` | Tags on `solution`, one after each Workshop 1 module (students catch up from these) |

`solution` is always `main` + module commits, so every change goes on `main` first.

## Change a guide, the data or provided code

```bash
git switch main
# edit, then:
git commit -am "w1: <what changed>"
git switch solution
git rebase main                 # replays the module commits on top of the new main
```

Then move the tags to the rebased commits. Each module commit's message starts with `w1-mN:`, which
`tools/retag.py` uses to find it:

```bash
uv run --no-project python tools/retag.py w1          # moves w1-m1 … w1-m7 to the matching commits
uv run --no-project python tools/retag.py w1 --check  # verifies tests at every tag (see below)
git push origin main solution --force-with-lease
git push origin --tags --force
```

## Change the reference code for one module

```bash
git switch solution
git rebase -i main              # mark the module's commit as "edit", change the code, then:
git commit --amend --no-edit && git rebase --continue
```

If the change touches a file that later modules also change (for example `tools.py` in M2, M4 and
M6), fix any conflicts so each later commit keeps its own additions. Then retag as above.

## What `--check` verifies

For each tag `w1-mN`, the tests of modules 1…N pass and the tests of later modules fail; on `main`,
only the `provided` tests pass. It runs the unit tests only, so it needs no API key.

## Publishing

- Keep `.env` out of every commit (it's in `.gitignore`); credentials live only in local `.env` files
  and in repository secrets.
- When students copy the repository with "Use this template", they must tick **Include all branches**.
  Forks and clones get everything.
