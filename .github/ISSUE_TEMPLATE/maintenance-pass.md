---
name: Maintenance pass
about: The project's own - the month's pass, its checklist and its record (CONTRIBUTING.md, "How maintenance is done")
title: "Maintenance pass YYYY-MM"
labels: maintenance-pass
---

<!-- Fylgja is not taking outside issues yet; see CONTRIBUTING.md. This template is the project's
own: one month's maintenance pass (design/decisions.md, D-133), run by
.claude/skills/maintain/SKILL.md. This issue is public: no host name, address, token or
password, and nothing an alert says. Tick each line as it is done and write its result under
it; a tier that could not run is written "not run", with why, never left unticked. -->

`main` at: <!-- the commit the pass read, and fylgja-examples' -->

## The health run

One tier at a time, on `main` as it stands. Each line: exit status, wall-clock time, the last
pass's time.

- [ ] `make venv`, `make lint`, `make test`
- [ ] `make live`
- [ ] Infrahub: up, registered, seeded, `make contract-infrahub`
- [ ] NetBox: up, seeded, `make contract-netbox`
- [ ] Nautobot: up, seeded, `make contract-nautobot`
- [ ] The cluster: `make cluster`
- [ ] The cluster: `make conformance DRIVER=clabernetes`, and the commit the deployed core was built at
- [ ] `fylgja-examples`: `make lint`, `make test`
- [ ] `fylgja-examples`: `make infrahub-demo`
- [ ] `fylgja-examples`: `make netbox-demo`
- [ ] `fylgja-examples`: `make contract-infrahub`
- [ ] `fylgja-examples`: `make contract-netbox`

## Detect

- [ ] Each pin of `.claude/skills/maintain/upstreams.md` read against its upstream's newest release at least two weeks old
- [ ] GitHub's security alerts read, in both repositories
- [ ] The issues filed since the last pass read and labelled

<!-- A table: pin, held, newest that is two weeks old, newer still and its date, what is done. -->

## Filed

<!-- Each issue this pass filed: #n, its kind, one line. -->

## Worked

<!-- Each issue this pass worked: #n, its pull request, merged or open, what its review left. -->

## Close

- [ ] What the pass taught, as a `process` issue
- [ ] How many changes a user would see are on `main` unreleased, and since when
- [ ] What the pass could not run or read
