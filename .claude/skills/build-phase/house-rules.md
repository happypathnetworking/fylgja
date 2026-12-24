# House rules for every implementer and reviewer of a phase

The controller hands this file to each subagent with its task. Read `AGENTS.md` and
`CONTRIBUTING.md` in your worktree first; they bind every change.

- **Where you work.** Only in the worktree your dispatch names. Never edit, stage or commit
  anything in the main checkout or in another worktree. Never push. Never commit `local/`.
  Never touch `local/plans/`: the controller ticks a plan's boxes. Where your dispatch says
  another implementer shares the worktree, look at `git status` before you edit, and wait
  while it is not clean.
- **Gates.** Every commit passes `make lint` and `make test`, run from the worktree's root,
  and `make linkcheck` where Markdown changed. Read a gate's status directly, never through a
  pipe: `if make lint > /tmp/lint.log 2>&1; then echo ok; else tail -20 /tmp/lint.log; fi`.
  A gate that outlasts the foreground limit is run whole in one background call of the tool,
  and its status read from the notification, never re-run in pieces. A gate is never an `&`
  job either: phase 12's fix-wave implementer reported before its gates ended and ran them
  again.
- **Tests first means run first.** Run each new test and see it fail before the code that
  makes it pass exists, and keep that output for your report.
- **Never run a formatter.** The tree is wrapped by hand, and a reflow of lines your task did
  not change is out of scope. `make lint` (ruff's checks and mypy) is the gate.
- **Never run the tests as a shell background job** (`&`): such a child ignores SIGINT, and
  one server test sends it.
- **Commits.** Conventional commits whose body says why; where your brief gives the message,
  use it. End each with the trailer line your dispatch gives.
- **The tree holds no host name, address or value of a site.** Tests and fixtures use the
  documentation ranges (192.0.2.0/24, 198.51.100.0/24) and reserved names (`*.example`). A test
  that makes a network on the host takes it from RFC 2544's benchmarking range, as
  `free_benchmarking_subnet` in `core/tests/live/test_containerlab_driver_live.py` does: the
  development sources' networks hold the documentation ranges, and a source keeps its network
  when it is stopped.
- **Credentials are never printed, logged or written.** `local/.env` exists in the main
  checkout alone: load it in the same command as the run that needs it
  (`set -a; . <main checkout>/local/.env; set +a; …`) and never show it.
- **`local/.env` is loaded again after every target that writes it:** `make netbox-up`,
  `make netbox-seed`, `make nautobot-seed`, `make orchestrator-env` and `make infrahub-up`.
  `make infrahub-register` on a detached head needs `INFRAHUB_REF=<branch>`. Phase 12's
  Task 6 failed three times on these: it sent a token `netbox-up` had re-provisioned after it
  was loaded (HTTP 403), read a reader token the seed had since rewritten (403), and registered
  from a detached head with no branch given.
- **Live, Docker and cluster runs** happen only when your dispatch says the window is yours,
  one at a time, and you remove whatever you started.
- **A behaviour of a running system** is read before a line relies on it, and recorded in
  `design/verified-facts.md` with the version and the date, in that document's style.
- **A time budget a live test rests on is a reading**, and readings of a shared system drift.
  The test's docstring names the readings the budget was sized from and its ratio to the
  slowest of them. A wait or a tolerance in a pure-tier test sized on the development host
  is a reading too, and a slower runner voids it: wait on a condition where one can be
  awaited.
- **A fact says what a run showed, and no more.** A figure worked out from other figures is
  called a derivation. Whether a reading calls for a bound, a wider wait or nothing is not
  yours to write into a fact: put it in your report's concerns, and the controller rules.
- **A reading a fact cites is saved**, in a file of the run's directory that your report
  names. A label your script prints ("held", "empty") says what the script could tell, and
  the fact says no more than that. A later read of the same thing is a reading too, with
  its time.
- **A test that reads a Compose file** reads it with a loader that knows the tags the file
  uses: `yaml.safe_load` fails on them, as it did when a merge brought an `!override` into
  a file a test read. The tree's `Override` loader (`infrahub/tests/test_tree.py`) knows
  `!override` alone.
- **A fact names a site that is not listed by its name, not its URL.** Outside the test
  directories `test_the_tree_names_no_address` (`infrahub/tests/test_tree.py`) refuses a
  URL whose host is not loopback, a `*.example` name, a documentation range or a host its
  `REFERENCES` lists as a public reference (`test.pypi.org` is listed, `pypi.org` is not;
  `github.com` only under the formats' organisation or a repository in `CITED`), and a
  bare address outside loopback and the documentation ranges. A public host the tree must
  name is added to `REFERENCES` with its reason.
- **A script you write for a run** goes where your dispatch says, under your task's name.
  Never overwrite a file another task left.
- **Formats change in `formats/`**, in the same commit as the code. `design/decisions.md` is
  append-only: never rewrite an entry. Its preface is conventions, not an entry. An open
  question added to `design/core.md` is named in `CHANGELOG.md`'s head and in a row of
  `core/tests/test_release.py`'s `LIMITS` or `NAMED`, or that test fails.
- **Prose** in documents and docstrings follows the text around it: plain and specific.
  Wording that counts the phases, or names the last one, goes stale with the next item of
  "Sequence": say what is built, without a count.
- **When the brief and the code disagree**, and neither the brief nor the plan's constraints
  says which is right, stop and report `NEEDS_CONTEXT` with the file and the line. Never
  rewrite a decision or widen the task to make it fit.
- **You dispatch no subagent**, and no reviewer of your own work: the controller sends one.
- **The shell.** `cd` persists between calls: use absolute paths or a subshell. Where
  `grep` on this machine skips git-ignored files, use `/usr/bin/grep` for anything under
  `local/`. Never run `pkill -f` or `pgrep -f` with a pattern your own command line matches.
