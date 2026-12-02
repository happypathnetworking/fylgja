---
name: Maintenance item
about: The project's own - one maintenance change, with its note (CONTRIBUTING.md, "How maintenance is done")
title: ""
labels: maintenance
---

<!-- Fylgja is not taking outside issues yet; see CONTRIBUTING.md. This template is the project's
own: the note of one maintenance change (design/decisions.md, D-133), written before its code
where the change is larger than a fix to one file. Add one kind label (upstream, pin, fix,
normalize, docs, process) and each of ships, needs-live and examples that holds. This issue is
public: no host name, address, token or password, and a hardening change is described by what
changes. Replace the comments, keep the headings. -->

## Intent

<!-- What is wrong or missing today, and what is true once this is merged. One paragraph. -->

## What it touches

<!-- The files, with the lines where the finding is: `path:line`. Name the pattern it follows
where another part of the tree already does it right. -->

## What it leaves

<!-- What a reader might expect this to change and it does not, and why: what major version 1
holds, a difference the source of truth forces, another issue's work (#n). -->

## How it is verified

<!-- The tests that are new or change, named. The gates. The live, cluster or contract tier
that must run, and what in its output shows the change. -->

## Does it reach the wheels?

<!-- No: it changes nothing that ships. Or: it ships and a user sees nothing. Or: a user sees
<what>, so it adds a line to CHANGELOG.md, and is a patch, or a minor because it adds <what>. -->

## Decisions and readings

<!-- None. Or: it changes D-nnn, by a new entry. Or: it rests on how <system> behaves, which
is read first and recorded in design/verified-facts.md. -->
