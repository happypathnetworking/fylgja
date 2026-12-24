---
name: maintain
description: Use when starting or continuing a maintenance pass of fylgja-core (the monthly pass), or when working a maintenance issue between phases - an upstream's new release, a pin, a fix, things that should match brought to one form, a stale sentence. Gives the pass's order, the health run, how an issue becomes a pull request, and what the session may and may not do, so that no earlier pass's records need reading first.
---

# Keeping fylgja-core between phases

Maintenance is the project's third lane (D-133), beside a change (D-033) and a phase (D-080).
`CONTRIBUTING.md`, "How maintenance is done", states the same for people; where the two
disagree, that section is right and this file is corrected.

## Before anything

- Read what `AGENTS.md` lists under "Read first". They bind every change.
- **Is it a phase?** It is when it adds a capability, a reader or a driver; when it adds a
  format, a route, a command or a setting; or when its parts must land together. Then stop
  and say so: a phase is built by `.claude/skills/build-phase/SKILL.md`. Changing what
  `docs/compatibility.md` holds waits for a major version, and is never maintenance. What is
  left is maintenance, and that includes an addition the page lets a minor release make to
  what is there: a rule id, a finding, an exported name, a member of an answer. Such an
  addition makes the next release a minor.
- **Never write on `main`.** Every change has a branch `maint/<issue>-<what>`.
- **What starting a pass asks for**, in this repository and in `fylgja-examples`:
  - on GitHub: the session pushes branches named `maint/*`, opens pull requests from them,
    files and comments on issues, closes the pass's own issue, and reads through `gh`. It
    never merges, never pushes `main` or a tag, never deletes a remote branch, never closes
    another issue by hand, and never changes a repository's settings;
  - on the development host: the health run's make targets, which start and stop the
    development sources and twins on the local driver, and remove what they started;
  - on the cluster: the two tiers that read it. Deploying an image to it is asked about at
    the opening, once.

  Anything else that leaves the checkout is asked about first.
- **The repositories are public, and so is every issue and pull request.** None holds a host
  name, an address, a token, a password or a line of `local/`. A hardening change is described
  by what changes, never by how the present code could be used. A vulnerability in the
  project's own code is told to the maintainer in the session and goes the way `SECURITY.md`
  says, never into an issue.
- **Site values are never in the tree.** They live in `local/`, in the main checkout only.

## A pass

One pass a month, in a session the maintainer starts on the development host. Its working
directory is `local/maintenance/YYYY-MM/` in the main checkout, git-ignored. Every command of
the health run saves its output there as `<nn>-<target>.log`, numbered in the order run, with
its exit status and its seconds as the last two lines:

```sh
( start=$(date +%s); if <command> > "$log" 2>&1; then status=0; else status=$?; fi
  echo "exit $status" >> "$log"; echo "seconds $(( $(date +%s) - start ))" >> "$log"; exit $status )
```

### 1. Open

1. In the main checkout: `git fetch`, then `main` checked out, clean, and the same commit as
   `origin/main`. `fylgja-examples`' checkout, beside this one (`../fylgja-examples`), the
   same. Where either is on another branch, holds a change or differs from its `origin`, say
   what holds it and stop: the pass reads `main` as GitHub holds it. A branch whose pull request
   is merged and whose tree is `main`'s holds nothing: go back to `main`.
2. Read the last pass's issue (`gh issue list --label maintenance-pass --state all --limit 1`):
   its tier times are what this pass's are compared with, and what it left is this pass's
   first reading. Where there is none, this is the first pass.
3. Read the pull requests the lane has open or merged since, in both repositories
   (`gh pr list --label maintenance --state all`). For each one merged, find its worktree
   (`git worktree list`), remove it (`git worktree remove`), and remove its local branch with
   `git branch -D`: `-d` refuses, since the maintainer's merge is a squash. Name each one
   still open to the maintainer. The squash leaves the branch at `origin` too: name each such
   branch, for the maintainer to delete.
4. Ask the maintainer, once, about the cluster: where `KUBECONFIG`, `FYLGJA_CLABERNETES_NAMESPACE`
   and `FYLGJA_POD_CIDR` are to be read from if `local/.env` does not hold them, and whether
   `main`'s image is to be built, pushed and deployed for this pass (`CONTRIBUTING.md`,
   "Running the core on a cluster", with the site's values from where they say). On no, the
   deployed core is read as it is.
5. Read whether `fylgja-examples` still has a demonstration's runner or its Prefect up from an
   earlier session: a demonstration refuses to start beside a runner it did not start. Name what
   is up, and end it (`make demo-down`, `make prefect-down`, in that checkout) on the maintainer's
   word.
6. File this pass's issue from `.github/ISSUE_TEMPLATE/maintenance-pass.md`, titled
   `Maintenance pass YYYY-MM`, labelled `maintenance-pass`.

The labels of "File" below are made in both repositories. One that is missing is named to the
maintainer and made on their word (`gh label create`).

### 2. The health run

On `main` as it stands, before anything is changed. One tier at a time: two live runs at once
have broken each other on this host. Each is one background call of the tool, gated on its
exit status and never read through a pipe; its notification is waited for. `local/.env` is
loaded in the same command as the run, and loaded again after each target that writes it
(`make infrahub-up`, `make netbox-up`, `make netbox-seed`, `make nautobot-seed`, and
`fylgja-examples`' `make orchestrator-env`).

In this order, each source stopped before the next is started:

1. `make venv`, `make lint`, `make test`: the baseline every later reading stands on. Where
   `make venv` refuses the host's uv, say so and stop.
2. `make live`.
3. Infrahub: `make infrahub-up`, `make infrahub-register`, `make infrahub-seed`,
   `make contract-infrahub`, `make infrahub-down`.
4. NetBox: `make netbox-up`, `make netbox-seed`, `make contract-netbox`, `make netbox-down`.
5. Nautobot: `make nautobot-up`, `make nautobot-seed`, `make contract-nautobot`,
   `make nautobot-down`.
6. The cluster, with the three variables of "Open" set: `make cluster`, then
   `make conformance DRIVER=clabernetes`. The second reads the core deployed on the cluster,
   not the checkout, and needs what `CONTRIBUTING.md`, "Test tiers", lists for it. Record the
   commit the deployed core was built at beside its result. A tier that cannot run, the
   cluster out of reach or a thing it needs not given, is recorded as not run, with why, and
   never as passed.
7. `fylgja-examples`, in its checkout, with this repository's sources stopped, since the two
   share the published ports. `local/` there is its own: its `local/.env` is loaded, never
   this repository's. In order: `make venv`, `make lint`, `make test`; `make infrahub-demo`,
   then `make demo-down`; `make netbox-demo`, then `make demo-down`; then its two contract
   tiers, `make contract-infrahub` and `make contract-netbox`, each with its source brought up
   and seeded and the rest as its `CONTRIBUTING.md`, "Test tiers", says, and the source stopped
   after.

A source's volumes are kept (`PURGE=1` is not given) unless a procedure the pass is following
calls for new ones.

What the run is read for:

- **A tier that fails** is an issue, `fix` or `upstream` by its cause. Read the failure before
  filing. Where the failing test's own docstring says its margin is a time, run that test
  once more, alone, and read it against the last pass's run before calling it a failure.
- **A tier's time.** Record each tier's seconds in the pass's issue. One that took half again
  as long as at the last pass, or more, is an issue with both figures: a budget a live test
  rests on is a reading, and readings of a shared system drift. The first pass has nothing to
  compare with and records its times alone.
- **Skips.** A tier whose summary lists a skipped test names it in the pass's issue, with the
  reason pytest gives.

### 3. Detect

- **Pins.** `upstreams.md`, beside this file, lists every pin: where it is written in the tree
  and where its upstream's releases are read. `CONTRIBUTING.md`, "Tooling", states most of
  their versions and the rule they are chosen by. For each, find the newest release that is
  **at least two weeks old today**; for a pin held by a commit or a digest, the date is the
  commit's or the image's. A pin behind it is an issue. A release newer than two weeks is
  noted in the pass's issue, with its date, for the next pass. A pin that was chosen younger
  than two weeks on the maintainer's word, as its row of "Tooling" then says, is not a finding.
- **A new major version of a source of truth, a new minor of Python, or a new major of a
  runtime** is an issue whose note says whether it is maintenance or a phase, and nothing
  else is done to it in this pass.
- **Security alerts**, in each repository:
  `gh api --paginate repos/happypathnetworking/<repository>/dependabot/alerts --jq '.[] | select(.state=="open")'`,
  where this repository is `fylgja`, not `fylgja-core`.
  A refusal (403, 404) is recorded in the pass's issue as "alerts not read", and never worked
  around. What an alert says is told to the maintainer in the session.
  - An alert on a dependency is worked as a pin: its issue is a `pin` issue that names the
    dependency and the version it moves to, and says nothing of the alert. Its pull request
    the same.
  - An alert on the project's own code is the maintainer's to route by `SECURITY.md`. Nothing
    is filed or pushed for it until they say what may be.
- **New issues**, in both repositories, opened since the last pass's issue was: each given its
  labels, or named to the maintainer where its kind is unclear.

An issue is read by `gh issue view <n> --json title,body,labels,comments`: without `--json` the
command fails here.

### 4. File

Each thing found is an issue in the repository it changes, with the label `maintenance`, one
kind, and each of the three marks that holds. Here it is made from
`.github/ISSUE_TEMPLATE/maintenance-item.md`; `fylgja-examples` has no template, and its
issue's body is the same note, by `note-template.md` beside this file.

| Label | Says |
|---|---|
| `upstream` | A new release of a source of truth, a runtime or a network operating system |
| `pin` | A tool's, a dependency's, an action's or an image's version |
| `fix` | Something that does not do what its documents say |
| `normalize` | Things that should match brought to one form, and the tests that keep them so |
| `docs` | A sentence that is no longer true, or a page's structure |
| `process` | The lane itself and its tools |
| `ships` | A user would see the change in a wheel |
| `needs-live` | A live, cluster or contract tier must run for it |
| `examples` | `fylgja-examples` changes with it: it has an issue there too, each linking the other |

Search before filing (`gh issue list --label maintenance --search "<words>"`): a finding
already filed gets a comment, not a second issue. One issue is one pull request's worth: a
finding that needs two is two issues, the second naming the first.

Search `design/decisions.md` for the subject before the note is written: a decision may already
make it a phase. "What it touches" is searched for in the whole tree, `design/architecture.md`
with it; only the records are left out, `design/decisions.md`, `design/verified-facts.md` and
`design/core.md`'s accounts of finished phases.

### 5. Work

In this order, until the maintainer ends the pass: a security alert; a broken health run;
`upstream`; `pin`; `fix`; `normalize`; `docs`. A `process` issue is worked when it blocks one
of the others, and otherwise last. Within a kind, the oldest first, but an issue that names
another as coming first waits for it. Say which issue is next before starting it. An issue
is worked as "A maintenance change" below.

### 6. Close

1. File a `process` issue for whatever the pass taught: what this file, `upstreams.md` or
   `CONTRIBUTING.md` got wrong or left to a guess. It is worked in this pass where time
   allows, and first in the next where not.
2. Comment on the pass's issue:
   - each tier with its exit status, its seconds and the last pass's;
   - each pin read, and each that moved or waits, with why;
   - the issues filed, and the pull requests opened, merged and still open;
   - how many changes a user would see are on `main` unreleased, and since when: where the
     changelog's head reads `unreleased`, its entries, and the date of the commit that moved
     `VERSION` (`git log -1 --format=%as -- VERSION`); otherwise none;
   - anything the pass could not run or read, and the `process` issue's number.
3. Close the pass's issue.

## A maintenance change

1. **The note.** Anything larger than a fix to one file has its note in the issue before any
   code, by `note-template.md`. Write it where it is missing and say so to the maintainer.
2. **The branch** `maint/<issue>-<what>`, cut from `main`, in a worktree beside the
   repository, `../fylgja-core-wt/maint-<issue>` (for `fylgja-examples`,
   `../fylgja-examples-wt/maint-<issue>`): the main checkout stays on `main` for the live
   tiers, which run its code. Run `make venv` there, then a baseline `make test`.
3. **A reading the note names is made first**, before any line rests on it: recorded in
   `design/verified-facts.md` with its version and date, in a commit of its own
   (`docs(facts): …`). A container, a twin or a file the reading started, beyond the
   development sources and their volumes, is removed. Its script and its output are saved under
   the pass's directory, a command typed by hand among them.
4. **Build it** test first: each new test is run and seen to fail before the code that makes
   it pass. Never run a formatter.
   - A decision that changes is a new entry in `design/decisions.md` at the next free number,
     with its index row and a status note on each entry it supersedes or adds to; then search
     `design/architecture.md` and `design/core.md` for every sentence it makes untrue.
   - A new term goes in `docs/glossary.md`, and a new rule in `docs/rules.md` or its reader's
     `rules.md`, in the same change.
   - A format gains a member only where the note says so and `docs/compatibility.md` lets a
     minor release add it; the change is made in `formats/`, in the same commit as the code.
5. **Gates**, each read by its own exit status: `make lint`, `make test`, `make linkcheck`,
   `make wheelcheck`. One that outlasts the foreground limit is run whole in one background
   call, and its status read from the notification. Stage a new file before the last
   `make test`: the tree's tests read tracked files. `make test`'s suites may be run at the same
   time, each its line of the recipe, with `MAKELEVEL=1` set: a test that starts `make` is run
   under one in CI, and there a `make` prints more.
6. **Where the issue is `needs-live`**, the tier it touches is run from the main checkout,
   which must be clean: checked out detached at the branch's commit for the run, and put back
   on `main` after, the pass's issue saying so. On a detached head `make infrahub-register`
   needs `INFRAHUB_REF=<branch>`.
7. **A source of truth's version** moves by its reader's own "Upgrading" section, step by
   step, and by nothing shorter. The version moves in this repository first:
   `fylgja-examples` installs the released readers, and on a version they do not list its
   demonstrations warn `<source>.version.unverified`. Its pull request says so, or waits for the
   release.
8. **Does it reach the wheels?** Where a user would see the change in a wheel, add its line
   to `CHANGELOG.md`. A change that reaches a wheel and changes nothing a user sees adds no
   line. Where the changelog's head is a released version, the same pull request first has a
   commit of its own, `chore(release): VERSION <version>, its changelog section unreleased`,
   as e7cdc0c was (`git show --stat e7cdc0c`). It moves:
   - `VERSION`, to the next patch version, or to the next minor where the change adds
     something a user can use;
   - each reader's floor on the core, `fylgja-core>=<version>,<2` in its `pyproject.toml`,
     then `uv lock`;
   - `CHANGELOG.md`'s head, `## <version> - unreleased`, with the known limits of the
     section below it restated;
   - whatever `make test` then names: `core/tests/test_release.py` and
     `core/tests/test_docs_installing.py` hold the version, the head, the limits and the
     floors.

   Never tag, and never run the release.
9. **One fresh reviewer** reads the diff: a subagent that works read-only in the change's
   worktree and commits nothing, handed `.claude/skills/build-phase/house-rules.md`, the
   issue's note and the diff, and nothing of this session. It is asked first whether the diff
   is what the note says, then whether it is well built, and whether anything in it a user
   would see is missing from the changelog. At most three rounds. What is still open goes
   into the pull request's description.
10. **Commit** with a conventional message whose body says why, and the attribution trailer
    the session is given. Push the branch and open the pull request
    (`gh pr create --label …`, the issue's labels) with the headings of
    `.github/PULL_REQUEST_TEMPLATE.md`. Its description says why, since the maintainer's merge
    is one commit made from it, and ends `Closes #<issue>`. Tell the maintainer its number and
    what its review left open. Never merge it.
11. **Where `fylgja-examples` changes with it**, the same there: its issue, its branch, its
    gates (`make lint`, `make test`, `make linkcheck`, `make wheelcheck`), its pull request
    under the same headings, each description naming the other.
12. **Changes that touch the same lines** are stacked, each branch cut from the one before, and
    may share one live run at the top of the stack. A pull request is opened for the lowest
    alone. Once it is merged, the next is rebased (`git rebase --onto origin/main <the merged
    branch's commit>`), its tree compared with the one that was tested, and only then pushed.

## When to stop and ask

The session decides what the procedure leaves to it, says what it decided, and goes on. It
stops for: an operation that cannot be undone, outside a development source's volumes; what a
security alert says; anything outside what starting a pass asks for; what only the maintainer
can read, such as a release behind a login; a note it cannot write without guessing what the
maintainer wants; and an issue that turns out to be a phase.
