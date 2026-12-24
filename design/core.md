# fylgja-core: a new Python core

This is the design of the new core: a Python rebuild of `fylgja-core` with a clean break in
formats, many named twins, and runtimes behind a driver seam. Phases 2–12 are planned from
it. The first release is built in this repository, as three distributions at one version, and
what its major version holds is stated on [one page](../docs/compatibility.md). A fourth
distribution, the Nautobot reader, is built and checked here at phase 11 and published in 1.1.0,
at phase 12's landing ([D-121](decisions.md#d-121)).

- **Done:** phase 0 (the decisions, the constitution, this repository); phase 1: the
  measurements on both runtimes (2026-10-30), and the multi-host stage on three k3s hosts
  (2026-11-02); phase 2: the formats, their model types and the loaders (2026-11-03); phase
  3: the compiler (2026-11-03); phase 4: one named twin on the local driver (2026-11-03);
  phase 5: step, verify and the burst on the local driver (2026-11-04); phase 6: the
  clabernetes driver, the core as a pod and the conformance suite (2026-11-08); phase 7:
  many twins at once, admitted by the runtime's room (2026-11-09); phase 8: the Infrahub
  reader, the example orchestrator and the cut-over (2026-11-12); phase 9: the NetBox reader
  and the example's NetBox change source (2026-11-13); phase 10: the first release, its
  candidate `1.0.0rc2` published to TestPyPI and accepted (2026-11-17), and 1.0.0 released
  from it (2026-11-18); phase 11: the Nautobot reader, built and publishable, its seed read
  into a twin on the local driver and verified (2026-11-20, [D-125](decisions.md#d-125)); and
  phase 12: the example orchestrator and the demonstrations moved to `fylgja-examples`, and
  1.1.0's candidate `1.1.0rc1` published to TestPyPI and accepted in both repositories
  (2026-11-22, [D-132](decisions.md#d-132)).
- **Next:** 1.1.0 itself, from the accepted candidate, then `fylgja-examples` at 1.1.0 and its
  tag `v1.1.0`, each act on the maintainer's word ([D-132](decisions.md#d-132)). No item of
  "Sequence" is settled after phase 12. What each phase left is under its item there and among
  the [open questions](decisions.md#open-questions). The `hardware` driver is a later release's.
- **Beside the core:** a reader for each source of truth, the Infrahub reader
  (`readers/infrahub/`, the distribution `fylgja-infrahub`), the NetBox reader
  (`readers/netbox/`, `fylgja-netbox`) and the Nautobot reader (`readers/nautobot/`,
  `fylgja-nautobot`, published from 1.1.0) are in this repository, and the example
  orchestrator, which rehearses a change of Infrahub or of NetBox, is in `fylgja-examples`
  ([D-128](decisions.md#d-128)); `infrahub/`,
  `netbox/` and `nautobot/` hold what runs beside each source for the readers' tiers: Infrahub's
  schema, query, template, seed and development set-up, and NetBox's and Nautobot's seed and
  development set-up
  ([D-005](decisions.md#d-005), [D-081](decisions.md#d-081), [D-095](decisions.md#d-095),
  [D-097](decisions.md#d-097), [D-118](decisions.md#d-118), [D-121](decisions.md#d-121),
  [D-127](decisions.md#d-127)). The Go core is retired: it gets
  no more fixes, and nothing tracked here needs it or the archived repository to build, test or
  run.

The constitution is [`design/constitution.md`](constitution.md). The formats are in
[`formats/`](../formats/README.md). Terms are in the [glossary](../docs/glossary.md).

## Requirements

| Requirement | Value |
|---|---|
| The shape | Three pieces ([D-081](decisions.md#d-081), in place of [D-003](decisions.md#d-003)'s two deployables): a core that turns one blueprint into a twin and steps, verifies, shows and destroys it; a reader for each source, which turns it into blueprints; and an example orchestrator, in `fylgja-examples` from 1.1.0, that owns stages, rehearsals and reports and drives the core through the API alone |
| What goes | The Go core's accumulated fields and its foundations: one twin at a time, state on local disk, one lab host |
| What must work | Many twins across many hosts |
| Language | Python, for its audience (network engineers) and its ecosystem (Infrahub's SDK, NetBox's client, Nornir, NAPALM) ([D-001](decisions.md#d-001)) |
| Runtimes | A driver seam ([D-017](decisions.md#d-017)): clabernetes on Kubernetes for production; a local containerlab driver, so development needs no Kubernetes; real hardware in a later release |
| Scale | About 5 concurrent twins of tens of nodes, on a 2–3-node cluster |
| First outside user | Not yet known. OIDC and RBAC roles wait for one |
| Node access | Direct, over SSH, gNMI or a CLI session, from outside the cluster |
| Core CLI | A thin API client |
| Repository | This repository: the core first; beside it, a reader for each source, the Infrahub reader at cut-over, the NetBox reader after it and the Nautobot reader after them, published from 1.1.0; the example orchestrator and its change sources were here until 1.1.0 and are in `fylgja-examples` ([D-005](decisions.md#d-005), [D-081](decisions.md#d-081), [D-095](decisions.md#d-095), [D-097](decisions.md#d-097), [D-118](decisions.md#d-118), [D-121](decisions.md#d-121), [D-128](decisions.md#d-128)) |
| Process | Design document, decision entry, pull request ([D-033](decisions.md#d-033)) |
| Constitution | One, for every piece, at `design/constitution.md` |
| The Go core | Retired at the cut-over ([D-081](decisions.md#d-081)); the reference while this core was built |
| Compatibility | A clean break: every format and interface starts at version 1, nothing older is read, and each reader and the example orchestrator are written to the new formats and API from the start ([D-002](decisions.md#d-002), [D-081](decisions.md#d-081)) |
| Management reach between local twins | Accepted on the local driver, where it is host-routed. Closed on clabernetes by a NetworkPolicy per twin ([D-019](decisions.md#d-019)) |

## The decision: build from scratch, in Python, with the Go core as reference

Do not port the Go code. Write `fylgja-core` new ([D-001](decisions.md#d-001)). Use the
frozen Go core to explain behaviour and to supply test scenarios, not as code to translate.

**Why not reuse the code:**
- A change of language means no code carries over, and a port would copy a structure that
  has the old foundations written into it: the fixed lab name `fylgja`, fixed workflow ids,
  `twin.json` under a local state root, one task queue, one host and the `clab` CLI
  ([D-018](decisions.md#d-018), [D-019](decisions.md#d-019),
  [D-024](decisions.md#d-024), [D-023](decisions.md#d-023),
  [D-017](decisions.md#d-017)).
- The Go core is about 32k source lines, 22% of them comments, plus about 96k test lines.
  Those tests are tied to Go or Temporal: replay histories, `GetVersion` shims, and about 80
  frozen contract copies.
- The archived formats carry fields nobody reads, facts stored three to five times, and
  one-host and Temporal identity throughout. A clean break leaves them out (see "The
  formats").

**What carries over:**
- **Principles**: the blueprint as the only input, the API as the boundary, a pure compiler,
  platforms as data, no rendered configuration, honest reports.
- **Scenarios**: the blueprints in `testdata/blueprint/` and the declarations in
  `testdata/probes/invalid/`; the archived repository's CTM and PSP defect fixtures, to be
  rewritten as rejection fixtures for blueprint 1 and platform package 1; and the nine
  end-to-end cases of its `scripts/e2e.sh`, re-expressed as behaviours.
- **Data**: `psp/*.yaml` and `probes/ping.yaml`, converted to version 1.
- **Knowledge**: the containerlab, SR Linux and cEOS sections of
  [`design/verified-facts.md`](verified-facts.md) (about 50 facts, with measured timeouts
  and memory), and [`design/decisions.md`](decisions.md).

## What the measurements settled (2026-10-30)

Measured on containerlab 0.79 locally and on clabernetes 0.10.1 in a kind cluster.

| Question | Answer | Decision |
|---|---|---|
| cEOS interface aliases | **None** in containerlab 0.79–0.82, so one rename rule stays. The kind's name pattern is unanchored at the start: a wrong name ending in `et<digit>` (`Ethernet1`) is accepted silently and wires a port EOS never sees | [D-015](decisions.md#d-015) |
| SR Linux interface aliases | Yes: `ethernet-1/1` deploys as `e1-1`, breakouts too; an out-of-range name is refused at post-deploy | [D-015](decisions.md#d-015) |
| Bootstrap | **Not needed** on either kind or driver. With no startup-config, each kind's baseline holds the hostname, linked ports enabled, LLDP and gNMI, and all of it survives the replace push | [D-015](decisions.md#d-015) |
| Link changes | `link_apply_mode: live` re-cables both kinds with no restart on both drivers, for ports present at boot (on clabernetes a recabled node may still be replaced where a node added or removed since it was made moved its management address: [verified-facts.md](verified-facts.md), "A recabled node replaced when a step adds or removes a node"). cEOS never sees a port added later. The mode is set at create only: on clabernetes a change replaces the pod of each node whose mode changed | [D-015](decisions.md#d-015) |
| The seam | **Seven calls** settled here, with `admit` joining to reserve what `plan` binds (a subnet, a namespace, devices); nine since phase 5 added `changes` and `exec`, ten since phase 6 added `events`, eleven since phase 7 added `capacity` | [D-017](decisions.md#d-017), [D-011](decisions.md#d-011), [D-049](decisions.md#d-049), [D-058](decisions.md#d-058), [D-073](decisions.md#d-073) |
| The core's own reconcile loop | Holds. Kills mid-apply, after apply, between pushes and mid-destroy each reach the desired state in one resume, given two recovery rules and each node's recorded incarnation (below). clabernetes finishes a step after its managers are killed mid-step | [D-023](decisions.md#d-023) |
| Isolation | A lab or a namespace per twin works, with concurrent creates. Management reach between twins is closed on clabernetes by a NetworkPolicy per twin, and accepted locally | [D-019](decisions.md#d-019) |
| Orphans | Locally, swept only through containerlab, since it leaves root-owned host entries. On clabernetes, the namespace delete sweeps the twin (49 s) | [D-019](decisions.md#d-019) |
| clabernetes 0.10.1 | Installs from one pinned chart in 20 s. Fixture twins are Ready in 70–240 s | [D-017](decisions.md#d-017), [D-022](decisions.md#d-022) |
| Node access | A LoadBalancer per node: SSH, gNMI and the push work through it. Auto-expose off, ports from the package. Across hosts, each Service needs `externalTrafficPolicy: Local` (below) | [D-020](decisions.md#d-020), [D-037](decisions.md#d-037) |
| Account-gated images | A private registry the cluster trusts, with a pull secret per namespace | [D-021](decisions.md#d-021) |
| Memory | About 1.6–2 GiB per SR Linux node and 0.9–1.5 GiB per cEOS node, on both drivers. clabernetes' default request (512 Mi) is too low, so requests come from the package | [D-015](decisions.md#d-015), [D-022](decisions.md#d-022) |
| Still open | One unexplained reading: an SR Linux marker read as present after its pod was replaced by a link-mode switch. Scheduling at the packages' requests | [Open questions](decisions.md#open-questions) |

## The formats

Every format and interface starts at version 1 ([D-002](decisions.md#d-002)), and each
has one schema in [`formats/`](../formats/README.md). This section says what each holds
and why.

### 1. Blueprint 1

Schema: [`blueprint-1.schema.json`](../formats/blueprint-1.schema.json);
[D-006](decisions.md#d-006).

- **Body:** the network (devices, interfaces, links, each device's configuration) and
  probes.
- **Id: the RFC 8785 (JCS) SHA-256 over the network and probes only.**
  - The same topology read from two branches, at two times or by two readers gets one id.
  - JCS is a standard, so any language computes the id without mimicking another's
    encoder.
- **Source envelope, carried but not read.** `branch`, `at`, `scope`, `mapping`,
  `schema_hash`, `observed_at` and the reader's fidelity rows travel as an opaque `source`
  object. The core neither validates nor hashes them.
- **Every field is stated.** `mgmt_only` and `enabled` are required, so an absent field
  never hashes differently from its default.
- **Nothing derivable is stored.** An interface's link and a link's id follow from `links`.
  A configuration is a plain string; checking it against the source is the reader's job, at
  read time.
- **Lists arrive sorted.** An unsorted or duplicated list is rejected, never sorted on the
  client's behalf.

### 2. Platform package 1

Schema: [`platform-package-1.schema.json`](../formats/platform-package-1.schema.json);
[D-015](decisions.md#d-015). A package states only what the runtime's kind does not
already know.

| Kind knowledge | containerlab | Platform package 1 |
|---|---|---|
| Interface names | SR Linux maps `ethernet-L/P[/C]`, `eL-P` and `mgmt0` and refuses unknown names at deploy | Production names, with no port templates where the kind has aliases (`alias: true`) |
| cEOS interface names | No aliases: only `ethN` reaches EOS as `EthernetN` | One `rename` rule per data rule (`alias: false`) |
| Logins | Each kind sets a documented default login | One credential reference per platform |
| Bootstrap | Each kind's baseline holds hostname, linked ports, LLDP and gNMI | None |
| Boot wait | SR Linux waits for `mgmt_server`; cEOS runs post-deploy over the CLI | Readiness is "the push transport answers" |

- **Only implemented behaviour is a field.** The push is always a replace (a merge cannot
  step) with an explicit commit, and the startup format is `cli`; none of these is a field.
  `delivery` names one of the two push mechanisms.
- **Only the core's consumers are served.** Matching a source's platform to a package, and
  the source's artifact names, are the reader's, held in its reader document
  ([D-082](decisions.md#d-082)), since only a reader needs them.
  Interface mapping examples are test data.
- **Image and resources sit under `runtime.containerlab`**, and each driver reads them its
  own way:
  - `pull_secret` is an image pull secret on clabernetes, and a presence check locally;
  - `memory_mb` and `cpu` are pod requests on clabernetes, and an admission budget locally.
- **Link changes:** `link_apply_mode` (set at create, never changed) and `hot_add_ports`
  (whether a port added after boot appears in the NOS).
- **Fylgja's own knowledge:** interface rules, fidelity and approximations, measured
  timeouts, the push mechanism and conformance read paths.

### 3. Probe declaration and probe package 1

Schemas: [`probes-1.schema.json`](../formats/probes-1.schema.json) and
[`probe-package-1.schema.json`](../formats/probe-package-1.schema.json).

- **The declaration** is a list of blueprint probes: one definition serves both. Its order
  is free.
- `format` is checked against the loaded packages, not a schema enum, so a new package
  needs no schema change.
- **Address family:** IPv4 only.
- **The package:** readiness by `exec` alone, an image with an optional pull secret, and a
  host kind that is always `linux`.
- The `FylgjaProbe` kind is the Infrahub reader's to read into a declaration
  ([D-082](decisions.md#d-082)).

### 4. Bundle 1

Schema: [`bundle-1.schema.json`](../formats/bundle-1.schema.json);
[D-011](decisions.md#d-011).

- **Runtime-neutral, with nothing per twin.** A bundle holds no topology file and no lab
  name: a driver's `plan` renders those with the twin's name. One bundle can then back many
  twins on any runtime.
- **The manifest holds** nodes (name, platform, configuration checksum and file), mapping
  rows, links, probes, and the blueprint id, which references the source envelope.
- **Fidelity is not in the hashed bundle.** It is computed per deployment from the platform
  package and the mapping, since the runtime decides software or hardware forwarding
  (constitution X). Rewording a package moves no bundle id.
- **No image.** An image is runtime-specific, so it lives in the deployment.
- **No stored copies.** Probe hosts, their links and the management port are derived where
  they are needed.
- Bundles live in the state store, addressed by id. On clabernetes the configurations reach
  the nodes as ConfigMaps; locally they are files beside the rendered topology.

The **deployment** ([`deployment-1.schema.json`](../formats/deployment-1.schema.json)) is a
driver `plan`'s output: the rendered runtime files, the allocation `admit` reserved, the
demand admission checks, and the deployment's fidelity. A step finds what changes on the
runtime by comparing the old and new deployments.

### 5. Twin record 1 (in the state store, the same on every runtime)

Schema: [`twin-record-1.schema.json`](../formats/twin-record-1.schema.json);
[D-019](decisions.md#d-019), [D-023](decisions.md#d-023).

- **Spec**, written by a client ([D-025](decisions.md#d-025)): the blueprint id (or bundle
  id), the driver, and allow-restart. Beside it, the twin's `generation` and `revision`, and
  `deletion_requested_at` once deletion is asked for.
- **Status**, written by the loop alone:
  - conditions: Ready, Stepping, Diverged;
  - the blueprint id and bundle id;
  - the deployment id (the driver's plan) and the allocation;
  - the phase reached and the run in progress;
  - `nodes[]` with the driver's node handle (container, pod or device), its incarnation,
    address, access endpoint and `holds`;
  - the last step, by its run id;
  - the observed generation.
- **Facts are reached by id, not copied.** The source is reached through the blueprint id,
  and node facts through the bundle.
- **Timings are events of the run**, and a step's wait and loss are in its verdict.
- **One record per twin**, in its own file locally, and a lab named for the twin.

### 6. Findings 1 and errors

Schemas: [`findings-1.schema.json`](../formats/findings-1.schema.json) and
[`problem-1.schema.json`](../formats/problem-1.schema.json);
[D-025](decisions.md#d-025).

- **One error model.** RFC 9457 problem documents for anything malformed or refused at the
  door (4xx), and findings only for domain verdicts, so each fault lands in one place.
- **The core's own rule catalogue.** A reader's rules are the reader's, and those for stages
  and rehearsals the example orchestrator's ([D-081](decisions.md#d-081)), and no rule names
  a host or a workflow engine.
- **Exit codes** on the thin CLI only: 0 ok, 1 negative verdict, 2 usage or transport,
  3 twin left dirty.
- **JSON only.** The core renders no text; clients render, and the rehearsal's report is
  the orchestrator's.

### 7. API 1, resource-oriented, every run asynchronous

Schema: [`api-1.openapi.yaml`](../formats/api-1.openapi.yaml);
[D-025](decisions.md#d-025).

| Call | What it does |
|---|---|
| `POST /v1/blueprints` → `{id}`; `GET /v1/blueprints/{id}` | Files a blueprint; idempotent, since the id is the content's |
| `POST /v1/bundles {blueprint_id}` → `{id, manifest, fidelity, findings}`; `GET /v1/bundles/{id}` | Compiles a filed blueprint with the loaded packages |
| `GET /v1/bundles/{a}/diff/{b}` | What a step between two bundles changes, runtime-independent |
| `POST /v1/packages:validate` | Holds a package to its schema and cross-field rules |
| `GET /v1/twins`, `GET /v1/twins/{name}` | Every twin; one twin's record |
| `PUT /v1/twins/{name}` `{spec: {blueprint_id \| bundle_id, driver?, allow_restart?}}` → the record | A new spec creates or steps the twin ([D-025](decisions.md#d-025)); `driver` defaults to the server's configured one |
| `GET /v1/twins/{name}?watch=true` (and the list) | Server-sent events, one per change to the record |
| `GET /v1/drivers` | The drivers this core serves and their capabilities |
| `PUT /v1/twins/{name}?dry_run=true` | The plan, without applying it |
| `POST /v1/twins/{name}/verifications` | Reads every node once and judges it |
| `DELETE /v1/twins/{name}` → 202, the record | Deletion is requested, the loop tears down, the record goes |
| `GET /v1/runs?twin=`, `GET /v1/runs/{id}`, `GET /v1/runs/{id}/events?after=N` (or SSE) | Runs, newest first; one run and its verdict; its events by cursor |
| `POST /v1/runs/{id}/cancel` | Cancels a run; it cleans up and ends |
| `GET /v1/version` | The API and build versions |

- **Every run is asynchronous.** A write answers at once and links its run, and a client
  follows it by cursor or by server-sent events. A request carries intent only: no output
  paths and no rendering options.
- **Auth.** Version 1 ships per-client bearer tokens (from Secrets, or a local file of
  hashes in development), each with a principal:
  - 401 and 403 kept distinct;
  - several keys valid at once, for rotation;
  - an audit log naming the principal;
  - TLS at the server ([D-063](decisions.md#d-063)).

  OIDC and RBAC roles follow when the first outside user is known.
- **Thin CLI**: `fylgja-core twin create|step|show|verify|destroy|list`,
  `run get|watch|cancel`, `blueprint push`, `bundle build|get|diff`, and `--json`. It renders
  text from documents and shares its client library with the orchestrator.

## Target shape

- **`core/`**: a Python 3.14 package, `fylgja_core`, with ruff, pytest and mypy in strict
  mode, the same tooling the orchestrator uses.
- **A shared model package** (blueprint 1, the JCS id, network types, validation, package
  loading), imported by the reader and the example orchestrator too, as the core's base
  install ([D-084](decisions.md#d-084)). It is one module
  per format, named for the schema's stem: `blueprint`, `platform_package`,
  `probe_package`, `probes` (the declaration), `bundle`, `deployment`, `twin_record`,
  `findings` and `problem`, with what they share in `documents` and the schemas in
  `schemas`. Each follows one pattern: `validate` reports every problem in one pass, the
  version first, then the schema, then the rules the schema cannot state, each with a stable
  rule id and a JSON pointer; `decode` builds the model type or raises `Rejected`; a
  loader's `load` reads a file. A model type encodes back to its document unchanged, so a
  document has one representation (Constitution XII). The API's own response shapes (a
  run, an event, a driver) were built with the server in phase 4; the bundle diff's,
  `BundleDiff`, was built with its route in phase 5.

### Runtimes behind one driver seam

| Driver | When | Isolation unit | Many hosts | Node access |
|---|---|---|---|---|
| `containerlab` (local) | now: development, the live tier, a single lab host | a lab named for the twin, with its own management network and subnet | no; one host | the host's management network |
| `clabernetes` | now: production | a namespace per twin, with a NetworkPolicy | the cluster's nodes | a LoadBalancer per node ([D-020](decisions.md#d-020)) |
| `hardware` | a later release | a reservation of devices from a pool | the pool | the devices' own management addresses |

The seam has eleven calls, and every call but `exec` is idempotent
([D-017](decisions.md#d-017), [D-049](decisions.md#d-049), [D-058](decisions.md#d-058),
[D-073](decisions.md#d-073)):
- `capabilities()`: whether the driver provisions nodes or claims existing ones; whether it
  can re-cable live; per-kind restart behaviour; how nodes are reached; whether applying
  again finishes an apply cut short ([D-068](decisions.md#d-068)).
- `admit(bundle, twin)`: reserves what the twin is bound to (a lab name and subnet, a
  namespace, a device reservation) into the twin record by compare-and-set, or refuses with
  the reason. `plan` is pure, so its allocation must exist before it runs.
- `plan(bundle, twin, allocation)`: pure; a runtime-specific deployment derived from the
  bundle, with its own id.
- `changes(before, after, packages)`: pure; what the runtime does to each node to go from
  one deployment to another, each with its reasons, and the links added and removed.
- `apply(deployment, files, packages, reconfigure)`, `inspect(twin)` and
  `destroy(deployment, files, packages)`: the packages' measured timeouts bound a deploy
  and a destroy, and `reconfigure` is the partial-lab remedy.
- `endpoints(twin)`: the management addresses that push, readiness, verify and flows use.
- `exec(twin, node, argv, timeout_s)`: an argument vector run inside a node, bounded in time
  and bytes; the one way into a node with no management transport, a probe host.
- `events()`: an asynchronous iterator of the names of twins whose runtime changed, which
  the loop kicks; a driver's own trigger, beside the write, the resync and the start.
- `capacity(reserved)`: the runtime's room as `admit` would read it now, each host's total and
  free CPU and memory and the pending demand of the twins whose allocations are `reserved`;
  `admit` is written over it, passing its own `reserved` ([D-073](decisions.md#d-073)).

Push, readiness, verify and flows sit above the seam: they reach a node's management
address whatever runtime it runs on. Nothing above the seam names a runtime; it may branch
on a declared capability (constitution XIII).

**The `hardware` driver** is not built now. Its shape checks the seam on paper:

| Call | `hardware` | What it asks of the seam |
|---|---|---|
| `capabilities()` | claims rather than provisions; cannot re-cable; forwards in hardware; a node restart is a reboot | a capability for "cannot satisfy a link change", so a step refuses or approximates (a port shut) and says so in fidelity |
| `admit` | reserves devices from an inventory | admission returns an allocation for every driver |
| `plan` | a device assignment: node to device, production port to physical port; refused if the bundle's links are not a subset of the pool's fixed cabling | the inventory is an input, like the allocation |
| `apply` | claims the reservation and resets each device to a stored baseline | the replace push needs a stored golden baseline per device |
| `inspect` | reservation held, devices reachable, baseline loaded | same shape |
| `destroy` | resets to baseline, then releases; nothing is deleted | the orphan sweep becomes a reservation sweep |
| `endpoints` | the devices' static management addresses | same shape |

### Consequences of the seam

- **The bundle is runtime-neutral** ([D-011](decisions.md#d-011)). It holds nodes, links,
  the interface mapping, configurations and probes, and no containerlab topology. Each
  driver's `plan` renders its own deployment: the same containerlab definition for both
  containerlab drivers (with production names where the kind has aliases, renamed ports
  where it does not, and the twin's lab name), a file of its own locally and wrapped in a
  `Topology` on clabernetes, and a device assignment for hardware.
  - Design choice: this keeps the compiler and the bundle id independent of where a twin
    runs. `plan` is pure too, and is tested with fixtures.
- **Platform packages get a per-runtime section** ([D-015](decisions.md#d-015)).
  - `runtime.containerlab`: kind, image, resources, measured timeouts, `alias`, `rename`,
    `link_apply_mode` and `hot_add_ports`. Both containerlab drivers share it.
  - `runtime.hardware`: added with that driver.
  - Platform-level sections (interfaces, push, readiness, gNMI, conformance, fidelity) stay
    shared.
- **Fidelity depends on the runtime.** Containers forward in software and hardware in
  silicon, so fidelity is computed per deployment, beside the bundle.

### clabernetes as the driver relies on it

clabernetes 0.10.1 (released 2026-10-20) embeds containerlab 0.81. Verified on a kind
cluster on 2026-10-30 unless marked "from its docs".

| Fact | Consequence |
|---|---|
| A `Topology` CR (`c9s.run/v1alpha1`) holds the containerlab YAML as-is in `spec.definition.containerlab` | The clabernetes `plan` wraps the containerlab definition the local driver's plan renders, less its `mgmt` block, with each device's ports declared, a gated image prefixed and the core's label (`fylgja.owner: core`) beside the twin's in its default labels. The two `plan`s share most of their code |
| One Deployment and pod per node, with no Docker or containerlab inside | Kind behaviour that containerlab runs at deploy time may differ from local; aliases and running without bootstrap were checked on both drivers |
| `restart` and `recreate` replace the pod, losing the pushed configuration | A step that restarts or recreates a node re-pushes it: the loop re-enters `pushed` for those nodes, and the driver's capabilities say so |
| Each node gets its own LoadBalancer Service, and by default 14 TCP ports are exposed per node | `plan` sets `expose.disableAutoExpose: true` and declares only the package's push, gNMI and SSH ports ([D-020](decisions.md#d-020)) |
| The pod network is flat: a node reaches another twin's pods | `plan` emits a NetworkPolicy per twin that admits its own pods, the clabernetes namespace, non-pod sources ([D-019](decisions.md#d-019)) and the core's namespace ([D-059](decisions.md#d-059)) |
| The `mgmt` block is ignored and binds are rejected (from its docs) | `plan` relies on neither. Per-twin management networks are the local driver's alone |
| The controller fetches the image manifest from a registry before creating a pod | The account-gated cEOS image lives in a private registry, pulled through `Topology.spec.imagePull.pullSecrets` with the CA trusted by the controller's config ([D-021](decisions.md#d-021)) |
| The default request is 200m CPU and 512 Mi per node | Requests come from the package's `cpu` and `memory_mb` |
| Each node's Service is `externalTrafficPolicy: Cluster`, with no setting to change it; a patched value is kept across steps, pod replacements and a drain | `apply` patches each Service to `Local`, and `inspect` patches one it finds that is not ([D-037](decisions.md#d-037), [D-057](decisions.md#d-057)) |
| A drain moves a host's nodes to the other hosts as new pods, at the same LoadBalancer addresses | The loop sees each moved node's new incarnation and re-pushes it ([D-036](decisions.md#d-036)) |
| No in-place upgrade from before 0.9; Kubernetes 1.31 or later, VXLAN and nftables required (from its docs) | Pin the clabernetes version in the driver's capabilities, and document the cluster prerequisites |
| containerlab 0.81.0 inside clabernetes (its `go.mod`); the development host moved from 0.79.0 to 0.81.0 on 2026-11-03 | No version skew between the two drivers: the local driver's containerlab is pinned to the version the clabernetes release embeds, so the kinds behave alike. The facts measured on 0.79 stand until phase 4 re-exercises them |

The clabernetes driver is one driver behind the seam ([D-017](decisions.md#d-017)). It is
developed on a three-server k3s cluster, kind having been retired
([D-060](decisions.md#d-060)); the production cluster is three k3s servers with embedded
etcd on SSD ([D-036](decisions.md#d-036)).

### Durability and state

- **The core owns its control loop** ([D-023](decisions.md#d-023)). A twin is a record
  whose desired state is a bundle. A level-triggered reconciler in the core process drives
  it through the driver, phase by phase: compiled, admitted, planned, applied, ready,
  pushed, verified, flows.
  It records each phase before the next begins, so a restarted core resumes from the record.
  - Neither kopf nor CRDs are used, because the local driver has no cluster.
  - Design choice: the Temporal Python SDK was kept as the fallback, should resuming mid-phase
    prove fragile. The conformance suite's kills resumed on both drivers, and it is retired
    ([D-072](decisions.md#d-072)).
- **Scheduling** ([D-023](decisions.md#d-023)): a work queue keyed by twin name and a
  bounded pool of workers, so each twin has at most one run while different twins proceed
  at once. A client's write, a driver's event, a periodic resync and the core's start each
  queue a twin. A twin waiting on the runtime goes back on the queue rather than holding a
  worker, and a transient failure backs off. One core per store: a Lease on Kubernetes, a
  lock on the local store's directory.
- **Two recovery rules** make a resume reach the desired state, measured on the local driver:
  - **A partial lab:** a lab present while the record lacks `applied` is probed. A plain
    redeploy of a partial lab is a silent no-op, so any node silent past the boot window
    means `deploy --reconfigure`.
  - **Residue after a killed destroy:** a resumed destroy cannot remove containerlab's
    root-owned host entries, so the fallback is deploy, then destroy.
- **Each node's incarnation** (the container's start time locally, the pod's uid and its
  container's restart count on clabernetes, [D-069](decisions.md#d-069)) is recorded. When
  `inspect` reports a different one, the node was replaced and lost its push: the loop voids
  its `holds` and pushes again.
- **A state-store interface** holds twin records, run records and their events, blueprints
  and bundles, and offers a compare-and-set write on a twin record.
  - `local`: a directory, for development, with each twin's record in its own file. No
    single state root assumes one twin.
  - `object`: S3-compatible storage that honours conditional writes, for production
    (Versity S3 Gateway in development, [D-061](decisions.md#d-061)).
  - Still no database (constitution IX). The compare-and-set write is what keeps concurrent
    runs on two twins from colliding.
- **On Kubernetes** the core runs as one replica, holding a Lease so that a second never
  reconciles at the same time. Pods and namespaces carry owner labels, so an orphan is found
  by a label sweep.
- **Run history**: run records and their events live in the store, read with a cursor by
  `GET /v1/runs/{id}/events`.
- **Node logins** come from the environment locally and from Secrets on Kubernetes, both
  behind one credential provider.
- **Platform behaviour**: SR Linux JSON-RPC push, EOS eAPI push, gNMI reads, verify, bundle
  diff and ping flows. For behaviour, read the archived repository's Go core:
  `internal/lab/push_jsonrpc.go`, `push_eapi.go`, `gnmi_get.go`, `internal/verify`,
  `internal/step` and `lab/flows.go`.

## Phase 4: one named twin on the local driver (settled 2026-11-03)

Phase 4 is six plans, each a branch and a pull request useful on its own, in this order:
the local store ([D-041](decisions.md#d-041)); the containerlab driver's pure half
(`capabilities`, the allocation `admit` reserves, and `plan`, which renders
`topology.clab.yml` and takes over the lossy and shared-port facts the compiler leaves to
it; [D-043](decisions.md#d-043), [D-044](decisions.md#d-044)); the driver's live half
(`admit`, `apply`, `inspect`, `destroy`, `endpoints`, the two recovery rules, each fact
re-verified on containerlab 0.81.0); push and readiness (the credential provider, the two
replace mechanisms of [D-027](decisions.md#d-027)); the reconcile loop with runs and events
([D-023](decisions.md#d-023), [D-040](decisions.md#d-040)); and API 1 with the thin CLI
([D-025](decisions.md#d-025), [D-026](decisions.md#d-026)). The live half and the push can
proceed in parallel once the pure half is in.

What the phase settled before code: its libraries ([D-039](decisions.md#d-039)), its
configuration and the credential provider's naming ([D-042](decisions.md#d-042)), and the
entries above. **Logging** is the standard library's, one JSON object per line on stderr,
each with the time, the level, the logger, the message and the fields it carries (a twin,
a run, a phase); the **audit log** is the same stream, each write to a twin carrying the
principal and the action, so no second sink is run. No credential reaches a line
(Constitution X): the credential provider logs names, never values.

The phase is done when `fylgja-core twin create`, `show` and `destroy` run end to end on a
fixture through the API, a kill at each phase boundary resumes to the desired state, and
every containerlab behaviour the driver relies on is recorded for 0.81.0.

## Phase 5: step, verify and the burst on the local driver (settled 2026-11-04)

Phase 5 takes a running twin from one bundle to another at layer 1, judges what the twin
formed, and sends one burst of traffic across it. It is built against the seam as phase 4
left it, on the local driver alone.

**What the phase is for.** The orchestrator rehearses a change on a twin: it steps the twin
to the change's blueprint and reports what happened. The report leads with traffic: which
declared flows pass after the change. The step is a layer-1 step, on links and nodes added,
changed and removed. Configuration rides along: the blueprint is a snapshot, so a new node is
pushed after it boots and a restarted or recreated one is pushed again, but a configuration
change as a workflow is the orchestrator's, in production, and a device may carry no
configuration at all ([D-048](decisions.md#d-048)). Verify is a layer-1 judgement: an
exception on a change, a wrong LLDP neighbour, a linked port down, a node missing or
replaced. The probes stay a placeholder: one format, `ping`, and one burst per probe after
the step settles, no flow across the step and no loss counters.

**What is settled before code.**

- **Configuration is optional, and absent means unmanaged** ([D-048](decisions.md#d-048)).
  Blueprint 1 drops `config` from a device's required members; a device with none compiles
  to a node with no configuration file; the push passes it over and marks it as holding the
  bundle; verify makes no claim of it; a step from a configuration to none pushes nothing,
  and the node keeps what it holds, which after a recreate is the kind's baseline. Both kinds'
  baselines carry the host name, linked ports enabled, LLDP and gNMI
  ([D-015](decisions.md#d-015)), so a blueprint with no configuration is a complete layer-1
  twin.
- **The seam grows by two calls and one argument** ([D-049](decisions.md#d-049)): `changes`,
  pure, says what the runtime does to each node between two deployments (kept, added,
  removed, re-cabled live, restarted, recreated, each with its reason), so the loop knows
  before `apply` what `allow_restart` must cover; `exec` runs an argument vector inside a
  node, for a probe host's readiness and the burst, since a host has no management
  transport; and `admit` takes the deployment a stepping twin has applied, keeps its
  allocation, and checks the demand the new deployment adds over it. containerlab's own dry
  run is `changes`'s oracle in the live tier, never its implementation. One case the oracle
  does not name: a port added after boot to a kind that cannot add one (cEOS under the
  `live` link mode gets a veth EOS never lists). `changes` answers it `recreated`, and the
  driver's `apply` makes it so by removing that node before the deploy, which recreates it
  with its ports. Plan 3 verified that on 0.81.0 (the phase 5 block, "`changes` against the
  dry run", of [verified-facts.md](verified-facts.md#containerlab-0790)): containerlab
  obliged, so the fallback, a refusal (`step.relink.unsupported` for that node) and never a
  dead port, was not needed.
- **A step's phases are the create's** ([D-050](decisions.md#d-050)): `compiled`,
  `admitted`, `planned`, `applied`, `ready`, `pushed`, `verified`, `flows`, each recorded
  before the next. After `planned` and before anything is touched the loop refuses, ending
  the run `rejected` with the twin running what it ran: a diverged twin
  (`step.twin.diverged`, [D-029](decisions.md#d-029)), a restart or recreate without
  `allow_restart` (`step.restart.required`), a link change on a driver that cannot re-cable
  (`step.relink.unsupported`). A refused step is recorded as a refused create is: the
  observed generation catches up, `Ready` is False with the refusal's rule as its reason,
  and `last_step` ends with the outcome `rejected`, naming the run, so a watcher reads the
  verdict from it. `ready` and `pushed` act on the nodes `changes` named and on every node
  whose incarnation `inspect` reports changed; a node whose configuration is unchanged
  between the two bundles is marked as holding the new one without a push, and a node
  without configuration likewise. `verified` is the wait: verify until it holds or
  `FYLGJA_STEP_WAIT_S` runs out, an expiry being a warning (`step.wait.expired`), never a
  failure ([D-032](decisions.md#d-032)). A kill resumes after the last recorded phase under
  the create's rules, with two differences: the partial-lab probe runs only when the run's
  events show an `apply` started and not ended, since on a step the lab is always present;
  and the silent-node remedy, `reconfigure`, recreates every node, so without
  `allow_restart` the step ends `diverged` (`step.node.silent`) instead. A step whose bundle
  is the twin's changes nothing of the lab: where every device node holds that bundle it ends `ok`
  at `compiled`, `last_step` outcome `unchanged`; where one holds none, as a restore that failed
  leaves one, it readies and pushes that node and runs verify, and ends `ok`, `unchanged`, or
  `failed` when that readiness or push fails, `last_step` then `rejected`
  ([D-070](decisions.md#d-070)). A spec written
  while a run is in flight is accepted: the run completes toward its own target, the pass
  records the generation it took the run under, and the next pass steps to the newer spec.
- **No rollback** ([D-029](decisions.md#d-029) stands). A step that fails or is cancelled
  after `apply` began leaves the twin up and `Diverged`, the record naming the phase and each
  node's held bundle; a diverged twin accepts only deletion. A cancel before `apply` ends the
  run `failed` with `run.cancelled` and touches nothing.
- **Verify reads layer 1 from both ends** ([D-031](decisions.md#d-031) stands,
  [D-051](decisions.md#d-051)): each device node's host name, asserted against the device
  name only where no configuration could have changed it, and otherwise read and reported,
  since a source-rendered configuration carries the production hostname and a reader renames
  the device to a DNS-1123 label; `port.enabled` on every cabled port, a link's end or a
  probe's endpoint; `port.neighbor` on both ends of every intent link, each end's
  `system-name` compared with the far node's read host name and its `port-id` with the far
  port, since a shut port still lists a far end that restarted while the far end sees none
  ([verified-facts.md](verified-facts.md)); the record's claim, for a node with a
  configuration; and the `burst`, each direction of each probe, run by `exec`. A port intent
  disables, its link, a synthesized link's neighbour, a node with no configuration's claim
  and a configured node's host name are skips, each an info finding. `nonconforming` means every node was read and an
  assertion failed; a node that could not be read ends the verdict `failed`
  (`verify.node.unread`) and is never nonconforming. Verify is refused `409` on a twin with
  no applied deployment, and reads a stepping or diverged twin as it stands, against the
  bundle it is stepping to. The reads are gNMI, by the package's `conformance` paths
  ([D-030](decisions.md#d-030)); the client library is [D-052](decisions.md#d-052).
- **The flow across the step is not built** ([D-051](decisions.md#d-051)). A step's verdict
  lists each probe of the target bundle, both directions, outcome `not_started`, and
  findings 1 says so in that value's description. The `flows` phase records that and is
  otherwise skipped. The burst is the traffic the report leads with.
- **The bundle diff is a pure function of two manifests**, answered by
  `GET /v1/bundles/{a}/diff/{b}` in API 1's `BundleDiff` shape: nodes added, removed and
  changed (reasons `platform`, `mapping`, `config`, where `config` covers a checksum moved
  and a configuration present on one side alone), links added and removed, probes added and
  removed. An image change is no bundle fact (formats note 3); `changes` finds it.
- **A dry run of a step** (`PUT …?dry_run=true` on a twin that exists) compiles, admits the
  added demand, plans and runs `changes`, writing nothing, and answers `Plan` with a new
  optional member, `changes`, beside the deployment and the verdict, `rejected` where the
  step would be refused.
- **Formats touched**, each in the change that builds it: blueprint 1 and bundle 1
  (`config` optional), twin record 1 (`holds` for a node with no configuration;
  `last_step.outcome` gains `rejected`; `status.generation_in_flight`, the generation the
  run the record names works toward ([D-054](decisions.md#d-054)); the description of
  `allow_restart` names `step.restart.required`, as [D-029](decisions.md#d-029) does, where it says
  `step.restart.refused`), findings 1 (`not_started`'s description),
  API 1 (`Plan.changes`; the `501` answers of the diff, verify and a step go), the server's
  settings (`FYLGJA_STEP_WAIT_S`, adding to [D-042](decisions.md#d-042)), and the rule
  catalogue (`step.*`, `verify.*`, `config.missing` narrowed).
- **Logging** stays as phase 4 set it. A step's events carry each node the phase acts on;
  the device's diff from a push lives in the run's events alone, bounded, as
  [D-029](decisions.md#d-029) says.

**Non-goals.** Flows across the step and loss counters; rollback or repair of a diverged
twin; a configuration-change workflow; a second probe format; clabernetes (phase 6); more
than one twin at a time (phase 7). **Anti-goals**, each a failure even if the code works: a
node restarted without `allow_restart`; a verdict that says a flow passed when none ran; a
read of a node's configuration; a client that learns what a step does from a runtime name.

**Six plans, each a branch and a pull request useful on its own, in this order:**

1. **Optional configuration** ([D-048](decisions.md#d-048)): the two schemas, the compiler,
   the push, the record, the rule catalogue, and a fixture with a device that carries none.
2. **The bundle diff**: the pure function, its route, `fylgja-core bundle diff`, and fixture
   pairs for every kind of change.
3. **The seam's growth** ([D-049](decisions.md#d-049)): `changes`, `exec` and `admit`'s
   held allocation on the seam and the local driver; probe hosts' readiness in the ready
   phase, for a create too; pure tests of `changes` over deployment pairs; a live test that
   holds `changes` to containerlab's dry run for every kind of change, recorded on 0.81.0.
4. **Verify** ([D-051](decisions.md#d-051), [D-052](decisions.md#d-052)): the gNMI reader
   of the fact vocabulary, the assertions derived from the manifest, the burst by `exec`, the
   route, `fylgja-core twin verify`, and a live test on a probed fixture.
5. **The step** ([D-050](decisions.md#d-050)): the loop's step path, its refusals, phases,
   wait, resume and cancel; the API's step and its dry run; `fylgja-core twin step`.
6. **The live tier for steps**: a link added and removed on SR Linux live; a cEOS node
   restarted under `allow_restart` and refused without it; a node added and removed; a kind
   change; a kill at each phase boundary; a cancel mid-apply ending diverged. Each
   containerlab behaviour the step relies on is recorded for 0.81.0.

Plans 1 and 2 are independent of each other and of the rest; 3 precedes 4 and 5; 6 closes.
The live tier runs one plan's scenarios at a time on the development host.

**The phase is done** when `fylgja-core twin step` takes a fixture twin through plan 6's
scenarios end to end through the API, a kill at each phase boundary resumes to the desired
state or ends `diverged` as designed, `twin verify` answers on demand with the burst held, the
bundle diff answers for every fixture pair, and every containerlab behaviour the step and
`changes` rely on is recorded for 0.81.0.

**Left to the builder.** The module layout (`fylgja_core.diff`, `fylgja_core.gnmi`,
`fylgja_core.verify`, `fylgja_core.burst`, or otherwise); when `status.bundle_id` and
`status.deployment_id` move to the target (they move at `applied`, with `blueprint_id` and
`nodes`, `last_step.from` keeping the previous and `last_step.phase` alone recording the phases
before it, [D-054](decisions.md#d-054)); the exact wording of each new finding; the shape of
`changes`'s reasons; `exec`'s output bound; and the fixtures.

### The deploy's output goes to a file (2026-11-04)

Plan 6 read on the running system that a `containerlab deploy` whose core has died dies of
SIGPIPE, at its next write by inference, since the core held its stdout and stderr as pipes. A
kill in a node's post-deploy wait leaves the nodes made and the hosts block and ssh config never
written, and a create's resume, finding every node answering, skips the apply: a Ready twin
no one on the host can reach by name. The driver therefore gives each deploy a file for its
output, `deploy.log` in the twin's directory, beside the topology it describes, and reads the
file's tail when the deploy fails. A deploy the core's death orphans then runs to completion,
which is what the waits of [D-054](decisions.md#d-054) item 14 and
[D-055](decisions.md#d-055) were premised on; the file is never logged
([D-056](decisions.md#d-056)).

## Phase 6: the clabernetes driver, and the core as a pod (settled 2026-11-05)

Phase 6 takes the walk phase 5 ends on to Kubernetes. The core runs as a pod on the
three-server k3s cluster; a twin is created there through the API, stepped through the step
fixtures and verified after each step, driven by the thin CLI from a workstation. It is
built against the seam as phase 5 left it, with one call added.

**What the phase is for.** Production runs twins on a cluster, and the core beside them.
Everything so far ran on one host: the core a process there, its store a directory, its
twins containerlab labs. This phase builds the second driver behind the seam, the second
store behind the store interface, and the core's own deployment, and proves the three
together by the same scenarios the local driver passes. It also answers whether the core's
own loop resumes on clabernetes after a kill, which the Temporal fallback has waited on
([D-023](decisions.md#d-023)).

**What is settled before code.**

- **The clabernetes driver** ([D-057](decisions.md#d-057)). A twin is the namespace
  `fylgja-twin-<twin>`, labelled as its own. The allocation holds that namespace and what
  the site decides that `plan` writes: the core's namespace when the core is a pod,
  clabernetes' namespace and the pod CIDR (two settings of the driver), and the image prefix
  of every pull credential the provider holds at admission. So a resumed `plan` renders the
  same files from the record alone, and a step may bring a gated kind. `plan`
  renders the namespace, a NetworkPolicy and a `Topology` wrapping the containerlab YAML the
  local driver's plan renders, less its `mgmt` block and binds; no Secret is a file, and
  `apply` makes each pull secret from the credential provider. `apply` waits within the
  packages' budget until two reads in a row, 2 s apart, find every node's pod and the
  Topology ready (the Topology's first write of a new generation keeps the readiness of the
  one before for a moment), and patches each Service to `Local`
  ([D-037](decisions.md#d-037)); `reconfigure` deletes the twin's pods. `inspect` reads
  pods: a pod's uid and its container's restart count are the node's incarnation
  ([D-069](decisions.md#d-069)), its Service's LoadBalancer address the node's address
  ([D-020](decisions.md#d-020)), and a node runs while its pod is `Running` and its
  container is. `destroy` deletes the namespace and waits for it to go. `exec` runs in the
  node's pod, naming no container. `changes` is pure, written from the recorded facts, and
  **held in the cluster tier to the pods' uids before and after each step fixture**,
  clabernetes having no dry run. A probe host runs as it does locally: its start-up lines
  set its address at every boot, and a change to them replaces its pod. A cEOS port added
  after boot arrives with a new pod, so `apply` deletes that pod once the Topology has taken
  the change, under an annotation a resumed `apply` finishes
  ([verified-facts.md](verified-facts.md)).
- **A twin's policy admits the core's namespace** ([D-059](decisions.md#d-059)). Read on the
  cluster: the policy as [D-019](decisions.md#d-019) wrote it refuses a pod in another
  namespace on every path to a node, and one `namespaceSelector` opens them while a third
  namespace stays refused ([verified-facts.md](verified-facts.md)). The core's namespace
  therefore holds the core and its store, and nothing else.
- **The seam's tenth call, `events`** ([D-058](decisions.md#d-058)): an asynchronous
  iterator of the names of twins whose runtime changed. The local driver follows Docker's
  events for its labs' containers; the clabernetes driver holds one watch on its twins'
  pods. The loop kicks each name. The periodic resync stays, so a missed event is only late
  ([D-023](decisions.md#d-023)).
- **A kick on a settled twin inspects it** ([D-067](decisions.md#d-067)). As built, a pass
  acts only on a deletion or a new generation, so a node the runtime replaced keeps its
  kind's baseline until the twin is stepped. Now a pass on a settled twin inspects it, and a
  node at another incarnation is readied and pushed again, and verify run, which is advisory,
  under a run of a new operation, `restore`, its principal the core's own. A node missing or
  not running is waited for and then reported (`twin.node.missing`), never made: nothing is
  applied, and a twin is not repaired. A refused restore leaves `Ready` False and is not
  repeated.
- **A driver declares whether applying again finishes an apply cut short**
  ([D-068](decisions.md#d-068)). The partial-lab probe and its reconfigure are containerlab's
  remedy. On clabernetes the controller goes on after the core dies, and a resumed core
  would find pods still coming up and delete them, or end a step `diverged`. The capability
  `reapply` is true for clabernetes and false locally; where it is true a resume applies
  again, with no probe.
- **The object store** ([D-061](decisions.md#d-061)). MinIO's open-source edition ended in
  2026, so [D-024](decisions.md#d-024)'s development store is replaced. The `object` store
  speaks S3 to any endpoint that honours conditional writes, with four calls signed by the
  core over httpx: `If-None-Match: *` creates, `If-Match` at the ETag read replaces and
  deletes, a run's event is one object created under its sequence number, and a document is
  written after its files and read before them. **The store proves its endpoint at start**
  and refuses one that accepts a write it should not. In development the endpoint is
  Versity S3 Gateway, one pod over a volume in the core's namespace, its conditions read
  under 32-way races ([verified-facts.md](verified-facts.md)). `FYLGJA_STORE` is a directory
  or `s3://<bucket>[/<prefix>]`.
- **The core on the cluster** ([D-062](decisions.md#d-062)): one pod in the namespace
  `fylgja`, under a Lease it takes before the loop starts and exits on losing; credentials
  as `FYLGJA_*` variables from Secrets ([D-042](decisions.md#d-042)); one ClusterRole; a
  kustomize base under `deploy/` that holds no address and no value, with the site's overlay
  under `local/`; and an image built from a `Dockerfile` in the tree, pushed to the private
  registry as the gated image was. The server refuses an `s3://` store without a Lease.
- **TLS ends at the server** ([D-063](decisions.md#d-063)): a LoadBalancer Service, the
  certificate and key named by two variables, and a CA the client names by a third. No
  ingress.
- **Libraries** ([D-064](decisions.md#d-064)): lightkube 1.0.1 for every Kubernetes call,
  imported by the clabernetes driver and the Lease alone; no S3 library. What the driver
  relies on in it was read against the cluster ([verified-facts.md](verified-facts.md)).
- **The cluster** ([D-060](decisions.md#d-060)): the driver is developed and its conformance
  suite run on the three-server k3s cluster; kind is retired. The pure tier covers the
  driver's `plan` and `changes` by fixtures and its acting calls over a fake of the
  Kubernetes API, so no change to the core needs a cluster.
- **The three leftovers that need no cluster.** The formats ship inside the package, built
  from `formats/`, so the server and the client validate wherever they are installed
  ([D-066](decisions.md#d-066)). Every command the local driver runs gets an environment
  from an allow-list ([D-065](decisions.md#d-065)). The CLI's watches reconnect when the
  server ends a stream before its end, resuming from the last revision or event seen, which
  the server already honours.
- **The conformance suite is one set of scenarios and two harnesses.** Phase 4's and
  phase 5's end-to-end scenarios (create, show, step through every step fixture with verify
  after each, destroy; the core killed at every phase boundary of a create and of a step,
  during an apply and during a destroy; a step cancelled mid-apply) are written once. A
  harness per driver says how to start the core, kill it (a signal locally, the pod's
  deletion on the cluster), replace a node behind its back, and look for leftovers. A
  scenario reads what a step should do from the driver's `changes` and never from a
  driver's name. The cluster's run adds isolation over TCP between two twins
  ([D-059](decisions.md#d-059)) and the two open questions it was left: the SR Linux marker
  after a pod replacement, and the resume after a kill
  ([open questions](decisions.md#open-questions)). Five twins at once are phase 7's.
- **Formats touched**, each in the change that builds it: deployment 1 and twin record 1
  (the clabernetes allocation's members; the files, which name no Secret; `holds` absent for a
  node a restore found replaced and has not pushed), API 1 (a run's operation gains `restore`,
  and a driver's capabilities `reapply`), findings 1 (a verdict's `operation` gains `restore`,
  since a run's verdict names its run's operation, [D-070](decisions.md#d-070)), the server's
  and the client's settings (`.env.example`, `FYLGJA_RESYNC_S` among them), and the rule
  catalogue (`admission.namespace.taken`, `twin.restoring`, `twin.node.missing`, and the rule
  an endpoint that fails the store's proof is refused with).
- **Logging** stays as phase 4 set it; on the cluster the stream is the pod's log. No
  credential reaches a line, a manifest in the tree, an image layer or a Topology.

**Non-goals.** Several twins at once, admission by capacity and scheduling at the packages'
requests (phase 7); a store or a core that survives its host's drain; an ingress, OIDC or
roles; a Helm chart; a published image; the flows beyond one burst a probe; the eAPI session
sweep; the repair of a twin whose node is gone; the `hardware` driver. A core run off the cluster against it serves the driver's own
live tests, and is not a deployment this phase delivers. **Anti-goals**, each a failure even
if the code works: a node of one twin reachable from another twin's pod; a credential in a
file of the tree, a stored deployment, an image or a log line; two cores reconciling one
store; a store that starts against an endpoint that ignores a condition; a host name or an
address in the tree; anything above the seam naming a runtime; a scenario that passes on one
driver by branching on its name.

**Seven plans, each a branch and a pull request useful on its own, in this order:**

1. **The leftovers that need no cluster** ([D-065](decisions.md#d-065),
   [D-066](decisions.md#d-066)): the formats in the package, with the test that installs the
   wheel outside the tree; the local driver's allow-listed environment, read on containerlab
   0.81.0; the CLI's watch reconnect.
2. **The object store** ([D-061](decisions.md#d-061)): the signer and its known answers, the
   store, its proof at start, its settings; pure tests over a fake endpoint, and a live test
   against Versity under Docker.
3. **The clabernetes driver's pure half** ([D-057](decisions.md#d-057),
   [D-059](decisions.md#d-059)): the allocation, `capabilities`, `plan` sharing the local
   driver's render, `changes`; the golden deployments for every fixture; the two formats'
   descriptions.
4. **The driver's live half** ([D-057](decisions.md#d-057), [D-064](decisions.md#d-064)):
   `admit`, `apply`, `inspect`, `destroy`, `endpoints` and `exec` over lightkube, a pull
   secret from the credential provider, run against the cluster from the development host;
   the registry's second name; `changes` held to the pods' uids for every step fixture; each
   behaviour recorded for clabernetes 0.10.1 on k3s v1.37.1.
5. **The trigger and the restore** ([D-058](decisions.md#d-058),
   [D-067](decisions.md#d-067), [D-068](decisions.md#d-068)): `events` on the seam and its
   fake, the loop's task, Docker's events locally and the pod watch on the cluster; the pass
   on a settled twin and the `restore` run; the `reapply` capability and the resume it
   changes; a live test on each driver that replaces a node behind the core's back. **Built**
   as [D-070](decisions.md#d-070) records: `events` and both drivers' sources, the loop's task
   and `FYLGJA_RESYNC_S`; the settled pass, the `restore` run and each absent node's boot
   window; a step to the twin's own bundle that pushes what holds nothing; `reapply` and the
   resume it changes; on clabernetes, a pod whose container ended in it deleted by the driver,
   at most three times in ten minutes a node, so that the cluster makes the node anew; and a
   module in the live tier and one in the cluster tier that replace nodes behind the core's
   back, with the resync an hour away.
6. **The core as a pod** ([D-062](decisions.md#d-062), [D-063](decisions.md#d-063)): the
   Lease, the TLS settings and the client's CA, the `Dockerfile` and `make image`, the
   kustomize base with Versity, the role's rules read from inside a pod, and the core
   deployed: `twin create`, `show` and `destroy` through its LoadBalancer address.
7. **The conformance suite**: the scenarios written once over the two harnesses, run on the
   local driver and on the cluster. It closes the phase.

Plans 1, 2 and 3 are independent of each other; 4 follows 3; 5 follows 4; 6 follows 2 and 4;
7 closes. The cluster's scenarios run one plan at a time, and never while the local live
tier boots labs, since here the two share a hypervisor.

**The phase is done** when the conformance suite passes on both drivers; on the cluster a
fixture twin is created through the API over TLS by the CLI from a workstation, stepped
through every step fixture with `twin verify` after each and the burst held, and destroyed
leaving nothing by its label; the core's pod killed at each phase boundary of a create and
of a step, during an apply and during a destroy, resumes to the desired state or ends
`diverged` as designed; a node replaced behind the core's back is restored without waiting
for the resync; and every behaviour the driver, the Lease and the store rely on is
recorded for the versions they run on.

**Left to the builder.** The module layout (`fylgja_core.clabernetes`,
`fylgja_core.object_store`, `fylgja_core.lease`, or otherwise) and `deploy/`'s; how the
build copies `formats/`; the environment's allow-list; the object keys beyond the rules
above; which pod changes `events` drops; the watch reconnect's backoff and when it gives up;
the pod's probes, which add no route to API 1; the role's exact rules; what a missing binary
answers through `exec`; the wording of each new refusal; and how the conformance harness is
parametrised.

## Phase 7: many twins (settled 2026-11-08)

Phase 7 runs several twins at once on each driver: three on the development host, five on
the three-server cluster. The orchestrator is the client that makes it so, one twin per open
proposed change, and the core's part is to admit what fits, refuse what does not with a
reason, and keep each twin's runs honest while the others run. It is built against the seam
as phase 6 left it, with one call added.

**What the phase is for.** The requirement is about five concurrent twins of tens of nodes
on a 2–3-node cluster. The loop was built for it: a queue keyed by twin, a bounded pool of
workers, one run a twin ([D-023](decisions.md#d-023)). What has never been exercised is the
rest. An admission that knows how much room the runtime has, so that a sixth twin is refused
in a second rather than scheduled into pods that never start; and the places five twins
share inside one core, gNMI's read threads, the node HTTP client, the step's and the
deploys' waits, and containerlab's post-deploy on one host, so that a verdict never says a
twin is wrong when the core was merely busy. The phase settles the first, builds the second,
and proves both with one scenario of the conformance suite, run on each driver.

**What is settled before code.**

- **Capacity is read from the runtime, never a budget the site declares**
  ([D-073](decisions.md#d-073)). At `admit` the driver reads the runtime: on clabernetes each
  host's allocatable CPU and memory less the effective request of every pod on it that has
  not ended, as the scheduler computes it ([D-077](decisions.md#d-077)), whoever owns the pod (clabernetes' and k3s's own
  pods, the core's, anything else the cluster runs), read on 2026-11-08
  ([verified-facts.md](verified-facts.md)); locally the kernel's available memory and the
  CPU count. Off that reading comes the **pending** demand: for each twin already
  admitted, its recorded demand less what the runtime already holds for it (its pods'
  requests on the cluster; locally nothing once every container of its lab runs, since the
  kernel's figure counts them, though a node grows for about a minute after it starts and
  that minute is uncounted, one twin at a time under the deploy lock), floored at zero, so that five twins admitted in one second do not
  each see the same free room. A twin **fits** when its demand fits the free sum less the
  pending demand, CPU and memory each, and each of its nodes fits the roomiest host; the
  scheduler places exactly, and admission only keeps the core from asking for what cannot
  be placed. A step is admitted on the demand it adds over the deployment the twin holds
  ([D-049](decisions.md#d-049)), as before, and on its sum alone
  ([D-077](decisions.md#d-077)). The refusal, `admission.capacity`, names each
  shortfall: what the twin needs, what the reading found free and pending, or the node no
  host can take. Nothing is queued: a twin that does not fit ends `rejected`, and the
  orchestrator asks again.
- **The allocation records the demand** ([D-073](decisions.md#d-073)). `admit` writes
  `demand` (nodes, CPU, memory) into the allocation beside the driver's own members, on both
  drivers, and a step's admission answers the allocation the twin holds with `demand`
  refreshed to the target's, which the loop now records at `admitted` for a step as it does
  for a create (today it drops a step's answer). So the pending demand is read from the twin
  records the loop already hands `admit`, and no store call is added. A step refused or
  cancelled before `applied` leaves the target's demand recorded while the twin runs the old
  deployment: the pending sum then over-counts that twin, by at most its own demand, until
  its next step. Conservative, and accepted.
- **The seam's eleventh call, `capacity`** ([D-073](decisions.md#d-073)): the reading above,
  as `admit` would take it now, with every admitted twin's pending demand; `admit` is written
  over it. The clabernetes reading lists the cluster's nodes and every pod through the Kube
  protocol, and the core's ClusterRole gains the rule for nodes; the local reading is two
  kernel files, the CPU count and one `docker ps` by label.
- **A client may look before it asks** ([D-076](decisions.md#d-076)). `GET /v1/capacity`
  answers the running driver's reading: each host's total and free CPU and memory, the
  pending demand and the count of twins admitted, with when it was read. The CLI shows it as
  `fylgja-core capacity show` ([D-079](decisions.md#d-079)). A dry run of the twin stays the way to ask whether this twin fits:
  its 422 carries the shortfall the create would.
- **Contention becomes waiting, never a verdict** ([D-075](decisions.md#d-075)). The sixteen
  gNMI read threads stop being one process-wide pool five twins race for: each twin's verify
  has a share of its own, the claim of one read per address staying global, so a node is
  reported unread only when it did not answer within its budget, never because another twin
  held the threads. Where a twin's own share still runs out, the node stays
  `verify.node.unread` and the verdict `failed`, as [D-051](decisions.md#d-051) has it, and
  the orchestrator asks again: the core does not wait past the budget. The push and the
  readiness wait each make a node HTTP client of their own per call, so no shared limit
  binds them; what five twins pushing together do to the host's connections is read and
  recorded, and nothing is bound unless the reading shows a need: it was read for three twins
  on the local run, and nothing is bound ([D-078](decisions.md#d-078)). The worker pool's default
  rises from four to eight, so that five twins
  created together each hold a worker through an apply with room beside. The step's wait and
  the deploys' budgets are measured on the many-twins run and widened where it shows them
  short, each a fact; none is shortened. None was short, and none was widened
  ([D-078](decisions.md#d-078)).
- **The local driver deploys one lab at a time** ([D-074](decisions.md#d-074)). Two labs
  deploy together without harm ([verified-facts.md](verified-facts.md), "Two labs at once"),
  and two live tiers booting eight SR Linux nodes between them took the host to a load of
  about 33 and crashed `sr_cli` in containerlab's post-deploy
  ([verified-facts.md](verified-facts.md), "Under memory pressure its own `sr_cli` can
  segfault", the 2026-11-03 reading). Admission
  still admits as many as fit, and every other phase runs beside, but `containerlab deploy`
  runs under one lock in the driver, its wait for the lock outside the deploy's budget, so
  a third twin's nodes boot after the second's. Destroys are not held: a destroy during
  another twin's deploy is what [D-055](decisions.md#d-055) already handles; the one deploy a
  destroy makes, of a twin with residue and no lab, is an apply and takes the lock
  ([D-077](decisions.md#d-077)). On clabernetes
  the scheduler spreads the boots over the hosts, and nothing is held.
- **Scheduling at the packages' requests** is exercised, not changed: `plan` already writes
  every node's requests into the Topology ([verified-facts.md](verified-facts.md), "The
  Topology's requests are by node name"), and the many-twins scenario records where the
  cluster placed fifteen pods at 0.5 CPU and 1.5–2 GiB each, which closes the open question
  the multi-host stage left ([open questions](decisions.md#open-questions)). Requests alone,
  never limits.
- **The many-twins scenario** joins the conformance suite, written once over both harnesses:
  the harness's count of twins created together (three locally, five on the cluster, from
  the `three-node` and `mixed` fixtures), each stepped once and verified while the others
  run, each step's final verdict and the suite's settled `twin verify` free of
  `verify.node.unread` (the suite's 30 s tolerance for a Service without its endpoint after
  a step stays, being the cluster's and not contention's); the capacity read before, during
  and after, agreeing with the refusal in its hosts and in its sign (free less pending below
  the refused twin's demand), never to the unit, since pods start between two readings; one
  twin that does not fit, refused at admission with the shortfall named, and its dry run
  refused alike; every twin destroyed, leaving nothing by its label.
- **Formats touched**, each in the change that builds it: deployment 1 and twin record 1
  (the allocation's `demand` member, on both drivers), API 1 (`GET /v1/capacity` and its
  schema), the server's settings (`FYLGJA_WORKERS`'s default), and the rule catalogue
  (`admission.capacity` filed by both drivers, with each shortfall it names). The
  deployment's `demand` keeps its three sums: the per-node figures live in the rendered
  Topology and in the packages the fit rule reads, which answers the open question in
  [formats/README.md](../formats/README.md#still-open).
- **Logging** stays as phase 4 set it. A refusal's log line carries the shortfall, and names
  no host beyond what the runtime calls it.

**Non-goals.** A queue or a priority among twins waiting for room; preemption; a declared
capacity budget or a quota a setting sets; scheduling constraints beyond requests (affinity,
spread, taints); limits on a pod; disk, ephemeral storage, image bandwidth or LoadBalancer
addresses as capacity; the orchestrator's own retry policy (phase 8); a core or a store that
survives its host's drain; the Lease's open questions; the flows beyond one burst; the
`hardware` driver's capacity. **Anti-goals**, each a failure even if the code works: a
verdict that says a twin is wrong when the core was busy; a twin held inside the core
waiting for room; an admission that counts twins and not the cluster's other pods; a refusal
whose numbers the capacity read would not show; a scenario that passes on one driver by
branching on its name; a host name or an address in the tree.

**Four plans, each a branch and a pull request useful on its own, in this order:**

1. **Capacity behind the seam** ([D-073](decisions.md#d-073)): the pure fit rule (a reading,
   a demand, the shortfalls), the allocation's `demand` and a step's refresh of it, the
   seam's `capacity` and `admit` over it on both drivers, the local reading and the
   clabernetes reading over the Kube protocol and its fake, the ClusterRole's rule for
   nodes; the two formats' descriptions and the rule catalogue; pure tests over readings
   taken from the cluster on 2026-11-08, and a cluster-tier test that reads the live cluster
   and agrees with `kubectl describe node`.
2. **The capacity read on API 1** ([D-076](decisions.md#d-076)): the route and its schema,
   the client and `fylgja-core capacity show`; the pure API tests; the dry run's 422 carrying the
   shortfall.
3. **Under load** ([D-074](decisions.md#d-074), [D-075](decisions.md#d-075)): the read
   threads a twin's own, `FYLGJA_WORKERS`'s default, and the local driver's one deploy at a
   time; pure tests of each; a live test of three labs created together locally, their
   host's load read and recorded. That test pushes nothing, so the connections were read in
   plan 4 ([D-078](decisions.md#d-078)).
4. **The many-twins scenario** in the conformance suite, run on the local driver and on the
   cluster: the count from the harness, the fixture that does not fit, the placement read on
   the cluster, and the waits measured and widened where needed, each a fact (none was). It
   closes the phase.

Plans 1 and 3 are independent of each other; 2 follows 1; 4 follows all. Live runs are one at
a time: plan 3's live test and plan 4's two runs never share the hypervisor.

**The phase is done** when the conformance suite, with the many-twins scenario, passes on
both drivers: on the cluster five twins created together all reach Ready, each is stepped
once and verified while the others run with no node unread, a twin that does not fit is
refused at admission with the shortfall named and the capacity read agrees with it in its
hosts and its sign, and all five are destroyed leaving nothing by their labels; locally three twins the same; and every
behaviour the reading, the threads, the lock and the waits rely on is recorded for the
versions they run on.

**Left to the builder.** The module layout (`fylgja_core.capacity`, or otherwise); the
capacity document's exact members within the rule above; the per-twin thread count and how
an idle twin's share is dropped; where the local deploy lock lives and what a resume's deploy
does under it; the fixture that does not fit (a bundle of many nodes, or a node no host can
take) and how the harness gives the count; the exact Kube calls and the fake's shape; the
wording of each refusal; and which waits the measurements widen.

## Phase 8: the Infrahub reader and the example orchestrator (settled 2026-11-09)

Phase 8 is the cut-over, and it is the first phase that is mostly not the core's. Someone
who already runs Infrahub takes two things from this repository and runs them unchanged:
the core, and a library that reads their Infrahub into a blueprint. They join the two with
the orchestration platform they have, or with code of their own. To show them how, the
repository carries a third thing they read once and then replace: an example orchestrator
that rehearses a proposed change on a twin and posts the report back. The prototype in the
archived repository is the reference for behaviour, and none of its code moves.

**What the phase is for.** Three pieces, held to three standards
([D-081](decisions.md#d-081)). The core stays as phases 4 to 7 built it. The **Infrahub
reader** is held to what a production workflow needs: it must not hand over a twin that is
quietly not the network, it must install into a platform it does not own, and it must
survive an Infrahub upgrade without a rewrite. The **example** is honest on its main path
and on plain failures, and is not hardened; what it must be is easy to take apart, by
someone with another workflow engine and, later, by a NetBox reader. The phase also retires
the Go core and moves Infrahub's registration here ([D-005](decisions.md#d-005)).

**What is settled before code.**

- **Three pieces, and imports that run one way** ([D-081](decisions.md#d-081)).
  `fylgja-core` in `core/`; `fylgja-infrahub` in `readers/infrahub/`; `fylgja-orchestrator`
  in `orchestrator/`. What Infrahub fetches (the two checks, the stage kind, the queries and
  the template) and the development seed are in `infrahub/` at the root, with `.infrahub.yml`
  beside it ([D-091](decisions.md#d-091)). The reader imports the core's model and
  client and nothing of the example; the example imports the reader, the core's client and
  model, and Prefect; the core imports neither. A test over imports holds each line. Both
  are written new, with the prototype as the reference.
- **The reader gives a blueprint or the faults, and never guesses**
  ([D-082](decisions.md#d-082)). It takes a connection, a branch, a time, a scope and a
  reader document. It is read-only. Every list is counted against the total Infrahub
  answers, and every scoped device has its configuration artifact, ready and matching its
  checksum; a gap is an error and no blueprint, or a fidelity row. A device whose intent, at
  the time read, is newer than its configuration is refused by name with the remedy (how the
  two are told apart is the prototype's rule, read again in plan 2 before it is built; as
  built it reads every node the configuration renders from, by stamps and by events,
  [D-089](decisions.md#d-089)); the
  one part of that rule that knew a proposed change is an optional time the caller gives,
  `generated_since`. No read is pinned at a time from the reader's own clock, and `head`
  answers the first instant after a branch's latest write. The same read gives the same blueprint id. The
  schema is checked first, and the first version requires the OpsMill DCIM library, told by
  the structure of the kinds its mapping reads, since an instance names no commit
  ([D-089](decisions.md#d-089)). The reader knows no stage, proposed change, twin or workflow
  engine.
- **The reader document** ([D-082](decisions.md#d-082)) holds what Infrahub's schema cannot:
  which manufacturer and platform pair is which platform package, the name of the artifact
  that holds a device's configuration, and whether probes are read. It holds no address and
  no credential, which are `FYLGJA_INFRAHUB_ADDRESS` and `FYLGJA_INFRAHUB_TOKEN`
  ([D-042](decisions.md#d-042)).
- **Plain HTTP, stated versions, and tests against a real Infrahub**
  ([D-083](decisions.md#d-083)). The reader uses httpx and no SDK: the prototype used one
  SDK call and undid two of its habits, and the SDK's pin on `whenever` holds Prefect at
  3.8.8 in any environment that has both. All contact with Infrahub is in one transport
  module, with every GraphQL document a file in one directory. The reader's README states
  the Infrahub versions its contract tier passed on, and the reader warns at connect outside
  them. Nothing is tested over recorded answers ([D-034](decisions.md#d-034)): the pure tier
  holds the mapping over rows built in the tests, and the contract tier everything that
  meets Infrahub, on a seeded instance at a version a make target takes. Infrahub is seeded
  by data files and a short script; the prototype's Go tool is not carried.
- **What an integrator installs and calls** ([D-084](decisions.md#d-084)). `fylgja-core`'s
  base install becomes the model and the client (PyYAML, jsonschema, httpx and referencing,
  which `schemas.py` imports directly, as ranges, [D-090](decisions.md#d-090)), and the
  server's libraries an extra,
  `fylgja-core[server]`, pinned exactly as now.
  Following the run a write started, to its verdict, moves from the CLI into the client
  library. Nothing is published; each of the three distributions carries the formats its own
  code reads and is installed from its wheel into an empty environment. Python 3.14 stays the floor. API 1 does not change.
- **The example is three layers** ([D-085](decisions.md#d-085)). A **rehearsal library**
  (plan, create, step, rehearse, the documents, the report) that imports the core's client
  and model alone. An **Infrahub change source** behind a seam of four calls: the change a
  trigger names, its stages in order, a stage read, the report posted with its status. And
  an **edge**: two Prefect deployments, the commands, and Infrahub's two checks. A stage's
  pin is read by its source alone, and the library assumes neither that a stage can be read
  later, nor a review object, nor a reliable trigger, nor a stored verdict, nor a comment,
  nor a stored artifact, so that NetBox is not ruled out
  (its documentation alone was read, and no running NetBox).
- **Prefect at the edge alone** ([D-085](decisions.md#d-085)). `stage-plan` and
  `twin-rehearse` are deployments, since Infrahub's checks start them over HTTP, wait, cancel
  and read their document, which Prefect 3.9.2 gives a caller with httpx alone
  ([verified-facts.md](verified-facts.md), "Prefect 3.9.2"). All six of the prototype's
  capabilities stay; the rest are commands that call the library in their own process, with
  no Prefect. After a cancel or a flow's time limit the rehearsal library asks the core to
  delete the twin, the one request that also cancels the run in flight, waits for nothing and
  raises again; the flow files no document then ([D-092](decisions.md#d-092)), and a
  run that ends with no document is concluded by the check from the run's state.
- **A stage mark names its branch** ([D-088](decisions.md#d-088)). Infrahub runs a proposed
  change's checks when it is created, a draft or not, and on a re-run; leaving draft starts
  nothing ([verified-facts.md](verified-facts.md), "Infrahub 1.11.11"). So that marks can be
  seeded before the maintainer opens the proposed change, which is creating it in
  Infrahub's UI (the maintainer, 2026-11-09), `FylgjaStage` names its branch as text and has
  no relationship to a proposed change. A change's stages are the branch
  point, the branch's marks in order of their time, and the head. A draft is not rehearsed:
  `fylgja-twin` passes over one, and `fylgja-step` plans it ([D-093](decisions.md#d-093)).
- **The rehearsal** ([D-086](decisions.md#d-086)). One twin a rehearsal, named from the
  change and the run. At its start a rehearsal deletes every other twin named for its
  change, and one left under its own name, each read until it is gone
  ([D-092](decisions.md#d-092)), so the newest stands, and at its end only its own. Plan
  every stage; look, with a dry run of each; create the baseline; settle it by asking verify
  again until it holds or a fixed budget passes; step, restarts allowed, and verify each
  later stage, a failure the baseline did not have being the change's; stop at the first
  stage that fails; destroy
  on every path; write the document, render the report, post it. A stage whose bundle is
  unchanged is skipped only while the twin is Ready. A rehearsal ends `passed`, `failed`,
  `not_rehearsed` or, where it was stopped before anything could be said of the change,
  `stopped` ([D-092](decisions.md#d-092)).
- **Phase 7's two questions** ([D-086](decisions.md#d-086), [D-076](decisions.md#d-076)).
  `admission.capacity` stays "ask again": a rehearsal refused for room ends **not
  rehearsed**, a status beside failed, and nothing is retried; asking again is a re-run of
  the checks, or an integrator's platform's (confirmed by the maintainer, 2026-11-09). The example looks before it asks with the dry
  runs, and reads `GET /v1/capacity` when one is refused, to show the room in the report.
- **What the example leaves out** ([D-086](decisions.md#d-086)): any reclaim beyond the
  twin's name, a deadline computed from the packages, a retry on a busy runtime, a bound on
  how many rehearsals run at once, and loss across a step.
- **The report** ([D-087](decisions.md#d-087)). Its heading is the verdict and its first
  sentence the cause. One table of five columns: the stage's number, its label, what changed
  in words, the result, verify's count. Each failure with its message; what the twin does
  not model and what was already failing, in plain words; the wait only when it expired; no
  loss. It says when the stages were read and that fidelity is asserted, not measured. It is
  a thread of two comments, the summary and the detail, each within Infrahub's 4,092 bytes.

**The formats touched.** Three new formats, each one current version in `formats/`: the
**reader document**; and the example's two documents, the **plan** and the **rehearsal**,
every field of which the report, a check or a command reads
([Constitution XII](constitution.md#xii-every-field-earns-its-place)). Each wheel carries
the formats its own code reads ([D-084](decisions.md#d-084)). API 1, blueprint 1 and
findings 1 do not change; findings 1's `loss` stays, with no consumer until the flow is
built ([D-087](decisions.md#d-087)). Two Infrahub schemas ship beside the code that reads them and
are no format of Fylgja's: `FylgjaProbe` with the reader, `FylgjaStage` with the example.
`formats/README.md` gains the three, and the reader's `rules.md` its rule ids.

**Non-goals.** A NetBox reader or change source; a schema other than the DCIM library, or a
mapping a user can change; loss across a step; a hardened orchestrator; a published
package; a Python floor below 3.14; byte-compatibility with anything the Go core or the
prototype wrote; a label naming the core that owns a twin, which two cores on one cluster
would need. **Anti-goals**, each a failure even if the acceptance run passes: a valid
blueprint of less than Infrahub holds, or of a configuration older than its intent; a reader
that imports Prefect or knows a stage, a proposed change or a twin; a reader that brings the
core's server or a pin its host platform cannot meet; rehearsal logic that names Infrahub or
Prefect; the same read giving two blueprint ids; a test that passes on a recording after
Infrahub changed; a token in a blueprint, a finding, a log line or the tree.

**What is not yet read.** The entries assert of Infrahub and Prefect only what
[verified-facts.md](verified-facts.md) records for the versions named. What the code will
lean on beyond that was read on Infrahub 1.11.2 in the archived repository, or not at all,
and is read at the start of the plan that needs it; where a reading differs from what an
entry supposes, the entry is restated at the landing. For plan 2: an artifact's status,
checksum, storage and content, at a past time too; the intent stamps and the branch's
events; Infrahub's own account; a branch's latest write; how the DCIM library's commit is
told; and whether the schema a pinned read is answered through is the branch's present one.
For plan 5: a proposed change found by its source branch, with its draft flag; its artifact
validation, and what a read meets while that validation still runs; the time a branch was
cut and what a rebase does to it; a mark's time where `as_of` is absent; a check's timeout,
environment and message; Infrahub's task workers reaching Prefect on the host; filing a
document from a cancelled flow; and how a thread renders. For the landing: a registration
read from GitHub. *As built (2026-11-12):* each reading listed for plans 2 and 5 was taken on
Infrahub 1.11.11 and Prefect 3.9.2
([verified-facts.md](verified-facts.md), "Infrahub 1.11.11" and "Prefect 3.9.2"), two of them
in plan 6's acceptance runs: a task worker reaching Prefect on the host, and how a thread
renders, which the maintainer read. Where a reading differed from what an entry
supposed, the entry is restated: the stale rule, the pin and the schema check in
[D-089](decisions.md#d-089), what the task workers are given in
[D-091](decisions.md#d-091), the clean-up after a cancel in [D-092](decisions.md#d-092), and
the account's permissions and the head's read in [D-093](decisions.md#d-093). A registration
read from GitHub was not read; it and what else the phase left unread are among the
[open questions](decisions.md#open-questions).

**Six plans, each a branch and a pull request useful on its own, in this order:**

1. **The base install and the client's following** ([D-084](decisions.md#d-084)): the
   `server` extra and the ranges; the test that the model and the client import nothing of
   it; the image, `make venv` and the wheel check on the extra, and a wheel check of the
   base alone; the client's call that follows a run, the CLI moved onto it; pure tests.
2. **Infrahub on the development host, and its seed** ([D-083](decisions.md#d-083)): the
   published Compose file at a stated version under `local/`, behind make targets that take
   the version; the DCIM library at its commit; the registration read from the main
   checkout's `.git` directory, mounted ([D-091](decisions.md#d-091)),
   with the configuration template and its artifact definition; the fixture network as data
   files, and the script that makes a branch and its staged edits, each with artifacts that
   are ready and its time kept. It begins with its readings, above.
3. **The reader** ([D-082](decisions.md#d-082), [D-083](decisions.md#d-083)): the transport,
   the schema check, the read and its mapping, completeness, the stale rule, `head`, the
   reader document and its format, the `FylgjaProbe` kind and its seeded objects, the
   command, `mapping.md` and `rules.md`; the pure tier; the contract tier on plan 2's
   Infrahub; the wheel check of `fylgja-infrahub`.
4. **The rehearsal library** ([D-085](decisions.md#d-085), [D-086](decisions.md#d-086),
   [D-087](decisions.md#d-087)): the seam's types, the plan, the create, the step and the
   rehearsal over a fake change source and the core's own server on its fake runtime, as the
   core's pure tier runs it, the main path and each plain failure; the two documents and
   their formats; the report, tested by what it says.
5. **The Infrahub change source and the edge** ([D-085](decisions.md#d-085),
   [D-088](decisions.md#d-088)), beginning with its readings, above: the stage kind, and the
   seed's marks and proposed change; the proposed change found, its stages, its
   `generated_since`, the thread posted; the two deployments and the clean-up after a
   cancel; the commands and the record; the two checks. What they run on: a development
   Prefect server and runner behind make targets, where Infrahub's task workers reach them,
   the override that gives the workers the address and the credential, the example's
   Infrahub account, and its token of the core's. Contract tests against plan 2's Infrahub,
   and one that serves the two deployments on a real Prefect and starts, cancels and reads
   them as a check does; `docs/integrating.md`.
6. **The acceptance run and the cut-over**: the seeded change rehearsed through Infrahub's
   own check on the local driver and on the cluster, with Infrahub, Prefect and the runner
   on the development host both times, reaching the cluster's core over TLS with its CA; the
   documents that still say the orchestrator lives elsewhere corrected, and the Go core's
   retirement recorded. It closes the phase. Pointing the registration at this repository on
   GitHub needs a push, and is the landing's.

Plans 1 and 2 are independent of each other; 3 follows 2 and, for its wheel check, 1; 4
follows 1 and may run beside 2 and 3; 5 follows 3 and 4; 6 follows all. Live runs are one at
a time: plan 6's two runs never share the hypervisor with another live run, and Infrahub,
4.46 GiB when read on the development host (a derivation, the sum of its containers'
memory; [D-091](decisions.md#d-091)), is stopped whenever the live tier or the conformance
suite runs on the development host.

**The phase is done** when the maintainer has watched this: a change is seeded on a branch
in Infrahub, with its marks; the maintainer opens the proposed change, which starts the
rehearsal with nothing else done by hand; and the maintainer reads the rehearsal's report on
the proposed change (the maintainer, 2026-11-09). Beside it: the run is made once
on the local driver and once on the cluster; the reader's contract tier passes on the
Infrahub version built against, with the same read twice giving one id; each of the three
distributions installs from its wheel; and every behaviour of Infrahub and Prefect the code
relies on is recorded for the versions it runs on. *Done on 2026-11-12*
([D-094](decisions.md#d-094); "Sequence", item 8).

**Left to the builder.** The module names and the exact signatures of the reader and the
seam; the reader's rule ids, the prototype's kept where the meaning is unchanged; the reader
document's and the two documents' members, each with its consumer; how a twin's name is made
from a change within 40 characters; the settle budget and the rehearsal's one time limit;
how the stale rule is built from the readings of plan 2, and what it does where a reading
differs from 1.11.2's; how the example's account is made and given its three permissions,
which as built are four ([D-093](decisions.md#d-093));
the check's timeout above the time limit; the wording of each
finding and of the report within the form above; and where the development Compose files
and the seed's data live, which is `infrahub/dev/`, `infrahub/seed/` and, for what a run
makes, `local/infrahub/` ([D-091](decisions.md#d-091)).

## Phase 9: the NetBox reader and the example's NetBox change source (settled 2026-11-12)

Phase 9 gives someone who runs NetBox what phase 8 gave someone who runs Infrahub: a
library that reads their source into a blueprint, and the example orchestrator rehearsing a
change of several steps and filing its report on the change. It is as close to phase 8 as
NetBox allows and no closer: "complete parity isn't a reasonable requirement" (the
maintainer, 2026-11-12). On the community edition a change is a branch of the branching
plugin and nothing more. There is no proposed change, no check that waits for an answer, and
no read of a branch as it stood earlier. So a step is read when it exists, a tag on the
branch asks for the rehearsal, and the report is a journal entry on the branch. The emphasis
is the demonstration: a script seeds the change, and how an engineer authors a change of
several steps in NetBox is a later phase's, "once the concept is proven" (the maintainer,
2026-11-12).

**What the phase is for.** Two pieces, at the two standards of
[D-081](decisions.md#d-081). The **NetBox reader** is held to what a production workflow
needs, as the Infrahub reader is: it must not hand over a twin that is quietly not the
network, it must install into a platform it does not own, and it must survive a NetBox
upgrade without a rewrite. The **NetBox change source** is the example's, honest on its
main path and on plain failures, and not hardened. The core stays as built. The rehearsal's
logic, the report's form and the two Prefect deployments stay as phase 8 built them: the
phase is the test of phase 8's seam, and each place it has to bend is named below, or is a
finding entered at the landing. *As built (2026-11-13):* two bends were found beside those
named below. The NetBox source puts an empty line before each list of the entry it files,
NetBox rendering a list only so; and the report's restated sentence grew the lines an Infrahub
summary always keeps, from at most 987 bytes to at most 1,079 of its 4,092
([D-100](decisions.md#d-100)).

**What is settled before code.**

- **A second reader, beside the first and sharing nothing with it but the core's model**
  ([D-095](decisions.md#d-095)). `fylgja-netbox` in `readers/netbox/`, the package
  `fylgja_netbox`, a library with a command of its own. It imports the core's base install
  and httpx; it imports nothing of the Infrahub reader or of the example, and a test over
  imports holds that. No library common to the two readers is made.
- **The reader gives a blueprint of a branch as it stands, or the faults, and never
  guesses** ([D-095](decisions.md#d-095)). It takes a connection, a branch or none for
  `main`, a scope and a reader document; a branch's name that is empty or whitespace alone is
  refused before any request ([D-098](decisions.md#d-098)). It takes no time: NetBox reads
  none. It writes nothing to NetBox, though its token must be one that may write, NetBox
  refusing a render otherwise. Every list is read over REST and counted against the `count`
  NetBox answers for it, GraphQL answering no total ([verified-facts.md](verified-facts.md),
  "NetBox 4.7.5 with netbox-branching 1.2.3"). The same state read twice gives the same
  blueprint id. NetBox's version is read first, and the reader warns outside the pairs of
  NetBox's version and the plugin's its contract tier passed on, a NetBox that names no plugin
  among them ([D-099](decisions.md#d-099)); a branch asked of a NetBox without the plugin is
  refused.
- **A device's configuration is what NetBox renders for it at the read**
  ([D-095](decisions.md#d-095)): one `render-config` request a scoped device, under the
  branch's header, its text taken verbatim
  ([Constitution IV](constitution.md#iv-fylgja-never-renders-configuration): NetBox renders,
  Fylgja does not). A device with no template, a template that fails, and an empty render
  are each an error naming the device, and no blueprint; and so, as built, are a render
  NetBox does not call `text/plain` or that is no UTF-8 text, and one answered any other
  status, 404 among them, which NetBox answers an account without the `render_config` grant
  ([D-098](decisions.md#d-098)). Nothing is stored between an edit
  and a render, so there is no configuration older than its intent, and the Infrahub
  reader's stale rule has no counterpart here.
- **A read is of one state, or refused** ([D-095](decisions.md#d-095)). A read is many
  requests and NetBox gives them no common instant. The reader takes the latest id of the
  changelog it reads from, `main`'s or the branch's, before its first list and after its
  last render, and a read the changelog moved under is refused with the remedy: read again.
  Rows of a kind no read reads do not count, a journal entry's first among them: a mark or a
  report written during a read of `main` adds a row to `main`'s changelog.
  This is the reader's guard against the quietly wrong twin, in the place the stale rule
  holds in the Infrahub reader. As built ([D-098](decisions.md#d-098)) the latest id is not
  the whole bracket: a sync was read to change what a branch reads and to add no row to
  either changelog. So the rows between the two ids are listed and held to their count; the
  rows at or below the open's id are counted at the open and at the close, for a row of a
  lower id that commits late; and a branch's own row is read again at the close, where one
  gone, no longer `ready` or synced refuses the read. The kinds that do not count are two, a
  journal entry's and the branch object's own, and only above the open's id. A request
  answered 400 after the open, as under a branch deleted or syncing, is weighed at the close.
- **The reader document** ([D-095](decisions.md#d-095)), a new format `netbox-reader-1`,
  holds what NetBox cannot: which manufacturer and platform pair is which platform package,
  and where probes are declared, or that none are read. It names no artifact, there being
  none. It holds no address and no credential, which are `FYLGJA_NETBOX_ADDRESS` and
  `FYLGJA_NETBOX_TOKEN` ([D-042](decisions.md#d-042)).
- **Probes are a configuration context** ([D-095](decisions.md#d-095)): one the reader
  document names, inactive, so that no device's rendered context takes it, whose data is a
  probe declaration ([`probes-1`](../formats/probes-1.schema.json)). One left active is an
  error, `probe.context.active` ([D-098](decisions.md#d-098)). NetBox needs no schema
  of Fylgja's and no further plugin.
- **Plain HTTP, stated versions, and tests against a real NetBox**
  ([D-096](decisions.md#d-096)). httpx and no client library of NetBox's; all contact in one
  transport module. The README states the versions of NetBox and of the branching plugin
  the contract tier passed on. Nothing is tested over recorded answers
  ([D-034](decisions.md#d-034)): the pure tier holds the mapping over rows built in the
  tests, and the contract tier everything that meets NetBox, on a seeded instance at a
  version a make target takes. That instance is netbox-docker at a stated version with an
  image that adds the plugin, under `local/`, seeded by a script over REST with the fixture
  network the Infrahub seed holds. As built its Compose project has a network of its own, a
  documentation range the override names, off the local driver's lab pool, which Docker had
  given it whole, so that the driver found no subnet of the pool free for a twin's lab while
  NetBox was up; `make netbox-up` recreates a standing network of another subnet, the volumes
  kept. And NetBox was pinned at 4.7.5, two
  days old when it was chosen, on the maintainer's word ([D-099](decisions.md#d-099)).
- **A change is a branch, and its stages are `main`, its marks and its head**
  ([D-097](decisions.md#d-097)). The first stage is `main` as it stands when the rehearsal
  reads it, the last is the branch as it stands then, and between them are the branch's
  marks in the order they were written.
- **A mark is taken when the step exists** ([D-097](decisions.md#d-097)), since the branch
  cannot be read at that step later. A new command of the example, `stage mark`, reads the
  branch through the reader, gives the blueprint to the core, which keeps it by its id
  ([Constitution IX](constitution.md#ix-state-lives-behind-one-store-no-database)), and
  writes a journal entry on the branch naming the mark's label, that id, the scope it was
  read under and when. A read that is refused writes no mark. A mark's blueprint is read
  back from the core by its id, and everything else of it from its entry, since the core
  keeps the envelope of whoever first gave it that intent. The example keeps no store of its
  own for marks: they are NetBox's, and the blueprints the core's. So a mark belongs to the
  core it was given to, and a change is rehearsed through the core it was marked through. As
  built a mark is held by its blueprint's id: the source reads it from whichever core the
  rehearsal runs through, so by the code a core given a blueprint of that id serves the mark
  too, which no run read, and one that holds none refuses the stage, `mark.unheld`. A change
  is seeded once for each core, on a branch of its own ([D-100](decisions.md#d-100)).
- **A tag on the branch asks for the rehearsal** ([D-097](decisions.md#d-097)). An event
  rule on the branch, conditioned on the tag, sends a webhook whose body NetBox renders, and
  which starts the `twin-rehearse` deployment over Prefect's own API with the branch's name.
  No service of the example's stands between them. The edge takes the tag off before it calls
  the library, by one call that it alone asks of a source and Infrahub's answers by doing
  nothing. The request is so used once, and a later edit to the branch object, its
  description or its tags, asks for nothing; setting the tag again asks again. The tag is
  held by NetBox's rule alone: a branch never tagged is never rehearsed by NetBox, which is
  the place a draft holds in Infrahub, and `twin rehearse` run by hand rehearses a branch
  tagged or not. As built ([D-100](decisions.md#d-100)) the source's call reads the tag and
  takes it off, and `twin rehearse` by hand goes through it and takes a tag off too. A branch
  that is not `ready` is refused before its tag is taken, so the tag stays and nothing is
  posted. In the runs read the tag came off 6.9 s to 15.9 s after it was set, and an edit of
  the branch object in that time asks again. The webhook names the deployment by its id, so
  the trigger is installed again after a new Prefect home.
- **The report is one journal entry on the branch** ([D-097](decisions.md#d-097),
  [D-087](decisions.md#d-087)), its kind the rehearsal's status: `success` for `passed`,
  `danger` for `failed`, and `warning` for `not_rehearsed` and `stopped`. It is one entry
  of the summary and the detail, NetBox having kept an entry of a megabyte whole. It gates
  nothing: "report is good enough" (the maintainer, 2026-11-12). As built the source puts an
  empty line before each list of the entry ([D-100](decisions.md#d-100)). The reports of
  the acceptance runs and their dry runs were 2,230 to 2,240 bytes, each of kind `success`,
  the one kind a rehearsal from a tag on a real driver was read to file; of the cluster's the
  maintainer read "The tables and lists render correctly" ([D-101](decisions.md#d-101)).
- **One edge, and its source a setting** ([D-097](decisions.md#d-097)).
  `FYLGJA_ORCHESTRATOR_SOURCE` names `infrahub` or `netbox`, and unset it is `infrahub`, so
  that phase 8's deployments run as they did. The chosen source's variables alone are
  required, NetBox's being `FYLGJA_NETBOX_ADDRESS`, `FYLGJA_NETBOX_TOKEN` and an optional
  `FYLGJA_NETBOX_CA`. A runner serves one source, and a Prefect server one source's runner,
  both sources' flows being served under the same two names. The two flows keep their one
  parameter, the branch. `stage-plan` stays a deployment and a command; NetBox starts only
  `twin-rehearse`. `stage mark` under `infrahub` is refused: there the operator writes the
  marks ([D-088](decisions.md#d-088)).
- **The seam bends in four places known now** ([D-097](decisions.md#d-097), on the seam and
  the edge as [D-092](decisions.md#d-092) and [D-093](decisions.md#d-093) built them). The
  library's sentences tell a reader to "run the checks again" and to "check the scope the checks run
  with", which are Infrahub's remedies: the words become the source's to give, by a member
  the seam gains, and the library names neither source. The report says the stages "were
  read at" one time and that later edits are not rehearsed, which is untrue of a mark read
  earlier: the sentence is made true of both sources, a mark's own time coming from its
  stage. The edge's source gains the call that takes a request. And the edge opens the
  source its setting names. The rehearsal's steps, its statuses and its two documents do not
  change. As built ([D-100](decisions.md#d-100)) the seam gains two members, not one,
  `again` and `scope_remedy`, the first used whole and as the end of a sentence of the
  library's; the call that takes a request is `claim`; a stage read earlier says its time in
  its `where`; and the edge's settings hold the chosen source's address, token and CA in
  fields that name no source.

**The formats touched.** One new format, `netbox-reader-1`, carried by the reader's wheel
([D-084](decisions.md#d-084)). Blueprint 1 does not change: the source envelope is the
reader's to write ([D-006](decisions.md#d-006)), and this reader's has no `at` and no schema
hash: its point in time
([Constitution VI](constitution.md#vi-intent-is-addressed)) is the changelog's id the read
was bracketed by, beside `observed_at`; of a branch that id is not the whole of it, a sync
moving neither changelog and the envelope carrying no `last_sync`
([D-098](decisions.md#d-098)). API 1, plan 1, rehearsal 1 and findings 1 do not change; if
building shows that one
must, the change is made in `formats/` in the same change and entered at the landing. No
schema is loaded into NetBox: a mark and the report are journal entries, the request is a
tag, and probes are a configuration context. `formats/README.md` gains the format, and the
reader's `rules.md` its rule ids.

**Non-goals.** How an engineer authors a change of several steps in NetBox, and any page,
button or script inside NetBox for it; a gate on the merge, which the plugin's merge
validators would give; the change-request layer of NetBox's paid editions, and NetBox Cloud;
Nautobot; a configuration rendered anywhere but by NetBox's `render-config`; virtual
machines, modules, virtual device contexts and a cable through a patch panel; a rehearsal
for each edit; a trigger delivered again when it is lost; a library shared by the two
readers; a client library of NetBox's; a published package. **Anti-goals**, each a failure
even if the acceptance run passes: a blueprint of a branch that changed while it was read; a
valid blueprint of less than NetBox holds, or with a device's configuration defaulted where
its render failed; a reader that writes to NetBox, or knows a stage, a mark, a tag, a
journal entry or a twin (the example's tag and its entries are meant: the reader's scope is
a tag on devices, and its bracket names the journal entry's kind among the rows that do not
count, by [D-095](decisions.md#d-095)'s own text); rehearsal logic that names NetBox,
Infrahub or Prefect; the same
state read twice giving two blueprint ids; a test that passes on a recording after NetBox
changed; a token in a blueprint, a finding, a log line or the tree; and phase 8's path
through Infrahub behaving otherwise than it did.

**What is not yet read.** The entries assert of NetBox only what
[verified-facts.md](verified-facts.md) records for the versions named. What the code will
lean on beyond that is read at the start of the plan that needs it; where a reading differs
from what an entry supposes, the entry is restated at the landing. For plan 1: a first start
on empty volumes, and the stack's memory, which the archived repository read at about
1.3 GiB on 4.7.4; a token provisioned for an account that is not the superuser, and the
permissions the reader's and the example's accounts need. For plan 2: whether a branch
reads what `main` gained after the branch's last sync; what a sync does to a branch's
changelog, and whether the latest id is enough to bracket a read through one; a list longer
than a page, and the largest page NetBox gives; a render of a device whose template reads
its configuration context, and of a template that renders nothing; what a render answers
for a device another request is editing; which kinds' rows no read reads, the journal
entry's beside them; and a cable whose ends are not two interfaces. For plan 3: how the API tells a branch
behind `main`; a branch that is merged or not ready, asked for its stages; Prefect's
`create_flow_run` taking NetBox's webhook as it is sent, from NetBox's worker to Prefect on
the host, and a deployment's id when Prefect's own store is made anew; a rule's condition
when a tag is removed by the flow itself; a webhook to an address that does not answer;
what an account that is no superuser reads of a webhook's headers; and how a journal entry
shows the report's table. *As built (2026-11-13):* each reading listed for plans 1, 2 and 3
was taken on NetBox 4.7.5 with netbox-branching 1.2.3 and on Prefect 3.9.2
([verified-facts.md](verified-facts.md), "NetBox 4.7.5 with netbox-branching 1.2.3" and
"Prefect 3.9.2"), but the largest page NetBox gives, which was not found: a `limit` of 5,000
answered all 135 rows of a list. Plan 4 began with a reading this paragraph gave it none of,
the local driver's lab pool held by NetBox's own network; it read a webhook's sending
refused its connection and not sent again once Prefect was back, and the report as the
Journal tab's page holds it, of which the maintainer said on the cluster's run that the
tables and lists render correctly. Where a reading differed from
what an entry supposed, the entry is restated: a sync, the bracket and the renders in
[D-098](decisions.md#d-098); the development NetBox's network and NetBox's pin in
[D-099](decisions.md#d-099); and a branch behind `main`, which no member of a branch tells,
and the webhook's headers, which both lesser accounts read in `main`'s changelog, in
[D-100](decisions.md#d-100). What the phase left unread is in the facts' "Not read" and among
the [open questions](decisions.md#open-questions).

**Four plans, each a branch and a pull request useful on its own, in this order:**

1. **NetBox on the development host, and its seed** ([D-096](decisions.md#d-096)):
   netbox-docker at a stated version under `local/`, the image that adds the plugin, and the
   plugin's configuration, behind make targets that take the versions; the accounts and
   their tokens' lines in `local/.env`; the fixture network on `main` as data and a script,
   the Infrahub seed's network, with a configuration template for it and the probes'
   configuration context; the tracked files under `netbox/`, as `infrahub/` holds
   Infrahub's. It begins with its readings, above.
2. **The reader** ([D-095](decisions.md#d-095), [D-096](decisions.md#d-096)), beginning
   with its readings: the transport, the version check, the read and its mapping, the
   count of every list, the renders, the bracket, the reader document and its format, the
   probes, the command, `mapping.md` and `rules.md`; the pure tier; the contract tier on
   plan 1's NetBox, the same state read twice giving one id among it; the wheel check of
   `fylgja-netbox`.
3. **The NetBox change source and the edge** ([D-097](decisions.md#d-097)), beginning with
   its readings: the source behind the seam, the change found by its branch's name, its
   stages, a mark written and read back, the tag taken off, the report filed; `stage mark`;
   the edge's setting and the source it opens; the remedy's wording moved to the source; the
   seed's change, the Infrahub seed's two staged edits, on a branch a script builds in steps
   and marks at each, which needs the core running; the tag, the event rule and the webhook
   made by a make target once Prefect and the runner are up, since the webhook's address
   holds the deployment's id, its credential from `local/.env`.
   Pure tests over a fake of NetBox's HTTP and the core's own server; contract tests against
   plan 1's NetBox, and one in which NetBox's own webhook starts the deployment on a real
   Prefect; `docs/integrating.md` gains NetBox.
4. **The acceptance run**: the change seeded and marked once through each core, a branch
   each, and rehearsed from its tag on the local driver and on the cluster, with NetBox, Prefect and the runner on the development host both times;
   phase 8's acceptance run made once more, on the local driver, to show the Infrahub path
   unchanged; and the documents that say Fylgja ships one reader corrected. It closes the
   phase. As made ([D-101](decisions.md#d-101)): what was rehearsed once more is the seed's
   proposed change, nobody creating one in Infrahub's UI; its results and its texts were
   phase 8's but for the sentence plan 3 restated, and its time about twice phase 8's. And
   the plan changed code, which this line does not name: the corrections plans 1 to 3 had
   parked for it, the development NetBox's network, and two behaviours of
   `scripts/netbox_dev.py` in its last fixes ([D-099](decisions.md#d-099)).

Each follows the one before it. Plan 3's pure tier may begin beside plan 2 once plan 0 has
fixed the reader's signatures. Live runs are one at a time, and NetBox and
Infrahub are both stopped whenever the live tier or the conformance suite runs on the
development host. As made, NetBox was up beside the local driver's twin in the acceptance
runs through its tag, its network off the lab pool ([D-099](decisions.md#d-099)), and up,
untouched, beside phase 8's rehearsal made once more ([D-101](decisions.md#d-101)).

**The phase is done** when the maintainer has watched this: a script builds a branch in
NetBox in steps and marks each; the branch is given its tag, by the script's last act or by
hand in NetBox; that starts the rehearsal with nothing else done by hand; and the maintainer
reads the rehearsal's report on the branch's journal in NetBox. Beside it: the run is made
once on the local driver and once on the cluster; the reader's contract tier passes on the
NetBox and plugin versions built against, with the same state read twice giving one id;
`fylgja-netbox` installs from its wheel, and the example's beside it; phase 8's rehearsal
through Infrahub still passes; and every behaviour of NetBox the code relies on is recorded
for the versions it runs on. *Done on 2026-11-13* ([D-101](decisions.md#d-101); "Sequence",
item 9). How each clause was met: on the local driver the maintainer watched the branch being
built, by their answer when asked, set its tag by hand and read "The journal includes the
rehearsal success report"; on the cluster the build's whole output was shown to them before
they set the tag by hand, which they ruled counts as their watching the branch being built,
and they read "The tables and lists render correctly" (the maintainer, 2026-11-13); each
tag started one rehearsal with nothing else done by hand, which ended `passed`. The NetBox
contract tier passed whole on NetBox 4.7.5 with netbox-branching 1.2.3, the reader's part
reading the same state twice to one id on `main` and on a branch. The wheels of the core,
of the Infrahub reader, of the NetBox reader and of the example were built and checked
outside the tree. Phase 8's seeded proposed change was rehearsed through Infrahub's own
check once more and passed, slower than phase 8 read it, and Infrahub's contract tier was
cited from the commit it last passed at, on the maintainer's word. The behaviours are in
[verified-facts.md](verified-facts.md), "NetBox 4.7.5 with netbox-branching 1.2.3".

**Left to the builder.** The module names and the exact signatures of the reader and the
source; the reader's rule ids, the Infrahub reader's kept where the meaning is unchanged;
the mapping's rows, which interface types are physical ports, and what is omitted with a
fidelity row; the reader document's members, each with its consumer; the source envelope's
members; the text of a mark's journal entry, which a person can read and the source parses,
and how an entry that is no mark is told from one; the tag's name; how the scope a mark was
read under is held to the rehearsal's; what a rehearsal says of a branch that is behind
`main`, within plan 3's reading; the accounts and their permissions; the wording of each
finding and of the report within the form of [D-087](decisions.md#d-087) and
[D-092](decisions.md#d-092); the names of the members the seam and the edge's source gain; how many times the source reads again a stage
refused for having moved; whether the example's wheel requires both readers or takes each
as an extra; and the make targets of each source's contract tier. *As built:* the tracked
files of the development NetBox are under `netbox/`; the tag is `fylgja-rehearse`; a branch
behind `main` is warned of and never refused; the seam's members are `again` and
`scope_remedy`, and the edge's source's `claim`; `main` and the head are read three times at
most; the example's wheel requires each reader ([D-100](decisions.md#d-100)); and
`make contract` stays Infrahub's beside `make contract-netbox`
([D-099](decisions.md#d-099)); it is `make contract-infrahub` since 2026-12-24
([D-141](decisions.md#d-141)).

## Phase 10: the first release (settled 2026-11-13)

Phase 10 makes the repository something a stranger can install, run and rely on, and
releases it as 1.0.0. Most of it is not new behaviour: a version number, published wheels,
documentation for a user, a statement of what will not change under them, and one command a
source of truth that shows a rehearsal from nothing. One part is a change of format, made
now because it could not be made after: a platform package lists its versions.

**What the phase is for.** Every distribution is version `0.0.0` and nothing is published
([D-084](decisions.md#d-084)). The core's wheel carries no platform package, so a server
installed from it starts only beside a checkout. No command prints a version, though the
API's document says the CLI's `--version` does. The commands and the API are described for a contributor, in
`CONTRIBUTING.md`, and nowhere for a user. A first rehearsal is a runbook of about ten steps
by hand. Several documents say the project is not released. And a platform package names
one image, in a shape that cannot grow a second release without breaking every package
written to it. The phase mends each, and says what 1.0 promises.

**What it is not** (the maintainer, 2026-11-13): support for several versions of a
platform, and new demonstrations. A design for both was drafted and set aside unmerged; its
readings are kept ([verified-facts.md](verified-facts.md), "SR Linux 26.7.2"), and the
package format below is the part of it that had to come first.

**What was read first**, on 2026-11-12. Dependencies' facts are in
[verified-facts.md](verified-facts.md) ("SR Linux 26.7.2", "Ubuntu hosts"); the rest is the
tree's own behaviour and is recorded here.

- SR Linux 26.7.2 runs by the 24.7.1 package's values with its image alone changed, and a
  step that changes one node's image recreates that node alone. A release can be a line of
  a package, not a package.
- A deployment whose package is not loaded is refused its step and its teardown once,
  `bundle.rejected`, and waits for a core that has the package
  ([D-054](decisions.md#d-054); [`docs/rules.md`](../docs/rules.md)). That check reads the
  bundle's package ids alone. With `nokia_srlinux`'s image edited and the core started
  again, a twin on the old image passed it: each step was refused, and its deletion raised
  "no package given runs the node n1 (nokia_srlinux, ghcr.io/nokia/srlinux:24.7.1)" from
  the local driver's lookup of a node's package by its kind and image, on every pass, eleven
  times in five minutes, the command waiting, until the package was put back. A defect.
- The development NetBox's Compose network held the whole of the local driver's default
  pool, and while it did no twin was admitted locally. Phase 9 met the same and pinned that
  one project's network off the pool ([D-099](decisions.md#d-099)). The server still has no
  setting for the pool, and any other Compose project, Infrahub's or a user's own, can take
  it the same way.
- The core's wheel, built from the tree, holds the formats and no file of `psp/` or
  `probes/`.

**What is settled before code.**

- **A platform package lists its versions, each with its image**
  ([D-102](decisions.md#d-102)). `versions` becomes an ordered list of versions, each with
  a name, and a runtime section names an image for each by that name, the `image` object
  as it is defined today, in place of its one image. Each shipped package lists the one
  version it was measured on. A package that lists more than one is refused at load, until
  a device can name the one it runs, so that no line of a package is read by nothing. The
  core runs a package's one version: the blueprint, the bundle and every rendered topology
  are what they were. `conformance.version` stays, the path of the leaf a version is read
  at, still with no reader ([D-030](decisions.md#d-030)); its reader comes with support for
  several versions. The probe package keeps its one image. *As built
  ([D-109](decisions.md#d-109)):* the rules are `package.versions.name`,
  `package.images.coverage` and `package.versions.several`, the last expected to be lifted; a
  version's name refuses a parenthesis and `+`; and `conformance.port.discovering`, which no code
  reads either, was made optional on the maintainer's word, so `conformance.version` is the one
  required member nothing reads.
- **A deletion the packages cannot account for is refused once, as a step is**
  ([D-102](decisions.md#d-102)). A step of a twin one of whose nodes runs an image no
  loaded package lists is already refused, `bundle.rejected`, from the error the driver's
  pure `changes` raises ([D-054](decisions.md#d-054)). The deletion gets the same: each
  driver's `destroy` meets that node before it touches the runtime, the loop refuses the
  deletion once with the same rule, naming the node, its image and the remedy, and the twin
  waits for a core whose packages list it. No pass raises for it, on either driver, for a
  device node or a probe host. The seam gains no call. The defect above is mended first. *As
  built ([D-109](decisions.md#d-109)):* "once" is once in a core's life, a core started again
  asking its driver again; and a cancelled or failed create's teardown and a create's apply
  resumed after `planned` are refused alike, the lab kept, where each would have raised.
- **The local driver's pool is a setting** ([D-103](decisions.md#d-103)). Its default
  stays. A create refused because Docker's networks hold the whole pool says so, and names
  the networks and the setting. *As built ([D-110](decisions.md#d-110)):* `FYLGJA_LAB_POOL`,
  read and checked under either driver and used by the local driver alone; where twins alone
  hold the pool, the refusal names the setting alone. Beside it the phase mended a teardown that
  left a lab's containers when a deletion cut its create's deploy: after a cancel each driver
  looks again, the local one listing the lab until it stays empty for 5 s and the clabernetes
  one reading the namespace again for 5 s.
- **One command a source** ([D-104](decisions.md#d-104)): `make infrahub-demo`,
  `make netbox-demo` and `make demo-down`. One script runs that source's runbook in the
  runbook's own order, with the core, the edge's Prefect and the runner in the background,
  and ends by opening the change the seeds make today as its source opens one: a proposed
  change in Infrahub, a tag on the branch in NetBox. It then waits for the `twin-rehearse`
  flow run the change started on the edge's Prefect, reads the rehearsal's document from it
  as Infrahub's check does, and prints the verdict and where the report is read. It exits 0
  for `passed` and 1 otherwise. Each runs alone, as its runbook has it: one Prefect serves
  one source's runner, and either source, up, starts the same two deployments by name
  ("Phase 9"; [D-099](decisions.md#d-099)). So a demonstration first stops the other source
  where it is up, by that source's own `down`, its volumes kept, and refuses while the
  other's runner is up. No seed, fixture or template changes. *As built
  ([D-111](decisions.md#d-111)):* Infrahub's seed runs once, last, with its proposed change,
  after Prefect and the runner, and the core is started once; a precondition or a command line
  is exit 2 and a Ctrl-C 130, and through make every failure is make's 2; the core's store and
  token file are always the demonstration's own under `local/demo/`; and it refuses any runner
  under `local/prefect` it did not record, and ends Prefect only where it started it.
- **What a demonstration does for the host, and what it only checks**
  ([D-104](decisions.md#d-104)). It writes under `local/` what is missing and can be
  generated, never printed: the core's store, its token file, and a client's token and
  address, as the development scripts write theirs. It pulls a public image that is absent. It checks, and
  stops naming what is missing, what only the host's owner can give: Docker and
  containerlab with their groups, the AppArmor widening SR Linux needs on Ubuntu, memory,
  free ports, the node login's two lines in `local/.env`, a branch checked out where the
  source registers the repository at one, and, once the source is up, a pool no Docker
  network holds whole, which Infrahub's own may ([D-103](decisions.md#d-103)). Those are the host's preconditions,
  stated in the user documentation; nothing else is done by hand. *As built
  ([D-111](decisions.md#d-111)):* the free ports are the core's, 4200 and the source's own,
  Infrahub's three others left to its start to refuse; the login is the core's from
  `local/.env`, never written, defaulted or printed; and the checks no stop can cure come before
  the earlier run is settled and the other source stopped, the host's memory and ports after.
- **What 1.0 promises** ([D-105](decisions.md#d-105)). The three published distributions
  share one version and follow semantic versioning. Within major version 1, what a user
  writes stays valid and means the same, and what a user reads only gains: API 1, the
  formats at version 1, the published commands with their options and exit statuses, the
  settings' names, and the Python names the documentation gives. So that an answer can
  gain a member, the client library and the example read answers ignoring a member they
  do not know, which today they refuse. A format's version 2 comes only with a major
  release. Not promised: the example orchestrator, its commands and
  its two documents; the make targets, the scripts and `deploy/`; the wording of a message;
  a bundle's or a deployment's id from one release to the next; and a store with twins in
  it carried across an upgrade, which each release's notes speak to. *As built
  ([D-112](decisions.md#d-112)):* what the client and the example held closed was problem
  documents and verdicts, now read open; a pattern's `$` is read as the end of the text, so a
  text ending in a newline that a checkout before 1.0 accepted is refused; and a value added to
  an enumeration an answer closes waits for a major release.
- **The release** ([D-106](decisions.md#d-106)). One version, in one place, for every
  distribution; each reader requires the core at its own version or later within the major. `fylgja-core`,
  `fylgja-infrahub` and `fylgja-netbox` are published to PyPI as wheels, by a workflow a
  version's tag starts, through trusted publishing, behind an approval that is the
  maintainer's. A candidate, `1.0.0rc1`, is tagged on the phase's integration branch and
  goes to TestPyPI; the release is tagged on `main` and goes to PyPI. No source
  distribution, no image and no example orchestrator is published. Each command answers `--version` with the version
  and the commit it was built from, and `GET /v1/version` gives the same as `build`. *As built
  ([D-113](decisions.md#d-113)):* the version is a root `VERSION` file, and each reader requires
  `fylgja-core>=<VERSION>,<2`; the commit is a `COMMIT` file in each wheel, given to the image by
  one build argument; each wheel is uploaded by a job of its own behind an environment of its
  own, six in all, and a GitHub release follows a release alone; and there were two candidates,
  `1.0.0rc1` and `1.0.0rc2`, the second after rc1's acceptance found the Infrahub reader failing
  on a request Infrahub shed ([D-116](decisions.md#d-116)).
- **The packages ship in the core's wheel** ([D-106](decisions.md#d-106)): `psp/` and
  `probes/`, as the formats do ([D-066](decisions.md#d-066)), and `FYLGJA_PACKAGES`, unset,
  means them. Set, it is every directory read, as now. The image takes its packages from
  the wheel, and its own copy of them goes. *As built ([D-113](decisions.md#d-113)):* under
  `fylgja_core/shipped/`, and `FYLGJA_PACKAGES` set to nothing means them too.
- **User documentation is reference, in `docs/`, held to the code by tests**
  ([D-107](decisions.md#d-107)): installing; running the server and its settings; the
  core's two commands; the API; the client library; the two demonstrations with the host's
  preconditions; and what 1.0 holds. The readers' commands stay in their READMEs, whose
  tables tests hold today and whose commands gain the same test. Plain Markdown, no
  generator. A test compares each page's commands,
  options, routes, settings, exit statuses and client calls with the code's, as sets. `README.md` is rewritten for a user, and
  `CONTRIBUTING.md` keeps what a contributor needs. *As built ([D-114](decisions.md#d-114)):*
  eight pages under `docs/`, the installing page and the promise's held by tests too; the
  README each published wheel carries as its description has its relative links written into
  the tag's tree at build; and no page states a tuning figure.

**The formats touched.** `platform-package-1` alone: `versions` and the runtime section's
images. Its `image` definition stays, since
`probe-package-1` refers to it. It stays version 1 ([D-002](decisions.md#d-002)), and this
is the last change of a format that may break a document written to it
([D-105](decisions.md#d-105)). `api-1.openapi.yaml` is corrected where it disagrees with
the server (where TLS ends, its licence), which changes no route or member; where it says
what `build` holds, the server is brought to it. *As built:* `conformance.port.discovering`
became optional ([D-109](decisions.md#d-109)), and a pattern's `$` the end of the text in every
format ([D-112](decisions.md#d-112)), both before the freeze; beside them, only descriptions
changed: the probe format's, which now say a flow is declared and not yet run, the API
document's 403, reserved until roles exist, and its `build`, for people, and those that named
a rule no code files, or the conformance suite as a reader it is not.

**Non-goals.** A device that names its version, a second version of any package, verify
asserting the version a node runs, or a reader's row naming one; a new demonstration, or a
demonstration on the cluster; a published image, source distribution or example
orchestrator; a documentation site; a Python floor below 3.14; roles, or any change to
authentication; a store's twins carried across an upgrade as a promise. **Anti-goals**, each
a failure even if the release is published: a package document valid at 1.0 that a later
1.x refuses; a pass that raises again and again where a refusal belongs; a version number
uploaded that is not the tagged tree's; a wheel that does not start a server by itself; a
page of the reference that names a command, an option or a route the code does not have, or
omits one it has; a demonstration that needs a step by hand beyond the host's stated
preconditions, or leaves a twin, a process or a listener behind it; a password or a token
written into the script; a token in a workflow, a log or the tree; anything pushed, tagged or
uploaded without the maintainer's word for that act.

**What is not yet read**, and is read at the start of the plan that needs it; where a
reading differs from what an entry supposes, the entry is restated at the landing. For plan
1: the clabernetes driver's teardown of a node no package lists, which by its code takes
the same lookup and raises the same error, run on the cluster. For plan 2: the time each demonstration takes from a host with nothing
running, and with the source's volumes kept; what the script meets where an earlier run
left the change open. For plan 3: how one version is read by three distributions' builds
under setuptools 80, and how a wheel learns its commit; trusted publishing from a GitHub
environment to TestPyPI and to PyPI, which needs the maintainer's accounts and is read by
the release candidate itself; and what `pip` resolves for a reader installed from TestPyPI
while the core's name is, or is not, held on PyPI. The three names were read on 2026-11-13,
on the maintainer's word, and are held by no project on either index
([verified-facts.md](verified-facts.md), "PyPI and TestPyPI"); whether an index takes each
is read when its publisher is registered. *As read:* the clabernetes driver's `destroy`
meets such a node before any request to the cluster, by the same lookup as the local driver's,
and the deletion is refused alike; each demonstration was timed on kept volumes, and from new
volumes at the candidates, about seventeen minutes each, and a run over a change an earlier one
left open passed; one version read through uv's lock and cache needed each member's cache keys
to name `VERSION`; TestPyPI took the three names by trusted publishing; and the wheels installed
from TestPyPI, PyPI the second index, took every dependency from PyPI, where no project held the
core's name ([verified-facts.md](verified-facts.md); [D-113](decisions.md#d-113),
[D-117](decisions.md#d-117)). Whether PyPI takes the names is read at the release.

**Five plans, each a branch and a pull request useful on its own, in this order:**

1. **The package's versions, the refusal and the pool** ([D-102](decisions.md#d-102),
   [D-103](decisions.md#d-103)). It begins with the deletion that raises without end,
   mended on both drivers and pinned by a test. Then the format, its model type and loader
   rules; every platform package rewritten, the two shipped and the tests' own; each reader
   of a package's image, which are both drivers' plans, the lookup by kind and image and
   the local driver's check that a gated image is present; the goldens shown unchanged; and
   the pool's setting with its refusal. Pure tests, then the live tier and the conformance
   suite on both drivers.
2. **The demonstration targets** ([D-104](decisions.md#d-104)): the script, the three make
   targets, what it writes under `local/`, the core and the runner in the background with
   their stop, the host's checks, the wait on the edge's Prefect and the readout; each run
   end to end on the local driver; `CONTRIBUTING.md`'s account of them.
3. **The version, the wheel and the publishing** ([D-106](decisions.md#d-106)), beginning
   with its readings: the one version and each build that reads it; `--version` and
   `build`; the readers' requirement of the core; the packages in the core's wheel, the
   setting's default and the image's own copy removed, with `make wheelcheck` holding that
   a server installed from the wheel loads them and answers `GET /v1/version` with no
   `FYLGJA_PACKAGES`, and `make imagecheck` that the image's are the wheel's; each
   distribution's metadata, and the two readers' READMEs, which say nothing is published; the publish workflow; `CHANGELOG.md`; the API document's
   corrections.
4. **The user documentation** ([D-107](decisions.md#d-107)): the pages, their tests, the
   test that holds each reader's README to its command, `README.md`, and what moves out of
   `CONTRIBUTING.md`.
5. **The promise and the release candidate** ([D-105](decisions.md#d-105)): the client's
   and the example's reading of an answer made to ignore a member they do not know, with a
   test that adds one to each answer they read; the page that says what 1.0 holds; the
   reason `CONTRIBUTING.md` and the pull request template give for taking no contributions
   yet, that the formats and the API are still settling, corrected, the lines themselves
   kept; the lines that say the core is being built, in `SECURITY.md`, whose scope
   takes in the readers and the example; each open question answered or written into the
   release's notes as a known limit; the candidate tagged, published to TestPyPI and
   installed from it; both demonstrations run from a fresh clone. It closes the phase.

*As built*, three changes ran beside the five plans: the `uv` change, a plan of its own on the
integration branch between plans 2 and 3 rather than a change merged to `main` first
([D-115](decisions.md#d-115)); a fix of the local driver's cut create, found by plan 2's
readings and merged beside plan 2 ([D-110](decisions.md#d-110)); and, at the candidate, a fix
of Infrahub's clients, which made the second candidate. The loopback branch was merged before
that candidate's tag, not at the landing ([D-116](decisions.md#d-116)). Plan 5 also ran the live
and cluster tiers whole, the maintainer having left them to the candidate
([D-117](decisions.md#d-117)).

Plan 2 follows 1, for the pool's setting; 3 may be written beside 1 and 2; 4 follows 2 and
3; 5 follows all. Live and demonstration runs are one at a time on the development host,
each source stopped for the live tier and the suite as now. Plans 1 and 2 are built once
phase 9 has landed (the maintainer, 2026-11-13). The environment becomes `uv`'s by a plan
of its own with its own entry, D-108, built after plan 2 and before plan 3, which edits the files
that plan rewrites.

**The phase is done** when the maintainer has done this, at the release candidate: from a
fresh clone of the candidate's branch, on the development host with its preconditions met,
both sources' volumes purged and nothing of Fylgja's running, `make infrahub-demo` and
`make netbox-demo` each end `passed`, the report read by the maintainer in the source's
interface, and `make demo-down` leaves no twin, process or listener of the demonstration's,
the source stopped and its volumes kept until `PURGE=1`; and the three wheels, installed from TestPyPI into an
empty environment, give a `fylgja-core --version` that names the candidate and its commit
and a server that starts with no `FYLGJA_PACKAGES`. Then, each on the maintainer's word:
the tag, the upload to PyPI, the push, and at the landing the merge of the branch that
binds the development Infrahub's ports to loopback. *As made (2026-11-17,
[D-117](decisions.md#d-117)):* at the second candidate, `1.0.0rc2`, from a clone of the public
repository at its tag, checked out on a local branch there since a demonstration on Infrahub
refuses a detached head; the loopback branch merged before that tag, on the maintainer's word;
and both demonstrations passed, each report read by the maintainer in its source, and the wheels
installed from TestPyPI as the criterion asks.

**Left to the builder.** The members' names in the package format, each with its consumer,
and how a version's name is spelled, the release's own text being the default; the rule
ids, and the wording of each refusal; the setting's name; the script's name and options,
and where its pid files and logs live under `local/`; where the one version is written and
how each build reads it; where the packages sit inside the wheel, and how a site names them
beside its own in `FYLGJA_PACKAGES`; the pages' names and order under `docs/`; the form of
`CHANGELOG.md`; how a driver's `destroy` says which node no package runs; and which open
questions are answered and which are noted. **Settled by the maintainer** on 2026-11-13,
with the section's approval: 1.0 does not yet take contributions. `CONTRIBUTING.md` and the
pull request template go on saying so, and plan 5 corrects only their reason, that the
formats and the API are still settling.

## Phase 11: the Nautobot reader (settled 2026-11-19)

Phase 11 gives someone who runs Nautobot what phase 9's reader gives someone who runs NetBox:
a library that reads their source into a blueprint, and no more than that. Nobody has asked
for Nautobot. The phase is there so that Fylgja reads the third DCIM source of truth most
networks keep.

Free Nautobot has no change to rehearse. By Network to Code's documentation, as read on
2026-11-19:

- branching is the Version Control app, on a Dolt database and offered as Early Access to
  Nautobot Cloud's customers;
- the Approval Workflows of Nautobot 3 gate a Job's run, not an edit of the data.

So there is no change source, and the example orchestrator does not change: "reader only,
free edition" (the maintainer, 2026-11-19). A twin read from Nautobot shows the network as
Nautobot holds it now. [D-118](decisions.md#d-118) supersedes
[D-004](decisions.md#d-004)'s demand for branching in that part.

**What the phase is for.** One piece, the **Nautobot reader**, at [D-081](decisions.md#d-081)'s
production standard, as the other two readers are held. It must not hand over a twin that is
quietly not the network, it installs into a platform it does not own, and a Nautobot upgrade
is a procedure, not a rewrite. It is as close to the NetBox reader as Nautobot allows, and
shares nothing with it.

The behaviour of the core, the two readers and the example stays as built. Only the tests
that list the workspace's members and the distributions change, the release's tooling and the
publishing workflow, and the documents that say how many readers there are. *As built
([D-123](decisions.md#d-123), [D-124](decisions.md#d-124)):* five tests beyond that list gained
the reader or its seed, each a list of what the tree holds: the core's `test_schemas.py`,
`test_wheelcheck.py` and `test_docs_installing.py`, the tree's test in
`infrahub/tests/test_tree.py`, and the example's `test_demo.py` with `scripts/demo.py`'s
`MAKE_VARIABLES`, the three Nautobot variables a demonstration's make child does not inherit;
and at the landing `test_release.py`'s `LIMITS`, for the reader's known limit in the release's
notes. No behaviour of a reader or of the example changed. The reader is
built and checked in this repository and **published in 1.1.0**, the release that phase 12's
move of the example closes, and held by the promise as the other readers are
([D-120](decisions.md#d-120), [D-121](decisions.md#d-121); the maintainer, 2026-11-19).

**What is settled before code.**

- **A third reader, beside the others and sharing nothing with them but the core's model**
  ([D-118](decisions.md#d-118)). `fylgja-nautobot` in `readers/nautobot/`, the package
  `fylgja_nautobot`, a library with a command of its own. It imports the core's base install
  and httpx, and nothing of either reader or of the example, which a test over its imports
  holds. No library common to the readers is made, a choice D-118 weighs now that there is a
  third.
- **It reads Nautobot as it stands, and takes no branch and no time**
  ([D-118](decisions.md#d-118)).
  - It takes a connection, a scope and a reader document, and answers a blueprint with its
    source envelope, or the findings that refused it.
  - The scope is a tag on devices. The tag is listed by its name first, so that a tag no tag
    has is told from a tag on no device. The devices are then listed by `?tags=`.
  - Nautobot refuses a filter it does not know, and a tag value no tag has, with 400
    ([verified-facts.md](verified-facts.md), "Nautobot 3.2.8 with Golden Config 3.0.8"). So a
    misspelt filter is a fault, never a wider list.
  - Every list is read over REST, its pages followed, and counted against the `count`
    Nautobot answers for it. *As built ([D-122](decisions.md#d-122)):* pages of 100, and a list
    asked by ids batched so that a request's path and query stay within 1500 bytes and 50 ids,
    since the development Nautobot's uWSGI dropped 1825 bytes unanswered.
  - The same state read twice gives the same blueprint id.
- **A device's configuration is Golden Config's render of it at the read**
  ([D-118](decisions.md#d-118)). That is one
  `GET /api/plugins/golden-config/generate-intended-config/?device_id=` a scoped device, its
  `intended_config` taken verbatim and nothing else of the answer. Golden Config renders,
  Fylgja does not ([Constitution IV](constitution.md#iv-fylgja-never-renders-configuration));
  core Nautobot renders no device.
  - The render uses the Golden Config setting that applies to the device, and that setting's
    template repository and query. The reader names no query.
  - It never sends Golden Config's `branch`, which renders from another branch of the template
    repository.

  Each of these is an error naming the device, and no blueprint:

  - **A device in no setting's dynamic group.** Golden Config's words are "No Golden Config
    settings found for this device". The remedy is to refresh the group's members, since they
    are stored, and a device tagged since the last refresh is not among them.
  - **A template the repository lacks.**
  - **A template that raises.** Golden Config's words are quoted; the cause is in Nautobot's
    log alone.
  - **A render of whitespace alone**, which Golden Config answers 200.
  - **A device Golden Config says it cannot find.** An account without the grant to view the
    device is answered in the same words.
  - **Any other answer.**
- **The render sees what the reader's account sees** ([D-118](decisions.md#d-118)).
  - Golden Config runs the setting's query with the rendering account's grants.
  - An account that could view devices and not their interfaces got a render of 200 without
    the interfaces.
  - So the reader's account must be able to view everything the site's query reads. The
    reader cannot check that, since the query is the site's. The README states it as the
    account's requirement and a known limit.
  - What the reader lists, it lists with the same account, so it sees at least what the
    blueprint holds.
- **The reader writes nothing it asks for, and names the one write a render makes**
  ([D-118](decisions.md#d-118)).
  - Every request is a `GET`.
  - A render fetches its template repository's branch first. Where the branch has moved,
    Nautobot saves the repository's new `current_head` and writes a row to the changelog, under
    the rendering account. It did so for a superuser's token with writing disabled, and for an
    account whose one grant was to view devices.
  - The reader asks for none of this and cannot prevent it; its README states it. The reader's
    account needs no grant to change anything.
  - The NetBox reader writes nothing at all, and this is where the two differ.
- **A read is of one state, or refused** ([D-118](decisions.md#d-118)). Nautobot's changelog
  rows are keyed by UUIDs and listed newest first, so no id orders them, and NetBox's bracket
  by the latest id has no counterpart. The bracket is the changelog's time and its count.
  - **At the open**, before anything else is listed, the reader takes the newest row's time and
    the changelog's total count. Inside the bracket it then lists Golden Config's settings and
    the template repositories they name, and takes each repository's `current_head`.
  - **At the close**, after the last render, it takes all three again. The read is refused,
    `read.moved`, with the remedy "read again", where any of these holds:
    - a row is newer than the open's time;
    - the total count has changed, which a row of an earlier time that became visible late
      would do;
    - a head has moved.

    *As built ([D-122](decisions.md#d-122)):* the open takes the newest row by its id beside its
    time, and the close refuses where its newest row is another, a newer row or another of the
    same time; and a repository the open listed and the close does not refuses the read too.
  - Every kind of row counts, since nothing of Fylgja's writes to Nautobot. That includes the
    row a render writes when its repository moved, because the renders before it used the
    older templates. So a read is refused at most once after a push to a template repository:
    the next read finds the head already fetched.
  - **A changelog with no row** opens with no time. Then any row at the close refuses the read.
  - **The close runs on every path past the open**, as the NetBox reader's does
    ([D-098](decisions.md#d-098)). A device that Golden Config cannot find after the open, or
    a list answered 400 then, is weighed at the close: where the bracket moved, the read is
    `read.moved`, and otherwise the device's error stands. *As built
    ([D-122](decisions.md#d-122)):* past an open that succeeded; a 400 where the close cannot
    tell, its repositories not listed whole, is its `read.incomplete` carrying the 400's words, and
    a 400 where nothing moved is raised; and a refusal past the open other than a 400 is a
    `NautobotError` raised with no close.
  - **The source envelope** carries the open's newest row, by its id and time, or none, and
    each repository's head. It carries no `at`. That is the point in time
    [Constitution VI](constitution.md#vi-intent-is-addressed) asks for, as near as Nautobot
    gives one, and its reader is whoever reads a twin's provenance, as with the other readers.
  - **What the bracket does not see is listed in `mapping.md`.** That includes a row pruned
    while another becomes visible late, which cancel in the count, and a group's stored members
    (next bullet). *As built ([D-122](decisions.md#d-122)):* of a group's members, a refresh by
    the job `RefreshDynamicGroupCaches`, which writes no changelog row, alone.
- **No configuration is stored, so there is no stale rule. A group's members are stored, and
  that is the reader's known limit** ([D-118](decisions.md#d-118)). A device edited so that
  it now matches the filter of another setting, before the groups are refreshed, renders under
  the setting its stored membership gives, with no error. Plan 2 reads whether a group's filter
  can be listed as devices and held to its stored members. If it can, a stale membership is an
  error naming the group. If not, it is named in the README as a known limit. *As read and built
  ([D-122](decisions.md#d-122)):* it can. Inside the bracket, before the renders, each setting's
  group's stored members and the devices its filter lists are held to each other for the scoped
  devices, `group.stale` an error naming the group; a group of another type than
  `dynamic-filter`, a static or a dynamic-set group, or one whose filter cannot be sent as a
  query, is `group.unchecked`, a warning. The account holds
  `view` on `extras.staticgroupassociation` for the members' list.
- **Golden Config must be there, and the versions are stated** ([D-119](decisions.md#d-119)).
  - Nautobot's `/api/status/` is read first. A Nautobot whose `nautobot-apps` does not name
    `nautobot_golden_config` is refused before any list.
  - Outside the pairs of Nautobot's version and Golden Config's that the contract tier passed
    on, the reader files a warning.
  - The pair built against is Nautobot 3.2.8 with Golden Config 3.0.8. Each was the newest
    release at least two weeks old on 2026-11-19, by PyPI's answer that day. Golden Config 3.0.8
    and 3.1.0 each require Nautobot 3.1 or later.
- **The reader document** ([D-118](decisions.md#d-118)) is a new format, `nautobot-reader-1`.
  - It holds what Nautobot cannot: which pair of manufacturer and platform is which platform
    package, and the name of the configuration context that declares the probes, or that none
    are read.
  - It names no query and no template, which are Golden Config's settings.
  - It holds no address and no credential. Those are `FYLGJA_NAUTOBOT_ADDRESS` and
    `FYLGJA_NAUTOBOT_TOKEN`, with an optional `FYLGJA_NAUTOBOT_CA` ([D-042](decisions.md#d-042)).
- **Probes are a configuration context** ([D-118](decisions.md#d-118)): the one the reader
  document names, inactive, and listed by its name. The fixture's device did not take an
  inactive context, read over GraphQL and over REST. Its data is a probe declaration
  ([`probes-1`](../formats/probes-1.schema.json)), held to the core's own loader. One left
  active is an error.
- **One mapping, `nautobot-dcim`**, documented in the reader's `mapping.md`
  ([D-118](decisions.md#d-118)). It takes:
  - the devices of the scope;
  - each device's platform and that platform's manufacturer, matched to a package by the
    reader document;
  - each device's physical interfaces, with `enabled` and `mgmt_only` as Nautobot holds them;
  - and a cable as a link where it has exactly one termination at each end, each a port of a
    scoped device and neither `mgmt_only`.

  Nautobot 3.2 answers a cable's ends both as `termination_a` and `termination_b` and as a
  map of lanes, `terminations`. Any other cable is omitted with its reason as a fidelity row,
  or is an error, by the NetBox reader's rows where the meaning is the same. Addresses are not
  read: they are the template's to render, as in NetBox, and blueprint 1 has no member for
  them.
- **Plain HTTP, stated versions, and tests against a real Nautobot**
  ([D-119](decisions.md#d-119)). httpx and no client library of Nautobot's, all contact in one
  transport module. The README states the pairs the contract tier passed on.
  - **The tests, as the NetBox reader's are built** ([D-099](decisions.md#d-099)). Nothing is
    tested over recorded answers ([D-034](decisions.md#d-034)).
    - The pure tier holds the mapping, the counting, the bracket, the renders, the probes, the
      command and the documents, over a fake of Nautobot's HTTP built in the tests.
    - The contract tier holds everything that meets Nautobot, on a seeded instance at versions
      a make target takes, behind a marker and a make target of its own. Where a rule cannot be
      provoked by writing to Nautobot, it is provoked by an answer altered in flight: Golden
      Config absent, a row that becomes visible late.
  - **The development Nautobot** is a Compose project under `local/`, from what `nautobot/dev/`
    tracks. Its services:
    - Network to Code's image of Nautobot at its version, the image's Python a make variable,
      with one layer adding Golden Config at its version by `uv pip install`. The image holds
      no uv, so the layer takes uv from its image pinned by digest, as the core's image does.
    - Postgres and Redis, each pinned by the two-week rule ([D-039](decisions.md#d-039)).
    - A worker, given its own entrypoint so that it does not migrate beside Nautobot.
    - A Git service serving the template repository, made under `local/` from the templates
      `nautobot/seed/` tracks. Its host is added to the hosts the tree's test allows.

    It is published on loopback alone, port 8810. Its network is 203.0.113.0/24, a
    documentation range off the local driver's lab pool and off the development NetBox's
    198.51.100.0/24. Its secrets are lines of `local/.env`. *As built
    ([D-123](decisions.md#d-123)):* the image's Python is 3.14; Postgres and Redis are
    `postgres:17.10-alpine` and `redis:7.4.11-alpine`, a tag's age counted from its index's push;
    the image's health check is disabled on Nautobot and its worker, and `make nautobot-up` waits
    on `/health/` from the host; the Git service runs under `init`, and is the Compose alias
    `templates.fylgja.example`, a name the tree's test already admits, so the test is not edited
    for it; and the superuser's token is given to the image's entrypoint, which takes it at every
    start.
  - **The seed**, a script over REST, makes:
    - `testdata/blueprint/three-node.json`'s network whole, its link from n1 to n3 among it,
      Nautobot having no change for it to be held back for;
    - the addresses its templates render;
    - the probe of `three-node-probed.json` as the probes' context;
    - and SR Linux templates that render a configuration the twin boots and verifies. Golden
      Config drops a template's last newline, so the bytes are the template's to make, and no
      equality with the NetBox seed's renders is asked.

    It edits the installed `Default Settings` rather than making a setting of its own. It sets
    the setting's repository, its path template, its query, which selects the device's name as
    `hostname` since a top-level `name` is lost to the render, and its group's filter, the tag.
    Golden Config is configured with intended configuration and its query on, and its other
    features off. *As built ([D-123](decisions.md#d-123)):* the seed commits the templates into
    the repository the Git service serves where they differ, so a change reaches Nautobot as a
    push; the query, `nautobot/seed/sotagg.graphql`, selects each device's `comments` as
    `description`, a device having no description; the seed's last act renders each device once
    and holds it to `three-node.json`'s configuration after its first line; and it makes the
    reader's account, `fylgja-reader`, of fourteen `view` grants, whose token the account mints
    itself, under a grant to add one that the seed deletes once the token exists.
- **Built here, and published in 1.1.0** ([D-120](decisions.md#d-120),
  [D-121](decisions.md#d-121)).
  - **In the tree:**
    - The reader is a member of the uv workspace, versioned by `VERSION` with every member
      ([D-115](decisions.md#d-115)), installed by `make venv`, and held by `make lint` and
      `make test`; `make lint` gains a separate mypy run for `nautobot/`, as `infrahub/` and
      `netbox/` have.
    - Its wheel is built and installed outside the tree, beside the base install alone, by
      `make wheelcheck`, which CI runs. Its metadata is the NetBox reader's in kind.
  - **Published** ([D-121](decisions.md#d-121)):
    - It requires the core at its own version or a later one below 2, as each reader does.
      Phase 11's tree was at `VERSION` 1.0.1 once `main` was brought in at its landing, so the
      floor was 1.0.1 there, and the version commits move it with the other readers' floors.
      *As built ([D-131](decisions.md#d-131)):* 1.0.1 was never tagged; the candidate's version
      commit moved the three floors to `1.1.0rc1`, and 1.1.0's moves them to 1.1.0.
    - `make wheels` builds four wheels, and `scripts/publish.py check` holds four to the tag and
      `VERSION`.
    - The publishing workflow gains `testpypi-fylgja-nautobot` and `pypi-fylgja-nautobot`, each
      waiting on its GitHub environment of the same name. The maintainer makes the two
      environments and the two pending publishers, on TestPyPI and PyPI, before the first
      candidate's tag; nothing here makes them.
    - `docs/compatibility.md` holds the reader as it holds the other two, from 1.1.0: its
      command, its settings, `nautobot-reader-1` among the formats, and the names under "The
      library" in its README, each of its rows marked "from 1.1.0". The page is retitled "What
      major version 1 holds", and "The version" names four distributions. The page's test holds
      them there.
    - The changelog's unreleased head gains the reader's line; phase 12 retitles that head
      1.1.0. *As built:* the candidate's version commit retitled it `## 1.1.0rc1 - 2026-11-21`,
      and 1.1.0's retitles it 1.1.0.
    - The README states the pairs the contract tier passed on and the upgrade procedure, as the
      other readers' do.
  - **Released at phase 12's landing.** Phase 11 lands with the reader publishable and
    `VERSION` unchanged; the release, 1.1.0, is made when phase 12 lands. 1.0.1 was not released
    on its own, and its fixes ship in 1.1.0. The release's acceptance run installs
    `fylgja-nautobot` from the candidate on TestPyPI beside the core's base install, outside
    the tree, and reads the development Nautobot's seed into a blueprint the candidate's core
    validates.

**The formats touched.** One new format, `nautobot-reader-1`, carried by the reader's wheel
([D-084](decisions.md#d-084)), listed in `formats/README.md` and held by the compatibility
page from 1.1.0 ([D-121](decisions.md#d-121)). The reader's `rules.md` gains its rule ids, the
NetBox reader's kept where the meaning is the same. Blueprint 1 does not change: the source envelope is the
reader's to write ([D-006](decisions.md#d-006)). API 1, findings 1 and the probe declaration
do not change. If building shows that one must, the change is made in `formats/` in the same
change and entered at the landing. *As built:* none did; `nautobot-reader-1` is the one format
the phase added.

**Non-goals.**

- **Nautobot's change features:** a change source, or anything of the example orchestrator's;
  the Version Control app and Golden Config's `branch`; Nautobot Cloud; Approval Workflows.
- **Golden Config beyond its render:** the stored intended configuration its job writes, and
  its backup, compliance, configuration plans and deployment.
- **Other ways to a configuration:** a configuration rendered by anything but Golden Config's
  render.
- **What the mapping leaves out:** addresses as members of a blueprint; virtual machines,
  modules and virtual chassis; a cable of more than one termination an end; and a cable
  through a patch panel.
- **Deployments the development Nautobot does not have:** a template repository behind
  credentials, and several web instances.
- **Everything around the reader:** a demonstration target, a library shared by the readers,
  a client library of Nautobot's, and a contract tier in CI.

**Anti-goals**, each a failure even if the acceptance run passes:

- a blueprint of a Nautobot that changed while it was read;
- a valid blueprint of less than Nautobot holds, or with a device's configuration defaulted
  where its render failed;
- a reader that asks Nautobot or Golden Config to write anything, or that leaves unnamed the
  write a render makes or the grants a render needs;
- a reader that knows a stage, a twin or a workflow engine;
- the same state read twice giving two blueprint ids;
- a test that passes on a recording after Nautobot changed;
- a token in a blueprint, a finding, a log line or the tree;
- a published reader whose command, document, settings or library names the compatibility page
  does not hold;
- and either reader or the example behaving otherwise than it did.

**What is not yet read.** The entries assert of Nautobot and Golden Config only what
[verified-facts.md](verified-facts.md) records, in "Nautobot 3.2.8 with Golden Config 3.0.8",
and, where they say so, what Network to Code's documentation says. What the code leans on
beyond that is read at the start of the plan that needs it. Where a reading differs from what
an entry supposes, the entry is restated at the landing.

- **Plan 1**, whose seed needs them:
  - a first start of the tracked Compose project, and the stack's memory;
  - the image of the Python chosen, beside the 3.12 one read;
  - uv taken into the layer;
  - an account that is no superuser and the least grants that let it list what the reader
    lists, read the changelog, the settings and the repositories, and render whole;
  - what the job `RefreshDynamicGroupCaches` writes to the changelog;
  - two settings of different weights over one device;
  - a template that reads the device's configuration context;
  - and the interface types the seed uses.
- **Plan 2:**
  - a list longer than a page, and the largest page Nautobot gives;
  - how interfaces and cables are listed for the scope's devices, and how many devices a
    request may name;
  - a row written inside a longer transaction, and when it becomes visible;
  - a render while another request edits the device;
  - a cable of more lanes;
  - a tag's name answered twice or not at all;
  - whether a group's filter can be listed as devices to hold its stored members to;
  - and what the reader's tests need of a second Nautobot web instance, which is a non-goal if
    it is more than a reading.

*As read (2026-11-19 and 2026-11-20; [verified-facts.md](verified-facts.md), "Nautobot 3.2.8 with
Golden Config 3.0.8"; [D-122](decisions.md#d-122), [D-123](decisions.md#d-123)):* plan 1 read
each of its items. A first start on new volumes took 690.1 s and 723.0 s, and the stack's five
services held about 2,828 MiB and 2,638 MiB in two reads, each a sum; the image of Python 3.14
answered as the 3.12 one had; uv adds Golden Config with no flag; twelve `view` grants were the
least for the lists and the renders; `RefreshDynamicGroupCaches` writes no changelog row; the
heavier of two settings is rendered, neither refused; a template reads the device's context as
the query's `config_context`, the inactive one absent; and `1000base-t` and `25gbase-x-sfp28`
were taken. Plan 2 read each of its own: a page of 100 is whole, and the source's `MAX_PAGE_SIZE`
defaults to 1000; interfaces are listed by `?device_id=`, an unknown device answered 400, and
cables by the ids the interfaces name, an id no cable has answering no row; a request of 1825
bytes or more of path and query was dropped unanswered; a row of a longer transaction becomes
visible at its commit, with its own time; two renders of one open that closed unmoved under one
writer's edits gave one text; a cable of more lanes answers one member a connector; `?name=` is
exact, letter case included; a group's filter can be listed as devices and held to its stored
members; and of several web instances, the installed source alone, not run. Left unread: two
writers at once; several web instances run; the page-size limit beyond 120 rows; the changelog's
retention; a template repository behind credentials; a dynamic-set or a static group's members; a
filter of a custom field or of a related object by its id; a group of more members than a page;
and a device whose name is null rendered ([open questions](decisions.md#open-questions)).

**Three plans, each a branch and a pull request useful on its own, in this order:**

1. **The development Nautobot and its seed** ([D-119](decisions.md#d-119)), beginning with its
   readings.
   - The tracked files under `nautobot/dev/`.
   - The make targets that take the versions; start, stop and purge the project; and give its
     lines in `local/.env` and `.env.example`.
   - The template repository and its Git service.
   - The seed under `nautobot/seed/`.
   - The tests of the scripts, as `netbox/tests/` holds NetBox's.
   - The tree's test extended for the Git service's host, and the separate mypy run. *As
     built:* not extended; the service is the alias `templates.fylgja.example`
     ([D-123](decisions.md#d-123)).
2. **The reader** ([D-118](decisions.md#d-118), [D-119](decisions.md#d-119),
   [D-120](decisions.md#d-120), [D-121](decisions.md#d-121)), beginning with its readings.
   - The transport, the version check, the read and its mapping, the count of every list, the
     renders, the bracket, the reader document and its format, the probes and the command.
   - `mapping.md`, `rules.md` and the README.
   - The pure tier, and the contract tier on plan 1's Nautobot, the same state read twice
     giving one id among it.
   - The workspace member, and the tests that list the workspace's members and the
     distributions.
   - The wheel check, and `scripts/wheelcheck.py`'s docstrings.
   - Four distributions published: `make wheels`' loop and its clean of each build directory;
     `scripts/publish.py`'s `NAMES` and its messages; `.github/workflows/publish.yml`'s comment,
     its upload artifact, its two upload jobs and the `release` job's `needs`; and their tests,
     `core/tests/test_publish.py` (its count of environments), `core/tests/test_release.py`
     (`PUBLISHED`, and the reader's floor) and `core/tests/test_compatibility_page.py`
     (`PYPROJECTS`, the commands and the settings).
   - The compatibility page, `formats/README.md`, the changelog's line, and
     `docs/installing.md`'s table and install lines.
3. **The acceptance run.**
   - The seed's network is read by `fylgja-nautobot`, the blueprint given to the core on the
     local driver, the twin created and verified, and the twin destroyed, with the maintainer
     watching.
   - The documents that say Fylgja reads two sources, or publishes three distributions, are
     corrected: `AGENTS.md`, `CONTRIBUTING.md` (its `make wheels` row, and "Releasing": four
     distributions, eight environments and eight pending publishers), `README.md`,
     `docs/glossary.md`, `docs/integrating.md`, `design/architecture.md`, and this document's
     opening, requirements and "Verification".
     The constitution's line on contract tests was amended with this section.

   It closes the phase.

*As built*, the design was amended to [D-121](decisions.md#d-121) before plan 2 began, so plan 2
also made the reader publishable. Plan 2 ran after plan 1's merge, each task in order, so none of
its tasks ran beside plan 1. Plan 3's live tasks waited on a hold that phase 12's work kept, on
the maintainer's word, on the host's containerlab, Infrahub and NetBox. Plan 3's runbook went
into `CONTRIBUTING.md`, "The acceptance run", with a second read whose id must equal the first
and a refused read provoked in the dry run, and the glossary gained **Nautobot** and **Template
repository** ([D-125](decisions.md#d-125)).

Each follows the one before it. Plan 2's pure tier may begin beside plan 1 once plan 0 has
fixed the reader's signatures. Live runs are one at a time, and Infrahub and NetBox are
stopped while the local driver's twin runs. Nautobot's network is off the lab pool, so it may
stay up.

**The phase is done** when the maintainer has watched this:

- on the development host, `fylgja-nautobot` reads the development Nautobot's seed into a
  blueprint;
- the core, on the local driver, creates a twin of it;
- verify passes on that twin;
- and the twin is destroyed.

The maintainer runs the commands, or the controller shows each command's whole output before
the next. *As made (2026-11-20, [D-125](decisions.md#d-125)):* the maintainer ran each command
at the session's prompt; the read gave the same id twice, `2ee2f750…a639`, and verify held 19 and
failed none; and the create, run a second time by mistake, was refused `412 twin.exists` and
changed nothing, and the maintainer ruled that the run counts. Beside that:

- the reader's contract tier passes on Nautobot 3.2.8 with Golden Config 3.0.8, the same
  state read twice giving one id;
- `fylgja-nautobot` installs from its wheel outside the tree beside the base install alone,
  and `make wheels` builds it among four; it is published at 1.1.0, when phase 12 lands;
- the pure tiers pass, with no test of the core, either reader or the example changed but
  those that list the workspace's members, the distributions, the release's uploads and
  environments, and what the compatibility page holds;
- and every behaviour of Nautobot and Golden Config the code relies on is recorded for the
  versions it runs on.

*As made* beside it: the contract tier passed whole on 2026-11-20, `nautobot/`'s 15 tests and the
reader's 41; five wheels were checked, and `make wheels` builds four; and the pure tiers passed,
with the tests beyond the list above ([D-123](decisions.md#d-123),
[D-124](decisions.md#d-124)).

**Left to the builder.**

- The module names and the exact signatures.
- The rule ids and the wording of each finding.
- The mapping's rows: which interface types are physical ports, and what is omitted with a
  fidelity row.
- The reader document's members, each with its consumer, and the source envelope's members.
- The make targets' names.
- The images' pins within the two-week rule.
- The development Nautobot's account and its grants, within plan 1's reading.

## Phase 12: the example orchestrator and the demonstrations in a repository of their own (settled 2026-11-19)

Phase 12 moves the example orchestrator and the two demonstrations out of this repository into
one of their own, `fylgja-examples`. The core and the readers stay here, released together at
one version as [D-106](decisions.md#d-106) has them. The phase closes with the release 1.1.0,
which also publishes the Nautobot reader phase 11 built ([D-121](decisions.md#d-121); the
maintainer, 2026-11-19).

The case for it is the branch `nornir-ospf`, which tried an OSPF check over Nornir 3.7.0a1's
asyncio runner in the example and is kept off `main` (the maintainer, 2026-11-19). The change was
the example's alone, and it moved the product twice:

- **The lock.** The example is a member of the one workspace ([D-108](decisions.md#d-108)), so
  its exact pins of two alphas, `nornir==3.7.0a1` and `nornir-scrapli==1.6.0a1`, entered the
  lock the core is released from: 212 lines of `uv.lock`, and the pin count a workspace test holds.
- **The fixtures.** The demonstrations' network is the core's fixture. `infrahub/tests/test_fixture.py`
  and `netbox/tests/test_fixture.py` hold each seed against `testdata/blueprint/three-node.json`, so
  giving the demonstration's links an address changed eight blueprints under `testdata/blueprint/`,
  two compiler facts, four golden deployments and the content-addressed ids in `docs/cli.md`.

*As built ([D-129](decisions.md#d-129)):* `nornir-ospf` is now `fylgja-examples`' branch, ported
there in plan 3 and kept off its `main`; its branch here was removed, its tip kept under a local
tag, and none of the core's fixtures carries its addresses.

"Given the version pinning issues we ran into with the nornir alpha testing, it appears that we
should break up the monorepo. The demos should be in a separate repo, at least; the orchestrator
probably should as well" (the maintainer, 2026-11-19). The readers stay: each depends on the core
and httpx alone, so nothing of theirs moved the lock, and a reader released apart from the core
would trade D-106's one release, and a format changed with its readers in one pull request, for
a compatibility matrix.

**What the phase is for.** An experiment in the example, a library pinned at an alpha or a
network changed for a demonstration, is made in `fylgja-examples` and changes nothing here. The
example remains what [D-081](decisions.md#d-081) made it, a client of the core like any other,
held to the standard of an example. Moved to a repository that installs the released packages,
it is that more plainly: what it imports, it imports as an integrator does.

The behaviour of the core, the readers and the example stays as built. Nothing 1.0 holds moves:
the compatibility page names the example, the make targets, the scripts and the demonstrations
among what is not promised ([D-105](decisions.md#d-105)).

**What is settled before code.**

- **A repository of its own, `fylgja-examples`** ([D-126](decisions.md#d-126)).
  - It is `happypathnetworking/fylgja-examples` on GitHub, public, Apache-2.0. The maintainer
    makes it on GitHub; nothing here makes or pushes to a remote.
  - **Its history starts at one commit**: the moved tree as it stands at a commit of this
    repository, whose message names that commit. The history before it stays readable here
    (the maintainer, 2026-11-19).
- **What moves** ([D-126](decisions.md#d-126)):
  - `orchestrator/`, the distribution `fylgja-orchestrator`, with its tests and `rules.md`;
  - the example's two formats, `plan-1.schema.json` and `rehearsal-1.schema.json`, to its own
    `formats/`; their content does not change;
  - the scripts the example and the demonstrations run: `scripts/demo.py`,
    `scripts/demo_dependencies.sh` and `scripts/edge_dev.py`;
  - the make targets: `demo-dependencies`, `orchestrator-env`, `prefect-up`, `prefect-down`,
    `orchestrator-serve`, `netbox-hook`, `netbox-change`, `infrahub-demo`, `netbox-demo` and
    `demo-down`, and the example's lines of `contract` and `contract-netbox`;
  - the documents of running them: what `docs/demonstrations.md` says, and the sections of
    `CONTRIBUTING.md` "Running the example orchestrator", "The demonstrations" and the acceptance
    runs "Through Infrahub's check" and "Through NetBox's tag".
- **What stays** ([D-126](decisions.md#d-126)): the core, the readers, `formats/` but for the
  example's two, `psp/`, `probes/`, `testdata/`, `deploy/`, and the release's tooling and
  workflows, `scripts/wheelcheck.py` losing its check of the example's wheel, which moves with it.
  `docs/integrating.md` stays and walks through the example, linking into `fylgja-examples` at a
  tag ([D-128](decisions.md#d-128)). `docs/demonstrations.md` stays as a short page that says
  where the demonstrations went, so that the links of entries here to it, which append-only
  keeps ([D-111](decisions.md#d-111)), still resolve. *As built ([D-129](decisions.md#d-129)):*
  the history starts at `62af120`, from this repository's `e7cdc0c`; beside the list above,
  `fylgja-examples` holds copies of the core's test fakes and boundary list, which its tests
  import, of the Infrahub reader's probe kind, which its seed loads, and of `scripts/linkcheck.py`;
  `core/tests/test_removed_paths.py` holds that no file here but `design/` and `CHANGELOG.md`
  names a moved path as this repository's; and the readers' boundary lists keep
  `fylgja_orchestrator` and `prefect`.
- **Each repository has its network** ([D-127](decisions.md#d-127)).
  - The core's fixture stays as it is: `testdata/`, and the seeds held to it.
  - `fylgja-examples` takes a copy of the seeds, the templates and the fixtures its tests read,
    and changes them freely: its tests hold its seeds against its own copies, and nothing here
    holds them.
  - The two may differ. A demonstration's network changed there is not a change here.
- **Both repositories run each source** ([D-127](decisions.md#d-127)).
  - **Here**, `infrahub/`, `netbox/`, `scripts/infrahub_dev.py` and `scripts/netbox_dev.py` stay
    for the readers' contract tiers, and are trimmed to what those tiers read. Infrahub keeps
    the schema library, the reader's probe kind, the seed's network, its branch and its timed
    stages, and in `.infrahub.yml` the query, the transform and the artifact definition. The rule
    of the trim is that what only the example reads goes. For Infrahub that is the two checks and
    their glue, the query `fylgja_branch`, the stage kind `FylgjaStage` and the seed's
    `--schema` of it, the seed's marks, its proposed change and `PROPOSED_CHANGE`, the example's
    account `infrahub/seed/account.py`, and the task workers' `FYLGJA_ORCHESTRATOR_*` settings
    and their host entry in `infrahub/dev/compose.override.yml`. For NetBox it is `hook.py`,
    `change.py`, `NETBOX_TAG`, and the example's half of `netbox/seed/account.py`, whose
    reader's half stays. `.env.example` loses the example's lines. The seeds, the writer
    `box.py`, the reader documents and the templates stay. *As built
    ([D-130](decisions.md#d-130)):* NetBox's trim also took `NETBOX_BRANCH`, which
    `netbox-change` alone used, and the `host.docker.internal` entries of
    `netbox/dev/compose.override.yml`, by which the hook alone reached the host; and
    `nautobot/tests/test_tree.py` was anchored again on `.env.example`, the one touch of
    `nautobot/`.
  - **In `fylgja-examples`**, a copy of the whole of both as they stand before the trim, so that
    the example runs as built.
  - **One source at a time on a host.** Each repository's Compose projects take names of their
    own, and the same published ports. A demonstration checks its ports free before it starts
    ([D-104](decisions.md#d-104)), which refuses it while the other repository's instance runs;
    it stops nothing of another repository's. The development NetBox's network is a fixed
    subnet, 198.51.100.0/24, kept by its `down`; `fylgja-examples`' NetBox takes a subnet of its
    own, off the lab pool and off those of this repository's NetBox and Nautobot. Whether Docker
    refuses a second network of the same subnet is not read, and a subnet of its own makes the
    question moot. *As built ([D-130](decisions.md#d-130)):* a demonstration checks the ports of
    its own source, the core's and Prefect's, so it is refused where the other repository runs
    the same source, and goes ahead beside the other source; `fylgja-examples`' NetBox subnet is
    `192.0.2.0/24`; and its Infrahub's network is one Docker chooses, which can be the lab pool's
    default `172.20.0.0/16`, so that `FYLGJA_LAB_POOL` is the remedy there and no subnet is fixed.
    The candidate's clone set its pool to a /16 apart from the default.
- **The example builds on the released packages** ([D-128](decisions.md#d-128)).
  - `fylgja-examples` has a uv project and a committed lock of its own, at the uv version this
    repository requires, its environment `.venv` at its root. It depends on `fylgja-core[server]`,
    `fylgja-infrahub` and `fylgja-netbox`, each pinned exactly at one release on PyPI. While plan
    1 was built that was 1.0.0: 1.0.1 was never released on its own, and its fixes, the one to a
    SIGTERM during the server's start among them, ship in 1.1.0 ([D-121](decisions.md#d-121)).
    The acceptance run moves the pins to 1.1.0's candidate, and its `main` takes 1.1.0 once it
    is released; `v1.1.0` is its first tag. It does not depend on `fylgja-nautobot`, since the
    example has no Nautobot source. *As built ([D-131](decisions.md#d-131)):* it depends on the
    core's base install, `fylgja-core[server]` in its `dev` extra alone, since its code imports
    the base install alone and its tests need the server; it is a uv workspace of one member,
    `orchestrator`, whose root `pyproject.toml` holds uv's tables alone.
  - **The pin is exact because the example's tests reach past the promise.** Its code imports
    the core's base install alone; its tests serve the core in process, through modules no page
    gives (`fylgja_core.server`, `containerlab`, `reconcile` among them). So moving to a new
    release is a commit of `fylgja-examples`, its tiers run and both demonstrations made again.
  - **Its packages are the core's wheel's.** The demonstration's core runs with the platform and
    probe packages its wheel carries, `FYLGJA_PACKAGES` unset ([D-106](decisions.md#d-106)),
    where `scripts/demo.py` set it before the move to the checkout's `psp/` and `probes/` (*as
    built*, [D-131](decisions.md#d-131): it takes the setting out of the core's environment
    whatever the host or `local/.env` holds); the tests load
    them from the installed core. `psp/` and `probes/` are not copied. At a pinned release the
    wheel's packages are the tag's, so the twin is the one the checkout's packages made.
  - **A test there that reads a path here** reads instead what the installed packages carry (the
    core's formats, `findings-1` among them, and its packages) or the example's own copy (a
    fixture, the example's formats). A test that holds a file of this repository's build, such
    as `core/setup.py`'s list of formats or a member's `pyproject.toml`, holds the installed
    distribution instead, or goes where it holds nothing of the example's.
  - **A change that needs both repositories** is made against a checkout of this one, named by a
    make variable of `fylgja-examples` that installs the checkout's members over the locked
    environment. The lock stays the release's, CI never uses the variable, and the change waits
    for a release before it merges there. How uv does this over a locked environment is read at
    plan 1's start. *As read and built ([D-131](decisions.md#d-131)):* the variable is `CORE`;
    `uv pip install -e` of the checkout's three members replaces the locked release silently,
    only `uv pip check` reporting it, `uv.lock` is unchanged, and `uv sync --locked` puts the
    release back, so `make venv CORE=<path>` prints that the environment is no longer the lock's
    and that `make venv` alone restores it (`fylgja-examples`' `design/verified-facts.md`, "uv
    0.12.23 over released packages").
- **Its version and its tags** ([D-128](decisions.md#d-128)). `fylgja-examples`' `VERSION` names
  the release, or the candidate, of the core it pins; the example's distribution takes it, and is
  published nowhere.
  - **A release's acceptance run makes the demonstrations there.** As
    [D-117](decisions.md#d-117) made them, from a fresh clone, now of `fylgja-examples`, on a
    branch of its own with its pins and `VERSION` moved to the candidate as installed from
    TestPyPI. *As built ([D-131](decisions.md#d-131), [D-132](decisions.md#d-132)):* that
    branch, `phase-12/3-candidate`, also named TestPyPI as an explicit index, with
    `[tool.uv.sources]` for the three distributions, amended the lock test to accept TestPyPI
    for them and widened the tree test's hosts of the lock by TestPyPI's file host; its wheel
    check ran with TestPyPI as an extra index, the script unchanged. It was not pushed, and the
    clone was made from the local repository at it, then switched to a branch of its own.
  - **After the release**, its `main` takes the release's pins and `VERSION`, its pure tier runs,
    both demonstrations are made again on the released packages, and that commit is tagged
    `vX.Y.Z`.
  - **A clone at a tag is a detached head**, which the Infrahub demonstration refuses
    ([D-111](decisions.md#d-111)); a run from a tag clones it and then `git switch -c` a branch.
  - `docs/integrating.md` and `docs/demonstrations.md` here link into `fylgja-examples` at the
    tag of the release they ship with, never at its `main`. That tag is made just after the
    release, so the links resolve once it is.
- **Its own process** ([D-128](decisions.md#d-128)). `fylgja-examples` carries an `AGENTS.md`, a
  `CONTRIBUTING.md`, a decision log of its own and a `verified-facts.md` that begins by pointing
  here. The entries here about the example, [D-085](decisions.md#d-085) to
  [D-088](decisions.md#d-088), [D-092](decisions.md#d-092) to [D-094](decisions.md#d-094),
  [D-097](decisions.md#d-097), [D-100](decisions.md#d-100), [D-101](decisions.md#d-101),
  [D-104](decisions.md#d-104) and [D-111](decisions.md#d-111), stay where they are, and bind it until an entry there supersedes
  one. A reading of Prefect, of Infrahub's checks or of NetBox's webhooks made later is recorded
  there.
- **CI.** `fylgja-examples` gates every pull request by lint, its pure tier and the check of the
  example's wheel, installed beside the pinned packages. Here the workflows do not change in
  this phase (phase 11 gives `publish.yml` the Nautobot reader's uploads): they run make
  targets, and `make lint`, `make test` and `make wheelcheck` lose the example's lines. *As
  built ([D-131](decisions.md#d-131)):* `fylgja-examples`' CI also runs `make linkcheck`; no CI
  ran on its candidate branch, which was not pushed, and there its wheel check passes only with
  TestPyPI as an extra index.
- **The workspace here** is `core`, `readers/infrahub`, `readers/netbox` and, by phase 11,
  `readers/nautobot` ([D-126](decisions.md#d-126)). `uv lock` drops Prefect and what only it
  needs. The tests that list the members and the distributions lose the example:
  `core/tests/test_workspace.py` (its members and its count of pins) and
  `core/tests/test_release.py`.

**The formats touched.** `plan-1` and `rehearsal-1` move unchanged to `fylgja-examples`'
`formats/`, where the rule of [D-066](decisions.md#d-066) holds for them: a change to either is
made there, in the change that needs it. `formats/README.md` here drops their rows and its
note 23 says where they went. No format changes.

**Non-goals.**

- **The readers released apart from the core**, or in a repository of their own.
- **A change of the example's behaviour**, or of a demonstration's, beyond the paths they read.
- **The example published**, or new demonstrations.
- **The history of the moved files in `fylgja-examples`.**
- **A library or a third repository shared by the two repositories' development stacks.**
- **A demonstration on the cluster**, which phase 10 left to a later phase.

**Anti-goals**, each a failure even if the acceptance run passes:

- a change of `fylgja-examples`' network or of its pins that changes a file here;
- a tier here that needs a checkout of `fylgja-examples`, or a tier there that needs a checkout of
  this repository;
- a readers' contract tier here that holds less of a reader than it held before: a test here is
  removed or changed only where it holds what the trim removes (the checks, the stage kind, the
  marks, the proposed change and its keys in `seed.json`, the example's accounts, the task
  workers' settings, the hook and the tag);
- the example, a demonstration or a reader behaving otherwise than it did;
- a link from a page here to `fylgja-examples`' `main`;
- a token in either tree.

**What is not yet read.** What uv does in each case below is read before the plan that leans on
it ([verified-facts.md](verified-facts.md), "uv 0.12.23", records the workspace as built):

- **Plan 1:** a uv project of one distribution locked against three distributions on PyPI; and
  the make variable's install of a checkout's members over that locked environment, and what a
  locked sync does to it after.
- **Plan 3**, or the next release: the pins moved to a candidate on TestPyPI, and installed from
  it with PyPI for everything else.
- **Plan 2:** that the readers' contract tiers pass on the trimmed seeds. Each reader's tests
  read the seed's branch and its stages' times, never a mark, by a search of their code. The
  trimmed run is the reading.

*As read:* each of the three. Plan 1's, on 2026-11-19, in `fylgja-examples`'
`design/verified-facts.md`, "uv 0.12.23 over released packages": a workspace of one member locked
128 packages against PyPI, the three distributions from the registry and the member editable, and
the make variable's install as above ([D-131](decisions.md#d-131)). Plan 3's, on 2026-11-21, in
the same file on its candidate branch, "The lock over TestPyPI, and both demonstrations from a
fresh clone, on fylgja-core 1.1.0rc1": with TestPyPI an explicit index for the three, the lock
named those three from TestPyPI and 125 packages from PyPI. Plan 2's, on 2026-11-21 at `152d0dd`,
in [verified-facts.md](verified-facts.md), "fylgja-core, phase 12: the readers' contract tiers on
the trimmed seeds": Infrahub's tiers 6 and 30 passed and NetBox's 13 and 45
([D-130](decisions.md#d-130)).

**Three plans, each a branch and a pull request useful on its own, in this order:**

1. **`fylgja-examples`** ([D-126](decisions.md#d-126), [D-127](decisions.md#d-127),
   [D-128](decisions.md#d-128)), beginning with its readings, on the maintainer's empty
   repository.
   - The moved tree, from the commit of this repository it names.
   - Its uv project and lock; its `Makefile`, the development stacks under Compose names of their
     own, and its `local/`; its fixtures and the tests that held paths here.
   - Its `AGENTS.md`, `CONTRIBUTING.md`, README, decision log and `verified-facts.md`; its CI.
   - The check of the example's wheel, moved from `scripts/wheelcheck.py`.
   - Lint, the pure tier and the wheel check pass, and both demonstrations pass from a fresh
     clone, on 1.0.0. It is not tagged before 1.1.0 is released.
2. **This repository without the example** ([D-126](decisions.md#d-126),
   [D-127](decisions.md#d-127)).
   - The moved files removed; `infrahub/` and `netbox/` trimmed, with `infrahub/tests/` and
     `netbox/tests/` held to the trim, `nautobot/` and its lines of `.env.example` (phase 11)
     left as they are; the workspace, the lock and the `Makefile`.
   - The core's tests that hold the example: `test_workspace.py`, `test_release.py`,
     `test_wheelcheck.py` (which reads `orchestrator/tests/test_boundary_edge.py`),
     `test_schemas.py`'s rows of `plan-1` and `rehearsal-1`, `test_compatibility_page.py`,
     `test_docs.py`, `pages.py` and `test_docs_demonstrations.py`; and `scripts/wheelcheck.py`'s
     check of the example's wheel.
   - The pages: `formats/README.md`, its rows and notes 11 and 23; `docs/compatibility.md`'s
     "Not promised"; `docs/integrating.md`, `docs/demonstrations.md`, `docs/README.md`,
     `docs/rules.md`, `docs/server.md`, `docs/glossary.md` and `docs/installing.md`; the README,
     `SECURITY.md`, each reader's README, `CONTRIBUTING.md`, `AGENTS.md` and
     `design/architecture.md`. Each link into `fylgja-examples` is at `v1.1.0`, the tag made
     there just after the release.
   - Both readers' contract tiers pass on the trimmed seeds; the pure tier, `make linkcheck`, the
     wheel check and the image check pass.
3. **The acceptance run, which is 1.1.0's** ([D-121](decisions.md#d-121),
   [D-128](decisions.md#d-128)). Before it, the maintainer makes the two GitHub environments
   and the two pending publishers of `fylgja-nautobot`, on TestPyPI and PyPI.
   - The candidate's version commit here, by `CONTRIBUTING.md`'s "Releasing": `VERSION`
     `1.1.0rc1`, the three readers' `fylgja-core` floor the same, `core/tests/test_release.py`,
     and the changelog's head, `## 1.0.1 - unreleased`, retitled and rewritten as `## 1.1.0rc1 -
     <date>`: 1.0.1's fix, the Nautobot reader published, and where the example and the
     demonstrations went. 1.0.1 was never released, so no section bears its number. The tag
     `v1.1.0rc1` uploads the four wheels to TestPyPI. *As built
     ([D-131](decisions.md#d-131)):* `core/tests/test_release.py` was not changed, since it reads
     `VERSION` from its file.
   - What D-117 checked of 1.0.0's candidate, on this one: each wheel installed from TestPyPI
     answers its `--version` and its commit, the server starts with `FYLGJA_PACKAGES` unset,
     and the live and cluster tiers pass at the candidate's commit.
   - From a fresh clone of `fylgja-examples`, a branch switched to and its pins and `VERSION`
     moved to the candidate as installed from TestPyPI, `make infrahub-demo` and `make
     netbox-demo` each end `passed`, with the maintainer watching. *As made
     ([D-132](decisions.md#d-132)):* the pins and `VERSION` were moved on the branch
     `phase-12/3-candidate` (`a27e199`), which was not pushed; the clone was made from the local
     repository at it, outside every worktree, and switched to `rc1-acceptance`.
   - `fylgja-nautobot` installed from TestPyPI beside the candidate's base install, outside both
     trees, reads the development Nautobot's seed into a blueprint the candidate's core
     validates; each reader's contract tier passes at the candidate's commit. *As made
     ([D-132](decisions.md#d-132)):* "validates" was read as the candidate's server filing the
     blueprint, `fylgja-core blueprint push`, and a bundle built from it.
   - `nornir-ospf` is cut again as a branch of `fylgja-examples`, and its demonstration passes
     with no change here. Its branch here is then removed, on the maintainer's word. *As made
     ([D-129](decisions.md#d-129), [D-132](decisions.md#d-132)):* its diff from `e7cdc0c` was 57
     paths, not the example's and the lock's alone; 38 were ported onto `fylgja-examples`' paths,
     11 were new, and the 8 of this repository alone (`core/tests/test_workspace.py`,
     `docs/cli.md`, two compiler facts and four golden deployments) were dropped, the OSPF
     fixtures keeping the branch's /31 on each link. Its demonstration ran in the candidate's
     clone, switched to `nornir-acceptance`, not in a fresh one, and passed on a second run after
     `make venv`, the first having failed on a `.venv` made for the candidate's lock.
   - The rest of the documents that place the example here are corrected: this document's
     opening and "Verification". The constitution's line on contract tests was amended with this
     section.
   - At the landing, the release's version commit on `main` (`VERSION` 1.1.0, the floors, the
     head `## 1.1.0 - <date>`) is the last before the tag `v1.1.0` publishes it. Then
     `fylgja-examples`' `main` takes 1.1.0's pins and `VERSION`, its pure tier runs, both
     demonstrations are made again on the released packages, and that commit is tagged
     `v1.1.0`, which the links here name.

   It closes the phase.

**Order beside phase 11.** Plan 1 may begin while phase 11 is built: it is another repository
and pins a published release, and it touches no file here. Plan 2 and plan 3 begin after phase
11 lands, from `phase-12-integration` cut from `main` then, this design rebased onto it and its
numbers confirmed: phase 11's plans and plan 2 edit the same files (the workspace and the lock,
the `Makefile`, `test_workspace.py`, `scripts/wheelcheck.py`, the compatibility page,
`docs/README.md`, `CONTRIBUTING.md`, `AGENTS.md`). Plan 2's links to `v1.1.0` resolve once that
tag is made. Live runs are one at a time, across both repositories and both phases.

**The phase is done** when the maintainer has watched this, running the commands, or with the
controller showing each command's whole output before the next:

- from a fresh clone of `fylgja-examples`, on a branch with its pins and `VERSION` at
  `1.1.0rc1`, `make infrahub-demo` and `make netbox-demo` each end `passed`, each report read by the maintainer in its source;
- `nornir-ospf`, cut again there, passes its demonstration, its diff touching no file of
  this repository;
- and `fylgja-nautobot` from the candidate reads the development Nautobot's seed into a
  blueprint the candidate's core validates.

*As made (2026-11-21 and 2026-11-22, [D-132](decisions.md#d-132)):* the controller ran each
command and showed its whole output. From the clone, `make infrahub-demo` and `make netbox-demo`
each ended `passed`, and the maintainer read each report in its source: "I read the rehearsal
thread, go ahead" and "I read the journal, go ahead". `nornir-ospf`'s demonstration passed in the
same clone, "I've read it". The Nautobot read gave one id twice, `2ee2f750…a639`, which the
candidate's server filed and built a bundle of. Beside that:

- 1.1.0's four wheels are on PyPI, and `fylgja-examples` is tagged `v1.1.0` at the commit whose
  demonstrations passed on them;
- here, both readers' contract tiers pass on the trimmed seeds, and the pure tier, the wheel check
  and the image check pass;
- `uv.lock` here names neither Prefect nor Nornir;
- and no test here reads a path of the example's, and no test there reads a path here.

*As made* beside it: the readers' contract tiers passed on the trimmed seeds, and the wheel check,
four wheels, and the image check passed, at `152d0dd` on 2026-11-21; the three contract tiers, the
live tier and the cluster tier passed whole at the candidate's commit; `uv.lock` names neither
Prefect nor Nornir. 1.1.0's wheels on PyPI and `fylgja-examples`' tag `v1.1.0` are not made at
this landing's design commit: they follow it, on the maintainer's word
([D-132](decisions.md#d-132)).

**Left to builder.**

- The names of the Compose projects and of the make variable, and the targets' names in
  `fylgja-examples`.
- Which fixtures it copies, and the shape of its tests' paths.
- The ids of its decision log's entries.
- The wording of the documents' links, within a tag.

## Sequence

0. **The baseline.** *Done.* The decision log ([decisions.md](decisions.md)), the
   constitution (`design/constitution.md`), the process (`CONTRIBUTING.md`) and this
   repository; the Go core frozen in the archived repository.
1. **Measure both runtimes.** *Done on 2026-10-30, and the multi-host stage on 2026-11-02.*
   See "What the measurements settled" and "The multi-host stage".
2. **Formats 1.** *Done on 2026-11-03.* The schemas are current in
   [`formats/`](../formats/README.md), the packages are converted, and the fixtures are
   blueprints. Every format has a model type in `core/src/fylgja_core/`; the blueprint
   module holds the id, the order rules and the cross-field rules; and the loaders for
   platform packages, probe packages and probe declarations hold each document to its
   schema and to the cross-field rules its schema names, with a rejection fixture per fault
   under `testdata/`. Two rules are the loaders' own: a probe package whose format this
   build has no mechanism for is refused at load ([D-014](decisions.md#d-014)), and a
   declaration's probe formats are checked against the loaded probe packages. The
   registry-level rule, two loaded packages with one id, is the server's, in phase 4.
3. **Compiler.** *Done on 2026-11-03.* Blueprint plus packages to bundle 1
   (`fylgja_core.compiler`, with `fylgja_core.mapping` deciding each interface by its
   package's rules). It is checked against the four fixtures for the **same facts** as the
   Go core's goldens: nodes, links, mapping rows, configurations, probes and omissions. Byte
   equality is not the target, since the formats changed. Lossy counts and ports shared by
   a rename are the driver plan's facts, since only the plan renders the rename, and are
   checked when the plan is built in phase 4. The defect fixtures became rejection tests:
   the compiler's under `testdata/compiler/rejected/`, and a test over imports enforces
   purity. What the compiler refuses and what it omits is [D-038](decisions.md#d-038): two
   choices bundle 1 made differ from the Go core (an interface no rule matches, and no link
   touches, is an omission fidelity reports rather than a refusal, and sharing is the
   plan's finding), a network with no devices is refused, a device's second management-only
   interface is an omission (`extra_management`), a device name is a DNS-1123 label,
   required by the blueprint schema, and a blueprint whose hashed body UTF-8 cannot encode
   is refused at the door. The rule catalogue starts at
   [`docs/rules.md`](../docs/rules.md).
4. **One named twin on the local driver**: the reconcile loop, the local store, create,
   readiness, push, show and destroy, through the API and the thin CLI. **No Kubernetes
   anywhere in this phase.** *Done on 2026-11-03.* It built the local store
   ([D-041](decisions.md#d-041)); the containerlab driver, its pure `plan` and its live
   `admit`, `apply`, `inspect` and `destroy` with the two recovery rules, every behaviour it
   relies on re-verified on containerlab 0.81.0; the credential provider, readiness and the
   two replace mechanisms ([D-027](decisions.md#d-027)); the reconcile loop, with runs and
   their events, which resumes after a kill at the phase after the one recorded
   ([D-023](decisions.md#d-023)); and API 1 on Starlette and uvicorn with per-client tokens,
   problem documents and watches by server-sent events, beside the thin CLI
   ([D-025](decisions.md#d-025), [D-026](decisions.md#d-026), [D-039](decisions.md#d-039)).
   The live end-to-end test runs `three-node` through `fylgja-core-server` and the CLI, with
   the server killed at every phase boundary of a create, during the deploy and during a
   destroy, each resumed to the state asked for. It left to phase 5 a probe host's
   readiness (probe hosts are deployed and their readiness skipped), steps (a new spec on a
   twin that exists answers `501`), verify, the flows, the Docker events trigger (the loop
   is kicked by writes and resyncs on a period), and the bundle diff route. It also left:
   the stray `containerlab deploy` a killed core leaves running in its own session, which the
   driver does not stop before it acts (the test that kills the server mid-deploy passed
   because the orphan had made the nodes before it ended; phase 5 read that such a deploy
   dies of SIGPIPE, at its next write by inference, since the core held its output as pipes,
   and gave the deploy a log file, [D-056](decisions.md#d-056)); a sweep of the eAPI
   configuration sessions a push leaves pending, beyond its best-effort abort; the CLI's
   reconnect of a watch the server ends early; and `schemas.formats_dir()`, which resolves
   `formats/` through the repository and so must change before the client is installed
   outside the tree.
5. **Step, verify and the burst** on the local driver: the bundle diff, a layer-1 step
   through the loop, verify's rules read from both ends, and one burst per probe. Settled
   and *done on 2026-11-04*; see "Phase 5". It built: configuration as an optional element
   of a blueprint, an unmanaged node pushed nothing ([D-048](decisions.md#d-048)); the bundle
   diff and its route; `changes` and `exec` on the seam, with `admit` holding a stepping
   twin's allocation ([D-049](decisions.md#d-049)); verify over gNMI with pygnmi and each
   probe's burst by `exec` ([D-051](decisions.md#d-051), [D-052](decisions.md#d-052),
   [D-053](decisions.md#d-053)); the step through the loop, the API and the CLI, with its
   refusals, its record before `applied`, its resume and its cancel, and a probe host's
   readiness by `exec` ([D-050](decisions.md#d-050), [D-054](decisions.md#d-054)); and a live
   tier that steps a twin through every fixture, kills the core at each phase boundary,
   cancels a step mid-apply and deletes a twin after a kill. Two driver rules came out of that
   tier: a destroy waits for a stray deploy and removes every container of the lab
   ([D-055](decisions.md#d-055)), and the deploy's output goes to a file so that a stray
   deploy runs to completion ([D-056](decisions.md#d-056)). It left to phase 6 the trigger
   that replaces the periodic resync, the CLI's watch reconnect and `schemas.formats_dir()`
   (item 6), and to later phases the flows beyond one burst per probe and the eAPI session
   sweep.
6. **The clabernetes driver**: the object store, the Lease, per-twin namespaces and node
   access. The driver conformance suite passes on both drivers. *Settled on 2026-11-05*; see
   "Phase 6". It takes up, from phases 4 and 5:
   - `formats/` shipped with the package, so the server and the client run installed outside
     the tree: the wheel carries the schemas and the OpenAPI document, and `schemas.formats_dir()`
     reads them from the installed package ([D-066](decisions.md#d-066));
   - the CLI's reconnect of a watch the server ends early, the server being remote for the
     first time;
   - the trigger that replaces the periodic resync, its shape decided with a pod watch in
     view beside the Docker events the local driver would use;
   - an allow-listed environment for every command the local driver runs
     ([D-065](decisions.md#d-065)). Each inherited the server's until phase 6, node
     credentials included; no deploy output read then held any
     ([verified-facts.md](verified-facts.md)), and the allow-list removes the question.

   Built, in the seven plans of "Phase 6": the formats in the package, the local driver's
   allow-listed environment and the CLI's reconnect; the object store; the clabernetes driver, its
   pure half and its live calls ([D-069](decisions.md#d-069)); the trigger and the restore
   ([D-070](decisions.md#d-070)); the core as a pod under its Lease, behind TLS
   ([D-071](decisions.md#d-071)); and the driver conformance suite, which passed on both drivers:
   on 2026-11-07 but for the cluster's cEOS scenarios, failed by a site whose deployed core held no
   EOS login, and those four on 2026-11-08 once the login was applied ("Verification"). *Done on
   2026-11-08*: the maintainer's own walk on the development cluster passed end to end, a twin
   created over TLS by the CLI from a workstation, stepped through every step fixture with
   `twin verify` after each, and destroyed, then a twin from `mixed` given its cEOS port, by the
   commands in [CONTRIBUTING.md](../CONTRIBUTING.md#running-the-core-on-a-cluster).
7. **Many twins**: concurrent create and step, and admission refused when capacity runs out.
   Several labs on the development host locally, and five twins on a 2–3-node cluster.
   *Settled on 2026-11-08*; see "Phase 7". Built, in its four plans: admission by the
   runtime's room on both drivers, the allocation's demand and the seam's eleventh call
   ([D-073](decisions.md#d-073), [D-077](decisions.md#d-077)); `GET /v1/capacity` and
   `fylgja-core capacity show` ([D-076](decisions.md#d-076), [D-079](decisions.md#d-079)); the
   read threads a twin's own, eight workers and the local driver's one deploy at a time
   ([D-074](decisions.md#d-074), [D-075](decisions.md#d-075)); and the many-twins scenario of
   the conformance suite. *Done on 2026-11-09*: the suite passed whole on both drivers with
   that scenario, three twins created, stepped and verified together locally and five on the
   cluster, their fifteen pods five a host, with no node unread and no wait expired, a twin
   of forty nodes refused with its shortfall and the capacity read agreeing, and nothing left
   ([verified-facts.md](verified-facts.md), "Three twins at once through the core" and "Five
   twins at once through the core"). No wait or budget was widened and no bound was set on
   the node clients ([D-078](decisions.md#d-078)). It left to later phases: a drain at the
   packages' requests; the node clients' connections for five twins on the cluster and for
   twins of tens of nodes; the refused twin's size read from the runtime and not fixed at
   forty nodes ([open questions](decisions.md#open-questions)); and the orchestrator's use of
   the capacity read and of `admission.capacity` as "ask again", which is phase 8's.
8. **Cut-over**, once phase 5 runs twins locally ([D-005](decisions.md#d-005)).
   *Settled on 2026-11-09*; see "Phase 8":
   - Write the Infrahub reader and the example orchestrator in this repository, new
     ([D-081](decisions.md#d-081)). They write blueprint 1 and call API 1 from the start
     ([D-006](decisions.md#d-006)).
   - Rehearse a proposed change end to end through Infrahub's own check, on both drivers.
   - Move Infrahub's registration here, and retire the Go core.
   - **The `hardware` driver** is a later release's feature, built on the seam as it then
     stands.

   Built, in the six plans of "Phase 8": the core's base install of the model and the client,
   and the client's call that follows a run ([D-084](decisions.md#d-084),
   [D-090](decisions.md#d-090)); the development Infrahub behind make targets, its registration
   and its seed ([D-083](decisions.md#d-083), [D-091](decisions.md#d-091)); the Infrahub
   reader, `fylgja-infrahub`, with its stale rule, its `head`, its reader document and its
   contract tier ([D-082](decisions.md#d-082), [D-089](decisions.md#d-089)); the example's
   rehearsal library, with its two documents and its report ([D-085](decisions.md#d-085),
   [D-086](decisions.md#d-086), [D-087](decisions.md#d-087), [D-092](decisions.md#d-092)); its
   Infrahub change source, the two checks and the Prefect edge
   ([D-088](decisions.md#d-088), [D-093](decisions.md#d-093)); and the acceptance run with the
   cut-over's documents. *Done on 2026-11-12* ([D-094](decisions.md#d-094)): the rehearsal ran
   through Infrahub's own check once with the core on the local driver and once with the core
   deployed on the cluster. Each time, a proposed change the maintainer created in Infrahub's
   UI, of the seeded branch with its marks, started it, and the rehearsal ended `passed`, its
   report read by the maintainer in the proposed change's thread
   ([verified-facts.md](verified-facts.md), "Infrahub 1.11.11", "A proposed change created by
   the maintainer in the UI, rehearsed through its own check, on the local driver" and "… on
   the cluster's core"). The registration is this repository's, and the Go core is retired.
   It left to later phases, or to the maintainer's word: pointing the registration at this
   repository on GitHub, and making the archived repository private; what a read of Infrahub
   costs as an instance's history grows; a check on a task worker that lacks its branch's
   commit, and one that runs for most of its `timeout`; what the stale rule does not yet rest
   on a reading of ([open questions](decisions.md#open-questions)); a NetBox reader and change
   source; a schema other than the DCIM library; and what the example leaves out by design
   ([D-086](decisions.md#d-086)).
9. **NetBox**, after the cut-over. *Settled on 2026-11-12*; see "Phase 9":
   - Write the NetBox reader, `fylgja-netbox`, beside the Infrahub reader
     ([D-095](decisions.md#d-095), [D-096](decisions.md#d-096)).
   - Give the example orchestrator a NetBox change source: marks taken as a branch is built,
     a tag that asks for the rehearsal, and the report as a journal entry
     ([D-097](decisions.md#d-097)).
   - Rehearse a seeded change of several steps from its tag, on both drivers.
   Built, in the four plans of "Phase 9": the development NetBox behind make targets, on a
   Compose network of its own, with its seed, its two accounts and NetBox's pin
   ([D-096](decisions.md#d-096), [D-099](decisions.md#d-099)); the NetBox reader,
   `fylgja-netbox`, with its bracket, its renders, its reader document and its contract tier
   ([D-095](decisions.md#d-095), [D-098](decisions.md#d-098)); the example's NetBox change
   source, with `stage mark`, the trigger of a tag, an event rule and a webhook, the report as
   a journal entry, and the edge's source a setting ([D-097](decisions.md#d-097),
   [D-100](decisions.md#d-100)); and the acceptance run with its runbook and the documents.
   *Done on 2026-11-13* ([D-101](decisions.md#d-101)): a branch the seed's script built in the
   development NetBox in two steps, each marked, was rehearsed from the tag the maintainer set
   on it by hand, once with the core on the local driver and once with the core deployed on
   the cluster. Each rehearsal ended `passed`, its report read by the maintainer on the
   branch's journal ([verified-facts.md](verified-facts.md), "NetBox 4.7.5 with
   netbox-branching 1.2.3", "A branch built in steps and marked by the seed's script, tagged
   by hand, rehearsed from its tag on the local driver, built while the maintainer watched,
   and its report as they read it on the Journal tab" and "A branch built in steps and marked
   by the seed's script through the cluster's core, its build's output shown to the
   maintainer, tagged by them by hand, rehearsed from its tag on the cluster's core, and its
   report as they read it on the Journal tab"). Phase 8's rehearsal through Infrahub's own
   check was made once more and passed. It left to later phases, or to the maintainer's word:
   how an engineer authors and marks a change of several steps in NetBox; Prefect's credential
   readable in NetBox's changelog, and what a deployment does instead; why Infrahub on the
   volumes kept since phase 8 failed to start twice of three and ran its own steps at about
   twice phase 8's times; why the cluster's rehearsal took 1.9 times the local driver's; a
   rule of verify that reads an address; a mark
   read through another core; what the reader's bracket and its account's grants do not yet
   rest on a reading of; and the small gaps of the last plan
   ([open questions](decisions.md#open-questions)).
10. **The first release**, after NetBox. *Settled on 2026-11-13*; see "Phase 10":
    - List a platform package's versions with their images, before the format is held
      ([D-102](decisions.md#d-102)); refuse once what raised without end, and make the
      local driver's pool a setting ([D-103](decisions.md#d-103)).
    - Demonstrate a rehearsal with one command a source ([D-104](decisions.md#d-104)).
    - Say what 1.0 promises ([D-105](decisions.md#d-105)); give every distribution one
      version, ship the packages in the core's wheel, and publish three wheels
      ([D-106](decisions.md#d-106)).
    - Document the commands, the API and the client for a user
      ([D-107](decisions.md#d-107)).

    Built, in the five plans of "Phase 10" and three changes beside them: a platform package's
    versions, each with its image, one a package, and the deletion that raised without end
    refused once in a core's life on both drivers ([D-102](decisions.md#d-102),
    [D-109](decisions.md#d-109)); the local driver's pool as the setting `FYLGJA_LAB_POOL`, and a
    teardown after a cancelled create that looks again on both drivers
    ([D-103](decisions.md#d-103), [D-110](decisions.md#d-110)); `make infrahub-demo`,
    `make netbox-demo` and `make demo-down` ([D-104](decisions.md#d-104),
    [D-111](decisions.md#d-111)); the environment by one uv workspace and its lock
    ([D-108](decisions.md#d-108), [D-115](decisions.md#d-115)); one `VERSION`, `--version` and
    `build` naming the commit, the packages in the core's wheel, three wheels and the workflow
    that publishes them ([D-106](decisions.md#d-106), [D-113](decisions.md#d-113)); the user's
    reference under `docs/`, each page held by a test ([D-107](decisions.md#d-107),
    [D-114](decisions.md#d-114)); the answers read open, a pattern's `$` the end of the text, and
    the page "What 1.0 holds" with the release's notes and their known limits
    ([D-105](decisions.md#d-105), [D-112](decisions.md#d-112)); and Infrahub's clients waiting
    out a shed request, the development database given 180 s to start and its ports on loopback
    ([D-116](decisions.md#d-116)). *Done on 2026-11-17* ([D-117](decisions.md#d-117)): the live
    and cluster tiers passed whole, each for the first time since phase 7, and the conformance
    suite whole on both drivers, on the candidate's core; `1.0.0rc2`, the second candidate, was
    published to TestPyPI and installed from it into an empty environment, and from a fresh
    clone at its tag `make netbox-demo` and `make infrahub-demo` each ended `passed`, each report
    read by the maintainer in its source ([verified-facts.md](verified-facts.md), "From new
    volumes, in a fresh clone at the candidates", under Infrahub and NetBox). The question of a
    core test whose margin was the host's load was answered. It left to later phases, or to the
    maintainer's word: 1.0.0 itself, its tag on `main`, its upload to PyPI and its GitHub release,
    and the archived repository's privacy; support for several versions of a platform, a device
    naming the version it runs, a second version listed and measured, and verify asserting the
    version a node runs, the reader of `conformance.version` with it; the better demonstrations,
    and a demonstration on the cluster; a published image and source distributions; a version's
    name that a parenthesis or `+` would need; the cancel's mark and the refused deletion, which
    a core restarted forgets; a fixed management address for each node on clabernetes, so that a
    recabled node is never replaced; `exclude-newer` for the two-week rule; the live wait of a shed
    request, which no run met; and the release's known limits, each among the
    [open questions](decisions.md#open-questions) but two, flows across a step and the cancel's
    mark on the cluster.
11. **Nautobot**, after the first release. *Settled on 2026-11-19*; see "Phase 11":
    - Write the Nautobot reader, `fylgja-nautobot`, beside the other two: Nautobot as it
      stands, each device's configuration rendered by Golden Config at the read, and a read
      bracketed by the changelog's time and counts and the template repositories' heads
      ([D-118](decisions.md#d-118)).
    - Run a development Nautobot with Golden Config at stated versions, seeded, and test the
      reader against it ([D-119](decisions.md#d-119)).
    - Build the reader here, and publish it in 1.1.0, the release phase 12 closes
      ([D-120](decisions.md#d-120), [D-121](decisions.md#d-121)).
    - Read the seed into a blueprint and verify its twin on the local driver.

    Built, in the three plans of "Phase 11": the development Nautobot with Golden Config behind
    make targets, its image of Python 3.14, its Git service and its seed, with the reader's account
    of fourteen `view` grants minting its own token ([D-119](decisions.md#d-119),
    [D-123](decisions.md#d-123)); the Nautobot reader, `fylgja-nautobot`, with its bracket of the
    changelog's newest row and count and the template repositories' heads, its renders, each
    setting's group's stored members held to its filter, its reader document `nautobot-reader-1`
    and its contract tier ([D-118](decisions.md#d-118), [D-122](decisions.md#d-122)); the fourth
    distribution, built, checked and publishable, the compatibility page holding it from 1.1.0
    ([D-120](decisions.md#d-120), [D-121](decisions.md#d-121), [D-124](decisions.md#d-124)); and
    the acceptance run with its runbook and the documents. *Done on 2026-11-20*
    ([D-125](decisions.md#d-125)): `fylgja-nautobot` read the development Nautobot's seed into a
    blueprint, twice to one id, and the core on the local driver created a twin of it, verified
    it, `held 19, failed 0`, and destroyed it, the maintainer running each command at the
    session's prompt ([verified-facts.md](verified-facts.md), "Nautobot 3.2.8 with Golden Config
    3.0.8", "The seed read, and a twin of it made, verified and destroyed while the maintainer
    watched, and the verdict as they read it"). It left to later phases, or to the maintainer's
    word: 1.1.0 itself, with the reader's two environments and pending publishers and its
    candidate's acceptance from TestPyPI, and until then an installing page that names the reader
    ([D-121](decisions.md#d-121), [D-124](decisions.md#d-124)); a change of Nautobot rehearsed,
    which waits for branching in the free edition; a library the three readers share; and what the
    reader does not yet rest on a reading of, several web instances and two writers at once among
    it ([open questions](decisions.md#open-questions)).

12. **The example in a repository of its own**, after phase 11. *Settled on 2026-11-19*; see
    "Phase 12":
    - Move the example orchestrator, its two formats and the demonstrations to
      `fylgja-examples`, starting its history at one commit; the core and the readers stay
      ([D-126](decisions.md#d-126)).
    - Give each repository its own network and its own development sources, the ones here
      trimmed to what the readers' tiers read ([D-127](decisions.md#d-127)).
    - Build `fylgja-examples` on the released packages, pinned exactly, its tags naming the
      release it passed on ([D-128](decisions.md#d-128)).
    - Make both demonstrations from a fresh clone there, and `nornir-ospf` cut again there with no
      change here.
    - Release 1.1.0, the four wheels, the Nautobot reader's among them
      ([D-121](decisions.md#d-121)), accepted on its candidate in both repositories.

    Built, in the three plans of "Phase 12": `fylgja-examples`, its history starting at one
    commit from this repository's `e7cdc0c`, with the example, its two formats, the
    demonstrations, copies of the seeds, the fixtures, the core's test fakes and boundary list
    and the reader's probe kind, its own process and CI ([D-126](decisions.md#d-126),
    [D-129](decisions.md#d-129)); its uv workspace of one member, locked against the released
    packages, the core's base install pinned with `[server]` in the `dev` extra, and the make
    variable `CORE` ([D-128](decisions.md#d-128), [D-131](decisions.md#d-131)); this repository
    without the example, its workspace of the core and the three readers, its lock naming
    neither Prefect nor Nornir, its development Infrahub and NetBox trimmed to what the readers'
    tiers read and its pages pointing into `fylgja-examples` at `v1.1.0`
    ([D-127](decisions.md#d-127), [D-130](decisions.md#d-130)); and 1.1.0's candidate,
    `1.1.0rc1`, with `nornir-ospf` ported as a branch of `fylgja-examples`
    ([D-121](decisions.md#d-121), [D-131](decisions.md#d-131)). *Done on 2026-11-22*
    ([D-132](decisions.md#d-132)): `1.1.0rc1` was published to TestPyPI and installed from it
    into an empty environment; the live and cluster tiers and the three contract tiers passed
    whole at its commit; `fylgja-nautobot` from it read the development Nautobot's seed twice to
    one id, which its server filed and built a bundle of; and from a clone of `fylgja-examples`
    at its candidate branch `make infrahub-demo` and `make netbox-demo` each ended `passed`, each
    report read by the maintainer in its source, and `nornir-ospf`'s demonstration passed in the
    same clone ([verified-facts.md](verified-facts.md), "fylgja-core, phase 12: the candidate
    `1.1.0rc1`"; `fylgja-examples`' `design/verified-facts.md` on its branches
    `phase-12/3-candidate` and `nornir-ospf`). It left to later phases, or to the maintainer's
    word: 1.1.0 itself, its version commit, its tag `v1.1.0`, its uploads to PyPI and its GitHub
    release; then `fylgja-examples`' candidate branch merged into its `main` with its facts,
    `main` taking 1.1.0's pins and `VERSION`, its tiers and both demonstrations made again on the
    released packages and that commit tagged `v1.1.0`, after which the links here into it
    resolve; `nornir-ospf` rebased onto that `main` and locked again, its two failing contract
    tests, an OSPF check run without the node login and a NetBox seed test whose expected
    configuration holds OSPF lines, left to a later fix there; and the environments' rule of
    type Tag, `local/.env` loaded again after a target that writes it, and `make venv` after a
    clone's switch of branch, which the process takes up after this landing.

## Verification

- **Formats**: every document the core emits validates against its schema. JCS ids are
  checked against a second, independent JCS implementation.
- **Compiler**: the four fixtures compile to the facts the Go core's goldens hold, tested by
  a small test that reads those goldens while they exist. The new bundles become the
  goldens.
- **API**: a pytest suite written from the OpenAPI document, run against the deployed
  service.
- **Driver `plan`**: pure fixture tests, one bundle rendered by each driver.
- **Live tier, local driver** (no Kubernetes): pytest end-to-end tests of the nine
  end-to-end behaviours, and several twins at once.
- **Driver conformance suite** (`core/tests/conformance/`): one set of scenarios, written once
  over a harness per driver, run on each driver's own runtime. It holds a twin created and shown;
  stepped through every step fixture with verify after each and the burst held, and the step's
  refusals; the core killed at each phase boundary of a create and of a step, during an apply and
  during a destroy, a waiting CLI riding through, a deletion after a kill, and a step cancelled; a
  node replaced behind the core and restored without the resync, and one stopped, reported missing
  and never made; leftovers read at each destroy and at the session's end, on the cluster by the
  twin's label; node access, each node read through its own transport at its recorded address;
  and isolation over TCP between two twins and from a third namespace, where the driver declares
  it. Locally twins are kept apart by names, so the isolation scenario skips; on clabernetes a
  stopped node is not expressible, clabernetes 0.10.1 scaling a node's Deployment back to one
  within 1.3 s, so that scenario skips. It passed on both drivers: on 2026-11-07, 48 tests and a
  skip locally and 44 and a skip on the cluster, where the four cEOS scenarios failed on the site,
  the deployed core holding no EOS login; and those four on 2026-11-08, 22 of the steps module
  passing once the login was applied ([verified-facts.md](verified-facts.md)). The clabernetes
  run needs a 2–3-node cluster. Phase 7 added many twins at once (`test_many.py`): the harness's
  count, three locally and five on the cluster, created together and all Ready; each stepped
  while the others run, every step's verdict and the verify after it with no node unread and no
  wait expired; the capacity read before, during and after; a twin of forty nodes refused in a
  dry run and at its create with the shortfall named, the capacity read agreeing in its hosts and
  its sign; and every twin destroyed, leaving nothing. With it the suite passed on both drivers on
  2026-11-09, 53 tests and a skip on each ([verified-facts.md](verified-facts.md)). On
  2026-11-16 it passed whole on each driver again, on the candidate's core, its
  unchanged step held by its phases and its end-to-end bound one a harness, and on the
  clabernetes harness a recabled node held as recreated where a node added or removed moved its
  management address ([D-110](decisions.md#d-110), [D-117](decisions.md#d-117)).
- **Resumption**: kill the core mid-phase on each driver; the twin reaches its desired state
  or is cleaned up. The suite's kill scenarios do so on both drivers, where the kill found the
  run unfinished ([D-072](decisions.md#d-072) names the two boundaries it did not on the
  cluster).
- **The readers, and the example orchestrator in `fylgja-examples`**: each reader's pure tier,
  and its contract tier against a real instance of its source, Infrahub, NetBox or Nautobot with
  Golden Config, with the same read twice giving one id. The example's own tests are that
  repository's: its rehearsal library over a fake source and the core's own server on its fake
  runtime, and each change source's contract tier against its source. A proposed change was
  rehearsed through Infrahub's own check on each driver ("Phase 8"), a branch from its tag in
  NetBox on each driver ("Phase 9"), and a twin created on the local driver from the Nautobot
  reader's read of its seed, verified and destroyed ("Phase 11").
- **The release**: the wheel check, which installs each published wheel into an empty
  environment, the Nautobot reader's too, and starts the core's server with no
  `FYLGJA_PACKAGES`; `make wheels`, which builds four wheels, the Nautobot reader's published
  from 1.1.0 ([D-121](decisions.md#d-121)); the image check; the
  release check before any upload, which holds the wheels to the tag, the commit and the version;
  the tests that hold each user page to the code; and, at a candidate, its wheels installed from
  TestPyPI and both demonstrations run from a fresh clone of `fylgja-examples` on a branch whose
  pins and `VERSION` are the candidate's, that repository having no tag before the release, and
  made again there at the release's tag after it ("Phase 10", "Phase 12").

## The multi-host stage (2026-11-02)

The clabernetes measurements of 2026-10-30 ran on a kind cluster on one host. The
multi-host stage repeated them on three Proxmox VMs running k3s v1.37.1+k3s1, each with
8 vCPU, 24 GiB and 80 GB on spinning disks. It decided the production cluster's shape
([D-036](decisions.md#d-036)) and confirmed clabernetes for production
([D-017](decisions.md#d-017)). The facts are in
[verified-facts.md](verified-facts.md#k3s-v1371k3s1-three-servers-with-clabernetes-0101).

| Question | Answer | Decision |
|---|---|---|
| The cluster | Three k3s servers with embedded etcd, MetalLB 0.16.0 in layer 2, clabernetes 0.10.1, and the private registry under Podman on one host | [D-036](decisions.md#d-036) |
| etcd | **Lost its leader on spinning disks** when three hosts unpacked an image at once, and k3s restarted on two servers. Relaxed timings and pulls one host at a time cut it to blips of 2–3 s. Production puts etcd on SSD | [D-036](decisions.md#d-036) |
| Spread | The default scheduler put each three-node twin one node per host, so every link crossed hosts over VXLAN | — |
| Steps across hosts | As on kind: default modes replace the cEOS pods (136–138 s); switching every node to `live` replaces every pod; `live` replaces none (25 s) | [D-015](decisions.md#d-015) |
| Node access over the LAN | **Refused for some nodes** by the twin's NetworkPolicy, until each Service was set to `externalTrafficPolicy: Local` | [D-037](decisions.md#d-037) |
| Isolation | Holds over TCP. Ping is no test: k3s's policy controller accepts ICMP echo into every pod | [D-019](decisions.md#d-019), [D-037](decisions.md#d-037) |
| Five twins | Three created at once were Ready in 89–119 s with the images present. 15 nodes, 15 addresses; every node's push transport, SSH and gNMI answered | — |
| Use | About 6.8 cores and 23 GiB for the five twins. Per node: SR Linux 0.35–0.5 core and 1.6 GiB, cEOS 0.2–0.45 core and 0.9 GiB. The packages' `cpu` is now 0.5 | [D-015](decisions.md#d-015) |
| Drain | One host drained in 6 s; every twin Ready again in 94–114 s on the other two, at the same addresses, its moved nodes new pods. Nothing moved back after the uncordon | [D-036](decisions.md#d-036) |
| Teardown | 13–14 s for an SR Linux twin, 46–48 s for a mixed one; nothing left by label | [D-019](decisions.md#d-019) |

The twins ran on clabernetes' default requests (200m CPU, 512 Mi), not the packages'. The
packages' `cpu: 0.5` is set from what the nodes used. The scheduler placed twins at the
packages' requests on 2026-11-09, phase 7's five twins of fifteen pods five a host
([verified-facts.md](verified-facts.md), "Five twins at once through the core"); a drain at
those requests is still to be read ([open questions](decisions.md#open-questions)).

### Production cluster sizing

Five twins of 20 nodes is 100 nodes. At the packages' requests (SR Linux 2 GiB and 0.5 CPU,
cEOS 1.5 GiB and 0.5 CPU) that is up to 200 GiB and 50 CPUs, which two hosts must hold
while the third is drained. So: **three hosts of 128 GiB and 32 vCPU each**, with etcd on
SSD ([D-036](decisions.md#d-036)). The trial's three hosts of 8 vCPU and 24 GiB held five
three-node twins with a host drained, with 10–11 GiB to spare on each remaining host.

### Cluster prerequisites

On each host:
- x86_64, with no nested virtualization;
- SSD for etcd, or else `etcd-arg` `heartbeat-interval=500` and `election-timeout=5000` in
  `/etc/rancher/k3s/config.yaml`, with images pulled one host at a time;
- k3s pinned by version, installed with `--disable servicelb --disable traefik`;
- the private registry's CA in `/etc/rancher/k3s/registries.yaml`;
- the `vxlan` and `nf_tables` modules;
- on Ubuntu, the AppArmor widening for SR Linux's `rsyslogd` (`design/verified-facts.md`);
- inotify limits of at least 512 instances and 524,288 watches;
- time sync.

Between them:
- one L2 segment for MetalLB, with a pool outside DHCP of one address per node of every twin
  at once, and one more for the core's Service;
- open: TCP 6443 and 10250, TCP 2379–2380 (etcd between servers), UDP 8472 (flannel),
  UDP 14789–14790 and TCP 14791 (clabernetes).

And beside them, the private registry on a host outside the cluster, which is never drained
with it.

On the cluster, the storage class `local-path`, for the store's volume
([D-061](decisions.md#d-061)).

## Risks to watch

- **clabernetes maturity.** The 0.8 → 0.9 upgrade was destructive, and there is no in-place
  upgrade from before 0.9. Pin the version, and read each release's notes before moving.
- **The cEOS name pattern.** containerlab accepts a wrong cEOS interface name silently. The
  plan emits only rename output for cEOS, and conformance checks that every linked port
  appears in the NOS. The pattern's defect is worth reporting upstream.
- **Privileged pods** for SR Linux, and memory: five twins need the multi-node cluster by
  phase 6.
- **Distributing the account-gated cEOS image** without making it public: the private
  registry must stay private ([D-021](decisions.md#d-021)).
- **LoadBalancer addresses.** One per node means five twins of tens of nodes take hundreds
  of addresses. A bastion or ingress per twin returns if the pool runs short
  ([D-020](decisions.md#d-020)).
- **The core's own reconcile loop.** Under the conformance suite's kills, resuming held on both
  drivers during an apply and a destroy, and at every phase boundary of a create and of a step
  where the kill found the run unfinished: every one but a step's `verified` locally, and on the
  cluster every one but that and a create's `pushed`, where the kill found the run ended. Temporal
  is no longer the fallback ([D-072](decisions.md#d-072)). The suite's kill scenarios are the
  guard, and a kill the loop does not survive is a design document first.
- **Two drivers drifting apart.** The conformance suite is the guard, and so is the rule
  that nothing above the seam names a runtime. Pin containerlab to the version clabernetes
  embeds.
- **A seam shaped by containers alone.** Hardware claims rather than creates. The paper
  `hardware` driver above checks the seam before it sets.
- **An unexplained reading, not seen again.** An SR Linux marker was once read as present after
  its pod was replaced by a link-mode switch. The conformance suite read it absent after each of
  three pod replacements on the cluster, each the pod's deletion; the link-mode switch itself was
  not repeated. A replaced pod boots the kind's baseline, as [D-048](decisions.md#d-048) and
  [D-023](decisions.md#d-023) assume ([verified-facts.md](verified-facts.md)). Nothing relies on a
  replaced node keeping its push.
- **etcd's disks.** On spinning disks, etcd lost its leader under parallel image pulls.
  Production needs SSD; relaxed timings are only a fallback ([D-036](decisions.md#d-036)).
- **A store on one host.** Development's object store is one pod over a volume bound to a
  host, so a drain of that host stops the core's writes until it returns
  ([D-061](decisions.md#d-061)). Production points the core at replicated S3 storage.
- **lightkube** has one maintainer and a 1.0 three months old. REST over httpx is the
  fallback ([D-064](decisions.md#d-064)).
- **The Services' traffic policy is a patch.** clabernetes has no setting for
  `externalTrafficPolicy`, so the driver patches it and watches for drift
  ([D-037](decisions.md#d-037)). Worth asking upstream for a field.
