# Verified facts

A **verified fact** is something about a dependency that was checked against the running
system, not taken from its documentation or from memory: how containerlab, clabernetes,
kind, a network operating system, Docker, GitHub's runner, Infrahub, NetBox, Nautobot, Prefect
or the host actually behaves.

This file holds the facts the core relies on: its runtimes, the nodes it boots, the probes
it runs on a twin and the hosts it runs on. It also holds the facts the Infrahub reader and
the example orchestrator rely on, each read again here on the version named; those the
NetBox reader and the example's NetBox change source rely on; and those the Nautobot
reader and its development Nautobot rely on. The archived repository's facts about Infrahub
1.11.2, Prefect 3.8.8 and NetBox 4.7.4 stay there, and nothing here relies on them.

The example orchestrator is in `fylgja-examples` ([D-126](decisions.md#d-126)). The facts
below about it stay here, as the readings they are, and bind that repository; a later reading
of Prefect, of Infrahub's checks or of NetBox's webhooks is recorded in that repository's own
`design/verified-facts.md`.

- Each fact names the version it was verified against and the date.
- **Re-verify a fact on any upgrade** of the system it names.
- **A fact recorded here is trusted over recollection.** Before a change depends on a
  behaviour that is not here, verify it and add it
  ([how a change is made](../CONTRIBUTING.md#how-a-change-is-made)).

Terms are the [glossary](../docs/glossary.md)'s. Dates are written in full, `YYYY-MM-DD`.
- A date alone up to 2026-10-08 is a verification on Ubuntu 24.04.1; a later one is on Ubuntu
  26.04.
- *(26.04, 2026-10-08)* beside an earlier date is a re-verification on Ubuntu 26.04 on that
  date.

---

## containerlab 0.79.0

The development host moved to containerlab 0.81.0 on 2026-11-03, the version clabernetes
0.10.1 embeds, so that both drivers run one containerlab. The facts below were verified on
0.79.0 and stand until each is re-exercised on 0.81.0, which phases 4 and 5 do as they build
the local driver and the step; a fact re-verified there gets a *(0.81.0, date)* mark.

**Deploy, inspect and destroy**

- `clab deploy` creates `clab-<lab>/` beside the topology file, or under
  `CLAB_LABDIR_BASE` when it is set, mostly root-owned; `clab destroy --cleanup` removes
  it without root in about 1 s. *(2026-09-15; 26.04, 2026-10-08; 0.81.0, 2026-11-03)* On
  0.81.0 the destroy of a two-node lab took 1.26–1.4 s, eight times, once after a failed
  deploy; the directory itself is root's, and `destroy -t <file> --cleanup`
  removed it with a three-node lab in 1.5 s.
- **A one-SR Linux, one-cEOS lab joined by one link deploys in 49.1–55.5 s** (five
  deploys, an otherwise idle host). The same two nodes with no link took 87.6 s, the cEOS
  node's post-deploy holding the deploy for 84 s. *(0.81.0, 2026-11-03)*
- containerlab applies an SR Linux `.cli` startup snippet over the default configuration
  and commits it itself, so the snippet carries no `commit` line; LLDP and gNMI are on by
  default. *(0.77, 2026-09-15; 26.04, 2026-10-08)*
- **No startup-config means the kind's baseline.** *(2026-10-30; 0.81.0, 2026-11-03: the local
  driver's plan renders no startup-config, and every push of phase 4's live runs, the
  end-to-end test's three SR Linux nodes and the push lab's SR Linux and cEOS nodes,
  replaced onto the baseline and landed)*
  - SR Linux 24.7.1 holds hostname = node name, linked ports enabled, LLDP with
    neighbours, gNMI and JSON-RPC.
  - cEOS 4.32.0.2F holds the hostname, ports connected, LLDP on every port
    (`Management0` included) and gNMI on 6030.
  - On both, all of it survives the replace push (`load startup`, and `rollback
    clean-config` with `copy startup-config session-config`) and a repeat push.
- `inspect --all --format json` gives each container's `absLabPath`, always absolute;
  `labPath` is relative to the caller's directory when the topology file is under it, so
  decode `absLabPath`. *(2026-09-16; 26.04, 2026-10-08)*
- **`inspect -t <file> --format json`** prints on stdout an object mapping the lab's name
  to one entry per container, its log on stderr, in 0.12–0.24 s. *(0.81.0, 2026-11-03)*
  - An entry's members are `lab_name`, `labPath`, `absLabPath`, `name`, `container_id`,
    `image`, `kind`, `state`, `status`, `ipv4_address`, `ipv6_address` and `owner`.
  - `name` is the container's, `clab-<lab>-<node>`: no member holds the node's own name.
  - `ipv4_address` carries the prefix length (`172.20.20.3/24`), so the management address
    is the part before the `/`.
  - `labPath` was relative (`push-explore.clab.yml`) with the caller in the topology's
    directory, and `absLabPath` absolute, as the `--all` fact above says.
- `inspect` reports an exited container's address as `N/A`. *(2026-10-03; 26.04, 2026-10-08)*
- A lab's node management addresses are reassigned at each deploy: read them after the
  deploy, never from an earlier one. *(2026-10-29; 0.81.0, 2026-11-03: a lab destroyed and
  deployed again gave `n1` `.4`, where its first deploy had given it `.2`)*
- **Labels.** The topology's `defaults.labels` reach every container, beside
  containerlab's own (`containerlab=<lab>`, `clab-node-*`, `clab-owner`). *(2026-10-30;
  0.81.0, 2026-11-03)* On 0.81.0 an SR Linux node carries exactly `clab-mgmt-net-bridge`,
  `clab-node-group`, `clab-node-kind`, `clab-node-lab-dir`, `clab-node-longname`,
  `clab-node-name` (the node's name in the topology), `clab-node-type`, `clab-owner`,
  `clab-topo-file` and `containerlab` (the lab's name); then the topology's `fylgja.twin`,
  and the image's own `description` and `org.opencontainers.image.*`.
- **Two labs at once**, each with its own `mgmt.network` and `ipv4-subnet`, deploy
  concurrently in 48–50 s, with distinct names, labels and hosts entries. Destroying one
  (1.6 s) leaves the other running. **Their management networks route to each other
  through the host** (3 ms ping between two labs' nodes). *(2026-10-30)* Re-exercised on
  0.81.0, all but the route *(0.81.0, 2026-11-03)*: `drv-live` and `drv-live-2`, three SR
  Linux nodes each, deployed at once through the driver in 53.1 s; destroying `drv-live`
  (1.6 s) left `drv-live-2` running, with its hosts block whole. **The route between two
  labs, which `isolation: names` rests on, was not re-exercised in phase 4**: it stands from
  0.79.0.
- **Three labs at once through the driver.** *(0.81.0, 2026-11-08)* `ml-1`, `ml-2` and `ml-3`,
  three SR Linux nodes each, applied under `asyncio.gather` on the development host, with no container running (load
  1.0 at the first sample)
  (`core/tests/live/test_many_labs_live.py`): the deploys ran one after the other under the
  driver's lock (D-074), in apply order, each `deploy.log`'s first line at or after the
  previous one's last timed line (to the second: 85170 to 85208, 85208 to 85249, 85249 to
  85297, seconds of the day). They took 37.7 s, 41.2 s and 48.3 s, 127.2 s in all, against
  about 53 s for two labs deployed together. Every deploy passed its post-deploy: each `apply`
  returned, and each twin's `inspect` showed three nodes running. The 1-minute load average,
  sampled every 2 s, rose from 1.0 to 11.47 against 10 CPUs and was still rising when the run
  ended (6.7 after the first lab, 9.9 after the second, 11.5 at the end), so 11.47 is where
  the run ended, not a plateau. Host-wide established TCP connections (`ss`, every
  connection on the host, unrelated traffic included) stayed between 25 and 36 against a
  baseline near 30. All three labs were then
  destroyed, and the host held none of their containers, hosts lines, ssh configs or
  networks. The test drove `driver.apply`, `inspect` and `destroy` alone: the containerlab
  driver never touches the node HTTP client, whose push and readiness belong to the reconciler,
  and that did not run. So the `ss` reading is unrelated host traffic and says nothing about
  whether the node client needs a bound; its connections are to be read where twins are
  created through the core (phase 7's many-twins scenario, the next bullet).
- **Three twins at once through the core.** *(0.81.0, 2026-11-09)* The conformance suite's
  many-twins scenario (`core/tests/conformance/test_many.py`) on the development host, quiet
  before it (load under 2), three times: the module alone, within the whole suite, and the module
  alone again after the review's fixes. `cf-many-1` and
  `cf-many-3` from `three-node` and `cf-many-2` from `mixed`, created through the CLI with
  `--no-wait` in 0.5 s, were all admitted within 0.9 s of the last ask. The capacity read then
  showed 10 CPU and 25605–25642 MiB free, with all nine nodes pending (4.5 CPU and 17408 MiB, every
  twin's whole demand). The deploys ran one after the other under the driver's lock (D-074): the
  three were Ready 57.5–65.2 s, 122.6–143.0 s and 163.9–177.2 s after their asks, their applies
  36.9–44.3 s, 98.0–108.6 s and 139.2–150.0 s, the later two's holding their wait for the lock.
  Each apply, its wait for the lock included, stayed within its deploy's budget, 240 s for an SR
  Linux twin and 360 s for a mixed one, which starts only when the deploy does; the deploys' own
  times were not read apart from their waits. Once all were Ready the read showed 5.5 CPU and
  12688–12768 MiB free and nothing pending: the free memory had fallen 12834–12961 MiB from the
  reading before any twin, against a demand of
  17408 MiB, being the kernel's figure and not the packages'.
  - Each twin was then stepped while the others ran, the three steps asked within 1.0 s:
    `cf-many-1` to `three-node-unlinked` in 2.3–2.4 s; `cf-many-2` to `mixed-e2-port`, its two
    EOS nodes recreated, in 80.3–88.6 s (the apply 64.8–73.7 s); `cf-many-3` to
    `three-node-unlinked` in 66.1–75.1 s, its apply of 65.1–74.0 s nearly all its wait for
    `cf-many-2`'s deploy, where `cf-many-1`'s apply took 1.4–1.5 s. Every step ended `ok` with its
    wait settled at the first verify, after 0.26–0.64 s of its 90 s budget, with no node unread and
    no wait expired, and each `twin verify` after it held at its first ask.
  - A twin of forty SR Linux nodes, `cf-big`, was refused in a dry run (422 in 0.35–0.55 s) in
    the words "The twin needs 20 CPUs, and the host has 5.5 free with 0 pending. The twin needs
    81920 MiB of memory, and the host has 12684 MiB free with 0 MiB pending." (12674 MiB and
    12655 MiB in the later runs). The capacity read just after said 12686 MiB, 12669 MiB and
    12652 MiB free with nothing pending, within 5 MiB of the refusal's own reading. Its create was
    refused alike (exit 1, the run `rejected` in 0.47–0.53 s, nothing in the runtime), its own
    sentence reading 12679 MiB, 12690 MiB and 12663 MiB free.
  - The three destroys, asked together, took 2.4–3.7 s each, and all three were gone within
    4.3 s; the read then showed 10 CPU and 25488–25577 MiB free, nothing pending and no twin.
  - The host's established TCP connections to ports 443, 57400 and 6030, read every 2 s from
    `/proc/net/tcp` and `/proc/net/tcp6` (whose count equalled `ss -Htn state established
    '( dport = :57400 or dport = :443 or dport = :6030 )' | wc -l` read beside it, five times
    before the runs, iproute2 6.19.0), were at most 7 during the creates (5, 5 and 7 over the three
    runs) and at most 7 during the steps and verifies (7, 4 and 7), against 1–5 at the quiet samples before, between and after. The count holds the
    host's own connections to port 443 beside the core's, and misses one opened and closed between
    two samples: it rose at most 2 above its first sample during the creates (5 against 3, 5
    against 4 and 7 against 5) and at most 4 during the steps (7 against 3, 4 against 1 and 7
    against 4).
- **Residue.** *(2026-10-30)*
  - `docker rm` of a lab's containers, followed by `destroy --cleanup`, leaves the
    management network, the `/etc/hosts` lines and
    `/etc/ssh/ssh_config.d/clab-<lab>.conf`. *(0.81.0, 2026-11-03)* `docker rm -f` of a
    three-node lab's containers (0.84 s) leaves the same three: the network, the whole
    hosts block (both markers and every node's line) and the ssh config.
  - `destroy --name` refuses a lab with no containers. *(0.81.0, 2026-11-03: `Lab '<lab>'
    not found - no running containers.`, status 1)*
  - A deploy followed by a destroy clears all of it. *(0.81.0, 2026-11-03)*: no
    container, no `/etc/hosts` line, no `/etc/ssh/ssh_config.d/clab-<lab>.conf` and no
    management network was left after any of eight labs, a failed deploy among them. The
    deploy over that residue reuses the management network left behind; the driver's
    residue rule took 25.0 s, the deploy 24 s of it, where a fresh deploy took about 40 s.
  - A deploy refused at its start leaves only the management network. *(0.81.0,
    2026-11-03)* A node image that no registry serves (`fylgja.invalid/none:0`) was refused
    at its pull, status 1 in 0.55 s. containerlab creates the network before it pulls, and
    no lab directory, host entry or ssh config yet. The driver's `inspect` reads it as
    `residue` that is not root-owned, and `docker network rm` alone clears it.

**What the local driver reads and runs** *(0.81.0, Docker 29.8.1, 2026-11-03)*

- **A lab's containers** are listed by
  `docker ps -a --filter label=containerlab=<lab> --format '{{.Names}}'`. The label's value
  is the lab's name exactly, so `drv-live`'s listing never holds `drv-live-2`'s containers.
- **`docker inspect --type container <names…>`** answers a JSON array. The driver reads:
  - `Name`, with a leading `/`;
  - `State.Running`;
  - `State.StartedAt`, RFC 3339 with nanoseconds (`2026-11-03T19:55:43.416491086Z`);
  - `Config.Labels["clab-node-name"]`;
  - `NetworkSettings.Networks["clab-<lab>"].IPAddress`, the node's address in the lab's
    management subnet.
- **An exited container** keeps its last `StartedAt` and its `IPAMConfig.IPv4Address`; its
  `IPAddress`, `Gateway` and `MacAddress` are empty, and `State.Running` is false.
- **`/etc/hosts`** holds each lab's entries in a block between
  `###### CLAB-<lab>-START ######` and `###### CLAB-<lab>-END ######`, one line per node:
  `<ipv4>\tclab-<lab>-<node> <short id>\t# Kind: <kind>`.
  - An IPv4-only management network's block held no IPv6 line.
  - `clab-<lab>-` also begins another lab's names (`clab-drv-live-2-n1`), so the driver
    finds a lab's residue by its start marker.
- **`docker network inspect --format '{{json .IPAM.Config}}' <ids…>`** prints one line per
  network: a list of `{"Subnet", "Gateway"}` objects, or `null` for `host` and `none`.
  `docker image inspect` of an absent image (`No such image`) and `docker network inspect`
  of an absent network each exit 1.
- **`docker network inspect --format '{{json .Name}} {{json .IPAM.Config}}' <ids…>`**, which
  the local driver's `admit` asks so that a refusal can name a network
  ([D-103](decisions.md#d-103)), prints one line per network: its name as a JSON string, one
  space, then the list of `{"Subnet", "Gateway"}` objects, or `null`. *(Docker 29.8.1,
  2026-11-13)* Read by hand on the development host at 20:43 UTC, over the ids
  `docker network ls` gave, with no container running and nothing changed: six networks and
  six lines, in the ids' order; `"host" null` and `"none" null`; the bridge's and the three
  Compose projects' each a list of one object, the development NetBox's
  `"fylgja-core-netbox_default" [{"Subnet":"198.51.100.0/24","Gateway":"198.51.100.1"}]`.
  No network of two subnets stood, and none was read in this form. The live tier's
  `test_8_a_pool_a_docker_network_holds_is_refused_naming_it_and_the_setting` holds the
  form for `host` and for a network it makes with `--subnet` alone, which read
  `"fylgja-live-pool" [{"Subnet":"192.0.2.0/24","Gateway":"192.0.2.1"}]`.
- **`docker events`, the driver's account of a container started, dead or removed**
  ([D-058](decisions.md#d-058)). *(Docker 29.8.1, 2026-11-06)* Read by hand under `env -i`
  with `PATH` alone, as `cli.environment` gives a command on this host, with nothing else live
  running: `docker events --filter type=container --filter label=containerlab --filter
  event=start --filter event=die --filter event=destroy --format '{{json .}}'`, and beside it
  the same stream with no `label` or `event` filter, which showed every action.
  - It prints one JSON object a line as each event happens, and runs until killed: it was
    still running 4 s after the last command, and `SIGKILL` ended it (status 137). Each line
    was in the file it wrote within 1 s of its command; read a line at a time from a pipe, as
    `cli.follow` reads it, a `run`'s `start` and an `rm -f`'s `die` and `destroy` each arrived
    before the command had returned. An object holds `Type` (`container`), `Action`,
    `Actor.ID`, `Actor.Attributes`, `scope`, `time` and `timeNano`. `Actor.Attributes` holds
    the container's labels, `containerlab` (the lab's name) among them, beside `image` and
    `name`; a `die` adds `exitCode` and `execDuration`. The longest of the seven lines was 304
    characters.
  - For an alpine 3.24.2 container labelled `containerlab=evt-probe`: `docker run -d` printed
    `start`; `docker restart`, `die` then `start`; `docker stop`, `die`; `docker start`,
    `start`; `docker rm -f`, `die` then `destroy`. The filters dropped `create`, `kill` (twice
    in a restart and in a stop, the container's `sleep` ignoring SIGTERM until it was killed
    10 s later), `stop` and `restart`.
  - **A `docker exec` prints nothing through it**: its actions are `exec_create: true `,
    `exec_start: true ` and `exec_die`, which `event=die` does not match. A container without
    the label printed nothing for its `create`, `start`, `kill`, `die` and `destroy`.
  - **Its reader gone, it ends at its next line, of SIGPIPE.** Started in a session of its own,
    its stdout a pipe whose read end a separate reader process alone held, as a core holds it:
    with the reader killed by `SIGKILL` it ran on for 3 s with no event to print, and the next
    event, an `rm -f`, ended it 0.3 s later with status -13 and nothing on stderr. So a core
    killed with `SIGKILL`, which runs no cleanup, leaves its `docker events` running until the
    next event it prints (a labelled container's start, die or destroy).
  - Under a `DOCKER_HOST` naming a socket that is not there it printed nothing on stdout and
    exited 1 after 0.13 s. Its stderr was `failed to connect to the docker API at
    <DOCKER_HOST>; check if the path is correct and if the daemon is running: dial unix
    <path>: connect: no such file or directory`: it names `DOCKER_HOST`'s value, which can be
    an address of the site, so the driver logs neither a failure's stderr nor a line of the
    stream.
- **The daemon replays its last 256 events, and no older.** *(Docker 29.8.1, 2026-11-06)*
  `docker events --since <t> --until <t'>` replays what the daemon holds in memory. Right after
  an alpine container's `run`, the replay since a moment before it held its `create` and
  `start`, and through the driver's filters its `start`. After 90 `docker exec <container>
  true` (15.6 s; each adds `exec_create`, `exec_start` and `exec_die`), the replay since the
  same moment held 256 events, all `exec_*`, and through the driver's filters nothing; the
  replay since 0 held 256. So every `docker exec` the core runs (a probe host's readiness, a
  burst, a flow) adds three events to that buffer, and the driver asks for no replay after its
  stream ends: it names every lab on the host instead.
- **Every lab on the host** is listed by `docker ps -a --filter label=containerlab --format
  '{{.Label "containerlab"}}'`. *(Docker 29.8.1, 2026-11-06)* It prints one line per container
  that carries the label, the lab's name: a lab of two containers twice, a created and an
  exited container included, a container whose label is empty as an empty line, and nothing
  for a container without the label. With no such container it printed nothing and exited 0;
  under a `DOCKER_HOST` naming a socket that is not there it exited 1, with the stderr
  `docker events` gives.
- **`destroy -t <file> --cleanup` needs the topology file.** Without it, it exits 1
  (`Stat <file>: no such file or directory`) and removes nothing.
  - `destroy --name <lab> --cleanup` needs no file. It removes the containers, the hosts
    block, the network and the lab directory, but leaves
    `/etc/ssh/ssh_config.d/clab-<lab>.conf`: it removes `clab-.conf`, an empty lab name.
  - So the driver writes the topology and destroys with `-t`.
  - **`destroy -t <file> --cleanup` removes only the nodes its file names**, not every
    container with the lab's label. *(0.81.0, 2026-11-04)* A stray deploy of a three-node
    topology made `n3`, and the file then held a two-node topology of the same lab. The destroy
    removed `n1`, `n2`, the hosts block and the ssh config, exited 0, and left `n3` running on
    the management network. So the `docker network rm` after it failed, each time. Run again
    with only `n3` left, it printed `no containerlab containers found` and exited 0, `n3` still
    up. `destroy --name <lab> --cleanup` did the same: it parsed the file the container's label
    names, found no container, exited 0 and left `n3`. Then `docker network rm` refused,
    naming `n3` among the network's active endpoints. `docker rm -f` of `n3` and `docker network
    rm` cleared it. The driver's destroy removes such a container first
    ([D-055](decisions.md#d-055)).
- **`destroy -t <file> --cleanup` of a running lab removes its management network too**: the
  driver's `docker network rm` found nothing to remove in any run.
- **Timings through the driver** for `three-node`, three SR Linux 24.7.1 nodes, on a host
  with 27 GiB available:

  | Operation | Time |
  |---|---|
  | Deploy | 44.1 s and 39.9 s |
  | Repeat deploy | 0.73 s |
  | `--reconfigure` | 40.1 s |
  | Destroy | 1.5 s |
  | Two labs at once | 53.1 s |
  | The residue rule (deploy, then destroy) | 25.0 s |
  | `inspect` (one `docker ps`, one `docker inspect`) | 0.07–0.17 s |
  | Two `admit`s | 0.18 s |

  The whole live tier, seven tests, took 212 s twice. A one-node `linux` lab (alpine)
  deploys in 1.6 s.

**Interface names**

- **`nokia_srlinux` takes production names as aliases**: `ethernet-1/1` → `e1-1`, and
  breakout `ethernet-1/1/1` → `e1-1-1`. `inspect interfaces` lists each port's `alias`.
  *(2026-10-30; 0.81.0, 2026-11-03: the end-to-end test's topology, its links between
  production names such as `n1:ethernet-1/1`, deployed every time; the breakout alias was
  not re-exercised)*
- **An out-of-range SR Linux name** (`ethernet-1/99`, `ethernet-2/1`) passes `validate`
  and is refused in post-deploy, about 30 s in, after the containers exist (deploy rc 1).
  *(2026-10-30)*
- **`ceos` has no aliases.** It refuses `Ethernet2/1` and `Et4` at deploy start ("ethX or
  etX"). Its pattern `eth[1-9][\w.]*$|et[1-9][\w.]*$` is unanchored at the start, so
  `Ethernet1` passes and becomes a Linux port EOS never lists: a silent failure, which in
  that lab also held cEOS's post-deploy for about 6 minutes. 0.80 through 0.82 are
  unchanged. *(2026-10-30)* *(0.81.0, 2026-11-03: the push lab's cEOS node deployed with its
  link on the Linux name `eth1`; the refusals were not re-run)*
- **`validate` checks no interface name.** *(2026-10-30)*

**A killed or partial deploy**

- `/usr/bin/containerlab` is setuid root: it runs with the user's real uid and effective
  uid 0. *(2026-09-15; 26.04, 2026-10-08, 2026-10-30; 0.81.0, 2026-11-03: a running
  deploy's `/proc/<pid>/status` reads `Uid: 1000 0 0 0`)*
  - The kernel clears `Pdeathsig` when it starts, so a `clab deploy` outlives a parent
    killed with `kill -9`: stop a stray `clab` before acting. *(0.81.0, 2026-11-03)* A
    deploy whose wrapping shell was killed with `kill -9` ran on and completed; where its
    output went was not recorded. *(0.81.0, 2026-11-04)* A deploy whose parent,
    `fylgja-core-server`, was killed with `SIGKILL` ran on 1.0–22.0 s (every run with the
    output piped, before D-056: the whole tier's and the fix wave's included; the deletion
    figures among them are upper bounds, read when the destroy returned) and ended, at its
    next write by inference (the next bullet). Killed 10 s into a deploy adding a node, the
    plain deploy run after it ended made that node anew, though its container was present and
    answering (phase 5's steps block).
  - **A deploy whose output's reader is gone dies of SIGPIPE, at its next write by
    inference.** *(0.81.0,
    Docker 29.8.1, SR Linux 24.7.1, 2026-11-04)* One SR Linux node, in a lab of its own, was
    deployed in a session of its own, its stdout and stderr each a pipe whose read end only a
    separate reader process held, as `fylgja-core-server` holds them. Four deploys:
    - The reader left alive: containerlab wrote its log lines from 0.18 s to 1.89 s, the last
      `Running postdeploy actions`, then nothing until `Adding host entries` at 44.46 s, and
      exited 0 at 44.6 s, its table on stdout last.
    - The reader killed with `SIGKILL` 2.0 s and 12.0 s in, both in that quiet stretch: the
      deploy ended 35.4 s and 32.2 s in, its wait status `SIGPIPE` (-13). The node's
      container was made and running; no host entries or ssh config were written, and the
      network and the lab directory were left.
    - The reader killed 0.41 s in, after `Creating docker network`: the deploy ended 0.56 s
      in, of SIGPIPE, with no lab directory or container, the network alone left.
    - Which write it died at is inferred, not seen: the line that followed in the run with the
      reader alive, `Creating lab directory` or `Adding host entries`, each written before
      what it names is done.
    - Each lab was torn down after it, by `destroy -t --cleanup` (status 0 each time, 0.99 s
      the one timed) and, for the last, `docker network rm`; no container, network, host entry,
      ssh config or `containerlab` process was left.
    - So the strays the live tier met most likely ended so, which their timings fit: 1.0–1.2 s
      after a kill early in a step's deploy, before it made `n3`, and 11.9–22.0 s after one in
      `n3`'s post-deploy wait (phase 5's steps block; every run with the output piped, the
      whole tier's included).
      Their status was not read: no process the tier runs was their parent once the server
      was killed.
  - **A deploy whose output goes to a file runs to completion once its parent is killed.**
    *(0.81.0, Docker 29.8.1, SR Linux 24.7.1, 2026-11-04)* The same one-node lab, deployed in
    a session of its own by a parent process that opened `deploy.log`, gave the deploy that
    file for stdout and stderr and closed its own copy, as `cli.run` does since D-056. Four
    deploys: the parent left alive (the control) ended in 40.8 s; the parent killed with
    `SIGKILL` 0.47 s, 2.07 s and 12.07 s in, the deploy ran on each time and ended 47.5 s,
    40.4 s and 46.9 s in. Each left the node's container up, the lab's four hosts lines
    (the two markers, the node's IPv4 and IPv6 entries), the ssh config, and a log of 19
    lines ending in containerlab's table. The deploy's exit status was not read (the parent
    that would have reaped it was dead); the table and the hosts block show it completed.
    `destroy -t --cleanup` of each exited 0 and left no container, network, host entry, ssh
    config or `containerlab` process.
  - **A failed deploy's output holds containerlab's log lines and the error alone.** *(0.81.0,
    Docker 29.8.1, 2026-11-05)* Read because `deploy.log` now persists in the twin's directory
    (D-056). Two one-lab deploys were run by hand with their output in a file, the core's
    environment inherited as `cli.run` leaves it: an image tag that does not exist
    (`ghcr.io/nokia/srlinux:0.0.0-does-not-exist`) failed at the pull in 1 s with 11 lines, the
    docker daemon's "failed to resolve reference … not found"; a link to `n1:e1-99` on SR Linux
    24.7.1 failed at post-deploy after 33 s with 20 lines, "invalid port 99, max is 58" in the
    error. Each output named the lab, the images, the nodes, the lab directory and the error,
    and nothing else: none of the five `FYLGJA_*` values in `local/.env` appeared in either
    (counted with `grep -cF`, each 0). The topology the driver renders carries no
    startup-config, environment or credential, so a deploy's output has nothing of the kind to
    echo; what reaches the nodes' credentials is the push and the gNMI reader, after the deploy.
    `destroy -t --cleanup` of each exited 0 and left the host clean.
  - `kill -9` from the user kills it. *(0.81.0, 2026-11-03)* A deploy of one SR Linux node,
    killed 4 s in, exited 137 at once. So did the local driver's budget kill, which sends
    `SIGKILL` to the command's process group (`cli.run`, with the command started in a
    session of its own): `CommandFailed` with status -1 after 4 s, and no `containerlab`
    process left.
  - **Some creates a killed client had sent are still made, and are listed only after the
    kill.** *(0.81.0, Docker 29.8.1, SR Linux 24.7.1, 2026-11-14)* Docker alone: five
    `docker create` clients started at once (three SR Linux, two `alpine:3.24.2`), each one's
    process group sent `SIGKILL`. Where the kill came 0.089, 0.118, 0.126 and 0.134 s in, a
    `docker ps -a` by the run's label taken right after it listed nothing; one or two of the
    five containers were listed afterwards, first seen 0.14, 0.13, 0.61 and 0.16 s after the
    kill (derivations), each `Created`, never started, its `Created` time before the kill, and
    the others were never made. Where it came 0.18 to 0.26 s in, the listing right after it
    held three to five. Through a core on the local driver, a deletion during a create's
    deploy of `three-node-probed`: the driver killed the deploy's group 27–29 ms after
    Docker's `Created` time of `n1`, `n2` and `n3`, and its teardown's listing, begun 96 ms
    after the kill (both derivations), held nothing. So it removed the management network
    alone (the removal succeeded) and the record was deleted, and the three containers were
    listed afterwards, `Created`. In a cut of the NetBox demonstration the same day, five such
    containers had `Created` times 0.20–0.25 s before the core logged the deploy stopped, and
    its teardown's listing, begun 0.10 s after that line (derivations), held none of them.
    Cuts through a core of the tree, the deletion asked at a set offset from the deploy's log
    line or from containerlab's first `Creating container` line in `deploy.log`: 15 cuts of
    `three-node` at the loop's shipped cancel poll of 0.5 s, by the offset, left none; with
    the poll set to 0.02 s for the runs, 17 cuts of `three-node` by the offset and 11 timed to
    the `Creating container` line left none, and 1 of 8 cuts of `three-node-probed` so timed
    left containers so. Once the driver's teardown after a killed deploy settled (the driver's
    `_settle`, listing the lab until it has been empty for 5 s), 16 cuts of
    `three-node-probed` so timed, at the 0.02 s poll, left none: in one, the teardown's listing
    held nothing and the settle's first, begun 0.43 s later (a derivation), held `n1`, `n2`
    and `n3`, which it removed. In five runs of a stream of SR Linux `docker create` clients
    (30 or 60, one every 0.005 to 0.03 s), killed 0.3–0.4 s after the lab's network stood,
    Docker's `create` events since the kill named two to five containers, the last 0.04–0.08 s
    after the kill by the event's time (derivations), and a listing taken at once missed one of
    them in one run.
- **A deploy killed in post-deploy** leaves running nodes that never answer, the network
  and the lab directory. *(2026-10-30)* *(0.81.0, 2026-11-03)* One SR Linux node killed
  4 s in, in its post-deploy, left the node running, the network and the lab directory, and
  no host entries or ssh config. containerlab creates the network, then the lab directory,
  then the containers; it writes the host entries and the ssh config only after the nodes'
  post-deploy. Whether that node ever answered was not checked. *(0.81.0, 2026-11-04)* It
  does not: one SR Linux 24.7.1 node, its post-deploy begun 2.0 s into the deploy, was
  killed with `SIGKILL` 7.0 s in (status -9, no `containerlab` process left). It left the
  node running with its management address and no host entries or ssh config, and its push
  transport never answered the readiness request: `readiness.timeout` after 88 s of a
  90 s budget.
- **A plain re-deploy of a partial lab skips containerlab's post-deploy** and leaves the
  bootstrap unapplied: after a killed deploy it returned 0 in 0.6 s and fixed nothing.
  Deploy over a partial lab with `--reconfigure`, which recovered the lab in 51.7 s.
  *(2026-09-15; 26.04, 2026-10-08, 2026-10-30)*
  *(0.81.0, 2026-11-04)* The same on 0.81.0: over that node, a plain `deploy -t` returned 0
  in 0.6 s with the container not restarted (`StartedAt` unchanged), and readiness timed
  out again after 88 s. `deploy -t --reconfigure` then returned 0 in 37.4 s, the node made
  anew (`StartedAt` moved), and its push transport answered 4.4 s later; `destroy -t
  --cleanup` took 0.9 s and left no container, network, host entry or ssh config.
  *(0.81.0, 2026-11-04)* A different case from this rule's, its own evidence untouched: a
  running three-node lab, after a step's deploy adding `n3` was cut short 10 s in by its
  parent's kill, and that deploy had ended. `n3`'s container was present and running, and its
  push transport answered the resume's probe 18.5–19.7 s after the kill. A plain `deploy -t`
  then took 23.6–25.1 s and made `n3` anew (`StartedAt` moved). What containerlab read to
  recreate it was not read (phase 5's steps block).
- **`--reconfigure` over a healthy lab recreates every node**: three SR Linux nodes in
  40.1 s, every container's `State.StartedAt` moved. *(0.81.0, 2026-11-03)*

**fylgja-core, phase 4: one twin end to end through API 1** *(0.81.0, Docker 29.8.1, SR Linux
24.7.1, 2026-11-03)*

The live end-to-end test (`core/tests/live/test_e2e.py`) runs `three-node` through
`fylgja-core-server` and the thin CLI, over a store in a temporary directory, on a host with
27 GiB available. It passed on its first full run and in the whole tier. As it grew a stricter
kill check and a deletion during the deploy, its next full run failed on a loop defect that
deletion found, since fixed, and the two after passed. *(2026-11-04)*

- **A create**, `twin create` to Ready, took 57.8–67.1 s end to end over eight runs: apply
  36.1–43.3 s, the three nodes' readiness 12.3–13.3 s, the three pushes 9.0–10.0 s together
  (2.9–3.5 s each), and compile, admit and plan under 0.2 s together. A destroy took
  1.4–2.1 s and left no container, host entry, ssh config or network.
- **A server killed with SIGKILL at each phase boundary of a create resumed the same run to
  Ready**, with no gap in its events' `seq` and no second create run. That held at
  `compiled`, `admitted`, `planned`, `applied`, `ready` and `pushed`, Ready 60.2–70.3 s
  after the create, five times. No kill caused a `--reconfigure`, and each create deployed
  once.
  - The kills at `admitted` and `planned` landed in the apply step's first `docker ps`,
    before its deploy began, so the run shows two `apply started` events and one deploy.
  - The kill at `pushed` landed before the run's end was written, and the resume wrote it.
- **A server killed 10 s into the deploy**: containerlab's deploy, run in a session of its
  own, ran on without the server. The resumed pass found the three containers, and each
  node's push transport answered within its readiness budget (46.6 s for the three, while
  the deploy finished), so it deployed nothing (apply `skipped`) and pushed: Ready
  72.2–78.9 s after the create.
- **A server killed during a destroy**: the restarted server took up the destroy run, and
  the twin was gone 2.6–3.2 s after its deletion was asked, nothing left on the host.
- **A deletion during the deploy**, asked once the deploy had made its three containers
  (0.9–1.6 s in): the loop stopped the deploy, killing its process group, and the cancel's
  `destroy -t --cleanup` of the partial lab took 0.75 s; the create run ended `failed`
  (`run.cancelled`), the destroy run `ok`, and the twin was gone 1.4–1.7 s after it was asked,
  no container, host entry, ssh config, network or `containerlab` process left. Asked 0.2 s
  in, before any container, it found only the management network, and removed it.
  *(2026-11-04)*
- The server answered its first request 0.5–1.2 s after each start; its 402–485 lines of log
  were each one JSON object, none holding the token or a password. The whole live tier, 27
  tests (the driver's, the push's and the end-to-end), took 904 s. *(2026-11-04)*
- Its harness moved to `core/tests/live/e2e.py` for phase 5's step module, and the module then
  passed alone again, 12 tests in 631.7 s. The create took 65.9 s. Ready came 62.0–69.7 s
  after a create killed at each boundary, and 73.8 s after one killed 10 s into the deploy.
  The twin was gone 2.7 s after a kill during the destroy, and 1.3 s after a deletion during
  the deploy. *(2026-11-04)*

**fylgja-core, phase 5: `changes` against the dry run** *(0.81.0, 2026-11-04)*

The live module `core/tests/live/test_changes_live.py` deploys the twin `chg-live` through the
local driver and steps it through every pair of the
[step fixtures](../testdata/blueprint/steps/README.md). Before each apply it compares `changes` with
`deploy --dry-run --format json` of the new topology, run with `CLAB_LABDIR_BASE` at the twin's
directory (**The dry run**, below). After it, each node's `State.StartedAt` says whether the
lab did what `changes` answered. Docker 29.8.1, SR Linux 24.7.1, cEOS 4.32.0.2F and alpine
3.24.2, on a host with 26 GiB available. **`changes` and the dry run agreed on every pair, in
every run that included it, and the lab agreed with `changes` on every node.** The one recreate
the dry run does not name is the hot-add, as [D-049](decisions.md#d-049) expects. The module
passed six times: alone in 262.5 s (14 tests), 260.1 s, 258.8 s and 255.6 s (15), its cEOS half
alone, and in the whole tier. The timings below are from the five runs that printed them.

| Step | The dry run (lists left empty are not shown) | `changes` | Apply; nodes made anew |
|---|---|---|---|
| `three-node` → `three-node-n1-disabled`, and back | nothing: every list empty | every node kept | 0.72–0.76 s each; none |
| `three-node` → `three-node-unlinked` | `deleted-endpoints` `n2:e1-2`, `n3:e1-1` | `n2`, `n3` recabled; `n1` kept | 0.77–0.83 s; none |
| → `three-node`, the link back | `added-links` `n2:e1-2 -- n3:e1-1` | `n2`, `n3` recabled; `n1` kept | 0.84–0.89 s; none |
| → `two-node` | `deleted-nodes` `n3`; `deleted-endpoints` `n1:e1-2`, `n2:e1-2` | `n3` removed; `n1`, `n2` recabled | 1.25–1.34 s; none |
| → `three-node`, the node back | `added-nodes` `n3`; two `added-links` | `n3` added; `n1`, `n2` recabled | 23.2–24.3 s; none |
| → `three-node-probed` | `added-nodes` `n1-loop-a`, `n1-loop-b`; two `added-links` | the hosts added; `n1` recabled; `n2`, `n3` kept | 2.23–2.46 s; none |
| → `three-node-probed-moved` | `recreated-nodes` both hosts, each with `node-change-reasons` `config drift: Exec`; two `added-links`; `deleted-endpoints` `n1:e1-10`, `n1:e1-11` | the hosts recreated (`exec`, `links`); `n1`, `n2` recabled; `n3` kept | 2.78–2.88 s; both hosts |
| → `three-node`, the probe gone | `deleted-nodes` both hosts; `deleted-endpoints` `n2:e1-10`, `n2:e1-11` | the hosts removed; `n2` recabled; `n1`, `n3` kept | 1.30–1.36 s; none |
| → `three-node-n3-eos` | `recreated-nodes` `n3`, `config drift: Kind, Image, KindSpecificConfig`; `added-links` `n1:e1-2 -- n3:eth2`, `n2:e1-2 -- n3:eth1`; `deleted-endpoints` `n3:e1-1`, `n3:e1-2` | `n3` recreated (`image`, `kind`, `links`); `n1`, `n2` recabled | 51.7–60.3 s; `n3` |
| `mixed` → `mixed-e2-port` | `added-links` `e1:eth10 -- e2:eth10`, and no node named | `e1`, `e2` recreated (`hot_add`, `links`); `s1` kept | 57.9–59.9 s; `e1`, `e2` |

`three-node-unmanaged` renders the same topology as `three-node-n1-disabled`: both change only
a configuration, so the first row stands for both.

- **The dry run over a running lab** answered `deployed-lab: false`. Each empty node list
  (`added-nodes`, `deleted-nodes`, `recreated-nodes`, `restarted-nodes`, `started-nodes`) was
  `[]`, never null, and no plan carried `lab-name`. Each answer took 0.25–0.41 s.
  - `node-change-reasons` appeared only beside a recreate.
  - `restarted-nodes` and `started-nodes` were empty in every step: every node is under `live`.
  - A link is `"<a> -- <b>"`, in the kind's alias names for SR Linux (`n2:e1-2`), where
    `changes` names SR Linux ports by their production names (`n2:ethernet-1/2`).
  - `deleted-endpoints` lists each port that a node in both topologies no longer has. A
    removed node's ports are not listed, nor is a port that stays with a new far end (a
    moved host's `eth1`).
- **A recabled node kept its incarnation in every step**, SR Linux re-cabled live. A recreated
  node's `StartedAt` moved, and no other node's did. The moved hosts' `exec` lines ran anew:
  `n1-loop-a`'s `eth1` held `10.2.10.2/24` and no `10.1.10.2`.
- **The hot-add recreate holds** (six runs, five of them printing). `apply` ran `docker rm
  -f` on `e1`, then on `e2`, each in 0.4–0.6 s, then a plain `deploy -t`, with no
  `--reconfigure`, from 0.9–1.1 s in. The deploy made both nodes anew with their ports, and
  the apply took 57.9–59.9 s.
  - `s1` kept its incarnation. Its two ports to the recreated nodes, `e1-1` and `e1-2`,
    were listed in its `/sys/class/net` after the step, each with a new ifindex in the two
    runs that read them (`1263` to `1274` and `1265` to `1280`; `1326` to `1337` and `1328` to
    `1343`). So the deploy made new interfaces for them in `s1`'s namespace, since a veth
    goes with its peer's.
  - EOS listed `Et10` on each node the first time it was asked, 0.4–1.0 s after the apply
    returned, the nodes asked in turn. In three runs it read `unknown` at first, with type
    `Unknown`, and it read `connected` (`EbraTestPhyPort`, `full`, `1G`) 0.5–3.5 s after
    the apply.
  - `e1` then listed `Et1`, `Et2/1` and `Et10`, all `connected`.
  - The dry run before the step named neither node.
- **`changes` takes a port not in the deployment applied before for one not present at
  boot**, since it compares two topologies and never asks the node. So a cEOS port removed in
  one step and re-added in the next counts as new: the link back answers `e1` `recreated`
  (`hot_add`, `links`), where the runtime would re-cable it live with no restart (**`cEOS
  live`**, under **Reconciling a running lab**, below). It is a recreate the step does not
  need, in the safe direction: the node gets its port either way. The pure tier pins that
  pair, `mixed` without its `e1:Ethernet1` link and then `mixed`; it was not run live.
- **cEOS's CLI through `docker exec`**: `Cli -c 'show interfaces Ethernet10 status'`, with no
  `-p 15`, took 0.26–0.51 s.
  - It answers status 0 and a table that names the port by its short name, `Et10`, never
    `Ethernet10`.
  - For a port the node lacks it answers status 1, with `% Invalid input at line 1` on stdout
    and stderr empty.
  - After `mixed`'s deploy, EOS answered at its first try, 0.5–0.6 s after the apply
    returned. Its linked ports read `connected` in one run and `unknown` in four.
- **`exec` in a probe host**, through the driver:
  - `ping -c 1 -W 1 127.0.0.1` answered status 0 in 0.13–0.15 s. Its stdout held busybox's
    summary, `1 packets transmitted, 1 packets received, 0% packet loss`.
  - `false` answered `Exec(1, "", "")` in 0.12–0.14 s.
  - **The ping package's own readiness command**, rendered with
    `probe_package.host_values` as the loop's ready phase renders it, is `ip -4 -o addr show
    dev eth1`, ready once its stdout holds the host's address with its prefix. In each of the
    two hosts it answered status 0 in 0.13 s, stderr empty, and one line on stdout, ending in
    a newline, from BusyBox 1.37.0's `ip` (alpine 3.24.2's `/sbin/ip` is a link to busybox).
    `n1-loop-a`'s:
    `1304: eth1    inet 10.1.10.2/24 scope global eth1\       valid_lft forever preferred_lft forever`.
    It starts with the port's ifindex, and the backslash, then seven spaces, is where `-o`
    folds the record's second line into the first. After the probe moved, each host showed
    its new address (`10.2.10.2/24`, `10.2.11.2/24`) and not its old one. *(the sixth run,
    2026-11-04)*
  - An `exec` into a node the lab lacks raised `DriverFailed` in 0.07 s.
- **Docker 29.8.1, for a container that does not exist**:
  - `docker exec <name> true` exits 1 with nothing on stdout. Its stderr is
    `Error response from daemon: No such container: <name>`, ending in a newline.
  - `docker rm -f <name>` exits 0 and writes nothing, in 0.07 s. So a hot-add removal that a
    resume repeats is a plain success, and the driver's `No such container` branch is not
    reached on this host.
- **`admit` with the held deployment** answered the held allocation in each step. It took
  under 0.01 s, and 0.06–0.10 s when it checked that the gated cEOS image was present.
- A deploy of `three-node` took 39.5–40.6 s, and one of `mixed` (two cEOS nodes, one SR Linux)
  55.0–57.1 s. A destroy took 1.1–1.8 s and left no container, host entry, ssh config or
  network. The whole live tier, 42 tests (this module's first 14 among them), took 1207 s.

**fylgja-core, phase 5: verify over gNMI** *(0.81.0, pygnmi 0.8.15, 2026-11-04)*

The live module `core/tests/live/test_verify_live.py` deploys the twin `vfy-live` from
`three-node-probed` through the local driver. It waits for each device node's push transport
and each probe host's readiness command through `exec`, pushes every node's configuration, and
runs `Verifier.verify` with the real gNMI reader and the driver's `exec`. Then it does the same
for `vfy-live-mixed` from `mixed`, its `e1` configuration edited to `hostname leaf-01`. Docker
29.8.1, SR Linux 24.7.1, cEOS 4.32.0.2F and alpine 3.24.2. Its first two runs found the
answers' shapes, which the reader was changed to read (the **gNMI** facts under SR Linux and
cEOS, below), and a stopped node holding a read. The third passed, 15 tests in 292 s, and so
did the fourth, in the whole tier.

- **Verify of `three-node-probed` is `ok` in 2.34–2.35 s** (the three runs after the reader
  was changed): 19 held (8 ports
  enabled, 6 neighbours, 3 claims, 2 bursts) and 5 skipped (the 3 configured host names,
  reported; the 2 synthesized links' neighbours). The three Gets run at once, about 0.5 s;
  the bursts run after them, one at a time.
- **A burst through `exec`**, `ping -c 5 -i 0.2 -W 2`, took 0.93–0.95 s in four runs, every
  echo answered: the first burst's first echo in 60–64 ms, every other in 0.6–0.9 ms.
- **A node stopped is a `failed` verdict**, by `containerlab stop --node n3` (0.68–0.70 s) and
  by `docker stop` (0.50–0.72 s) alike, in 16.2–16.9 s in the last two runs: one
  `verify.node.unread` on `n3`, its read cut at 15 s (`TimeoutError`). `n3`'s six assertions
  and the two neighbours facing it are skips; 12 held, none failed. Before the read was
  bounded, a verify with `n3` just stopped took 73.3 s.
- **`containerlab start --node n3` keeps the node's links** (0.67 s). Its push transport
  answered 29.6–30.4 s later, `e1-1` and `e1-2` in its `/sys/class/net`, and verify was `ok`
  again 9.7 s after that, at its second try, in both runs: the first was `nonconforming`, two
  neighbours not yet listed.
- **`docker start` loses them.** Started again after `docker stop`, `n3`'s push transport
  answered 29.7–30.0 s later (four runs). Its `/sys/class/net` no longer listed `e1-1` and
  `e1-2`, holding only `gway-2800`, `lo`, `mgmt0`, `mgmt0-0` and `monit_in` (three runs). The
  far ends were not read; since a veth's peer goes with it, they are taken to have lost
  theirs. Verify was `nonconforming`: each end of `n3`'s two links lists no neighbour (4
  failed, 15 held, 5 skipped), steady over 127 s of polling (18 tries) in one run and the
  same at each later run's one read, while each port's admin state still read `enable`.
- **A configured node's host name is reported**: on `vfy-live-mixed`, `e1`'s skip names
  `leaf-01`, and the neighbours facing it, `s1:ethernet-1/1` and `e2:Ethernet1`, held against
  `leaf-01`. Verify was `ok` at its first try, in 0.27–0.46 s: 15 held (6 ports, 6
  neighbours, 3 claims) and 3 skipped.
- **An abandoned read keeps its thread.** pygnmi's Get has no deadline, so a read cut at its
  budget keeps its thread until the TCP connection fails: one ended 38.8 s after `docker
  stop`, seen when `asyncio.run` waited for it to close the loop, the reads then running on the
  loop's default executor (min(32, CPUs + 4) workers, 14 on this 10-CPU host), where under
  sustained node loss healthy nodes' reads could queue behind abandoned ones. That design note
  is answered by phase 5's plan 5: each read is a daemon thread of its own, at most 16 at once
  (`gnmi.READ_THREADS`; since D-075, 2026-11-08, the sixteen are a twin's own pool) and one per node's address, so a node whose last read still runs is
  unreadable at once and its retries never add threads, and a read finding all 16 busy waits
  for one within its budget. The pure tier holds each of these. On Python 3.14.4 a read held in
  its thread neither held `asyncio.run`'s close nor the process's exit: the process exited in
  about 1 s with the read held 60 s, where with a `ThreadPoolExecutor` it was still waiting at 30 s.
  Not exercised against a node.
- **A TLS dial whose channel is not ready in time waits again, with the process's environment
  changed.** pygnmi's `wait_for_connect` (`pygnmi/client.py`, about line 320) catches the
  `FutureTimeoutError` of a channel that is not insecure, sets `GRPC_SSL_CIPHER_SUITES=HIGH`
  in `os.environ`, where it stays for the rest of the process, and waits another
  `gnmi_timeout` on the same channel. The reader's budget cuts the read first; its thread
  waits on. Read from pygnmi 0.8.15's source, not exercised.
- **An abandoned read no longer holds up a clean exit of `fylgja-core-server`.**
  `uvicorn.Server.run` is `asyncio.run`, whose `Runner.close` joins the default executor for up
  to 300 s (`asyncio.constants.THREAD_JOIN_TIMEOUT`) once `serve()` has returned, and the
  interpreter's exit joins every `ThreadPoolExecutor`'s workers. While the reads ran on the
  default executor, a read thread still dialling kept the process until it ended, SIGINT's exit
  included. A read's daemon thread is in neither, and the exit does not wait on a daemon thread.
  SIGTERM was never held: uvicorn restores the default handler and raises the signal it caught
  inside `serve()`, so the process ends there, before the join. Read from Python 3.14.4's
  `asyncio.runners` and `concurrent.futures.thread` and uvicorn 0.54.0's
  `Server.capture_signals`; the reads' part held by the pure tier, the server's not exercised.
  *Since 2026-11-06* the server handles SIGTERM itself, so in a container, as PID 1, it is not
  ignored (["The core's image"](#the-cores-image)): the handler uvicorn restores is `main`'s, which
  ends the run as Ctrl-C's, so SIGTERM's exit now passes the join as SIGINT's does, and holds no
  read there.
- In the module's four runs, a deploy of `three-node-probed` took 36.9–42.9 s, its push
  transports answered 3.7–4.8 s later, each host showed its address at the first try
  (0.13–0.14 s), and each push took 2.3–3.1 s. A deploy of `mixed` took 56.3–57.4 s (three
  runs), its cEOS nodes' transports answered 10.1–15.0 s later, and the pushes took 2.7–4.4 s
  (cEOS) and 2.4–3.5 s (SR Linux). A destroy took 1.7–1.9 s and left no container, host
  entry, ssh config or network. The whole live tier, 58 tests (this module's 15 among them),
  took 1476 s.

**fylgja-core, phase 5: steps end to end** *(0.81.0, 2026-11-04)*

The live module `core/tests/live/test_e2e_step.py` runs `fylgja-core-server` and the thin CLI,
with the harness phase 4's module uses, now `core/tests/live/e2e.py`, and the server's step wait
at 90 s (`FYLGJA_STEP_WAIT_S`). It creates four twins:
- `e2e-step` from `three-node`. `fylgja-core twin step` takes it to SR Linux
  [step fixtures](../testdata/blueprint/steps/README.md) from their base, and back where the
  next step needs the base, then turns its `n3` into a cEOS node. Until the fix wave it took
  `three-node-unlinked`, `two-node` and `three-node-probed`; from the fix wave on, also
  `three-node-n1-disabled`, `three-node-unmanaged` and `three-node-probed-moved`, so every SR
  Linux fixture (**The fix wave's runs**, below).
- `e2e-step-eos` from `mixed`. Its two cEOS nodes are given a port.
- `e2e-step-kill` from `two-node`. It is stepped to `three-node`, a node added, with the server
  killed at each phase boundary, during the deploy, and before a deletion.
- `e2e-step-cancel` from `two-node`. Its step to `three-node` is cancelled during the deploy,
  and the diverged twin is then deleted.

After each step the module reads back the record, the run's verdict and events, each
container's `State.StartedAt` through `docker`, and a verify through the API. Docker 29.8.1,
SR Linux 24.7.1, cEOS 4.32.0.2F and alpine 3.24.2, on a host with 26–27 GiB available when it
was read, before the fix wave's runs; the earlier runs' was not recorded.

**The steps passed in each of their five runs.** The first two had only the SR Linux steps: 8
tests in 131.3 s and 129.3 s. The next two had the cEOS scenarios too: 14 tests in 371.0 s and
376.8 s. The fifth was the whole module. Each range below is over the runs that included its
step: five for the steps the first two runs had, three for the probe removed and the rest.

The kill scenarios ran three times: twice alone, and once with the whole module, 23 tests in
833.6 s. The first run's deletion found the defect [D-055](decisions.md#d-055) fixes. With
the fix, the kill scenarios passed alone (9 tests in 472.2 s), and the whole module passed.
The whole live tier's runs and the fix wave's, the last bullets, are not folded into these
ranges.

- **Every step that changed a twin ran as a `step` run and ended `ok`**, `last_step` `stepped`
  at `flows`. Ready was True and Stepping False, both for `twin.ready`, and every device node
  held the new bundle. Each step no kill cut short ran one plain `containerlab deploy`, with no
  `--reconfigure`.
  The record's incarnations were the containers' `StartedAt`, and each run's events had no gap.
- **A link removed** (`three-node` → `three-node-unlinked`): exit 0 in 1.9 s end to end,
  the apply 1.03–1.11 s. No node was made anew, nothing was readied, and each node's push
  was `skipped`. The wait held at its first try, `after_s` 0.47–0.48 s. Verify then was `ok` in
  0.53–0.54 s: 11 held (4 ports, 4 neighbours, 3 claims), and the 3 configured host names
  reported. No finding named the removed link's ends.
- **The link added back** (→ `three-node`): 1.9–2.0 s, the apply 1.08–1.14 s, every node kept
  and its push `skipped`. The wait held at its first try (0.47–0.49 s), and verify was `ok` with
  every neighbour held, 15 held and 3 skipped. So both re-cabled ends listed their far end
  within about half a second of the apply's return. Whether that was a fresh LLDP frame or an
  entry kept since the link's removal 4 s earlier was not read.
- **A node removed** (→ `two-node`): 2.3–2.4 s, the apply 1.48–1.60 s. `n3` was gone from the
  record and from `docker ps -a`. `n1` and `n2` kept their incarnations, and their pushes were
  `skipped`. The wait held at 0.46–0.49 s, and verify was `ok`, 6 held and 2 skipped.
- **A node added** (→ `three-node`): 33.1–34.3 s end to end. The apply took 21.7–23.9 s,
  `n3`'s push transport answered 6.2–7.6 s later, and its push took 2.8–3.0 s. Only `n3` was
  readied (`ready done`) and pushed (`push done`); `n1` and `n2` kept their incarnations, their
  pushes `skipped`. The wait held at its first try, 0.47–0.48 s after the push, with the new
  links' neighbours listed at both ends. Verify was `ok`, 15 held.
- **A probe added** (→ `three-node-probed`): 15.2–16.7 s end to end. The apply took
  2.40–2.59 s, and both hosts showed their addresses at the first try, 0.18–0.25 s for the two.
  Every device node kept its incarnation, and its push was `skipped`. **The wait held after
  12.1–13.6 s, at its second try**, in all five runs. That is inferred from the 5 s poll: a held
  try with the bursts takes about 2.4 s, so the first try took about 4.7–6.2 s and did not
  hold. The run keeps only the last try's verdict, so what the first one found was not seen.
  The verdict's `loss` listed `n1-loop` from `a` and from `b`, each `not_started`. Verify then
  was `ok` in 2.39–2.42 s, 19 held (the two bursts among them) and 5 skipped (the host names
  and the probe endpoints' neighbours). **So SR Linux takes a port added after boot**: `n1`,
  its incarnation kept, was cabled live onto `ethernet-1/10` and `ethernet-1/11`, ports it had
  no link on at boot, and both bursts held across them. `changes` relied on that
  (`hot_add_ports: true`), answering `n1` recabled, not recreated.
- **A step to the bundle the twin runs** (`twin step --bundle` with the twin's own bundle,
  a new spec with the same bundle): exit 0 in 0.20–0.22 s. `last_step` was `unchanged` at
  `compiled`, from and to the same bundle, and the run's only events were `compile`'s. Nothing
  was deployed and no incarnation moved.
- **The probe removed** (→ `three-node`): 2.4–2.6 s, the apply 1.58–1.70 s. Both hosts were
  gone from the record and the lab. The three nodes kept their incarnations and their pushes
  were `skipped`. `loss` was `[]`, and the wait held at 0.47 s.
- **A kind change** (→ `three-node-n3-eos`, with `--allow-restart`): 68.8–71.8 s end to end.
  The apply took 52.6 s, and `n3` was made anew from `ceos:4.32.0.2F` while `n1` and `n2`,
  re-cabled live, kept their incarnations. `n3`'s eAPI answered 12.2–14.2 s later, and its push
  took 3.1–4.0 s; `n1` and `n2` were neither readied nor pushed. The wait held at its first try,
  0.46–0.47 s. Verify was `ok` in 0.48–0.51 s, 15 held and 3 skipped, `n3`'s host name
  reported as `n3`. **LLDP across the two kinds**, read from each end after verify (the same
  in all three runs):
  - SR Linux's state, through a JSON-RPC `get` of
    `/system/lldp/interface[name=ethernet-1/2]/neighbor`. On `n1` it listed one neighbour,
    `system-name` `n3`, `port-id` `Ethernet2`, `port-id-type` `INTERFACE_NAME`; on `n2`, `n3`
    on `Ethernet1`.
  - EOS's `show lldp neighbors | json` on `n3`, through `docker exec`. It listed `Ethernet1`
    to `n2` on `ethernet-1/2` and `Ethernet2` to `n1` on `ethernet-1/2`, each with `ttl` 120,
    and nothing else, no `Management0` entry among them.
  - So each kind names the far port by its production name, which verify judges against.
- **A cEOS port added without `allow_restart`** (`mixed` → `mixed-e2-port`): exit 1 in 0.3–0.4 s,
  the run `rejected`. Its only errors were `step.restart.required` on `e1` and on `e2`, and
  the server logged the refusal before anything was touched. Ready and Stepping were False for
  `step.restart.required`, and `last_step` was `rejected` at `planned`. The record's bundle,
  blueprint, deployment and `phase` (the create's) were unchanged, and so were what
  each node held. The run's events were `compile`'s, `admit`'s and `plan`'s alone. Nothing was
  deployed, and every container's `StartedAt` was unchanged.
- **The same with `--allow-restart`**: exit 0 in 74.5–76.6 s, from a twin that was Ready False.
  The apply took 58.9–59.6 s: `docker rm -f` on `e1`, on `e2` 0.58–0.71 s later, then the plain
  deploy 1.2–1.3 s in. `e1` and `e2` were made anew and `s1` kept its incarnation. The two cEOS
  nodes were readied in 8.5–10.6 s together and pushed (`push done`) in 5.3–6.2 s together;
  `s1` was neither readied nor pushed (`push skipped`). The wait held at its first try,
  0.47–0.49 s. EOS listed `Et10` `connected` on both nodes at the first ask, 0.4–0.6 s for the
  command (`routed`, `full`, `1G`, `EbraTestPhyPort`). Verify was `ok` in 0.48–0.51 s, 19 held
  and 3 skipped.
- **EOS on a port the node lacks**: on `e2`, after `mixed`'s create had ended,
  `Cli -c 'show interfaces Ethernet10 status'` answered status 1 in all three runs. Its stdout was
  `% Interface does not exist at line 1`, after the echoed command. Plan 3's module read
  `% Invalid input at line 1` for the same command 0.5 s after the deploy returned. What makes
  the two differ was not read.
- **A server killed after each phase boundary of a step ended with the same run `stepped`**, in
  every one of the three runs. The kill came with SIGKILL as soon as the watch showed
  `last_step.phase` at the boundary. Killed after `verified`, the run had already ended, and no
  pass resumed it. Killed after `compiled` or `admitted`, the run resumed after `planned` in five
  of six tries (the table). Each run so ended:
  - was the same step run, ended `ok`, with no second step run;
  - ran no `--reconfigure`;
  - left one lab, of the three nodes;
  - left `n3` holding the bundle;
  - and verify then was `ok`, 15 held.

  | Killed after | Resumed after (the server's log) | `apply started`, deploys | Kill to `stepped` |
  |---|---|---|---|
  | `compiled` | `compiled` once, `planned` twice | 1 and 1 once; 2 and 1 twice | 50.6–59.8 s |
  | `admitted` | `planned` | 2 and 2 | 40.7–44.5 s |
  | `planned` | `planned` | 2 and 2 | 41.8–44.5 s |
  | `applied` | `applied` | 1 and 1 | 8.6–11.7 s |
  | `ready` | `ready` | 1 and 1 | 4.2–5.6 s |
  | `pushed` | `pushed` | 1 and 1 | 1.6–1.7 s |
  | `verified` | none: the run had ended | 1 and 1 | 1.1–1.3 s |

  - **The first three phases are recorded within about 50 ms**, so a kill that follows the
    record of `compiled` or `admitted` landed after `planned` in five of six tries.
  - **A deploy running at the kill ended 1.0–1.2 s after it, without making `n3`**: at its
    next write, by inference (**A killed or partial deploy**, above), which came before it
    created `n3`'s container. This happened when the kill followed `admitted` or `planned`. The
    resume's probe took 7.3–9.3 s: `n1` and `n2` answered, and `n3` was absent, so not silent.
    It found no stray deploy to wait for and applied plainly. That deploy made `n3`, its
    `StartedAt` 10.2–10.9 s after the kill.
  - **The kill after `compiled` was the twin's first step after its create.** That step's
    deploy of `n3` took 38.8–41.9 s, where every later deploy adding it took 21.6–24.2 s. Why
    was not read.
  - **Killed after `verified`, the run had already ended in each run**: the `flows` phase and
    the run's end take about 10 ms. The record read `stepped` after the restart.
- **Killed 10.1–10.2 s into the step's deploy** (three runs): the deploy, in `n3`'s post-deploy
  wait, ran on 12.0–12.8 s after the kill and ended, at its next write by inference, before it
  wrote the host entries. The resume's probe waited 18.5–19.7 s for `n3`'s push transport and
  found no stray left, so the driver did not wait. It applied plainly: that deploy took
  23.6–25.1 s and made `n3` anew, its `StartedAt` 21.1–21.9 s after the kill, though the probe
  had found its container present, running and answering. Why containerlab recreated it was
  not read. The run showed 2 `apply started` and 2 deploys, with no `--reconfigure`. It was
  `stepped` 54.6–55.3 s after the kill, and verify was `ok`.
- **A deletion asked 1.1–1.3 s after a kill 5 s into a step's deploy**, the deploy still
  running. The step's resume was cancelled and ended `diverged` (`step.diverged`), its apply
  begun.
  - In the first run, the record still named the `two-node` deployment. The destroy ran at
    once beside the deploy: it removed `n1` and `n2` and left `n3`, which the deploy had
    started 0.6 s in. Every retry, on the loop's backoff from 1 s doubling to 60 s, failed on
    the network (**What the local driver reads and
    runs**, above), and the deletion never completed: the defect D-055 fixes.
  - With the fix, in two runs, the destroy logged that it waited for the stray deploy, for
    16.6–16.7 s; the deploy ran on 19.2–19.5 s after the kill and ended, at its next write by
    inference. The destroy then removed `n3` with `docker rm -f` and ran containerlab's
    destroy, and the destroy run ended `ok`. The twin was gone 18.1–18.2 s after its deletion
    was asked. No container, host entry, ssh config, network or `containerlab` process was
    left.
- **A step cancelled 5 s into its deploy** (`e2e-step-cancel`, `two-node` → `three-node`):
  the same in both runs, alone and in the whole tier.
  - `POST /v1/runs/{id}/cancel` answered 202, and the run ended `diverged` 0.40–0.41 s later.
    Its one error was `step.diverged`: "The step was cancelled during apply, after its apply
    began; the twin is left as it stands, diverged, and accepts only deletion. The last phase
    it recorded is planned." The message goes on to name what each node holds.
  - The cancel killed the deploy's process group, so no `containerlab` process was left and
    nothing ran on.
  - The record: Diverged True and Ready False, both for `step.diverged`; `last_step`
    `diverged` at `planned`; its bundle and deployment still `two-node`'s. The lab held `n1`,
    `n2` and `n3`.
  - A `PUT` of another spec answered `409 twin.diverged`.
  - `twin verify` answered `ok`, exit 0, against the running bundle: 6 held and 2 skipped.
  - `twin destroy` exited 0 in 1.7–2.0 s. The destroy removed `n3`, which the
    `two-node` deployment it destroyed does not name (D-055), with no stray deploy to wait
    for, then ran containerlab's destroy, which alone would have left `n3` (**What the local
    driver reads and runs**, above). Nothing was left on the host.
- The creates took 60.2–64.0 s (`three-node`) and 80.3–86.3 s (`mixed`), verify of `mixed` then
  `ok` in 0.29–0.50 s. The destroys took 1.7–2.0 s, and each left no container, host entry, ssh
  config, network or `containerlab` process. The server answered 0.71–1.27 s after each start,
  the kills' restarts among them. Each run's log was all JSON, with no line holding a password:
  226 lines in each SR Linux run, 390 in each cEOS run, and 713, 1013 and 1072 in three of the
  runs with the kills (the first, the whole module's, and the tier's). Those were read by hand;
  from the fix wave on, the module's last test asserts it, the token too (`e2e.assert_log_clean`,
  which phase 4's module runs as well).
- **The whole live tier**, 82 tests, passed in 2371.3 s (39.5 min), this module's 24 among
  them. Its run of this module, the sixth of the steps and the fourth of the kills, gave these
  figures outside the ranges above:
  - the node added: 34.6 s end to end, with a 3.3 s push;
  - the kind change: an apply of 52.8 s;
  - the cEOS restart: 72.6 s end to end, the two nodes readied in 7.0 s together;
  - the kill 10 s into the deploy: `stepped` 51.6 s after the kill, the deploy having run on
    11.9 s after it, and `n3` started 19.7 s after the kill;
  - the deletion, asked 0.8 s after a kill 5 s into the deploy: gone 20.3 s after it was
    asked, the destroy having waited 18.9 s for the deploy, which ran on 21.1 s after the kill.

  Every kill resumed as the table says. The cancel was as its bullet says. The host was left
  clean.
- **The module alone took about 15 minutes** before the fix wave: 833.6 s for its first 23
  tests, and 75.3 s for the cancel alone.
- **The fix wave's runs** *(2026-11-04)*. The module gained the three SR Linux fixtures the runs
  above left out, each stepped to from its base, a dry run and a verify through the
  CLI, and the log check: 31 tests, which passed alone in 937.3 s, on a host with 26–27 GiB
  available. A run before it stopped at the dry run's test, whose expected exit status was wrong
  (a recreate needs `allow_restart`, probe hosts included); the 11 tests before it passed. Where
  both runs had a step, its range is over the two.
  - **A port disabled by intent** (→ `three-node-n1-disabled`), and enabled again (→
    `three-node`): 1.8–1.9 s each end to end, the apply 0.94–1.03 s. No node was made anew or
    readied, and every push was `skipped`, `n1`'s configuration being the same. The wait held at
    its first try, 0.47–0.48 s. Verify of the disabled port's twin was `ok`, 12 held and 6
    skipped: `n1:ethernet-1/2`'s admin state and both neighbours of its link to
    `n3:ethernet-1/2` are skips, beside the three host names.
  - **A configuration dropped** (→ `three-node-unmanaged`, `n2` with none): 1.8 s, the apply
    0.96–1.00 s. Every push was `skipped`, `n2`'s among them, and every node held the new bundle
    (D-048). `n2`'s running configuration kept its pushed `ethernet-1/1` description,
    `to n1 ethernet-1/1`, read by a JSON-RPC `get` of the running datastore. Verify was `ok`, 15
    held and 3 skipped: `n2`'s host name asserted and held, its claim a skip. Given back (→
    `three-node`): 4.8–5.0 s, `n2` alone pushed, in 3.0–3.2 s.
  - **`twin verify --json` through the CLI** on `three-node-probed`: exit 0 in 2.5 s, `ok`, 19
    held and 5 skipped, both bursts held.
  - **A dry run of the probe moved** (`twin step --dry-run --json`, → `three-node-probed-moved`):
    exit 1 in 0.2 s, `rejected` with `step.restart.required` on `n1-loop-a` and `n1-loop-b`. Its
    `changes` were the driver's for that pair in plan 3's table, above: the hosts `recreated`
    (`exec`, `links`), `n1` and `n2` `recabled`, `n3` `kept`. No spec was written, nothing was
    deployed, and no incarnation moved.
  - **The probe moved** (→ `three-node-probed-moved`, with `--allow-restart`), one run: 15.9 s,
    the apply 3.16 s. Both hosts were made anew and readied (0.28 s together), no device node;
    every push was `skipped`. The wait held after 12.04 s, at its second try by the probe
    added's inference. Verify was `ok`, 19 held, both bursts from the hosts' new addresses
    through `n2` among them: `n2` too took `ethernet-1/10` and `ethernet-1/11` live. The probe
    removed from `n2` after it took 2.4 s, the apply 1.58 s.
  - Its figures outside the ranges above, the 31-test run's:
    - the link removed: an apply of 1.02 s; the node removed: 2.2 s, the apply 1.43 s;
    - the node added: an apply of 24.42 s, `n3` readied in 5.43 s and pushed in 3.43 s;
    - the probe added: the wait held after 12.06 s; the step to the bundle it runs: 0.23 s;
    - the kind change: an apply of 53.28 s, `n3` readied in 12.16 s;
    - the cEOS refusal: 0.5 s; the cEOS restart: 73.0 s end to end, the apply 58.19 s, the
      two nodes readied in 8.27 s, the wait held at 0.26 s;
    - the kill after `compiled`: `stepped` 60.0 s after the kill; after `admitted` and
      `planned`, `n3` started 10.1 s and 11.0 s after the kill;
    - the kill 10 s into the deploy: `stepped` 55.6 s after it, `n3` started 22.2 s after it;
    - the deletion, asked 1.6 s after a kill 5 s into the deploy: gone 20.5 s after it was
      asked, the destroy having waited 18.9 s for the deploy, which ran on 22.0 s after the kill;
    - the cancel: the run ended 0.51 s after it was asked; the server's starts: 0.75–1.48 s.

    Every kill resumed as the table says, and every stray a resume met had ended before its
    probe was done. The server logged 1240 lines. The host was left clean.
  - **The whole live tier** then passed, 89 tests in 2406.7 s (40.1 min), this module's 31
    among them. Phase 4's module logged 485 lines and this one 1240, every one JSON with no token
    or password. Its run of this module gave these figures outside the ranges above, the fix
    wave's included:
    - the link added back: an apply of 1.16 s; the verify through the CLI: 2.4 s;
    - the probe moved: an apply of 3.01 s, its hosts readied in 0.21 s, the wait held after
      12.20 s; the probe removed from `n2`: an apply of 1.52 s;
    - the kind change: 68.6 s end to end, the apply 52.32 s, `n3` readied in 12.14 s;
    - the cEOS refusal: 0.2 s; the cEOS restart: an apply of 60.00 s, the two nodes readied in
      8.49 s;
    - the kill 10 s into the deploy: `stepped` 53.2 s after it, the deploy having run on 12.9 s
      after it, and `n3` started 20.5 s after it;
    - the deletion, asked 1.1 s after a kill 5 s into the deploy: gone 20.4 s after it was
      asked, the destroy having waited 18.9 s for the deploy, which ran on 21.5 s after the kill;
    - the cancel: the run ended 0.51 s after it was asked.

    Every kill resumed as the table says; no stray was left for a resume to wait for. The host
    was left clean.
  - **The whole live tier with the deploy's output in a file** ([D-056](decisions.md#d-056))
    *(0.81.0, Docker 29.8.1, 2026-11-04)*: 89 tests in 2391.2 s (39.9 min), 88 passed and one
    failed as the change foretold, the driver's live test listing the twin's directory, which
    now holds `deploy.log` beside the topology; its expectation was corrected and that module
    passed alone, 7 tests in 209.5 s, the log's table asserted. A stray deploy now runs to
    completion:
    - the kills after `admitted` and `planned`, both landing inside the deploy: the deploy ran
      on 23.4 s and 22.8 s after the kill, about a step's whole deploy of `n3`, and `n3`
      started 0.5 s after the kill; the resume ran a second deploy, `stepped` 39.7 s and
      40.2 s after the kill;
    - the kill after `compiled`, landing after `planned` before the deploy: no stray, one
      deploy, `stepped` 55.9 s after the kill;
    - the kill 10.2 s into the deploy: the deploy ran on 14.0 s after it, `stepped` 30.3 s
      after it, and `n3` kept the start it had 9.7 s before the kill: the resume's plain deploy
      no longer made it anew, as it had in every run with the output piped (why was not read;
      the orphan now finishing `n3`'s post-deploy is the likely cause);
    - the deletion, asked 1.2 s after a kill 5 s into the deploy: the destroy logged that it
      waited for the stray from 22:36:47.996 to 22:37:06.821, 18.8 s, so the stray ended about
      20 s after the kill; gone 20.2 s after it was asked. (The test's own figure, 21.4 s, is
      read when the destroy has returned, an upper bound, as the earlier deletion figures are.)
    - the create killed 10 s into its deploy (phase 4's module): Ready 70.5 s after the create
      with no deploy by the resume, the hosts block and the ssh config present, which the test
      now asserts.

    No resume of a step waited for a stray: each stray had ended before the resume reached its
    apply. Why was not read; the resume's probe waiting for `n3`'s push transport, which answers
    once the orphan's post-deploy is done, is the likely reason. The host was left clean.

**fylgja-core, phase 6: the local driver's environment** *(0.81.0, Docker 29.8.1, 2026-11-05)*

Every command the local driver runs gets the variables of `cli.ALLOWED_ENV` that the server's
environment sets, and nothing else ([D-065](decisions.md#d-065)). The list was read with the
driver's live module (`core/tests/live/test_containerlab_driver_live.py`: admit, apply,
inspect, a repeat and a `--reconfigure` apply, destroy, the residue rule, two labs at once),
`local/.env` loaded and nothing else live running. A name set on the host stays when the module
fails without it, and goes when it passes without it.

- **The list is `DOCKER_HOST` and `PATH`.** On the host, `HOME` and `PATH` were set and
  `DOCKER_HOST` was not; `local/.env` sets six `FYLGJA_*` names and nothing else. Under the
  starting list, `DOCKER_HOST`, `HOME` and `PATH`, the module passed, 7 tests in 216.8 s.
- **`HOME` goes: the module passed without it**, 7 tests in 209.9 s. By hand under `env -i`
  with `PATH` alone, `docker ps`, `docker network ls`, `docker image inspect`, `containerlab
  version` and `containerlab inspect --all` exited as they did with `HOME`, with the same
  stderr. The host has no `~/.docker/config.json`, so no Docker context or registry login was
  there to miss; a host that has one adds `HOME` with its own reading.
- **`PATH` stays, on this reading and on the decision's word.** Without it the module failed, 5
  of its 7 tests in 4.4 s; the admit and a destroy that found nothing, which run `docker` alone,
  passed. `containerlab deploy -t …/topology.clab.yml` exited 1 in 0.2 s, the last line of its
  error `exec: "getent": executable file not found in $PATH.`, after `Failed to lookup
  containerlab admin group: error while looking up user groups using getent command
  clab_admins:`. Python found `containerlab` in `os.defpath` (`/bin:/usr/bin`); containerlab's
  own search found no `getent`, though it is in `/usr/bin` too. Run by hand under `env -i` with
  `HOME` alone, the deploy failed the same way and made nothing. D-065's first bullet holds
  `PATH` whatever a host shows: without it, Python finds a command in `os.defpath` alone, where
  this host's `containerlab` and `docker` happen to be.
- **`DOCKER_HOST` stays on the decision's word.** It is unset here, and a host on the default
  socket cannot show another's need.
- **A deploy's output names no value of the core's.** One deploy of `three-node` through the
  driver under the list, as the twin `env-read`, `local/.env` loaded, took 39.0 s and wrote a
  `deploy.log` of 32 lines ending in containerlab's table, with no `WARN` or `ERRO` line. None
  of the six `FYLGJA_*` values in `local/.env` appeared in it (counted with `grep -cF`, each
  0); the twin's name, counted the same way, was on 6 lines. Its destroy took 1.7 s.
- **The whole live tier under the list** passed, 90 tests in 2430.3 s (40.5 min): the 89 of
  phase 5's last run and the waiting `twin create` through a kill (`test_e2e.py`, 72.9 s). By
  module, each test's setup, call and teardown summed from a JUnit report: the driver's 7 in
  209.2 s, `changes` 15 in 276.5 s, the end-to-end 13 in 690.8 s, the steps 31 in 888.4 s, the
  push 9 in 93.1 s and verify 15 in 271.4 s. The containerlab that the `changes` and verify
  modules run by hand now gets the list's names too (with `CLAB_LABDIR_BASE` for the dry run),
  and ran so for the first time. The host was left clean: no `clab-*` container, no lab, no
  `containerlab` process.

**fylgja-core, phase 6: a node replaced behind the core's back** *(0.81.0, Docker 29.8.1,
2026-11-06)*

The live module `core/tests/live/test_restore_live.py` runs the loop in-process over the local
driver, its resync at 3600 s and its step wait at 20 s, and makes the twin `rst-live` from
`three-node` ([D-058](decisions.md#d-058), [D-067](decisions.md#d-067)). Once the twin is Ready,
`n3` is restarted by `docker restart`, `n1` is stopped from inside and started again by Docker's
own restart policy, and `n2` is removed by `docker rm -f`. The driver's follower is `cli.follow`
itself, wrapped to keep each line's time; a second `docker events`, without the driver's filters,
writes every action Docker raised for the lab; and the reconciler keeps each pass's start and end.
SR Linux 24.7.1, on a host with 25.7 GiB available. The module passed alone three times, 3 tests
in 238.6 s, 245.5 s and 243.9 s; each range below is over those runs. Times are from the act's
return, and for Docker's own restart from its `start`.

- **The driver's `docker events` ran once for the whole module and never ended**: the first run
  of `ContainerlabDriver.events` against Docker. The driver read each line within 0.01 s of the
  time Docker gives it. The create's deploy printed a `start` for each node, and those kicks,
  folded while the create held the twin, cost one pass after it that made no run and wrote
  nothing. The create took 60.1–67.7 s, the destroy at the end 1.43–1.57 s.
- **`docker restart`** returned in 0.80–0.83 s. Docker raised `kill` (−0.71 to −0.74 s), `stop`
  and `die` with `exitCode` 143 (−0.38 to −0.40 s), then `start` and `restart` (−0.01 s); the
  driver's filters passed the `die` and the `start`. **The pass the `die` caused took the
  restore** (in the two runs that kept the passes): it began when the line was read, and its
  `docker inspect` answered only once the container had started again, reading `n3` running at
  its new incarnation (the inspect bullet below). No pass saw `n3` not running, in any run: the
  loop logs the first sighting of an absent node, and none was logged. The restore run was made
  at +0.00–0.01 s, `n3`'s push transport answered at +30.1–30.6 s (`ready done`), its push was
  done at +33.0–33.9 s, and the run ended `ok` at +53.4–54.4 s, `Ready` True again. The
  `start`'s kick, which came while that pass held the twin, cost one pass after it, 0.16 s long,
  that did nothing.
- **`n3` lost its links across `docker restart`**, as a node does across `docker stop` then
  `docker start` (phase 5's verify block). After the restore its `/sys/class/net` listed
  `e1-1-0`, `e1-10-0`, `e1-11-0`, `e1-2-0` (taken to be SR Linux's subinterfaces of the pushed
  configuration, by their names; not read), `gway-2800`, `gway-2801`, `lo`, `mgmt0`, `mgmt0-0` and `monit_in`, and no
  `e1-1` or `e1-2`, the links' own ports. So the restore's wait expired at 20.5 s on verify
  `nonconforming`, each end of `n3`'s two links listing no neighbour (11 held, 4 failed, 3
  skipped), and the run ended `ok` with the warning `step.wait.expired`. Nothing is applied and a
  twin is not repaired (D-067): the twin is Ready, every node holding the bundle, its two links
  gone.
- **A node that Docker starts again by itself.** containerlab gives an SR Linux node the restart
  policy `no` and a `linux` node, a probe host, `always`: read by hand on a one-node alpine 3.24.2
  lab deployed under `env -i` with `PATH` alone, whose destroy left nothing. The module gave `n1`
  `always` (`docker update --restart always`, 0.11 s) and sent its init SIGTERM from inside
  (`docker exec --user 0 … sh -c 'kill -TERM 1'`, 0.14–0.16 s). Docker raised `exec_create`,
  `exec_start` and `exec_die` for the command, then `die` with `exitCode` 143 and, 0.37–0.39 s
  later, `start`; no `kill`, `stop` or `restart`. `RestartCount` went from 0 to 1. The pass the
  `die` caused took the restore here too (in the two runs that kept the passes), and no pass saw
  `n1` not running; the run was made 0.01–0.02 s after the `start`: `ready done` at
  +30.1–30.5 s, `push done` at +33.5–33.9 s, the run ended `ok` at +54.0–54.4 s, the wait
  expired. `n1` lost its links as well (9 held, 6 failed: `n1`'s two links, and `n3`'s, still
  gone).
- **`docker rm -f`** returned in 0.54–0.58 s. Docker raised `kill` (−0.45 to −0.48 s), `die` with
  `exitCode` 137 (−0.10 to −0.11 s) and `destroy` (−0.01 s). **The pass the `die` caused failed**,
  in every run: its `docker ps` listed `n2`, and its `docker inspect` of the three containers, run
  once `n2` was removed, exited 1, a transient failure logged at WARNING and backed off. The
  `destroy`'s kick, folded meanwhile, ran the next pass at once (+0.07–0.08 s, in the two runs
  that kept the passes): it found `n2` missing and began its boot window, SR Linux's 60 s
  (logged at +0.26–0.29 s). A pass every 5.2 s inside the window wrote nothing. The pass at
  +60.26–60.29 s wrote `Ready` False for `twin.node.missing` (its `since` +60.46–60.48 s) and
  logged a warning naming `n2`. No run was made, the lab held `n1` and `n3`, and no
  `containerlab` process ran.
  - *(0.81.0, Docker 29.8.1, 2026-11-06, with the driver's `inspect` taking its listing again
    once when its `docker inspect` fails)* The module's re-run: **no pass failed**. The `die`'s
    pass (−0.09 to +0.30 s) listed `n1`, `n3` and `n2`; its inspect of the three failed. It
    listed `n1` and `n3` again, inspected those, and found `n2` missing at +0.30 s, with no
    WARNING. The `destroy`'s kick, folded meanwhile, cost a pass (+0.30 to +0.50 s) that wrote
    nothing. `Ready` False came at +60.48 s, the record written once over the window (revision
    20 to 21). The module passed, 3 tests in 253.3 s. Its figures outside the ranges above: the
    create 68.5 s, `docker rm -f` 0.64 s, and for Docker's own restart `ready done` at +31.83 s,
    `push done` at +34.73 s and the run's end at +55.21 s.
- **`docker inspect` while a container starts again** (by hand: an alpine 3.24.2 container run
  with `--init`, inspected back to back, 23–28 inspects of 0.07–0.28 s each per act).
  - Asked after the `die` of a `docker restart`, it answered 0.28 s later, after the `start`,
    with the container running at its new `StartedAt`. Asked before the `die`, it answered at it,
    not running.
  - Under the restart policy `on-failure:3`, after `kill -TERM 1` from inside: asked before the
    `die`, it answered after it with `Running` true, the old `StartedAt` and `RestartCount` 1, the
    container restarting; asked in the 0.27 s between the `die` and the `start`, it answered after
    the `start`, running at the new `StartedAt`.
  - So a pass that a `die` causes, its inspect asked after the line, read a container Docker was
    starting again at its new incarnation, here and in each run of the module, and never one not
    running.
  - A `docker inspect` of several containers, one of them removed since they were listed, exits
    1 (the removal's first pass, above).
- **The whole live tier** then passed, 154 tests in 2804.7 s (46.7 min), the first run since the
  loop gained its settled pass and both drivers their `events`. By module, each test's setup,
  call and teardown summed from a JUnit report: the driver's 7 in 225.8 s, `changes` 15 in
  262.4 s, the end-to-end 13 in 729.3 s, the steps 31 in 913.4 s, the object store 61 in 59.1 s,
  the push 9 in 93.6 s, this module's 3 in 246.6 s and verify 15 in 273.4 s. This module's
  figures fell within the ranges above but for Docker's own restart: `push done` at +33.24 s and
  the run's end at +53.72 s.
  - Each end-to-end module's server was killed with SIGKILL 9 times, and each kill left the
    server's `docker events` running, as the reader-gone bullet above has it; the harness ended
    each, 18 in all, through a pidfd taken while the server was its parent. Each module's last
    stop left none.
  - Neither server's log showed its `docker events` ending, a restore or a node missing, across
    the creates, the steps and the kills.
  - The host was left clean: no `clab-*` container, network, host entry or ssh config, and no
    `docker events`, `containerlab` or `fylgja-core-server` process.

**fylgja-core, phase 6: a node replaced by `containerlab stop --node` and `start --node`, and one
stopped** *(0.81.0, Docker 29.8.1, SR Linux 24.7.1, 2026-11-07)*

The conformance module `core/tests/conformance/test_restore.py` runs on the local harness:
`fylgja-core-server` as a subprocess, its resync at 3600 s and its step wait at 90 s, and the
twin `cf-restore` from `three-node` ([D-067](decisions.md#d-067), [D-058](decisions.md#d-058)).
The harness replaces a node with `containerlab stop --node`, then `start --node`, on the twin's
topology, returning once Docker's `StartedAt` of the node has moved; it stops one with the `stop`
alone. No client writes meanwhile. The module ran alone twice, with `test_zz_end.py`: 6 tests in
243.6 s and 239.8 s. Nothing else of the phase ran on the development host, and no cluster
command was run from it. Each range below is over the two runs. Times are from the harness's
return, or from the `stop`'s return for the stopped node, and the passes are read from the
core's log.

- **A replacement is one restore, taken at the `start`.** `stop --node` returned in 0.71–0.76 s
  and `start --node` in 0.62–0.69 s, so the whole replacement took 1.66–1.76 s.
  - The pass the `stop` caused saw the node not running and began its boot window, SR Linux's
    60 s.
  - The pass the `start` caused came 0.54–0.59 s later. It found the node at another
    incarnation and took the restore, and the record named the run with Ready False for
    `twin.restoring`.
  - No pass reported `twin.node.missing`. The run was made 0.05–0.07 s before the harness
    returned, since the harness reads `StartedAt` after the `start` has returned.
- **`n2` configured, from `three-node`.**
  - `ready done` came at +30.4–30.5 s from the run's start, and `n2` was pushed at
    +33.5–33.6 s.
  - Verify held at the wait's first try (0.46–0.47 s). The run ended `ok`, Ready True, at
    +33.97–34.00 s from the harness's return.
  - Nothing else was readied, pushed or moved, and verify then held 15.
- **`n2` unmanaged, from `three-node-unmanaged`.**
  - `ready done` came at +30.6–31.1 s, and its push was `skipped`.
  - Verify held after 16.7 s and 5.9 s of the wait. The run ended `ok`, Ready True, at
    +47.27 s and +37.03 s.
  - Verify then held 15, with 3 skipped.
  - Why the wait took seconds with no push, where it held at its first try after one, was not
    read.
- **A node stopped and started by containerlab holds the kind's baseline, not its push.**
  - Before the replacement, `n2`'s `ethernet-1/1` in the running datastore held the description
    the create from `three-node` had pushed, `to n1 ethernet-1/1`, with `admin-state` `enable`
    and subinterface 0. The step to `three-node-unmanaged` had pushed nothing.
  - After it, with no push since, the port held `admin-state` `enable` alone, with no
    description and no subinterface.
  - The marker was absent in both runs. So `stop --node` then `start --node` keeps the node's
    links (phase 5's verify block, above; here verify held `n2`'s neighbours with no push) and
    loses its push.
- **A node stopped and left so.** `stop --node n3` returned in 0.66–0.76 s.
  - The pass it caused saw `n3` not running, not missing, and began its window. A pass about
    every 5.1 s inside the window wrote nothing.
  - The pass 60.2 s after that first sighting wrote Ready False for `twin.node.missing`, its
    `since` +60.4 s from the `stop`'s return, and logged a WARNING naming `n3`.
  - No run was made, the generation stayed, and the harness read `n3` at no new incarnation.
  - `twin verify` exited 1 in 14.4 s, `failed`, with 8 held and 10 skipped; its one error was
    `verify.node.unread` on `n3`.
  - The destroy took 1.6–1.7 s and left nothing.

**fylgja-core, phase 6: the conformance suite on the local driver** *(0.81.0, Docker 29.8.1, SR
Linux 24.7.1, cEOS 4.32.0.2F, 2026-11-07)*

The conformance suite, `core/tests/conformance/`, on the local harness: `fylgja-core-server` as a
subprocess over a store in a temporary directory, its resync at 3600 s and its step wait at 90 s,
driven through API 1 and the thin CLI and killed with SIGKILL. The tree read was the branch's head
at the runs, 8a0c8f4: its `core/src` that of `c6be28a`, unchanged on the branch and the commit the
cluster's image was built at, and the suite as the branch holds it. Each run was timed by `time`
and judged by its exit status, `local/.env` loaded, with the cluster quiet: the deployed core held
no twin, and nothing else ran there. The driver's capabilities read `isolation` `names` and
`reapply` False. Each figure below fell outside a range of phase 4's or phase 5's blocks above, or
of the block just above, given beside it, over the suite's two runs, or has no earlier range and
says so; every other reading fell inside.

- **`make conformance DRIVER=containerlab`: 48 passed, 1 skipped in 1870.46 s** (31:12 by `time`,
  17:29 to 18:00Z), exit 0: 12 tests of `test_lifecycle.py`, 20 of `test_steps.py`, 10 of
  `test_step_kills.py`, 4 of `test_restore.py` and 2 of `test_zz_end.py`. `test_isolation.py`'s
  one scenario skipped: `the driver keeps twins apart by names, not by the network`.
- **`make live`, whole: 158 passed, 1 skipped in 3049.30 s** (50:51 by `time`, 18:00 to 18:51Z),
  exit 0: the driver's own modules under `core/tests/live/`, 110 tests (`test_object_store_live.py`
  61, `test_changes_live.py` and `test_verify_live.py` 15 each, `test_push.py` 9,
  `test_containerlab_driver_live.py` 7, `test_restore_live.py` 3), then the suite again, as above.
- **Each session's end**: the runtime held nothing and no record named a twin; the core logged 2032
  and 2035 lines, each one JSON, holding no token or password; it started 19 times a session, in
  0.88 to 1.67 s (0.71–1.48 s), and served again 1.09 to 1.97 s after each kill; the harness ended
  the 18 `docker events` processes the kills left, and the last stop left none. The host was left
  clean after each run: no container, network, host entry or ssh config of a lab, and no
  `containerlab`, `fylgja-core-server` or `docker events` process.
- **The lifecycle** (phase 4's block):
  - the create from `three-node` took 69.3 and 67.4 s end to end (57.8–67.1 s), its apply 45.46
    and 44.56 s (36.1–43.3 s) and its readiness 13.61 s once (12.3–13.3 s); `cf-step`'s took 65.1
    and 65.3 s (60.2–64.0 s, phase 5's);
  - killed 10 s into the apply: Ready 71.7 and 76.9 s after the create's `--no-wait` returned
    (72.2–78.9 s after the create); the deploy running at the kill ran on 61.6 and 66.6 s after it,
    which no earlier block read; the resume deployed nothing, as phase 4's did;
  - a waiting `twin create`, the core killed 10.6 and 10.7 s after it was asked, which no earlier
    local block read: the command ended 65.2 and 63.8 s after the kill, exit 0.
- **The steps** (phase 5's steps block):
  - the link removed and added back, the port disabled and enabled, and the configuration dropped:
    1.82 to 2.06 s end to end (1.8–2.0 s), the applies 0.96 to 1.16 s (0.94–1.14 s);
  - the configuration given back: 5.07 and 5.40 s, `n2`'s push 3.26 and 3.52 s (4.8–5.0 s;
    3.0–3.2 s); the node removed: 2.44 s once (2.2–2.4 s);
  - the node added: 34.2 and 36.3 s end to end (33.1–34.6 s), the apply 24.60 and 24.66 s (up to
    24.42 s), `n3`'s push 3.55 and 3.37 s (2.8–3.43 s);
  - the probe added: the apply 2.68 s once (2.40–2.59 s), the wait held after 12.23 and 12.02 s
    (12.06–13.6 s);
  - the step to the bundle it runs: 0.26 and 0.28 s (0.20–0.23 s);
  - the probe moved: 15.99 and 16.05 s, the apply 3.14 and 3.20 s, the wait held after 12.25 and
    12.24 s (15.9 s; 3.01–3.16 s; 12.04–12.20 s);
  - the kind change: the apply 53.92 and 54.48 s (52.3–53.3 s), `n3` readied in 10.22 and 10.26 s
    (12.1–14.2 s), its push 2.71 s once (3.1–4.0 s);
  - the cEOS port with `--allow-restart`: the apply 60.74 and 60.46 s (58.2–60.0 s), the two nodes
    readied in 6.22 s once (7.0–10.6 s), pushed in 7.20 s once (5.3–6.2 s);
  - the cancel: the run ended 0.52 s once after it was asked (0.40–0.51 s).
- **The step's kills** (phase 5's table and its D-056 run):
  - after `admitted` and `planned`: `stepped` 38.5 and 42.0 s, and 41.3 and 40.2 s, after the kill
    (40.7–44.5 s and 41.8–44.5 s in the table; 39.7 and 40.2 s with the deploy's output in a
    file), `n3` started 0.5 to 0.6 s after it, as in the D-056 run, and the deploy running at the
    kill running on 39.4 to 42.9 s after it by the suite's audit (22.8 and 23.4 s in the D-056
    run);
  - after `pushed` and `verified`: `stepped` 2.0 s, and 1.4 and 1.7 s, after (1.6–1.7 and 1.1–1.3
    s);
  - killed 10.0 s into the deploy: `stepped` 30.0 and 29.2 s after the kill (30.3 s), `n3` keeping
    the start it had 9.5 s before it, but the deploy running at the kill ran on 30.9 and 30.2 s
    after it, where the D-056 run read 14.0 s. Why the stray deploys ran on longer by the suite's
    audit than in that run was not read.
- **A node replaced or stopped** (the block just above): `stop --node` then `start --node` took
  1.69 to 1.81 s (1.66–1.76 s), the restore run made 0.01 to 0.04 s before the harness returned
  (0.05–0.07 s); the configured `n2` was Ready again at +33.67 and +34.30 s (+33.97–34.00 s); the
  unmanaged `n2` at +30.52 s, the wait holding at its first try, and +47.38 s, the wait holding
  after 16.93 s (+37.03–47.27 s); a `stop --node` alone took 0.65 s once (0.66–0.76 s). The marker
  read absent in both runs.

**fylgja-core, phase 10: a destroy under packages that do not list a node's image** *(0.81.0,
Docker 29.8.1, SR Linux 24.7.1, 2026-11-13; the first two were read by hand at 19:05Z, before the
run, and their output not saved)*

`core/tests/live/test_containerlab_driver_live.py` ran alone (`cd core && .venv/bin/pytest -q -rA
-m live tests/live/test_containerlab_driver_live.py`), ending at 19:11Z, the log's last write:
**8 passed in 251.08 s**, exit 0. Its
`test_4b_destroy_under_packages_that_do_not_list_the_image_is_refused_and_removes_nothing` pins
what follows ([D-102](decisions.md#d-102)), but the host before the run and after the module,
which were read by hand and are no assertion of the module's.

- **The host before the run**, read by hand at 19:05Z: `docker ps -a -q --filter
  label=containerlab` and `docker ps -q` each printed nothing, and `docker network inspect` of each network `docker
  network ls` listed gave no subnet inside or over 172.20.0.0/16.
- **The call.** The twin `drv-live`, `three-node` planned under the shipped packages, ran its
  three SR Linux containers, made anew by the `apply` with `reconfigure` of the test before. The
  driver's `destroy` was given that deployment and its files, and the shipped packages with one
  change: `nokia_srlinux`'s image reference with `-moved` appended, as a package edited to another
  image while a twin runs the one it had.
- **It was refused in 0.01 s**, by `Unpackaged`: `no package given runs the node n1
  (nokia_srlinux, ghcr.io/nokia/srlinux:24.7.1)`. The test compared the error's node to `n1`, its
  kind to `nokia_srlinux` and its image to the shipped package's reference. That the node named
  is the first of the topology file, in its order, and the image the one that file writes, is
  the pure tier's reading
  (`test_destroy_meets_a_node_no_given_package_runs_before_any_command`), not this run's.
- **What the test read of the lab was as before the call**: the names of the containers under
  the lab's label, the lab's lines of `/etc/hosts` (its two markers and a line a node), that the
  ssh config `clab-drv-live.conf` and the network `clab-drv-live` exist, `inspect`'s three nodes,
  each at the incarnation (`State.StartedAt`) and the address it had before the call, and the
  names of the entries of the twin's directory under the driver's root. That no command runs
  before the refusal is the pure tier's reading of the driver
  (`test_destroy_meets_a_node_no_given_package_runs_before_any_command`); this run read those,
  and nothing else of the host.
- **The destroy with the shipped packages**, the module's next test, took 1.67 s, after which the
  test read no container under the lab's label, none of the lab's lines in `/etc/hosts`, no ssh
  config and no network of the lab, `inspect` `absent`, and the twin's directory gone.
- **The host after the module**, read by hand, at a time not kept: `docker ps -a -q --filter
  label=containerlab` printed nothing, `docker network ls` listed no network named `clab-`,
  `grep -c clab-drv-live /etc/hosts` printed 0 and `pgrep -x containerlab` found no process. The
  module itself asserts each twin's leftovers gone at that twin's destroy, its ssh config among
  them.

**fylgja-core, phase 10: the live tier and the conformance suite on the local driver, under
packages that list their versions** *(0.81.0, Docker 29.8.1, SR Linux 24.7.1, cEOS 4.32.0.2F,
2026-11-13; containerlab's and Docker's versions were read on the host after the runs, at 01:07Z
the next day, `task-5-versions.log`)*

The live tier ran whole once, and one of its modules once more after a mend to that module's
test. **The tier had no one whole passing run, and no time of a whole passing tier was
measured**: the run below is the only whole one, and by a ruling it was not made again. Each log
named is the run's own output, or a reading of the host taken beside it, kept outside the tree
with the records of phase 10's plan 1, Task 5; `local/.env` was loaded in each run's command.

- **The host before the whole run**, at 21:48:42Z (`task-5-before-live.log`): `docker ps -a -q
  --filter label=containerlab` and `docker ps` each printed nothing, no network was named
  `clab-`, and of the six networks Docker listed, `host` and `none` with no subnet and four with
  one each, none held a subnet inside or over 172.20.0.0/16.
- **`make live`, whole, at `ab859ef`: 7 failed, 159 passed, 1 skipped in 3528.72 s** (58:48 by
  pytest, 21:49:01 to 22:47:53Z by the host's clock), `make`'s exit status 2
  (`task-5-live.log`). The driver's own modules under `core/tests/live/`, 113 tests:
  `test_object_store_live.py` 61 passed, `test_verify_live.py` 15,
  `test_containerlab_driver_live.py` 9, `test_push.py` 9, `test_restore_live.py` 3,
  `test_many_labs_live.py` 1, and `test_changes_live.py` 8 passed and 7 failed; then the suite,
  54 tests, below.
- **The seven failures were `test_changes_live.py`'s tests 05 to 11, by one cause, a comparison
  in the module's helper `step`** (`task-5-live.log`). The helper admitted each step with the
  deployment the twin held and asserted the answer equal to the allocation of the twin's first
  admit. Four tests failed at that line, the answer differing in `demand` alone, `lab` and
  `mgmt_subnet` equal each time: to `steps/two-node` it held 2 nodes, 1.0 CPU and 4096 MiB, to
  `three-node-probed` and to `steps/three-node-probed-moved` 5 nodes, 1.7 CPU and 6208 MiB, and
  to `steps/three-node-n3-eos` 3 nodes, 1.5 CPU and 5632 MiB, against the first admit's 3 nodes,
  1.5 CPU and 6144 MiB. The other three failed for want of the step before them. `test_06`, the
  step back to `three-node`: `changes` answered `kept` for all three nodes, where `n1` and `n2`
  recabled and `n3` added were expected, the node never having been removed. `test_08`: `docker
  exec` into the probe host `n1-loop-a` failed with status 1, the host never having been made.
  `test_10`, the step that removes the probe: `changes` answered `kept` for `n2`, where
  recabled was expected, and named neither probe host, where both removed were expected, the
  probe never having been added. Tests 02 to 04, whose targets hold three SR Linux nodes as the
  first admit did, passed, as did the module's two destroys and its cEOS tests.
  - The driver answered as [D-073](decisions.md#d-073) has it, a step's allocation carrying the
    target's demand. That the comparison is phase 5's and the answer phase 7's, both on `main`
    and neither changed by phase 10, is the tree's history and no reading of this run; so is
    that the whole tier is not recorded as run between phase 6's block above and this one.
- **The conformance suite on the local harness passed within that run: 53 passed, 1 skipped**
  (`task-5-live.log`): 12 tests of `test_lifecycle.py`, 20 of `test_steps.py`, 10 of
  `test_step_kills.py`, 5 of `test_many.py`, 4 of `test_restore.py` and 2 of `test_zz_end.py`;
  `test_isolation.py`'s one scenario skipped, `the driver keeps twins apart by names, not by the
  network`. At the session's end the runtime held nothing and no record named a twin, and the
  core had logged 2318 lines, each one JSON, holding no token or password. The suite was not
  run alone on this harness, and no time of it alone was measured.
- **The driver's module passed whole within that run**, 9 tests, the refusal of a destroy under
  packages that do not list a node's image (the block above) and the refusal of a pool a Docker
  network holds ("Ubuntu hosts") among them (`task-5-live.log`).
- **The host after the whole run**, at 22:48:04Z (`task-5-after-live.log`): no container
  labelled `containerlab`, no network named `clab-`, the same six networks, and no line of
  `/etc/hosts` naming a lab; every container the host held was a stopped one of a Compose
  project.
- **`core/tests/live/test_changes_live.py` alone, at `f337d7c`: 15 passed in 264.83 s**
  (22:59:52 to 23:04:18Z), exit 0 (`task-5-changes-live.log`), after the helper was mended to
  hold a step's answer to the twin's allocation in every member but `demand`, and its `demand`
  to the one the target's plan answers. Tests 05 to 11 passed. Before it, at 22:59:47Z
  (`task-5-before-changes-live.log`), the host answered as before the whole run: no container
  labelled `containerlab`, none running, no network named `clab-`, and the same six networks
  with the same subnets. After it, at 23:04:24Z (`task-5-after-changes-live.log`):
  no container labelled `containerlab` and none running, the stopped ones not listed; no
  network named `clab-`; the same six networks by name, their subnets not read again; and no
  line of `/etc/hosts` naming a lab.
- **Not shown:** the tier whole and passing in one run, at either commit; the time of such a
  run; the suite alone on this harness.

**fylgja-core, phase 10: the live changes module with its step planned on admit's answer**
*(0.81.0, read on the host the same day; 2026-11-16)*

`core/tests/live/test_changes_live.py`'s helper `step` admits each step with the deployment the
twin holds, plans the target with the allocation that admit answers, and keeps that answer as
the twin's allocation, as the loop's step does. The script and its log are kept outside the tree
with the records of phase 10's plan 5, Task 5 (`task-5-live.sh`, `task-5-live.log`); `local/.env`
was loaded in the run's command.

- **The host before the run**, at 04:40:37Z: no container labelled `containerlab` and none
  running; no network named `clab-`; of the six networks Docker listed, `host` and `none` with no
  subnet and four with one each, none inside or over 172.20.0.0/16; no line of `/etc/hosts`
  naming `clab-`.
- **`core/tests/live/test_changes_live.py` alone, `-m live`, at `949bfd9`: 15 passed in
  284.41 s** (04:40:39 to 04:45:25Z), exit 0, the tree clean before the run.
- **The host after the run**, at 04:45:25Z: no container labelled `containerlab` and none
  running; no network named `clab-`; the same six networks with the same subnets; no line of
  `/etc/hosts` naming `clab-`.

**fylgja-core, phase 10: the live tier whole on the release candidate's code** *(0.81.0, as the
block above read it, not read again; 2026-11-16)*

`make live`, whole, uninterrupted, at `a1feb33`, the tree clean, timed by `date +%s` and Python's
clock in the run's own command, the cluster quiet. The script and its log are kept outside the tree
with the records of phase 10's plan 5, Task 6 (`task-6-live.sh`, `task-6-live.log`); `local/.env`
was loaded in the run's command.

- **The host before the run**, at 05:45:12Z: no container labelled `containerlab` and none
  running; no network named `clab-`, and none over the local driver's pool; no `fylgja-twin-*`
  namespace on the cluster.
- **`make live` at `a1feb33`: 167 passed, 1 skipped in 3708.35 s** (1:01:48 by pytest, 05:45:14
  to 06:47:06Z, 3711.4 s by Python's clock), exit 0; 168 tests by collection. `tests/live` 114:
  `test_object_store_live.py` 61, `test_verify_live.py` 15, `test_changes_live.py` 15,
  `test_containerlab_driver_live.py` 10, `test_push.py` 9, `test_restore_live.py` 3,
  `test_many_labs_live.py` 1. The conformance suite on the local harness, 54: `test_lifecycle.py`
  12, `test_steps.py` 20, `test_step_kills.py` 10, `test_many.py` 5, `test_restore.py` 4,
  `test_zz_end.py` 2, and `test_isolation.py`'s one skipped, `the driver keeps twins apart by
  names, not by the network`.
- **The host after the run**, at 06:47:06Z: as before, no container labelled `containerlab`, none
  running, no network named `clab-`, and the same networks with the same subnets.

**fylgja-core, phase 10: the local harness's suite whole at the fix wave's head** *(0.81.0, as the
block above read it, not read again; 2026-11-16)*

`make conformance DRIVER=containerlab`, whole, uninterrupted, at `6bf4965`, the tree clean, timed by
`date +%s` and Python's clock in the run's own command, the cluster quiet. `core/src` at `6bf4965`
is `a1feb33`'s in code: it differs in one docstring of `clabernetes/changes.py`, the module's syntax
trees equal with docstrings blanked. The suite's own code is not: an unchanged step held by its
phases, the walk's tolerance of a re-addressed node and the kill scenarios' share of it came after
`a1feb33` (`1f9aabd`, `b5743c9`, `6f37a92`). So this run supersedes the conformance half of `make
live` at `a1feb33`, above, as the local harness's reading of the suite's code. The script and its
log are kept outside the tree with the records of phase 10's plan 5, Task 11
(`task-11-conformance-local.sh`, `task-11-conformance-local.log`); `local/.env` was loaded in the
run's command.

- **The host before the run**, at 14:26:24Z: no container labelled `containerlab` and none running,
  the development Infrahub and NetBox among them; no network named `clab-`, and none over
  `172.20.0.0/16`; no `fylgja-twin-*` namespace and no `fylgja-conformance-probe` on the cluster.
- **`make conformance DRIVER=containerlab` at `6bf4965`: 53 passed, 1 skipped in 2198.71 s**
  (0:36:38 by pytest, 14:26:27 to 15:03:08Z, 2201.3 s by Python's clock), exit 0; 54 tests by
  collection. `test_lifecycle.py` 12, `test_steps.py` 20, `test_step_kills.py` 10, `test_many.py` 5,
  `test_restore.py` 4, `test_zz_end.py` 2, and `test_isolation.py`'s one skipped, `the driver keeps
  twins apart by names, not by the network`. No line of the walk's tolerance was printed: no
  recabled node came back anew, and on a core on this host none is tolerated.
- **The host after the run**, at 15:03:08Z: as before, no container labelled `containerlab`, none
  running, no network named `clab-`, the same networks with the same subnets, and nothing of a twin
  on the cluster.

**The dry run**

- `clab deploy --dry-run --format json` prints a plan on stdout (`added-nodes`,
  `deleted-nodes`, `recreated-nodes`, `restarted-nodes`, `added-links`,
  `deleted-endpoints`, `node-change-reasons`) and writes nothing. *(2026-10-01; 26.04, 2026-10-08)*
  On Ubuntu 26.04 every plan also carried `started-nodes`, and no `deployed-lab: false`
  plan carried `lab-name`, which every such plan on 24.04 at the same release did. A
  `deployed-lab: true` answer still carries it. *(26.04, 2026-10-08)* *(0.81.0, 2026-11-04)*
  The same members on 0.81.0, `started-nodes` among them. Over a running lab every empty list
  is `[]`, and `node-change-reasons` appears only beside a recreate (phase 5's block, above).
  Seen by hand, outside the live module: with no container of the lab, the answer was
  `deployed-lab: true` with `lab-name` and every list null, in 0.16 s.
- **That dry run must run with `CLAB_LABDIR_BASE` at the running lab's directory.**
  containerlab decides a recreate from `.state.clab.yaml` there, so from any other base an
  image or kind change is invisible. *(2026-10-01; 26.04, 2026-10-08)* From another base while the
  lab runs, the answer is still a plan, `deployed-lab: false`, that misses the change (a
  kind change showed only as a restart, for `deleted endpoint`). `deployed-lab: true` with
  `lab-name` and every list `null` comes only when no container of the lab exists.
  *(26.04, 2026-10-08)* *(0.81.0, 2026-11-04)* At the running twin's directory, the dry run
  read the lab (`deployed-lab: false`) and named the kind and image change a recreate (phase
  5's block). The other-base half was not run again.

**Reconciling a running lab**

- **`clab deploy` without `--reconfigure` reconciles a running lab.** *(2026-10-01; 26.04,
  2026-10-08)*
  - A link added or removed re-cables SR Linux live and restarts a cEOS node in place
    (3.5–14.6 s for the apply). *(0.81.0, 2026-11-04)* The SR Linux half: 0.77–1.34 s,
    with no `StartedAt` moved (phase 5's block). The cEOS restart, under the `restart`
    mode, was not run. *(0.81.0, 2026-11-04)* Through `twin step`, an SR Linux link removed
    took 1.03–1.11 s and added 1.08–1.14 s, with no node made anew (phase 5's steps block).
  - A node added is created with containerlab's post-deploy (31.3 s). *(0.81.0,
    2026-11-04)* One SR Linux node in 23.2–24.3 s, two `linux` hosts in 2.23–2.46 s.
    *(0.81.0, 2026-11-04)* Through `twin step`, one SR Linux node in 21.7–23.9 s and two
    hosts in 2.40–2.59 s.
  - An image or kind change is a recreate (20.3 s, 58.7 s with a far cEOS end's restart).
    *(0.81.0, 2026-11-04)* SR Linux to cEOS in 51.7–60.3 s, the SR Linux far ends re-cabled
    live. A `linux` node whose `exec` lines change is recreated too (2.78–2.88 s for two).
    *(0.81.0, 2026-11-04)* Through `twin step`, SR Linux to cEOS in 52.6 s, the SR Linux far
    ends re-cabled live (phase 5's steps block).
  - A node removed is deleted (0.85 s); nothing to do takes 0.39 s. *(0.81.0,
    2026-11-03)* A repeat deploy of a running three-node lab, with nothing to do, took
    0.73 s and moved no node's `State.StartedAt`. *(0.81.0, 2026-11-04)* A node removed
    took 1.25–1.34 s. *(0.81.0, 2026-11-04)* Through `twin step`, 1.36–1.60 s over 29
    steps, and a probe's two hosts 1.58–1.70 s.
  - **A node whose container is gone is made anew by a plain deploy**, with its ports and
    its links to the nodes that stayed. *(0.81.0, 2026-11-04)* Two cEOS nodes removed with
    `docker rm -f` came back in 57.9–59.9 s, in the five runs that printed it. The node that
    stayed listed its two ports to them with a new ifindex each, in the two runs that read
    them (phase 5's block). *(0.81.0, 2026-11-04)* Through `twin step`'s hot-add, the two
    cEOS nodes came back in 58.9–59.6 s, each listing `Et10` `connected` (phase 5's steps
    block).
  - On Ubuntu 26.04: an SR Linux link added in 0.66 s and removed in 0.59 s, live, with
    neither node's `StartedAt` moved; a link between cEOS and SR Linux 3.2 s; a node added
    37.0 s; a kind change 53.6 s; a node removed 1.04 s; nothing to do 0.53 s.
- **SR Linux steps with production names**: a link removed in 0.75 s and added in 1.0 s,
  a node added in 40.7 s and removed in 2.2 s; no existing node restarted, and pushes were
  kept. *(2026-10-30)* *(0.81.0, 2026-11-04)* The same through `twin step`. Each of those
  steps kept every existing node's incarnation, skipped its push, and kept what it held
  (phase 5's steps block).
- **`link-apply-mode` is a node field in 0.79** (the strict parser knows it). *(2026-10-30)*
  - `cEOS live`: a link removed or re-added on a port present at boot applies in about
    0.7 s, with no restart, the push kept and LLDP re-formed. containerlab warns that the
    mode is more permissive than the kind's default.
  - A port **added** after boot comes up in Linux, and EOS never lists it.
  - The default (restart) restarts both ends, loses the push, and took 18 s and 125 s to
    apply.
- A changed SR Linux `.cli` is never applied to a running node by a reconcile. *(2026-10-01;
  26.04, 2026-10-08)*
- Disabling one end of a containerlab link takes the link down at both ends: both are
  oper `down`, neither has a neighbour, and the far end's admin-state stays `enable`.
  *(2026-09-19; 26.04, 2026-10-08)*

**Install**

- Its `.deb` installs `/usr/bin/containerlab` setuid root, creates the group
  `clab_admins` and puts the installing user in it. *(26.04, 2026-10-07)*
- It does not need `clab_admins` among the calling process's groups: a process with
  `docker` as its group and no `clab_admins` among its groups (the user listed in it by
  `getent`) deployed and destroyed every twin of a full live run. *(26.04, 2026-10-08)*
- Its setup script (`https://containerlab.dev/setup`, `install-docker`) pins Docker per
  distribution release in its own text, `29.8.1` for Ubuntu 26.04, and fails, removing
  nothing, when that release is not in Docker's repository. `CLAB_VERSION` names
  containerlab's own release, and the copy at its `v0.79.0` tag predates 26.04. On 26.04
  it installed `docker-ce` 29.8.1, `containerd.io` 2.3.6 and the Compose plugin 5.6.0.
  *(2026-10-07; 26.04, 2026-10-07)*

**The `ping` host**

- **The image** is `alpine:3.24.2`, pulled by hand: its id and its repository digest are
  both `sha256:294b683cb724975bec92580e1e685676bd4b50bda910ddb8c51d4cabeaec77e6` on Docker
  29.8.1, its busybox `v1.37.0`. *(2026-10-29)*
- **busybox 1.37.0's `ping` and `ip` are the mechanism's tools.** *(Docker 29.8.1,
  2026-10-28)*
  - `ping` takes `-c`, `-i`, `-W` (seconds to wait for the first response after the `-c`
    packets are sent), `-w`, `-q`, `-I` and `-t`. `-i 0.2` is accepted as root with no
    minimum-interval refusal.
  - `ip` has `address`, `route` and `link`; `pgrep`, `pkill` and a fractional `sleep` are
    applets of the same image.
  - A reply line reads `64 bytes from <a>: seq=0 ttl=64 time=…` (`seq=`, where iputils
    writes `icmp_seq=`), and the summary `N packets transmitted, M packets received, P%
    packet loss`.
  - A background `ping` sent `SIGINT` prints the same summary and exits: an interrupt ends
    a flow and reads its counters.
- **A `linux` node with `exec` lines plans and deploys beside SR Linux.** *(SR Linux
  24.7.1, alpine 3.24.2, 2026-10-28, 2026-10-29)*
  - `clab deploy --dry-run --format json` checks a topology of a `linux` node and a
    `nokia_srlinux` node without the `linux` node's image and pulls nothing.
  - Both hosts of a probe deploy beside three privileged SR Linux nodes (46.7 s for 5
    nodes), a `linux` node privileged too.
  - Each runs its two `exec` lines after its links are made: inside
    `clab-fylgja-n1-loop-a`, `eth1` holds `10.1.10.2/24` and the route `10.1.11.2 via
    10.1.10.1 dev eth1` sits beside the connected one, 0.1–0.2 s after the deploy returns.
  - A host's container holds about 700 KiB, and its pings to the far host go through the
    device (TTL 63; `traceroute` reads the gateway, then the far host).
- **A failed `exec` line is logged, not failed**: a route through an unreachable gateway
  is logged `ERRO Failed to execute command … rc=2` with its stderr (`ip: RTNETLINK
  answers: Network unreachable`), and the deploy exits 0 with the node `running`. So the
  host's readiness must read the lines' effect itself. *(2026-10-29)*
- **`docker exec -d` and `pkill -INT` in a containerlab-run container**: `docker exec -d
  <host> sh -c 'pkill -x ping; exec ping -i 0.2 <far> > /run/flow.log 2>&1'` exits 0 and
  leaves `ping` running; `pkill -INT -x ping` makes it print its counters at once (the
  read 0.15 s), as outside containerlab. *(Docker 29.8.1, 2026-10-29)*

**A probe's flows and burst**

- A burst, `ping -c 5 -i 0.2 -W 2`, takes 0.93–0.96 s when every echo is answered. `twin
  verify` on a probed three-node twin took 5.3 s (22 assertions over 5 nodes), 6.0 s with
  the burst failing. *(2026-10-29)*
- **Starting and reading the flows adds no measurable time to a step.** *(SR Linux 24.7.1,
  cEOS 4.32.0.2F, 2026-10-29)*
  - Three steps of a probed twin, each pushing `n1` alone, took 12.0, 40.8 and 18.3 s at
    the client, the second waiting out a 30 s wait on a failing burst.
  - The loss read across them: `0/45` with `n1:ethernet-1/2` disabled, `176/190`
    (longest gap 35.2 s) with the probe's own port disabled, and `41/77` (8.2 s) back.
  - A step across a cEOS node's restart in place lost `369/403` (gap 73.8 s) and `321/356`
    (64.2 s).

---

## clabernetes 0.10.1

On kind v0.33.0 (below), unless marked; on three k3s hosts in
[its own section](#k3s-v1371k3s1-three-servers-with-clabernetes-0101).

- **Install.** Helm OCI `oci://ghcr.io/clabernetes/clabernetes/clabernetes`, version
  `0.10.1` (no `v`; digest `sha256:d98a5b25…`), installs with `--wait` in 20 s: 3
  managers, 4 planner pods, CRDs `configs`, `links`, `nodeprofiles`, `nodes`,
  `topologies`. *(2026-10-30)*
- **The default Config** requests 200m CPU and 512 Mi per node, with `imagePull`
  `IfNotPresent`. *(2026-10-30)*
- **The `Topology` spec** carries `imagePull.pullSecrets`, `expose.{exposeType,
  disableAutoExpose, useNodeMgmtIpv4Address}`, `rollout`, `statusProbes`,
  `disableManagement` and `deployment.{persistence, resources, scheduling, filesFrom*}`.
  *(2026-10-30)*
- **Production names.** The Topology takes containerlab YAML verbatim, and SR Linux
  production names compile (containerlab 0.81 inside). cEOS takes `ethN` names. *(2026-10-30)*
- **Fixtures.** *(2026-10-30)*
  - Three-node: Ready in 237 s on a first pull of SR Linux.
  - Mixed: Ready in 208 s on a first pull of cEOS from the private registry.
  - About 70 s with the images cached.
  - One LoadBalancer IP per node, with 14 TCP ports exposed by default.
  - No LLDP over management.
- **Steps.** *(2026-10-30)*
  - Default modes: a cEOS link change replaces both cEOS pods (about 140–156 s) and loses
    their push; the SR Linux pod is kept.
  - `live`: no pod is replaced, and pushes are kept. A node is added in 70 s and removed
    in 29 s.
  - `restart` and `recreate` each replace the link's cEOS pods (108–116 s).
  - Changing any node's `link-apply-mode` replaces every pod.
  - A cEOS port added after boot is never seen.
- **Managers killed mid-step.** With all three manager pods deleted 10 s into a step, the
  step completed (136 s against 116 s). *(2026-10-30)*
- **Namespace delete.** `kubectl delete namespace` removes a twin in 49 s, leaving
  nothing by its label and releasing its LoadBalancer IPs. *(2026-10-30)*
- **Reach between twins.** The pod network lets one twin's node reach another twin's pod.
  A NetworkPolicy refuses it and keeps the push, the links and Ready. The policy admits the
  twin's own pods, the `c9s` namespace and `0.0.0.0/0` except the pod CIDR. *(2026-10-30)*
  On k3s across hosts it also needs each LoadBalancer at `externalTrafficPolicy: Local`
  (below). *(2026-11-02)*
- **A private registry** (registry 3.0.0, TLS by a private CA, htpasswd) on loopback and
  the kind network. *(2026-10-30)*
  - The controller trusts it via `Config.spec.imagePull.registryMetadataTrust`.
  - Each namespace gets a pull secret.
  - `fy-registry` resolves from pods and nodes.
  - The cEOS image's uncompressed layer is the recorded `sha256:09ab9635…` (cEOS, below).
- **Memory**, close to local containerlab: about 1.6–2 GiB per SR Linux node and
  0.9–1.5 GiB per cEOS node. *(2026-10-30)*
- **An apply cancelled at its namespace's create, then destroyed at once.** *(k3s
  v1.37.1+k3s1, lightkube 1.0.1, 2026-11-16)* On the three k3s hosts, the deployed core
  scaled to none: `core/tests/cluster/test_clabernetes_driver_cluster.py`'s
  `test_8_an_apply_cancelled_at_its_namespace_create_then_destroyed_leaves_no_namespace`,
  eighteen twins of `three-node`, each `apply` cancelled 0, 2, 5, 10, 20 or 50 ms after its
  Namespace's request was sent (three each; the cancel landed 2.4 to 55.9 ms after the send),
  then `destroy` asked at once and the namespace read every 0.5 s for 30 s after it returned.
  - At 0, 2 and 5 ms the Namespace's call was itself cancelled, 2.9 to 8.7 ms after the send.
    In eight of those nine, `destroy`'s one read, answered 21.2 to 41.7 ms after the send,
    found no namespace, and `destroy` returned with nothing to delete. In the ninth (5 ms, the
    call cancelled at 7.8 ms) that read, at 55.1 ms, found the namespace: the API had made what
    the client cancelled. `destroy` deleted it and read it gone 6.11 s after the send.
  - At 10, 20 and 50 ms the Namespace's call had returned, 12.7 to 14.8 ms after the send;
    at 50 ms the NetworkPolicy's and a Secret's had too, by 53.5 ms. `destroy`'s first read
    found the namespace 55.1 to 94.2 ms after the send, deleted it, and read it gone 6.11 to
    6.15 s after the send.
  - No read in any row's 30 s after `destroy` returned found its namespace, and no
    `fylgja-twin-` namespace stood before the run or after it.
- **The same, with the driver's settle, forty rows.** *(k3s v1.37.1+k3s1, lightkube 1.0.1,
  2026-11-16)* The test as above, run again once the driver read a namespace it found absent
  again every 2 s for 5 s after an `apply` it saw cancelled (`_settle`): three rows each at 0,
  2, 5, 20 and 50 ms and five each at 6 to 10 ms, every row cut and destroyed, then every row's
  namespace read every 0.5 s for 30.7 s.
  - In 27 rows the cancel landed before the Namespace's call returned: the call was cancelled
    2.7 to 13.4 ms after the send. In 13 (at 20 and 50 ms, and seven of the ten at 9 and 10 ms)
    the call had returned first, 13.2 to 14.2 ms after the send.
  - In 21 of the 27 (every row from 5 to 8 ms, and three at 9 and 10 ms, the cancel at 7.5 to
    12.4 ms) the API made the namespace the client had cancelled. `destroy`'s first read was
    sent 27.3 to 35.6 ms after the send and found it 44.5 to 59.4 ms after it; in the 13 whose
    call had returned, sent 35.2 to 72.5 ms and found it 53.6 to 91.2 ms. Each was deleted, and
    `destroy` returned 6.09 to 6.13 s after it was asked.
  - In the other six (0 and 2 ms, the cancel at 2.2 to 5.1 ms) `destroy`'s first read was sent
    10.9 to 22.3 ms after the send and found none, nor did the settle's three reads after it;
    `destroy` returned 6.05 to 6.07 s after it was asked. No settle read found a namespace the
    first read had not.
  - No read of the 30.7 s found any row's namespace, every `apply` ended cancelled, and no
    `fylgja-twin-` namespace stood before the run or after it.
- **A recabled node replaced when a step adds or removes a node: a known limit.** *(k3s
  v1.37.1+k3s1, the core at `a1feb33349d1`, 2026-11-16)* The direct runtime gives each Node a
  management address in clabernetes' default management `/24` that is a pure function of the namespace's whole set
  of Nodes. The Nodes are ordered by UID, and each address is `sha256(uid + "\x00" + attempt)`,
  moving to the next attempt on a collision (`controllers/node/directmanagement.go`,
  `allocateDirectManagementAddresses` and `hashedPrefixAddress`, read in clabernetes' source at
  commit `5a23fe7`, which the checkout read tags `v0.10.0`; the 0.10.1 source was not compared).
  So a node a step adds, with a fresh UID, can take a device's address, and one a step removes
  can give a displaced device its own address back. The device's certificate Secret then
  changes. When the device's own Node is next reconciled, because a step changes its links,
  the pod-retaining path finds that the Deployment no longer conforms and recreates the pod
  instead. clabernetes reports nothing of this, and the pod comes back with a new uid. That can
  happen in the step that moved the address or, if the device was kept there, in the next step
  that recables it, while the node that displaced it stands.
  - Seen in the clabernetes conformance suite's second run at `1f9aabd` (08:39 to 09:48Z):
    `n2` of `cf-step`, which the dry run answered `recabled`, came back at a new incarnation in
    the step to `three-node-probed-moved`, which added and removed nothing (its hosts
    `recreated`), and again in the step back to `three-node`, which removed the hosts. In the
    probed-moved step the hosts' clabernetes Nodes went from generation 1 to 2 on the twin
    `cf-diag`, so they were updated in place and kept their UIDs, and the set of UIDs did not
    change there. By the allocation, then, `n2`'s address moved at the step before, to
    `three-node-probed`, where `n2` was kept. That is a derivation: no address was read in that
    run. Each step's apply took about
    57.5 s, readied and pushed `n2`, and ended `ok` with verify holding.
  - Reproduced on `cf-diag` (09:54 to 11:37Z): in the step to `three-node-probed` at 11:30:54Z,
    `n1` (answered `recabled`) moved to another management address of the `/24`, and its pod
    went from `e4a49ed2…` to `d8992242…`. The step ended `ok`, verify 19 held.
  - About 1.3% of the steps that add a probe's two hosts to `three-node`, by simulating the
    allocation over 40,000 random UID sets. Three of the 56 steps read showed it.
  - The core handled each case as a replaced node: it readied and pushed the new incarnation,
    and the step ended `ok` with verify holding. But the dry run had answered `recabled`, so a
    step without `--allow-restart` restarted that node. The conformance walk
    (`core/tests/conformance/reads.py`, `walk`) tolerates exactly this on a core reached over
    the network: in a step that adds or removes a node, or the step after one, a recabled node
    may come back anew, and is then held as recreated (readied and pushed). The driver's
    `changes` says so in its docstring. `core/src` changed in no code for it, only in that
    docstring.
  - Not verified: that clabernetes takes containerlab's `mgmt-ipv4` on a node as a declared
    address (the loop above reserves a declared one before allocating the rest), which would
    let the plan fix each node's address so that an added node could never displace it.

---

## kind v0.33.0 (Kubernetes 1.37.0, containerd 2.3.4)

- **kind needs no root.** The `vxlan` module loaded on demand. *(2026-10-30)*
- **kindnet enforces NetworkPolicy** (clabernetes, above). *(2026-10-30)*
- The empty three-node cluster holds about 1 GiB. *(2026-10-30)*

---

## k3s v1.37.1+k3s1, three servers, with clabernetes 0.10.1

Three Proxmox VMs, each 8 vCPU, 24 GiB and 80 GB on spinning disks the VMs share; Ubuntu
26.04.1, kernel 7.0.0-42; k3s with embedded etcd, containerd 2.3.4-k3s1, flannel VXLAN and
k3s's embedded network policy controller (kube-router v2.6.3); MetalLB 0.16.0 in layer 2 on
the LAN; clabernetes 0.10.1 at its default requests (200m CPU, 512 Mi). Five twins: three
three-node SR Linux twins and two mixed ones (two cEOS, one SR Linux). A bullet of a run through
the deployed core says so, and its twins ran at the packages' requests.

- **The cluster stands as recorded, with nothing left on it.** *(2026-11-05)* Read before
  phase 6, through its kubeconfig and one node's shell:
  - three nodes `Ready` as `control-plane,etcd` on k3s v1.37.1+k3s1 and containerd
    2.3.4-k3s1, up 2 days 5 h, each with 8 CPU and 23.5 GiB allocatable and no disk pressure;
  - clabernetes 0.10.1 deployed by its chart in the namespace `c9s`, its manager 3 of 3 and
    its planner pool 4 of 4; MetalLB's controller at v0.16.0, with one pool and one L2
    advertisement;
  - no `Topology`, `Link` or `Node` object (`c9s.run/v1alpha1`), one `Config`, no namespace
    beyond the system's, `c9s` and `metallb-system`, and no LoadBalancer Service;
  - use by `kubectl top`: 145–231m CPU and 0.98–1.66 GiB a node;
  - both images cached on every node: SR Linux by digest from ghcr, cEOS 4.32.0.2F from the
    private registry, which answers 401 without credentials on its TLS port;
  - on the node read, k3s's config holds the two relaxed etcd timings and
    `registries.yaml` the registry's `ca_file`.

- **The cluster's room, as an admission by capacity would read it.** *(2026-11-08)* Read
  through its kubeconfig before phase 7, with the core's pod and its gateway the only thing
  of Fylgja's running and no twin:
  - each of the three hosts reports 8 CPU and 24603252–24603268 Ki (23.46 GiB) as both
    `capacity` and `allocatable`: k3s reserves nothing for the system by default, so
    allocatable is the figure to read and equals the machine's;
  - the pods on a host request 70m–320m CPU and 192–460 MiB in all, from clabernetes'
    manager and planner pods (10m and 32 Mi, 50m and 128 Mi each), k3s's own (100m and
    70 Mi each) and the core's namespace (250m and 256 Mi for the core, 50m and 64 Mi for
    the gateway); MetalLB's speakers and controller request nothing, and so are invisible to
    a reading by requests, as they are to the scheduler; `kubectl describe node`'s "Allocated
    resources" sums the same requests (320m and 460 Mi, 300m and 320 Mi, 70m and 192 Mi);
  - so allocatable less requests leaves 7.7–7.9 CPU and about 23 GiB a host, about 23 CPU and
    70 GiB in all: five three-node SR Linux twins at the package's requests (0.5 CPU and
    2048 MiB a node) take 7.5 CPU and 30 GiB, and a twin of 36 such nodes does not fit.
  - read through the driver (`ClabernetesDriver.capacity()`) on 2026-11-08, with no twin of the
    tier up: three hosts of 8 CPU and 24026 MiB total, free 7.68–7.95 CPU and 23566–23962 MiB
    a host, 23.56 CPU and 71362 MiB in all, nothing pending, the core's pod scaled off for the
    run and its gateway not: the gateway's 50m and 64 MiB stayed on one host, the one with
    7.95 CPU and 23962 MiB free, which is 8 CPU and 24026 MiB less exactly those;
  - with the two-node SR Linux twin admitted and reserved and not applied, the same free
    room and 2 nodes, 1 CPU and 4096 MiB pending; with its pods running, the free memory had
    fallen by exactly 4096 MiB (to 67266 MiB, 22.56 CPU free) and nothing was pending: the
    pods' requests are what the reading takes, and the twin's demand and its pods' requests
    agree.

- **The quantities and the pod shapes a reading by requests meets.** *(2026-11-08)* Read
  through the kubeconfig, read-only, a pod of clabernetes' namespace, the core's pod and the
  nodes; no twin's pod was read (a twin's pod has two init containers, `clabwire`
  restartable: "The Topology's requests are by node name"):
  - nodes' `capacity` and `allocatable` are strings: `cpu` a whole number (`"8"`) and `memory`
    in Ki (`"24603252Ki"`), each equal in the two;
  - requests across every pod of the cluster come as `cpu` in milli (`250m`) and `memory` in
    `Mi` (`256Mi`) or in `M`; no CPU in whole numbers or decimals, no memory in bytes, `Gi`
    or an exponent, though `cpu` and `mib` parse them all;
  - clabernetes' manager pod has one init container, not restartable (`restartPolicy`
    absent), with its own request (50m and 128 Mi), so a pod with an init container is met
    here; the core's pod has none; four pods of the cluster have one; no pod read carries
    `overhead` (it is absent, null).

- **Five twins at once through the core.** *(2026-11-09)* The conformance suite's many-twins
  scenario (`core/tests/conformance/test_many.py`) against the core deployed at its image
  `d909573040e0`, with `FYLGJA_RESYNC_S` 3600 and the step's wait at its default 180 s, twice:
  the module alone, then within the whole suite, the development host quiet. Before any twin the
  capacity read showed three hosts, 23.31 CPU and 71106 MiB free and nothing pending. `cf-many-1`,
  `cf-many-3` and `cf-many-5` from `three-node` and `cf-many-2` and `cf-many-4` from `mixed`,
  created through the CLI with `--no-wait` in 2.4–2.7 s, were all admitted within 1.0 s of the
  last ask, the read then showing the same free room with all fifteen nodes pending (7.5 CPU and
  28672 MiB). The SR Linux twins were Ready 142.7–170.3 s after their asks and the mixed ones
  200.7–224.2 s, the last 206.7–226.1 s after the first ask; their applies took 108.8–135.6 s and
  151.9–177.1 s, within budgets of 240 s and 360 s. Once all were Ready the read showed 15.81 CPU
  and 42434 MiB free and nothing pending: the free room had fallen by exactly the twins' demand,
  7.5 CPU and 28672 MiB, the pods' requests being what it counts.
  - **The placement at the packages' requests**: the scheduler put the fifteen pods, 0.5 CPU and
    1536–2048 MiB each, five on each of the three hosts, after the creates and again after the
    steps, in both runs.
  - Each twin was then stepped while the others ran, the five steps asked within 5.6 s: the SR
    Linux twins to `three-node-unlinked` in 10.8–21.5 s (the applies 8.5–19.6 s), and the mixed
    ones to `mixed-e2-port` in 186.3–206.4 s, their applies of 159.6–171.6 s replacing the four
    cEOS pods together, where the multi-host stage replaced one twin's two in 136–138 s. Every
    step ended `ok` with its wait settled at the first verify, after 0.31–0.80 s of its 180 s, with
    no node unread and no wait expired, and each `twin verify` after it held at its first ask:
    the suite's 30 s tolerance for a Service without its endpoint was not used.
  - A twin of forty SR Linux nodes, `cf-big`, was refused in a dry run (422 in 0.43–0.62 s) and at
    its create (exit 1, the run `rejected` in 0.71–0.72 s, no namespace made), in the words "The
    twin needs 20 CPUs, and the cluster has 15.81 free with 0 pending. The twin needs 81920 MiB of
    memory, and the cluster has 42434 MiB free with 0 MiB pending." in both runs. The capacity
    read just after said 15.81 CPU and 42434 MiB free with nothing pending, the refusal's own
    reading to the MiB.
  - The five destroys, asked together, took 16.6–17.1 s for an SR Linux twin and 46.9–48.9 s for
    a mixed one, all gone within 50.4 s; the read then showed 23.31 CPU and 71106 MiB free again,
    nothing pending and no twin, and no namespace of a twin was left.
  - The development host's established TCP connections to ports 443, 57400 and 6030, counted
    every 2 s as the local run counts them, were at most 5–8 during the creates and 3–7 during
    the steps. The core runs in its pod, so the count is the suite's own connections to the core,
    the CLI's and the harness's, on port 443, which the suite's address names by giving no port,
    beside the host's other traffic: it says nothing of the core's connections to the nodes, which
    the local run read.

- **etcd on spinning disks shared by the hosts** loses its leader when the three hosts
  unpack a 5.2 GB image at once. Applies took 5 s against an expected 100 ms, and k3s
  restarted on two servers, cancelling the pulls. With `etcd-arg` `heartbeat-interval=500`
  and `election-timeout=5000` in `/etc/rancher/k3s/config.yaml`, and images pulled one host
  at a time, the outages fell to blips of 2–3 s. *(2026-11-02)*
- **A private registry is trusted** by `configs."<host:port>".tls.ca_file` in
  `/etc/rancher/k3s/registries.yaml`, after a k3s restart (about 31 s a host). *(2026-11-02)*
- **First pulls.** A three-node SR Linux twin from ghcr was Ready 257 s after its apply, its
  three hosts pulling at once. cEOS pulled from the private registry in 107–111 s per host.
  With the images present, a mixed twin was Ready in 107 s, and three twins created at once
  in 89–119 s. *(2026-11-02)*
- **Spread.** The default scheduler put each three-node twin's nodes one per host, so every
  link crossed hosts over VXLAN. *(2026-11-02)*
- **Steps across hosts** behave as on kind. *(2026-11-02)*
  - Default modes: a cEOS link change replaced both cEOS pods (136–138 s); the SR Linux pod
    was kept.
  - Switching to `live` replaced every pod (137 s).
  - `live`: no pod was replaced (25 s), and cEOS ports went `notconnect` and `connected`
    across hosts.
- **A LoadBalancer with `externalTrafficPolicy: Cluster`** reaches a pod on another host with
  its source rewritten to the announcing host's flannel address (`10.42.N.0`), inside the
  pod CIDR. *(2026-11-02)*
  - A policy admitting `0.0.0.0/0` except the pod CIDR then refuses it. That hits whichever
    nodes MetalLB announces from a host other than the pod's.
  - `Local` keeps the client's address, and MetalLB then announces from the pod's host.
  - clabernetes has no setting for it. It keeps a patched value across Topology updates, pod
    replacements and a drain.
- **A LoadBalancer's address with no ready pod behind it drops what is sent to it.** *(MetalLB
  0.16.0, 2026-11-07)* Read from the development host, on the cluster's layer 2, at the core's
  Service (`externalTrafficPolicy: Cluster`, port 443), the core scaled to no replica for 151 s,
  one TCP connect at a time:
  - for 0.7 s, while the pod terminated and the address was still announced, each connect was
    refused in 1–2 ms;
  - then one hung 14.3 s, and each of the 43 after it failed `No route to host` in 3.05–3.11 s,
    nothing answering with a refusal. A failure in about 3 s is the kernel's sign of an ARP
    resolution that failed, so MetalLB likely announces no address without a ready endpoint; that
    is inferred, its speaker's log and the host's neighbour table not read;
  - scaled back to one replica, the address answered 7.7 s after the scale.

  The core's client watching a twin across the same absence: its stream ended at the server's
  graceful stop, its first reconnect was refused at once, **its second open waited out its whole
  30 s connect timeout**, and each of thirteen after it failed `No route to host` in about 3.06 s;
  it gave up 185.4 s after the stream ended. A client off this link meets what its router does,
  and a router that drops leaves each open its whole connect timeout. So each reconnect is given
  5 s to connect (`core/src/fylgja_core/client.py`).
- **k3s's network policy controller accepts ICMP echo into every pod**, whatever the policy
  (its `KUBE-NWPLCY-COMMON` chain). It refuses other traffic with REJECT, which a client sees
  as connection refused. A pod started a few seconds before is not yet in the controller's
  sets. Test isolation over TCP, from a pod that has run for 15 s. Over TCP, a twin's pod
  could not reach another twin's node on 22 or 57400, and a pod of the same twin
  could. *(2026-11-02)*
- **A pod in another namespace is refused by a twin's policy on every path, and one
  `namespaceSelector` admits it.** *(2026-11-05)* Read on a two-node SR Linux twin under the
  policy above, each Service at `Local`, from a pod 25 s old in a second namespace, on the
  host of one node and not of the other:
  - gNMI and SSH were refused at each node's pod address, its Service's cluster address and
    its LoadBalancer address, while the development host reached both ports at both
    LoadBalancer addresses;
  - with a `namespaceSelector` on `kubernetes.io/metadata.name` naming that namespace added
    to the policy, every path to both nodes answered within 1 s, the LoadBalancer address of
    the node on the other host included;
  - a pod in a third namespace, 25 s old, stayed refused on every path.
- **A node's pod** has one container, named `node-<uuid>-primary-<hash>`, running the
  node's image by digest, and two init containers of the clabernetes manager image:
  `planner`, and `clabwire` with `restartPolicy: Always`, so the pod reads `2/2`. It carries
  `c9s.run/topologyNode` (the node) and `c9s.run/topologyOwner` (the Topology) beside the
  topology's default labels. Its Services are `<node>` (the LoadBalancer) and `<node>-wire`
  (headless, UDP 14790). An exec that names no container runs in the node's: `sr_cli`
  answered, and an argument vector's exit status came back as the exec's. *(2026-11-05)*
- **A probe host runs as locally.** *(2026-11-05)* On a twin of one SR Linux node, one cEOS
  node and one `linux` node on `alpine:3.24.2` carrying two `exec` lines (an address and a
  route on `eth1`), auto-expose off and each device's ports declared:
  - the host's pod came up with the address and the route set, runs as root, and `ping` and
    `ip` work in it by exec;
  - a node that declares no port gets no LoadBalancer Service, only its `-wire` one; each
    device's Service listed its declared ports alone;
  - **a change to the host's `exec` lines alone replaced the host's pod**, with the new
    address set, and kept the others;
  - a deleted host pod's replacement came up with its address and route set.
- **A cEOS port added after boot arrives with a new pod.** *(2026-11-05)* On that twin, both
  devices under `live`, a second link to the cEOS node replaced no pod, and 30 s after the
  Topology settled the node had no `eth2` in Linux and listed `Et1` alone. With its pod then
  deleted, the replacement was `Ready` in 63 s, at the same LoadBalancer address, and listed
  `Et1` and `Et2`, both connected.
- **With the images cached**, that twin's Topology read `topologyReady` 55 s after its
  apply, the development host idle; its namespace and the two beside it were gone 12 s after
  their delete. *(2026-11-05)*
- **The Topology's requests are by node name.** *(2026-11-05)* Read from the
  `topologies.c9s.run` CRD's one version, `v1alpha1`, making no object:
  - `spec.deployment.resources` is an object keyed by node name, each value a container's
    resource requirements (`requests`, `limits`, `claims`), and `requests` and `limits` map
    a resource to a quantity such as `500m` or `1536Mi`. A node's entry overrides the
    `Config`'s requests; a key `default` stands for every node the map does not name, and
    the `Config`'s are then never read for that topology;
  - `spec.expose.disableAutoExpose` is a boolean, `false` by default, beside `exposeType`
    (`LoadBalancer` by default);
  - `spec.imagePull.pullSecrets` is a set of names of Docker-config Secrets in the
    Topology's namespace, put on each device pod's `imagePullSecrets` and never mounted in
    its container;
  - `spec.definition.containerlab`, a string holding the containerlab topology, is the
    spec's one required member.
- **Five twins at once** (11 SR Linux and 4 cEOS nodes) took 15 LoadBalancer addresses.
  Every node's push transport, SSH and gNMI answered from off the cluster. *(2026-11-02)*
- **Use per node**, by `kubectl top`: SR Linux 0.35–0.5 core and 1.58–1.63 GiB; cEOS
  0.2–0.45 core and 0.89–0.96 GiB. The five twins used about 6.8 cores and 23 GiB, leaving
  14.4–15.2 GiB available on each host. *(2026-11-02)*
- **Drain.** *(2026-11-02)*
  - Draining a host holding one node of each of the five twins evicted in 6 s.
  - Each twin was Ready again on the other two hosts in 94–114 s, each node at its same
    LoadBalancer address. The moved nodes are new pods.
  - The two remaining hosts held 10.1 and 11.4 GiB available, with about 2.5 of 8 cores busy
    on each.
  - etcd stayed in quorum, with one blip of 2–3 s just after the evictions.
  - Nothing moved back after the uncordon.
  - A drain refuses a pod with no controller, until it is deleted.
- **Namespace delete** removed an SR Linux twin in 13–14 s and a mixed one in 46–48 s,
  leaving nothing by its label and releasing its LoadBalancer addresses. *(2026-11-02)*

**fylgja-core, phase 6: the Topology's status, and the pods replaced, read by hand**
*(clabernetes 0.10.1, k3s v1.37.1+k3s1, 2026-11-05)*

Read on SR Linux twins, the Topology's status and the twin's pods sampled every 0.25 to 0.4 s.
The pure tier's fake of the cluster, `core/tests/fake_kube.py`, is written from them.

- **A pass that observes a new generation says the Topology is not ready** *(2026-11-05:
  superseded the same day, at this bullet's end: its first write can keep the readiness of
  the generation before)*. At the first read after an apply that moved the generation, 0.4 to
  0.5 s after it, `status.observedGeneration` already equalled the generation and
  `status.topologyReady` read false, in three steps:
  - the first apply;
  - a link added under `live`, which replaced no pod; ready again 3.6 s after the apply;
  - one node's link mode changed, which replaced that node's pod; ready again 54.8 s after.

  The generation observed and the Topology still ready from before was never read.
  Superseded by a closer reading the same day: sampled every 0.1 s, the first write of a new
  generation kept the readiness of the one before for about 0.14 s, in four steps of six, a
  window these reads 0.25–0.4 s apart missed ("the clabernetes driver's calls", below).
  *(2026-11-05)*
- **A pod deleted with no change of spec**, on a settled twin of two nodes. 0.5 s after the
  delete, `topologyReady` read false and `readyNodeCount` 1; the old pod read deleting and
  still `Ready`, beside its replacement, `Pending`. The old pod read `Failed` 1.7 s after the
  delete and was gone at 2.2 s. The replacement was `Running` at 40.7 s and `Ready` at 42.3 s,
  when `topologyReady` read true again. What the status reads in the first half second after
  a delete was not sampled.
- **A link-mode change replaces the pods of the nodes whose mode changed, and no other.** On
  three nodes, all `live`, cabled n1–n2 and n2–n3:
  - n1 to `restart` replaced n1's pod alone;
  - n1 back to `live`, n1's alone;
  - n1 and n2 to `recreate`, those two, and n3's was kept.

  The reading above that switching to `live` replaced every pod ("Steps across hosts") had
  changed every node's mode at once. The kind reading that changing any node's mode replaces
  every pod (clabernetes 0.10.1, "Steps", 2026-10-30) was not read again.

**fylgja-core, phase 6: the clabernetes driver's calls** *(clabernetes 0.10.1, lightkube
1.0.1, k3s v1.37.1+k3s1, 2026-11-05)*

Read from the development host through the driver as the server makes it (`drivers.make`),
with the cEOS pull credential set and every image cached on every node.
`core/tests/cluster/test_clabernetes_driver_cluster.py` runs the twin `drv-k8s` (`three-node`);
`core/tests/cluster/test_clabernetes_changes_cluster.py` steps the twin `chg-k8s` from
`three-node` through the step fixtures and back, then steps `hot-k8s` from `mixed` to
`mixed-e2-port`. The modules passed alone, 7 tests in 4.1 min and 14 in 9.7 min, and again in
`make cluster`, 27 tests with `test_kube_cluster.py`'s in 14.8 min; a range below is the two
runs'. Two throwaway scripts read beside them: a container ended in its pod, and the
Topology's whole status every 0.1 s across six steps. A node's uid below is its pod's.

- **Timings.**
  - A create: `three-node` 56.2–66.6 s from the apply to its return (five), `mixed`
    74.8–76.0 s.
  - A repeat, and a step that renders the same Topology (`three-node-n1-disabled` and back):
    0.20–0.21 s, the generation unmoved.
  - `reconfigure`: 62.8–64.0 s, the three addresses kept.
  - Steps: a link removed or added, or a node removed, 4.2–4.3 s; a node added 65.4–65.5 s;
    a probe added 24.1–24.8 s, moved 53.9–55.5 s, removed 32.9–33.0 s (its hosts' pods took
    31 s to go); a kind change 63.9–75.7 s (four), and back 85.8 s; the hot-add recreate
    resumed, 71.7–72.4 s.
  - A destroy: `three-node` 14.1 s, the same with a cEOS node 46.3–48.3 s, `mixed`
    46.3–46.4 s, a namespace holding no pod 6.1 s; a second destroy 0.02 s.
  - With `apply`'s settled wait at two reads in a row (below), the next `make cluster` took
    15.9 min, each apply about one poll longer: a repeat 2.2–2.3 s, a re-cable or a node
    removed 6.3 s, `three-node` created in 57.7–67.5 s, `mixed` in 80.6 s, a kind change
    77.5 s, the hot-add resumed 75.3 s.
  - With a pod's deletion at the second of two reads that find the generation observed, and
    a LoadBalancer required for each node that declares ports, the next `make cluster` took
    15.7 min, 27 tests passing *(2026-11-05)*:
    - the killed apply stopped 4.3 s in, a poll later than before; the resumed one read the
      generation observed at 0.04 s, deleted `e1`'s and `e2`'s pods at 2.27 s, returned at
      77.9 s, and both nodes listed `Et10` 0.4–1.0 s after its return;
    - `reconfigure` 56.8 s; `three-node` created in 58.5 s and 67.5 s (the second at DEBUG),
      `mixed` 76.6 s, a re-cable or a node removed 6.3 s, a node added 57.3 s, a probe added
      25.7 s, moved 55.6 s, removed 35.0 s, a kind change 78.0 s, a repeat 2.3 s;
    - every apply returned 0.5–3.7 s after its Topology last turned ready in the 0.25 s
      samples, two reads or fewer, but the probe's removal, which the wait held until its
      hosts' pods were gone (31.9 s) and which returned 3.1 s after: no wait was read held by
      a node that declares ports and had no LoadBalancer. The Services themselves were not
      sampled;
    - the DEBUG create's 6,166 records (`httpcore2.http11` 5,590, `httpx2` 559,
      `httpcore2.connection` 6, `fylgja.clabernetes` 8, `fylgja.credentials` 3) carried no
      value of the credential.
- **A node's Service is the LoadBalancer of its name** in the twin's namespace, as lightkube
  read. After each apply every one read `Local`; one patched to `Cluster` read `Local` after
  one `inspect`. Port 22 at each node's address opened from the development host within
  0.01 s.
- **The pull secret.** Its `auths` holds one key, the registry's host and port: the
  allocation's prefix up to its first `/`. The Secret is `kubernetes.io/dockerconfigjson`,
  and every pod of a twin admitted with the credential names it in `imagePullSecrets`, an SR
  Linux or `alpine` pod's too. With it, each clabernetes `Node` of `hot-k8s` read
  `PlanApplied` `True`, where a missing Secret reads `False` (lightkube 1.0.1, below), and
  both cEOS pods read the image by digest, where the Topology names it by tag. *(2026-11-05:
  that the controller resolved the cEOS manifest through the registry with the Secret is
  inferred, not read. Which field carried the digest was not recorded, and every image was
  cached on every node: a container status's `imageID` would carry one with no request to
  the registry.)*
- **No log record carries the credential at DEBUG.** `drv-k8s`'s create, the root logger at
  DEBUG and the credential set, emitted 6,122 and 6,188 records: `httpcore2.http11`
  5,550–5,610, `httpx2` 555–561, `httpcore2.connection` 6, `fylgja.clabernetes` 8,
  `fylgja.credentials` 3 (variable names) and lightkube none. No record's message,
  arguments or exception held the password, the base64 of `username:password`, or the
  Secret's `.dockerconfigjson`; in these runs httpcore2 wrote a request as
  `<Request [b'PATCH']>`, never its body.
- **`changes` held to the uids**, read before each apply and after its return. Every answer
  held:
  - `three-node` to `three-node-unlinked`, and back: `n1` kept, `n2` and `n3` recabled; no
    uid moved.
  - To `two-node`: `n3` removed, its pod gone; `n1` and `n2` recabled, their uids kept. Back:
    `n3` added, a new pod.
  - To `three-node-n1-disabled`, and back: every node kept.
  - To `three-node-probed`: both hosts added; `n1` recabled; `n2`, `n3` kept. Each host's
    readiness command showed its address at the first try.
  - To `three-node-probed-moved`: both hosts recreated (`exec`, `links`), new uids, `n1-loop-a`
    showing `10.2.10.2/24` and not its old address; `n1`, `n2` recabled; `n3` kept. Back to
    `three-node`: the hosts removed, `n2` recabled, `n1` and `n3` kept.
  - **To `three-node-n3-eos`: `n3`, its kind and image changed, recreated, a new uid; `n1`
    and `n2` recabled, their uids kept.** A kind or image change replaces that node's pod
    alone.
  - `mixed` to `mixed-e2-port`: `e1` and `e2` recreated (`hot_add`, `links`), new uids; `s1`
    kept.
- **The hot-add recreate, killed and resumed.** An apply over a `Kube` that raised at the
  first pod deletion stopped 2.2 s in. The Topology then carried `fylgja.recreate` naming
  `e1` and `e2` at their uids, and both pods stood at them. The session's driver applied the
  same deployment: it read the annotation, deleted both pods 0.1 s into its apply, applied the
  Topology as rendered at once, and returned 71.7–72.4 s in. `e1`'s replacement was `Ready`
  at 61.6–61.7 s and `e2`'s at 71.4–71.6 s, the three addresses kept. Each listed `Et10`,
  `connected`, at the first `show interfaces status` after the return, 0.5–1.3 s after it.
  The controller's script, deleting a pod 0.3 s after its generation was observed, settled
  64 s later. The driver now deletes a pod it replaces, or every pod under `reconfigure`,
  only at the second of two reads `POLL_S` apart that find the generation observed, a poll
  after the first: the controller's first write of a generation can keep the readiness of the
  one before for about 0.14 s ("A new generation can be observed", below). When the
  controller writes what a replaced node's pod is made from was not read, and neither was a
  pod deleted inside that window; the script's deletion, 0.3 s after the observation, came
  back with the port. *(2026-11-05)*
- **`exec`**, beside the local driver's ("A probe host" and "Docker 29.8.1" under
  containerlab):
  - `sh -c "echo out; echo err >&2; exit 7"` answered `Exec(7, "out\n", "err\n")` in 0.14 s;
  - a binary the node lacks is the API's `500 InternalError`, a `KubeFailed`, in 0.14 s,
    where `docker exec` answers 127, which the local driver raises as `DriverFailed`;
  - a node the twin lacks is `DriverFailed` with nothing run, in 0.04 s (locally 0.07 s);
  - `sleep 30` within 3 s raised `ReadTimeout` at 3.07 s, a `KubeFailed`, the command left
    running.
- **An SR Linux node's container ended in its pod is restarted there: the pod's uid stays,
  its restart count grows by one, the node boots again and its push is lost.** Read on an SR
  Linux node alone. On a settled `three-node`, `n1`'s configuration was pushed over JSON-RPC
  at its address (2.8 s), and its `ethernet-1/1` description read back by `sr_cli`. Its
  container's first process is `/tini -- fixuid -q /entrypoint.sh sudo -E bash -c touch
  /.dockerenv && /opt/srlinux/bin/sr_linux`, running as root; `exec` of `sh -c "kill 1"` ends
  it (SIGTERM, which `tini` passes to its child). Read through the driver's `Kube`, from the
  kill:
  - 0.9 s: the pod not `Ready`, its phase `Running`; the container `terminated`, reason
    `Error`, exit code 143 (the script, through lightkube's model);
  - 23.7–26.7 s: restart count 1, the container running, the pod still not `Ready`;
  - 29.3–31.0 s: the pod `Ready` at the same uid, restart count 1;
  - the phase read `Running` throughout, so `inspect` answered `n1` running while its pod was
    not `Ready`, and its incarnation moved from `<uid>/0` to `<uid>/1`, the other two nodes'
    not;
  - the first process had run 29–30 s, against 62 s before; `sr_cli` answered 1.5–1.7 s
    after `Ready`, and the description was gone.

  The Topology read `topologyReady` false and `readyNodeCount` 2 of 3 from 0.9–1.2 s until the
  pod was `Ready`. `inspect` reads the container's state for `running` since: in the next run
  it answered `n1` not running at each read while the container was down and the count
  unmoved, and running from the count's move, the node booting and its pod not yet `Ready`;
  the pod was `Ready` 36.7 s after the kill.
- **A pod deleted through the API.** 0.06 s after the delete `inspect` answered `n1` at
  another uid, not running, its address kept; the new pod was `Running` at 47.8–51.1 s.
  `topologyReady` read false at 0.32 s, the old pod deleting and still `Ready` beside its
  replacement, `Pending`; the old pod read not `Ready` at 1.46 s and was gone at 1.75 s.
  Under `reconfigure` all three old pods read deleting within 0.45 s and were gone at 2.8 s;
  the new ones were `Ready` 51.6–62.5 s after the apply.
- **A new generation can be observed before the readiness of it is written.** Sampled every
  0.1 s across six steps (a kind change each way, twice, and a link removed and added): the
  generation moved 0.20–0.21 s after the apply began, and `observedGeneration` followed at
  0.33–0.37 s. In four of the six, that first write kept the status of the generation before
  for about 0.14 s: `topologyReady` true, `topologyState` `running`, `readyNodeCount` the old
  count, and the `TopologyReady` condition `True` at its old transition time (a condition
  carries no `observedGeneration`). At 0.47 s `topologyReady` read false and `topologyState`
  `degraded`. Sampled every 0.25 s in the step module, 5 of its 18 steps over the two runs
  read the same at their first read (0.34–0.39 s), false at the next (0.63–0.67 s); one read
  `readyNodeCount` 4 of a `nodeCount` already 3. Through that window every pod is its old
  one, `Ready`: a replaced node's old pod began deleting 1.0–2.8 s after its generation read
  observed. So `observedGeneration` equal to the generation does not say the readiness read
  beside it is that generation's. `apply`, which then believed one read, returned on no old
  pod in these runs: the generation was observed 0.12 s or more after it moved, and the wait
  read at once after the Topology's apply and next 2 s later. **`apply`'s settled wait rests
  on the window's width**: it believes the twin ready only when two reads in a row, `POLL_S`
  (2 s) apart, fourteen times the window, each find the generation observed, `topologyReady`
  true and every node's current pod `Ready`, so no two of its reads fall in one window, while
  the window stays narrower than `POLL_S`: it was read only on a lightly loaded cluster. In the
  next `make cluster`, 3 of its 9 steps read the window at their first read, and no apply
  returned on an old pod.
- **A kept pod's readiness can blink after a step.** Three times a node whose pod the step
  kept read not `Ready` for 1–2 s, 1.8–21 s after the Topology first read ready again, its
  uid and restart count unchanged, the Topology not ready meanwhile: twice after the apply had
  returned.
- **`admit`, `inspect` and `destroy` leave a namespace that is not the twin's.** A namespace
  of the twin's name made with no label refused the twin, `admission.namespace.taken`;
  `inspect` answered `absent`; `destroy` left it, logging a warning. The namespace alone,
  applied from `namespace.yaml`, inspected as `residue`, and `destroy` removed it.

**fylgja-core, phase 6: a container restarted in its pod** *(clabernetes 0.10.1, SR Linux 24.7.1,
lightkube 1.0.1, k3s v1.37.1+k3s1, 2026-11-06)*

Read from the development host on four throwaway twins of `steps/two-node`, each made through the
driver as the server makes it (`drivers.make`) and destroyed after, and once through the loop
(the restore module, `core/tests/cluster/test_restore_cluster.py`). Each time `n1`'s container was
ended in its pod by `exec` of `sh -c "kill 1"`, as in the block above; the kubelet restarted it at
the same uid, restart count 1, the pod `Ready` 34.3 s, 34.4 s, 27.5 s and 25.4 s after the kill in
the four throwaway readings, and 27.6 s through the loop.

- **The node's address answers nothing again.** From the development host, JSON-RPC at the
  node's LoadBalancer address answered `ConnectTimeout` or `ConnectError` at every try for 420 s
  after the kill in one reading and 240 s in another, and in two more until the pod was deleted,
  48.9 s and 58.7 s after it. TCP to SSH (22) and gNMI (57400) timed out; to JSON-RPC (443) it
  failed at once. Before each kill all three answered, JSON-RPC within 3.0–3.9 s. The Service's
  EndpointSlice still listed the pod, `ready` and `serving`, not `terminating`, throughout. Through
  the loop, the restore taken 34.6 s inside `n1`'s boot window waited the package's 60 s for
  readiness and ended `failed` for `readiness.timeout`, `Ready` False, not repeated.
- **Inside the node all of it runs.** After the restart, by `exec`: the JSON-RPC server's
  configuration (enabled on the `mgmt` network instance, HTTPS on `clab-profile`) and its state,
  `oper-state up`; `mgmt0` `oper-state up`; JSON-RPC answering on 443 inside the node's
  `srbase-mgmt` namespace (HTTP 405 to a `GET` of `/jsonrpc` with no login), with gNMI on 57400
  beside it; `/etc/opt/srlinux/config.json` on an `ext4` mount, its size and time unchanged, and
  `clab-profile`'s certificate and key. The data link stayed up: `ethernet-1/1` `oper-state up`
  on both nodes and each the other's LLDP neighbour, at 60 s after `Ready` and at 240 s after the
  kill. The pod's interfaces kept their names and MACs (`c9s0`, the pair `c9sr0`/`mgmt0`, `c9sm0`,
  the pair `c9ss…`/`e1-1`, `gway-…`), and `c9s0`, the pod's own, its address.
- **What changed is the management subinterface's address.** `mgmt0.0`, in `srbase-mgmt`, is a
  DHCP client in the node's running configuration (`ipv4 { admin-state enable dhcp-client { } }`),
  and before the kill held one IPv4 address, `/24`, `origin dhcp`, which is not the pod's address.
  After the restart it held none, only a link-local IPv6 address, and its state listed no IPv4
  address. Nothing in the pod's network namespace or in `srbase-mgmt` listened on UDP, before the
  kill or after it. Of the pod's init containers, `planner` had run once and ended and `clabwire`
  (restart policy `Always`) ran, its restart count 0, before and after.
  - **Not read:** which process served the first lease (that `planner`, which runs once a pod,
    did is inferred from the above, not read); how traffic to the pod's address reaches
    `mgmt0.0`'s (the image holds no `iptables-save` or `nft`); and whether the lease returns past
    420 s.
- **A pod deleted then is a node reachable again.** `n1`'s pod deleted through `kube` after the
  restart: the replacement, another uid, restart count 0, answered JSON-RPC at the same
  LoadBalancer address 56.1 s and 68.6 s after the delete, with SSH, gNMI and JSON-RPC all open
  and the EndpointSlice listing it. Its `mgmt0.0` held its IPv4 address again, `origin dhcp`, the
  same address as before the kill.
- **What the watch delivers of the container's end, and of a pod starting** *(2026-11-06)*. Read
  on a fifth throwaway twin, its pods watched through lightkube from before its apply, each change
  with its one container's `state` (which of `running`, `terminated` and `waiting` is set, with the
  reason) and its `lastState`:
  - **A pod starting** (the apply's two, and a deleted pod's replacement): `ADDED` `Pending` with no
    container status, then the container `waiting`, reason `PodInitializing`, with no last state,
    through the init containers' run (`planner` `running`, then `terminated`, `Completed`;
    `clabwire` `running`), then `running` with no last state 46.98–50.31 s in, `started` after,
    and `Ready`. Restart count 0 throughout; never `terminated`, and never a last state.
  - **A container ended in its pod** (`kill 1`): one `MODIFIED` 0.54 s after the kill, the
    container `terminated` (reason `Error`, exit code 143), restart count 0, no last state, the
    pod `Running`, not `Ready`, not deleting. Nothing more until 25.14 s, when it read `running`
    at restart count 1, its last state `terminated` (`Error`, 143), then `started` and `Ready`.
  - **A pod deleted**: deleting first, its container still `running` (0.02 s), then not `Ready`,
    then phase `Failed`, its container `terminated`, its last state `terminated` and `clabwire`
    `terminated` (`Error`, 2), all while deleting, then `DELETED` at 1.13 s.

  So a container that has ended in its pod is delivered, for about 25 s before it runs again, in
  a state a starting pod never shows (`terminated` at the count it had), on a pod not being
  deleted; a pod deleted shows it only once it is deleting. Not read: a container that fails
  before it ever runs, a cEOS node's or a probe host's container ended in its pod, and the
  `waiting` (`CrashLoopBackOff`) state, which a container that ends again within the kubelet's
  backoff would show with its last state `terminated`.

**fylgja-core, phase 6: a node's pod deleted behind the core** *(clabernetes 0.10.1, SR Linux
24.7.1, cEOS 4.32.0.2F, alpine 3.24.2, lightkube 1.0.1, k3s v1.37.1+k3s1, 2026-11-06)*

`core/tests/cluster/test_restore_cluster.py` runs the loop in-process over a store of its own,
on the cluster tier's event loop, its resync at 3600 s and its step wait 180 s, over a
clabernetes driver made as the server's is, on the twin `rst-cluster`: `steps/two-node`, then
stepped through the loop to `three-node-probed` and to `steps/three-node-n3-eos`. Every image
was cached on every node, and each test's act was the only change on the cluster. The module
passed alone, 8 tests in 827.0 s (13.8 min), and in `make cluster`, 35 tests in 1719.3 s
(28.7 min). A range below is those two runs', and for the first test also the earlier run that
read the restore of a container restarted in its pod fail (the block above). Once the driver
renewed a pod at its container's end, the module passed alone again, three times, 8 tests in
783.2 s, 804.9 s and 792.4 s; the in-place path's range is those runs', and the rest, which that
change does not touch, stands as read before. Times are from the act's return.

- **The create through the loop** ended `ok` in 71.4–80.4 s. Its pods' changes named the twin 6
  times while the create held it, and the passes they caused after it wrote nothing and made no
  run.
- **A pod deleted (`n2`, SR Linux).** The pod watch delivered 19 changes:
  - the old pod deleting and still `Ready` at +0.02–0.03 s, its replacement `ADDED`, `Pending`,
    at +0.06–0.07 s;
  - the old pod `Failed` at +0.84–0.89 s and `DELETED` at +1.43–1.81 s, carrying `fylgja.twin`;
  - eleven `MODIFIED` of the replacement while `Pending`, each changing nothing the driver keeps;
  - the replacement running at +43.33–47.47 s, two more unchanged, then `Ready` at
    +51.00–51.20 s.

  The driver's `events` named the twin 6 times, where the pure tier's fake gives 4: it marks
  the old pod `Failed` before it goes, and the replacement runs before it is `Ready`. The first
  pass found `n2` not running at +0.12–0.14 s; the passes every 5.05 s inside SR Linux's 60 s
  window wrote nothing. The pass at the replacement's running took the restore at
  +43.37–47.52 s, 12.6–16.7 s inside the window, so `twin.node.missing` never showed. `ready
  done` came at +55.1–57.2 s, `push done` at +58.1–60.3 s, and verify held at its first try
  (0.3 s; 6 held, 2 skipped). The run ended `ok` at +58.4–60.6 s, `Ready` True at
  +59.4–61.4 s. One pass after it, the replacement's `Ready` folded, wrote nothing. The record
  held `n2` at the new pod's uid, `/0`, at the address it had, and `n1` as it was; both Services
  read `Local` after an `inspect`. **The link came back**: `ethernet-1/1` up on both nodes, each
  the other's LLDP neighbour.
- **A container ended in its pod (`n1`), its pod replaced by the driver at its restart count's
  move** *(2026-11-06: the driver as first built; superseded the same day, the bullet after this
  one)* (the block above). The container read down at +0.61–1.35 s, and running again at restart
  count 1 at
  +25.85–26.81 s. The driver deleted the pod 0.02–0.03 s later, with one INFO line naming the
  twin, the node, the pod, its uid and its count. The old pod was `DELETED` 1.6–1.9 s after; its
  replacement was `ADDED` at once, running 38.5–39.9 s after the deletion and `Ready` 2.1–3.4 s
  after that. The watch delivered 21 changes, and `events` named the twin 8 times.
  - The first pass found `n1` not running at +0.70–1.36 s, and so did the pass the count's name
    caused, after the deletion.
  - **The window passed** at +60.74–61.48 s: a WARNING named `n1`, and `Ready` read False for
    `twin.node.missing` for 4.0–5.0 s. The node's 60 s ran from its container's end, across the
    restart in place and the replacement's boot: the replacement ran 64.4–64.6 s after that
    first pass.
  - The replacement's running took the restore at +65.39–65.76 s (`Ready` False for
    `twin.restoring`). `ready done` came 6.5–9.5 s later and `push done` 2.2–3.0 s after that;
    verify held at its first try. The run ended `ok` at +74.69–78.14 s, `Ready` True at
    +75.63–78.68 s.
  - One restore in all, none `failed`. `ethernet-1/1` was up on both nodes, each the other's
    LLDP neighbour.
- **A container ended in its pod (`n1`), its pod replaced by the driver at the container's
  end.** The watch delivered the container `terminated` at +0.71–1.32 s, and the driver deleted
  the pod 0.04–0.06 s later, with one INFO line; the replacement was `ADDED` at once, ran
  41.1–47.3 s after the deletion and was `Ready` 3.8–10.4 s after that. The old pod, already
  deleting, was restarted by the kubelet at +24.8–26.7 s (restart count 1, running), then read
  `Failed` and was `DELETED` at +25.8–28.0 s; being deleting, it was passed over. The first pass
  found `n1` not running at +0.88–1.46 s, and the replacement's running took the restore at
  +42.5–48.1 s, 12.7–18.9 s inside the 60 s window: **`twin.node.missing` never showed**. `ready
  done` came at +57.65–57.75 s and `push done` at +60.3–60.8 s, verify held at its first try, and
  the run ended `ok` at +60.5–61.1 s, `Ready` True with its end. One restore in all. The watch
  delivered 20–21 changes, and `events` named the twin 8 times. `ethernet-1/1` was up on both
  nodes, each the other's LLDP neighbour.
- **Left alone for 180 s**, the settled twin's pods changed not once, in either run: no change
  delivered, no name, no pass.
- **Steps through the loop.**
  - To `three-node-probed` (`n3` and two hosts added, `n1` and `n2` re-cabled): `ok` in
    67.6–67.7 s, verify held after 2.2 s. Its pods' 43 changes named the twin 11 times while the
    step held it; at most one pass ran after its end, and it wrote nothing.
  - To `steps/three-node-n3-eos` under `allow_restart` (`n3` recreated as a cEOS node, the hosts
    removed): `ok` in 81.9–83.9 s, 34–35 changes and 16 names; no pass ran after it.
  - Neither was followed by a restore, and in the 30 s after either no kept pod's `Ready`
    blinked: the blink of the block above was not seen.
- **A probe host's pod deleted (`n1-loop-a`, ping).** Its replacement ran at +8.38–8.84 s, and
  the restore was taken at +8.43–8.91 s, 21.3–21.7 s inside the ping package's 30 s window. It
  readied both hosts and pushed nothing. Verify held after 31.6–32.6 s (19 held, 5 skipped), and
  the run ended `ok` at +40.9–41.2 s. The old pod stayed deleting and running until it read
  `Failed` at +30.4–30.5 s, and was `DELETED` at +31.2–31.4 s. The watch delivered 19–20 changes,
  and `events` named the twin 6 times.
- **A cEOS pod deleted (`n3`).** Its replacement ran at +56.95–62.06 s, and the restore was
  taken at +57.01–62.11 s, 28.0–33.2 s inside cEOS's 90 s window. `ready done` (eAPI) came at
  +69.3–78.3 s and `push done` at +72.3–80.8 s; verify held at its first try (0.2–0.3 s; 15 held,
  3 skipped). The run ended `ok` at +72.6–81.1 s. The old pod read `Failed` at +30.6 s and was
  `DELETED` at +31.1–31.2 s; 21 changes, 6 names. `n3` listed `Et1` and `Et2` connected and `n2`
  its LLDP neighbour on `Et1`.
- **The teardown's destroy** took 40.4–46.4 s with the cEOS node.
- **Not read:**
  - a twin whose every pod went while the watch was down: the loop's start names every twin, so
    on the cluster only a gap in a running watch shows it, and none could be made without
    deleting a twin's Deployments;
  - how often a long quiet watch's own reconnect lands on a compacted version: the server's
    watch timeout was not waited out (what such a version is answered with is in the lightkube
    section, below);
  - what a closed or cancelled watch does on the API server's side.

**fylgja-core, phase 6: the core as a pod** *(k3s v1.37.1+k3s1, MetalLB 0.16.0, lightkube 1.0.1,
Versity S3 Gateway v1.10.0, Python 3.14.9 in the image and 3.14.4 on the workstation, 2026-11-07)*

The core deployed from the base under `deploy/` and a site's overlay under `local/deploy/`, by
`kubectl apply -k local/deploy`, its image pushed to `<registry>` by CONTRIBUTING.md's recipe;
three-node SR Linux twins created through it from the development host, the workstation, at
`https://<the Service's address>`. Two faults the readings showed were fixed and the image rebuilt
and rolled each time (`0be0fdbacebd`, then `7b807d9d7621`, then `b9721894e252`); a reading made
before a fix is marked so. **The core stays deployed, with no twin, for the conformance suite: the
image `fylgja-core:b9721894e252`**, one replica. The tree after that commit changes `core/src` only
by narrowing the server's catch of a refused raise to `PermissionError` and by a refactor of the
client's page read, neither rolled.

- **The Service's address** is asked of MetalLB by the annotation `metallb.io/loadBalancerIPs`.
  Read on two scratch Services, each asking for a free address of the pool that the allocator would
  not have given first: each got the address asked for, in 0.2 and 0.4 s; the older
  `metallb.universe.tf/loadBalancerIPs` was honoured too, with a second event, `Warning
  deprecatedAnnotation`. No MetalLB CRD names either key.
- **The CA, as Python's client verifies it.** `ssl.create_default_context(cafile=…)` (Python
  3.14.4, OpenSSL 3.5.5) sets `verify_flags` 557088: `VERIFY_X509_STRICT`,
  `VERIFY_X509_PARTIAL_CHAIN` and `VERIFY_X509_TRUSTED_FIRST`. The site's CA certificate, made by
  `openssl req -x509` with the default configuration (`basicConstraints` critical `CA:TRUE`, SKI
  and AKI, no key usage), was refused: verify code 92, `CA cert does not include key usage
  extension`, by Python's context in a loopback handshake and by `openssl verify -x509_strict`. The
  same CA's certificate issued again over its own key and subject with
  `keyUsage=critical,keyCertSign,cRLSign` was accepted by both, and so was every certificate the
  CA had signed: the core's (an EC P-256 key; `CA:FALSE`, `digitalSignature`, `serverAuth`, the
  address as an IP SAN, SKI and AKI) and the registry's. The client was given that certificate as
  `FYLGJA_API_CA`; the site's own CA file was left as it was, so a strict client given it is still
  refused.
- **Applied.** From the apply to the first `serving API 1 on 0.0.0.0:7650 over the store
  s3://fylgja, driver clabernetes, 4 workers`: **23.7 s**. The core's pod started before its store:
  its first two runs took the Lease (created, holder the pod's name, transitions 0, then taken again
  at once under the same name, `acquireTime` rewritten) and exited 1 at the proof's first put,
  `cannot start: the object store cannot be opened: … the endpoint could not be reached
  (ConnectError)`, the gateway's pod still binding its claim; after the kubelet's backoff of 10 s the
  third served, 0.16 s after it held the Lease, Ready 3.4 s later. The gateway's log holds the
  proof: `PUT` 200, 412, 200, 412, `DELETE` 412, 204 on one key. Every line of the core's log was
  one JSON object, no off-loopback warning among them. A rollout to a new image (`Recreate`) took
  16.7 and 17.4 s from the apply to `successfully rolled out`, the old pod gone before the new was
  made. `kubectl apply -k` printed `configured` for the StatefulSet and three Secrets whose content
  had not changed (the StatefulSet's generation stayed 1) and deletes nothing it does not apply: the
  pull secret `fylgja-registry` made by hand for Task 7's reading was not deleted by it, and stayed,
  unused, beside the overlay's `fylgja-registry-<hash>` until the maintainer deleted it on
  2026-11-07.
- **From the workstation, over TLS** (`core/.venv/bin/fylgja-core`, the address, the CA issued
  again and a token of the overlay's token file in the shell's environment): without
  `FYLGJA_API_CA`, exit 2 in 0.74 s, `… failed: the server's certificate is not trusted: unable to
  get local issuer certificate` and `FYLGJA_API_CA names the CA file an https:// address is
  verified against`. With it, `twin create pod-e2e --blueprint testdata/blueprint/three-node.json`
  exit 0 in 83.3 s; `twin show pod-e2e --json` exit 0 in 0.86 s, Ready True, three nodes each at a
  pool address, its node's LoadBalancer Service's; `twin destroy pod-e2e` exit 0 in 15.4 s, the
  namespace already gone (the destroy run ends with it). Every secret value the core was given,
  one a line, matched none of the pod's log lines (`grep -c -F -f`: 0).
- **A second pod does not reconcile.** Scaled to two replicas, the second was Running and never
  Ready (its readiness probe `connect: connection refused`, 25 times in two minutes: nothing
  bound), its log one line, `waiting for the Lease fylgja-core, held by <the first>`; the Lease's
  holder did not change; a `twin create` meanwhile reached Ready in 91.7 s, each of its run's
  log lines the first pod's.
- **The holder deleted** (`kubectl delete pod`): its Lease released 0.43 s after the delete,
  `stopped by SIGTERM` its last line, exit 143. The waiting pod took the Lease 1.50 s after the
  release (its next read) and was Ready 3.9 s after the delete, the twin read through the same
  address. *Before the fix* (`0be0fdbacebd`), the same delete released the Lease and then exited 1
  with a traceback: a process in the pod may not signal itself ("The core's image", below).
- **A forced delete is no kill.** `kubectl delete pod --grace-period=0 --force` removed the pod
  object at once, and the kubelet still sent SIGTERM: the holder stopped as above, its Lease
  released 0.44 s after the delete, and the waiting pod held it 3.5 s after the delete.
- **The Lease's 15 s, read by cutting the holder off from the API**: the holder labelled and a
  NetworkPolicy selecting that label alone with `policyTypes: [Egress]` and no rule. Its renewals
  failed (`ConnectError`), the log counting down (`it is lost in 10.0s`, `… in 5.0s`), and **15.00 s
  after its last renewal was sent it stopped at once** (`the server stops at once: no renewal
  succeeded within 15 s`, rule `lease.lost`), nothing released, exit 1: both times by the holder's
  own clock, its last `renewTime` and its log line. **The waiting pod held the Lease 15.46 s after
  that renewal**: its `acquireTime`, by its own clock, against the holder's `renewTime`, two pods'
  clocks; by the development host's clock alone, its watch received the last renewal and the
  takeover 15.45 s apart. The cut pod, restarted in place, logged `cannot be read or
  written (ConnectError)` until the policy went, then `the Lease fylgja-core answers again` and
  waited. Scaled back to one replica, the Deployment kept the holder and removed the waiting pod
  (exit 143, `stopped by SIGTERM while waiting for the Lease fylgja-core`). Each renewal there was
  refused at once, as the countdown's whole seconds show. A renewal left unanswered to its 5 s
  bound was not read on the cluster: that the next is then sent at the cut, so that one such
  renewal costs nothing, is read on the fake clock alone (`core/tests/test_lease.py`).
- **A pod deleted mid-create**, when the run's last event was `apply started` (0.13 and 0.25 s
  after it, two runs): the deletion landed in the apply, after its four objects were applied,
  while it waited for the Topology; the pod released the Lease and exited 143. The Deployment's
  next pod held the Lease 4.5 and 4.6 s after the release, logged `create run <id> resumed after
  planned`, wrote a second `apply started` and applied the four objects again (the driver declares
  `reapply`, D-068): no reconfigure. The twin was Ready 91.9 and 92.1 s after the delete, under the
  same run, its 21 events numbered 1 to 21 without a gap. A waiting `twin create` said once on
  stderr `GET https://<the Service's address>/v1/twins/<name> ended before its end;
  reconnecting`, printed each later phase once and exited 0. A `run watch` begun as the server
  went met the refusal at its version read, made once before any stream, and exited 2 at once.
- **The LoadBalancer's address while no pod is ready** drops what is sent to it (the bullet above
  on MetalLB's address). The core's client watching a twin across the core scaled to no replica
  gave up 185.4 s after its stream ended, one reconnect's open waiting out its whole 30 s connect
  timeout; with each reconnect given 5 s to connect, the same open timed out at 5.01 s and the
  watch gave up 160.3 s after its stream ended. Across a 5 s absence the watch reconnected and went
  on.
- **The gateway stopped** (`kubectl scale statefulset/versity --replicas=0` 10 s into a create's
  apply, back to one 63 s later; Ready 2.9 s after that, its claim kept). The core's first store
  call hung its whole 10 s connect timeout (`ConnectTimeout`), and that call held the event loop:
  **one renewal gap of 10.11 s**, the Lease kept. Each call after was refused at once, the pass
  backing off 1 to 32 s, one WARNING each; a read route answered `500 server.error` (`twin list`
  exit 2). The waiting `twin create`'s twin watch reads nothing from the store while idle: it
  printed nothing, ended nothing, and exited 0 once the create had finished. The pass resumed on its
  backoff's schedule, 8.9 s after the gateway was Ready; the twin Ready 42.7 s after the scale back,
  its events without a gap. The core never restarted.
- **The gateway made slow.** `kubectl exec versity-0 -- kill -STOP 1` answered `can't kill pid 1:
  Permission denied`, the process still running. Stopped from its node's shell (`sudo kill -STOP`
  of the PID `k3s crictl inspect` reports for its container) for 22.3 and 22.6 s:
  - under a destroy, after its namespace was gone: **one store call hung 11.3 s**, to its 10 s
    `ReadTimeout`, the renewal gap 13.48 s, the Lease kept;
  - under a create's apply, where the loop reads its run every 0.5 s for a cancel while the call on
    the runtime runs: **two reads in a row held the event loop, and 21.08 s after its last renewal
    was sent the core stopped at once** (its `renewTime` and its log line, its own clock),
    `lease.lost`, exit 1; restarted in place, it took the Lease again at once under its own name,
    the gateway continued by then, served, and resumed the create, Ready 80.9 s after the gateway
    continued. The waiting `twin create` said once `… failed: peer closed connection without
    sending complete message body (incomplete chunked read); reconnecting` and exited 0.
  - **So the holder outlived its deadline**: it stopped 6.08 s past the 15 s D-071 item 3 promises,
    while a waiting core takes the Lease from about 15.5 s (the cut from the API, above). No core
    waited here; had one, two would have been up together for about 5.6 s. This holder was blocked
    in a read throughout and wrote nothing late, but nothing checks the deadline before a write:
    once a blocked call returns, the loop may write before the cut, the store's compare-and-set
    limiting what such a write can overwrite (D-071's status note).
- **A pass on a twin of twenty runs.** A step to a twin's own bundle with the same spec makes no
  run (the route answers the spec unchanged), so the steps alternated `--allow-restart`; each ended
  `unchanged … at compiled`. The store keeps a destroyed twin's runs, so a name used again counts
  them. From 4 runs to 20, the step's spec write to its first event went from 0.146 to 0.389 s, to
  its run's end from 0.235 to 0.484 s; the API's `GET /v1/runs?twin=` (the store's
  `list_runs(twin)`) from 45 to 154 ms (21 runs): **about 7 ms a run, and about 15 ms a run a
  step's pass**, which lists the twin's runs twice. A settled pass lists none and logs no line: not
  timed.
- **The gateway shut to twins.** Under its NetworkPolicy the gateway stayed Ready, the kubelet's
  probe answering (one failure, as it restarted); the core's proof passed at each start and its
  9395 requests were answered 200, 204, 404 or 412; from a pod 37 s old in a namespace with no
  label, `versity.fylgja:7070` answered `Connection refused` at once, three times, while the same pod
  resolved its name and reached `kubernetes.default:443` and `kube-dns.kube-system:53`.

**fylgja-core, phase 6: the conformance suite's cluster harness** *(k3s v1.37.1+k3s1, clabernetes
0.10.1, lightkube 1.0.1, the core's image `fylgja-core:c6be28acb35b`, 2026-11-07)*

The core deployed as the block above leaves it, rolled once by the site's overlay with
`FYLGJA_RESYNC_S` 3600 and a token for the principal `conformance`: 11.9 s from the apply to
`successfully rolled out`, the new pod `holding the Lease` at its first line, the old one having
released it. Read from the development host, with `kubectl` and with
`core/tests/conformance/harness.py`'s `ClusterHarness`, the cluster holding no twin but where one is
named; nothing else ran on the cluster or the host.

- **An egress-deny NetworkPolicy on k3s v1.37.1 leaves an established connection alone, so the cut
  did not cut the Lease of an idle core.** The holder labelled and the NetworkPolicy of the block
  above applied (`policyTypes: [Egress]`, no rule): a new connection was refused within 4 s (the
  store's read behind `twin list` answered `500 server.error`, the core logging `GET /v1/twins
  failed`), and the holder's renewals, over the connection its Lease's client already held, did not
  fail once in 153 s under the cut, the Lease's `renewTime` moving every 5 s. Which rule passes the
  open connection was not read: its effect alone.
  - **Why the reading above held, and this one does not.** lightkube 1.0.1 gives its httpx client no
    limits, so the client keeps an idle connection for httpx's default `keepalive_expiry` of 5.0 s
    (read in the library's source). At `b9721894e252` each renewal was sent 5 s after the one before
    was answered: the renewals were 5.02 s apart (plan 6's reading, the Lease watched), so the
    connection had been idle past its 5 s and closed before each, and each renewal opened a new one,
    which the cut refused (not re-read on that image: an explanation from that spacing, plan 6's
    `ConnectError` and the library's default, an idle of about 5.00 s against an expiry of 5.0 s).
    Since `b39be82`, in the merged tree (`c6be28acb35b`), each is sent 5 s after the one before was
    sent: read now at 5.000 to 5.001 s apart, the connection is reused before it expires, and the
    cut does not reach it while it is. Each reading holds where it was made: on an idle core, as
    here, the renewals rode one connection through 153 s of the cut; under a twin's create they did
    not always, the holder's renewals stopping under the cut in two kills of one run and four of
    nine of another (the conformance suite's block below, its last bullet).
  - **A release that meets a Conflict gives up.** `Lease.release` writes the Lease held by no one as
    a replace at the version it holds; a 409 is `Conflict`, which `release`, catching any failure,
    logs as one WARNING (`the Lease <name> was not released (Conflict): it is taken 15s after its
    last renewal`) and answers False. It reads nothing back and tries nothing again; the server then
    stops as it would have, `stopped by SIGTERM`, and the Lease stays held under the name of the pod
    that went until a waiter has seen it unchanged for its duration.
- **Nor does the cut keep the release from the API.** The holder cut and deleted with no grace
  (`kubectl delete pod --grace-period=0 --force`), 0.24 s after the cut and again 21.3 s after it:
  each time its log ended `Shutting down`, then `released the Lease fylgja-core` 0.12 s after that
  line, and `stopped by SIGTERM`; the next pod held the Lease at its first read, 3.2 to 3.3 s after
  the deletion, and was Ready 6.4 to 6.5 s after it. A `kubectl logs -f` begun before a deletion
  with no grace delivered the pod's lines to its container's end. A twin watch held open to the core
  across the deletion changed nothing: the core logged `Waiting for connections to close`, closed it
  0.87 s after the deletion, and released the Lease 0.32 s after `Shutting down`.
- **What leaves the Lease unreleased: a write of the Lease between two renewals.** An annotation
  written on the Lease 0.38 s after a renewal was seen, then the holder deleted with no grace: its
  release was refused, `the Lease fylgja-core was not released (Conflict): it is taken 15s after its
  last renewal`, then `stopped by SIGTERM`. The Deployment's next pod logged `waiting for the Lease
  fylgja-core, held by <the pod that went>` 3.4 s after the deletion, held it 15.03 s after that,
  18.8 s after the last renewal (two pods' clocks), and was Ready 21.1 s after the deletion. Read
  again through the harness's `kill` (the cut 1.17 s after a renewal, then the write and the
  deletion): the next pod waited from +3.23 s, held the Lease at +18.25 s, 19.66 s after the last
  renewal, was Ready at 21.23 s and answered over the LoadBalancer at 22.30 s. The development
  host's clock and the holder's agree: four renewals were seen 9 to 52 ms after their `renewTime`, a
  read's round trip 8 to 9 ms.
- **A node's Deployment scaled to no replica is scaled back at once.** In a twin from `three-node`
  (`rd-scale`, created through the core in 92.0 s), each node's Deployment is owned, as its
  controller, by clabernetes' `Node` of the node's name. `n3`'s, scaled to 0 (its generation 2),
  read one replica again 1.3 s later (generation 3), its pod deleted and another `Pending`; that pod
  ran at +46.2 s, the core made a restore run (`core`) at +45.9 s, Ready False for `twin.restoring`,
  and Ready True at +59.7 s. So a node stopped behind the core is not expressible on the cluster:
  the harness's `stop_node` raises, and the scenario of a stopped node skips there with that reason.
  The destroy took 15.4 s.

**fylgja-core, phase 6: the conformance suite's reach** *(k3s v1.37.1+k3s1, clabernetes 0.10.1,
BusyBox 1.37.0 in `alpine:3.24.2`, lightkube 1.0.1, the core's image `fylgja-core:c6be28acb35b`,
2026-11-07)*

Read from the development host on a twin from `three-node-probed` (`rd-iso`, created through the
deployed core in 99.7 s), with `LightKube.exec` as the driver's `exec` calls it, naming no
container, and from a pod made in a third namespace; nothing else ran on the cluster or the host.

- **The probe host's exec runs in the host's own container.** `n1-loop-a`'s pod has one container,
  `node-<uuid>-primary-<hash>`, running `alpine` by digest, beside the init containers `planner` and
  `clabwire` (`restartPolicy: Always`) of the clabernetes manager's image; no launcher stands
  between. An exec naming no container answered `/etc/alpine-release` `3.24.2`, `BusyBox v1.37.0`,
  uid 0 and a first process `/bin/sh`, each in 0.08 to 0.12 s.
- **BusyBox's `nc -z -w 3 <address> <port>`, by exec, answers by its status alone**, printing
  nothing on either stream (its help lists `-z` "Zero-I/O mode" and `-w SEC` "Timeout for connects
  and final net reads"):
  - **0 where the connection is accepted**, in 0.10 to 0.12 s with the exec's round trip: from
    `n1-loop-a`, 91 s old, to its own twin's `n1` on 57400 at its pod's address, its Service's cluster
    address and its LoadBalancer address, and on 22 at its pod's address;
  - **1 where it is refused**, in 0.10 to 0.15 s: from `n1-loop-a` to `n1`'s pod address on port 1,
    which nothing serves, and from a pod of a third namespace to `n1` on 22 and 57400 at each of its
    three addresses, under the twin's NetworkPolicy;
  - **1 where nothing answers**, in 3.12 s: to an address of TEST-NET-1 that nothing routes, from
    either pod.
- **A pod of a third namespace is refused as soon as it runs.** That pod (`alpine:3.24.2` running
  `sleep 3600`, image cached) ran 2.6 s after it was made; at 0.8 s old and again at 15.0 s old its
  six probes answered 1 in 0.10 to 0.15 s. A probe still waits until its source has run 15 s: a pod
  a few seconds old is not yet in the controller's sets (above, "accepts ICMP echo"), which would
  refuse a source the policy admits; that was not read here. Its namespace was gone 11.8 s after its
  delete.

**fylgja-core, phase 6: the conformance suite on the cluster** *(k3s v1.37.1+k3s1, clabernetes
0.10.1, SR Linux 24.7.1, lightkube 1.0.1, the core's image `fylgja-core:c6be28acb35b`, 2026-11-07)*

Each module of `core/tests/conformance/` ran alone with `test_zz_end.py` (`cd core &&
FYLGJA_CONFORMANCE_DRIVER=clabernetes .venv/bin/pytest -q -rA -m cluster tests/conformance/<module>
tests/conformance/test_zz_end.py`), from the development host against the deployed core of the block
above, over TLS, as the principal `conformance`; then the whole suite ran, `make conformance
DRIVER=clabernetes`, and `test_restore.py` twice more (the block's last bullets). Each start printed
the image's tag `c6be28acb35b`.
The development host booted nothing, and nothing else ran on the cluster. The default driver's
capabilities read `nodes` `provisions`, `relink` True, `forwarding` `software`, `access` `direct`,
`isolation` `network` and `reapply` True. Every kill is the harness's (the block above), its seconds
from the deletion to the next pod's first answer over the LoadBalancer.

**Across the 35 kills** (31 read whole; a kill made beside a waiting CLI printed into that CLI's
captured output until the harness kept its readings for the session's end):
- the next pod first read the Lease 3.1 to 8.1 s after the deletion;
- it held the Lease 15.02 to 15.04 s after that read, 18.1 to 23.1 s after the deletion and 18.7 to
  24.1 s after the last renewal;
- it was Ready at 21.0 to 26.3 s, and the kill answered at 21.2 to 26.5 s;
- every next pod waited for the Lease the pod that went held.

- **`test_lifecycle.py`: 14 passed in 1127.42 s, and 14 passed in 1163.60 s** (13:26 to 13:45Z,
  14:43 to 15:02Z).
  - **The create** took 79.2 and 89.6 s end to end. Its apply took 58.9 to 67.6 s, its ready 11.1 to
    12.1 s and its push 7.8 to 8.8 s. Each node answered its own host name through its push
    transport at its LoadBalancer Service's address, and verify held 15 and skipped 3. The audit
    read three LoadBalancer Services at `Local`, no `fylgja.recreate` and one pod a node, at its
    first read. The destroy took 14.5 s.
  - **A kill at each phase boundary of a create** answered in 21.5 to 22.8 s, and each resume was
    the same run.
    - At `compiled`, `admitted` and `planned` (0.9 to 3.3 s into the create), the record read
      `planned` after the kill, the core logged `create run … resumed after planned`, and the resume
      applied again (2 applies started). Ready came 79.2 to 91.5 s after the create.
    - At `applied` (61.5 to 68.9 s in) and `ready` (81.7 to 84.1 s in), it resumed after the phase
      killed at. One apply started, each node kept the incarnation it had at the kill, and Ready
      came 101.7 to 112.6 s after the create.
    - At `pushed` (81.5 to 91.5 s in), the run had ended before the cut, and nothing resumed.
  - **Killed 10 s into a create's apply**, the core answered in 21.3 and 22.2 s and resumed after
    `planned` with 2 applies (`reapply`, D-068). Ready came 87.4 and 89.5 s after the create's
    `--no-wait` returned.
  - **A waiting `twin create`, killed in its apply.** The core served again 33.4 and 32.9 s after
    the create was asked, and the command ended 47.1 and 54.6 s after that, exit 0. **The CLI's
    watch outlasted the pod's replacement.**
  - **A waiting `twin destroy`, killed once the destroy had started.** The core served again 23.4
    and 22.6 s after the destroy was asked, and the command ended 0.6 and 2.5 s after that, exit 0.
  - **A deletion 2.4 to 2.6 s into a create's apply**, its first nodes made, left the twin gone 61.1
    and 15.3 s after it was asked. The create ended `failed` with `run.cancelled` alone, and the
    destroy `ok`. Why the first took 61 s was not read.
  - **The sessions' logs** were 549 and 559 lines, each one JSON, holding no token or password. The
    harness kept 510 and 520 of them from the nine pods each session's kills deleted.
- **`test_steps.py`: 18 passed, 4 failed in 635.30 s** (13:46 to 13:57Z).
  - `cf-step` was created in 88.2 s, and every step through `three-node-probed-moved` and back
    passed:
    - the link and port steps took 3.8 to 7.9 s;
    - `two-node` took 12.0 s;
    - `three-node`, `n3` added, took 76.2 s, its verify settling after 10.8 s;
    - `three-node-probed` took 50.5 s, its verify settling after 22.5 s;
    - the own bundle took 0.58 s, `unchanged` at `compiled`;
    - `three-node-probed-moved`, its hosts recreated under `--allow-restart`, took 59.8 s;
    - back to `three-node` took 36.8 s.
  - The step wait's budget read 180 s, the core's default.
  - **The four cEOS scenarios failed on the site, not the code.** The deployed core holds no EOS
    login: its overlay's credentials gave it the SR Linux login and the cEOS pull credential alone.
    - The step to `three-node-n3-eos` ended `diverged` at `applied`, after a 77.8 s apply, with
      `credential.missing: the environment variable FYLGJA_CREDENTIAL_EOS_USERNAME is not set`.
    - The create from `mixed` ended `failed` on the same rule for `e1`, so its two steps' dry runs
      answered no changes.
    - Each twin was destroyed `ok`.
    - The dry run of a create from `mixed` answered `ok`: the image could be had.
    - The cEOS scenarios were not read on the cluster.
- **`test_step_kills.py`: 12 passed in 1010.76 s** (14:17 to 14:34Z), at its second run.
  - **The first run** (13:58 to 14:15Z) passed 11 and failed in `kill_base`'s step back to
    `two-node`. That step ended `ok`, its own wait settled, and a `twin verify` asked 1.2 s later
    read `verify.node.unread` on `n2`: `ConnectionRefusedError` on its gNMI port at its LoadBalancer
    address. `n2` was the node the step kept, and its Service was without an endpoint for a moment,
    as the driver's block above reads a kept pod not Ready for 1 to 2 s after a step.
    `reads.verified` now asks again every 2 s, within 30 s, while its only errors are nodes unread.
    The second run did not meet it.
  - **A kill at each phase boundary of a step** answered in 21.2 to 26.5 s.
    - At `compiled`, `admitted` and `planned` (0.5 to 1.0 s into the step), the record read the step
      `running` at `planned`. It resumed after `planned` with 2 applies and was stepped 64.3 to 85.2
      s after the kill.
    - At `applied` and `ready`, it resumed after that phase with 1 apply, stepped 23.4 to 28.4 s
      after the kill.
    - At `pushed`, it resumed after `pushed` or `verified`, stepped 22.2 to 23.0 s after.
    - At `verified`, the run had ended and nothing resumed.
  - **Killed 10.1 s into a step's apply**, the core answered in 21.8 and 22.3 s, resumed with 2
    applies (`reapply`), and stepped 55.6 and 66.1 s after the kill.
  - **A deletion asked once the core answered again** (23.2 s after a kill 5 s into a step's apply)
    left the twin gone 33.2 s later. The step ended `diverged` and the destroy `ok`, and nothing was
    left, the node the apply had added (`n3`) among it.
  - **A step cancelled 5 s into its apply** ended 0.56 and 0.59 s after the cancel. It left the twin
    `diverged` at `planned`, refusing a new spec `409 twin.diverged`, with verify holding 6 and
    skipping 2. The destroy took 44.9 and 50.7 s.
- **`test_restore.py`: 5 passed, 1 skipped in 222.33 s** (14:34 to 14:38Z).
  - The create took 79.3 s.
  - **`n2`'s pod deleted** (the harness's `replace_node`): the next was there 0.11 s later. The core
    made the restore run 46.77 s after `replace_node` returned, with `ready` and `push` done for
    `n2` alone and verify held at its first try (0.28 s). Ready True came at +60.36 s.
  - **Stepped to `three-node-unmanaged`, `n2`'s pod deleted again**: the restore run came at +46.08
    s, with the push `skipped`, and Ready at +56.86 s. **The marker read absent**: `n2`'s
    `ethernet-1/1` held no description after its pod was replaced, the kind's baseline.
  - The stopped node's scenario skipped with the reason of the block above, the twin destroyed
    first.
- **A run stopped before its end.**
  - **One Ctrl-C** (SIGINT to pytest) 5 s into `cf-life`'s create, its namespace made: pytest's
    session teardown ran the harness's `close`, which asked the twin's deletion 0.55 s after the
    interrupt. The create ended `failed` with `run.cancelled`, and the twin was gone 61 s later
    (exit 2, nothing left).
  - **Two Ctrl-Cs 0.21 s apart**, 6 s into the create: the same, the deletion asked 0.38 s after the
    first. The second interrupt surfaced only after the teardown, in pytest's report (exit 130).
  - **A run stopped hard** (SIGKILL, exit 137) 5 s into the create, as a closed terminal or a lost
    host would stop it: it left the twin in the store (`twin.creating`, phase `planned`) with its
    namespace. The next run's start printed `removing the twin cf-life left behind`, and that run
    passed (the second lifecycle run above).
- **`test_lifecycle.py` after the review's fixes: 14 passed in 1173.66 s** (15:58 to 16:18Z), the
  kill cutting the holder and keeping its log first, then reading the renewal window on the
  client that writes the Lease and deletes the pod, and holding the take-over.
  - **The run before it** (15:36 to 15:54Z, at `17c1cc0`) passed 12 and failed 2 of the create
    kills, at `compiled` and `ready`, in the harness. What was read: with the cut made before the
    window was read, the Lease's `renewTime` did not move within the window's 15 s wait, twice, so
    the holder's renewals stopped under the cut; at `ea90e1c` the passing run's kills wrote at the
    overdue mark four times in nine (below). Why the renewals stopped was not read (the holder's
    log was not): the explanation is that a renewal's connection was opened anew and the cut
    refused it, the cut reaching the Lease then. A renewal overdue by 6 s (`OVERDUE_S`, `RENEW_S`
    and 1 s) now lets the kill write at once.
  - **In the passing run, four of the nine kills wrote at that overdue mark** (6.01 to 6.05 s
    behind the last renewal) and five within the window (0.31 to 2.04 s).
  - **Every next pod read the Lease 2.95 to 4.90 s after the deletion and held it 15.02 to
    15.03 s after that read**, 17.97 to 19.93 s after the deletion, the harness now asserting no
    less than the Lease's duration, less 1 s. Each pod was Ready at 21.3 to 22.1 s, and each kill
    answered at 21.6 to 22.4 s.
  - The create took 98.6 s. The kills at each phase boundary landed and resumed as above, each the
    same run, with Ready 89.3 to 115.0 s after the create.
  - **A waiting `twin create`** was killed 15.2 s after it was asked, the core serving again 21.8 s
    after the kill, and the command ended 75.6 s after the kill, exit 0.
  - **A waiting `twin destroy`** was killed 2.7 s after it was asked, the core serving again 21.8 s
    after the kill, and the command ended 23.0 s after the kill, exit 0.
  - The deletion during the apply left the twin gone in 15.4 s. The log held 545 lines, each one
    JSON, with no token or password.
- **`test_isolation.py`: 3 passed in 271.94 s** (16:49 to 16:54Z), each probe the harness's `reach`
  as read in "the conformance suite's reach", above. Its local run, after it, skipped the scenario
  for the local driver's isolation by `names` (2 passed, 1 skipped in 6.28 s).
  - **The twins.** `cf-iso-a` (`three-node-probed`) was created in 94.3 s and `cf-iso-b`
    (`two-node`) after it in 74.0 s. Both records then read Ready and settled, and verify held 19
    and skipped 5, and held 6 and skipped 2. The destroys took 46.8 s and 12.5 s.
  - **The control.** From `n1-loop-a` of `cf-iso-a`, 160.6 s old on 22 and 182.2 s old on 57400,
    its own twin's `n1` answered 0 at its pod's address, its Service's cluster address and its
    LoadBalancer address, each in 0.11 to 0.13 s.
  - **Another twin, refused.** From `n1-loop-a` (161.1 to 183.1 s old), each node of `cf-iso-b`
    answered 1 on 22 and 57400 at each of its three addresses, in 0.11 to 0.12 s.
  - **A third namespace, refused.** The pod of no twin ran 1.24 s after it was asked and was first
    used at 15.0 s old. From it, each device node of both twins answered 1 on 22 and 57400 at each
    of its three addresses: in 0.09 to 0.13 s, but `cf-iso-a`'s `n3`, refused in 1.15 to 1.17 s on
    every path and port, still a refusal well inside `nc`'s 3 s; why `n3` alone was slower was not
    read.
  - **The test's host** connected to each device node's record address (its LoadBalancer's) on
    57400 within 0.01 s.
  - **At the session's end** the probe's namespace was gone 9.3 s after its delete, the runtime held
    no twin, and the core's 88 lines were each one JSON, with no token or password.
- **`test_isolation.py` after the review's fixes: 3 passed in 287.80 s** (17:14 to 17:19Z). A
  refusal is now status 1 with nothing on either stream, and the probe pod's age is the harness's own
  clock from its first read of the pod running. Every probe answered as above:
  - the control 0 on every path, from `n1-loop-a` 161.5 s old on 22 and 187.7 s old on 57400;
  - each node of `cf-iso-b`, from `n1-loop-a`, and each device node of both twins, from the pod of no
    twin (first used at 15.0 s, 1.77 s after it was asked), refused on every path and port, with
    nothing printed.
  - The twins were created in 90.0 s and 84.7 s and destroyed in 46.8 s and 12.5 s; the test's host
    reached each device node's record address on 57400 within 0.01 s; the probe's namespace was gone
    11.7 s after its delete.
  - **The slower refusals moved.** This run, every path to `cf-iso-b`'s `n2`, from either source,
    was refused in 1.13 to 1.17 s, and `cf-iso-a`'s `n3` in 0.10 to 0.12 s; every other refusal took
    0.10 to 0.13 s. So the slower refusals belong to no one node and no one twin; which host each pod
    ran on, and why a refusal took a second longer, was not read.
- **The whole suite, `make conformance DRIVER=clabernetes`: 44 passed, 4 failed, 1 skipped in
  3450.33 s** (57:32 by `time`, 18:52 to 19:49Z), `make`'s exit status 2, after the local runs had
  ended, the development host booting nothing. Its start found the core's pod Ready, the tag
  `c6be28acb35b` and `FYLGJA_RESYNC_S` 3600, and no twin left behind. Passed: `test_isolation.py` 1,
  `test_lifecycle.py` 12, `test_restore.py` 3 (the stopped node skipped, as above),
  `test_step_kills.py` 10, `test_steps.py` 16 and `test_zz_end.py` 2.
  - **The four failures are the site's, as in the module's run above.** The deployed core still held
    no EOS login: the overlay's EOS login was not applied, and the credentials Secret was the one
    the module's run met. The step to `three-node-n3-eos` ended `diverged` at `applied` after a
    77.78 s apply, for `credential.missing` in `ready`; the create from `mixed` ended `failed` in
    125.4 s, its one error `credential.missing` on `e1`, `FYLGJA_CREDENTIAL_EOS_USERNAME is not
    set`, so the dry runs of its two steps answered no changes. The dry run of a create from `mixed`
    had answered `ok`. Each twin was destroyed `ok`.
  - **The create** from `three-node` took 89.4 s end to end: its apply 67.95 s, its readiness
    12.04 s and its push 8.28 s; each node answered its own host name through its push transport,
    and the destroy took 14.7 s. The other creates from `three-node` took 88.1 to 90.9 s, from
    `two-node` 75.7 to 84.6 s and from `three-node-probed` 90.0 s.
  - **Each step of `cf-step`**, the wait settling at its first try (0.26 to 0.28 s) unless named:
    - the link removed and added back, the port disabled and enabled, and the configuration dropped:
      3.94 to 8.10 s end to end, the applies 2.31 to 6.37 s; the configuration given back: 6.66 s,
      `n2`'s push 2.60 s; `two-node`: 8.04 s;
    - `three-node`, `n3` added: 65.78 s, its apply 57.55 s, `n3` readied in 3.85 s and pushed in
      2.70 s;
    - `three-node-probed`: 63.36 s, its apply 25.49 s, the wait settling after 35.86 s;
    - the bundle it runs: 0.83 s, `unchanged` at `compiled`;
    - `three-node-probed-moved`, under `--allow-restart`: 62.18 s, its apply 58.02 s, the wait
      settling after 2.17 s; back to `three-node`: 36.85 s, its apply 35.05 s.
  - **The 18 kills.** The Lease was written 0.32 to 2.82 s after a renewal in fifteen, and at the
    overdue mark, 6.01 to 6.05 s after one, in three. The next pod read the Lease 3.08 to 4.89 s
    after the deletion and held it 15.02 to 15.03 s after that read, 18.10 to 19.92 s after the
    deletion and 18.68 to 24.89 s after the last renewal; it was Ready at 21.23 to 22.82 s, and each
    kill answered at 21.51 to 22.97 s. Every next pod waited for the Lease the pod that went still
    held. The harness kept 1413 lines of the pods that went.
  - **A kill at each phase boundary of a create**, each resume the same run: at `compiled`,
    `admitted` and `planned` (1.2 to 1.8 s in) the record read `planned`, the core logged `resumed
    after planned` and applied again (2 applies), and Ready came 80.3 to 91.3 s after the create; at
    `applied` (70.3 s in) and `ready` (80.6 s in) it resumed after that phase with 1 apply, Ready
    109.0 and 108.7 s after the create; at `pushed` (91.7 s in) the run had ended and nothing
    resumed. Killed 10 s into a create's apply, the core answered at 22.47 s, resumed after
    `planned` with 2 applies, and was Ready 86.6 s after the create's `--no-wait` returned.
  - **A waiting `twin create`**, the core killed 13.9 s after it was asked, served again 22.2 s
    after the kill, and the command ended 74.2 s after the kill, exit 0. **A waiting `twin
    destroy`**, the core killed 0.9 s after it was asked, served again 22.0 s after, and the command
    ended 24.3 s after the kill, exit 0. **A deletion 2.6 s into a create's apply** left the twin
    gone 15.1 s after it was asked.
  - **A kill at each phase boundary of a step** (`cf-skill`, `two-node` to `three-node`), each
    resume the same run: at `compiled`, `admitted` and `planned` (0.9 to 1.2 s in), resumed after
    `planned` with 2 applies, stepped 75.0 to 93.3 s after the kill; at `applied` (58.8 s in),
    `ready` (63.2 s) and `pushed` (65.2 s), resumed after that phase with 1 apply, stepped 22.9 to
    26.8 s after; at `verified` (66.8 s in) the run had ended and nothing resumed. Killed 10.1 s
    into the step's apply, the core answered at 21.71 s, resumed after `planned` with 2 applies, and
    stepped 54.2 s after the kill. The step back to `two-node` that followed the kill at `compiled`
    took 97.95 s, its apply 96.10 s, where each of the others took 6.29 to 10.42 s; why was not
    read.
  - **A deletion asked once the core answered again**, 22.1 s after a kill 5 s into a step's apply,
    left the twin gone 33.4 s later: the step `diverged`, the destroy `ok`, `n3` among what was
    removed. **A step cancelled 5 s into its apply** ended 0.59 s after the cancel, the twin
    `diverged` at `planned` and refusing a new spec `409 twin.diverged`; it was destroyed in 46.7 s.
  - **A node replaced.** `n2`'s pod deleted, the next was there 0.12 s later; the restore run was
    made 44.72 s after `replace_node` returned, readied and pushed `n2` alone, and Ready came at
    +59.99 s. Stepped to `three-node-unmanaged` (3.88 s) and `n2`'s pod deleted again: the restore
    run at +52.77 s, its push `skipped`, Ready at +67.51 s. **The marker read absent**: `n2`'s
    `ethernet-1/1`, which held the pushed description `to n1 ethernet-1/1` and subinterface 0 before
    the replacement, held `admin-state` `enable` alone after it.
  - **Isolation**, as in the module's runs: `cf-iso-a` created in 90.0 s and `cf-iso-b` in 82.4 s;
    the control accepted on every path, from `n1-loop-a` 161.2 s old on 22 and 187.0 s old on 57400;
    each node of `cf-iso-b` from `n1-loop-a`, and each device node of both twins from the pod of no
    twin (running 1.23 s after it was asked, first used at 15.0 s old), refused on every path and
    port, nothing printed. The slower refusals, 1.11 to 1.16 s, were this time every path to
    `cf-iso-b`'s `n1`, from either source; every other took 0.10 to 0.15 s. The test's host reached
    each device node's record address on 57400 at once; the destroys took 46.8 and 12.6 s.
  - **At the session's end** the runtime held no twin and no record named one; the core's 2006 lines
    were each one JSON, holding no token or password; the probe's namespace was gone 11.8 s after
    its delete. Read by `kubectl` after it: no namespace labelled `fylgja.owner=core`, `fylgja.twin`
    or `fylgja.conformance=probe`; in `fylgja` the NetworkPolicy `versity` alone, no pod labelled
    `fylgja.reading` and no annotation on the Lease.
- **`test_restore.py` twice more, with `test_zz_end.py`: 5 passed, 1 skipped in 220.33 s, and in
  224.82 s** (19:51 to 19:55Z and 19:55 to 19:59Z), exit 0 each, the stopped node skipped as above.
  The creates took 79.6 and 81.9 s. `n2`'s pod deleted, the restore run was made 47.52 and 45.71 s
  after `replace_node` returned, and Ready came at +58.33 and +59.46 s; stepped to
  `three-node-unmanaged` (3.94 s each) and replaced again, the restore run came at +41.41 and
  +49.14 s, its push `skipped`, and Ready at +55.41 and +55.96 s. Each session's 106 lines were
  each one JSON, holding no token or password, and the cluster was left as the whole run left it.
- **The SR Linux marker after a pod replacement: absent in all three readings**, the whole run's and
  the two above, as in the module's run before them. Each time `n2`'s `ethernet-1/1` held the
  description `to n1 ethernet-1/1` and subinterface 0 that the create from `three-node` had pushed,
  the step to `three-node-unmanaged` pushing `n2` nothing; after its pod was replaced, with no push
  since, the port held `admin-state` `enable` alone. **So a replaced pod boots the kind's baseline,
  not what its node was pushed**, as [D-048](decisions.md#d-048) and [D-023](decisions.md#d-023)
  assume. The one earlier reading, of a marker present after a link-mode switch replaced the pod,
  was not seen again; the switch itself was not repeated, the pod being replaced by its deletion in
  each of the three readings.

- **The four cEOS scenarios, read on 2026-11-08 once the site's EOS login was applied** (the
  overlay rolled by the maintainer; the core's pod rolled with `FYLGJA_CREDENTIAL_EOS_USERNAME`
  and `FYLGJA_CREDENTIAL_EOS_PASSWORD` present; the image still `fylgja-core:c6be28acb35b`;
  the suite at `c12d986`). `test_steps.py` alone with `test_zz_end.py`: **22 passed in
  827.96 s** (21:14 to 21:28Z). The dry run of a create from `mixed` answered `ok`; the step to
  `three-node-n3-eos` was refused without `--allow-restart` (`step.restart.required` on `n3`)
  and with it ended `ok` in 85.8 s, `n3` recreated and `n1` and `n2` kept, its phases apply
  77.6 s, ready 4.3 s, push 1.8 s; `cf-eos` was created from `mixed` in 95.2 s and verified; the
  step to `mixed-e2-port` was refused without `--allow-restart` and made with it, as the dry run
  answered. No namespace was left. With this the suite has passed whole on both drivers.

**fylgja-core, phase 10: a destroy under packages that do not list a node's image** *(SR Linux
24.7.1, 2026-11-13; k3s v1.37.1+k3s1, clabernetes 0.10.1 and lightkube 1.0.1 are the cluster's
and the core's pin as this file records them elsewhere, and no output of this run holds them)*

`core/tests/cluster/test_clabernetes_driver_cluster.py` ran alone from the development host (`cd
core && .venv/bin/pytest -q -rA -m cluster tests/cluster/test_clabernetes_driver_cluster.py`,
`local/.env` loaded), from 19:26:31 to 19:30:49Z: **8 passed in 255.63 s**, exit 0, none skipped.
Its `test_6b_destroy_under_packages_that_do_not_list_the_image_is_refused` (the run's log,
`task-1-cluster3.log`, names it `…_is_refused_before_any_request`: the test was renamed after the
run, by a change of its name alone) pins what follows ([D-102](decisions.md#d-102)), as the local
driver's block does above ("containerlab 0.79.0"), but the cluster before the run and after the
module, which were read by hand and are no assertion of the module's.

- **The cluster before the run**, read by hand with `kubectl` at about 19:25Z: `get deployment
  fylgja-core -n fylgja` gave the deployed core's replicas as 0 with none ready. Listings of the
  namespaces named `fylgja-twin-*`, and of the pods, Services and Secrets, in every namespace, that carry the label
  `fylgja.owner=core` or `fylgja.twin`, each counted no line; the counts were of the lines
  printed, the listings' errors not kept. The module's first test asserts that `inspect` answers
  `absent` for the twin before it is admitted.
- **The call.** The twin `drv-k8s`, `three-node` planned under the shipped packages, ran its three
  SR Linux pods, each made anew by the `apply` with `reconfigure` of the test before. The driver's
  `destroy` was given that deployment and its files, and the shipped packages with one change:
  `nokia_srlinux`'s image reference with `-moved` appended.
- **It was refused in 0.02 s**, by `Unpackaged`: `no package given runs the node n1
  (nokia_srlinux, ghcr.io/nokia/srlinux:24.7.1)`. The test compared the error's node to `n1`, its
  kind to `nokia_srlinux` and its image to the shipped package's reference. That the node named
  is the first of the Topology's definition, and the image the one the Topology writes, a gated
  one under its registry's prefix, is the pure tier's reading
  (`test_destroy_meets_a_node_no_given_package_runs_before_any_call`), not this run's.
- **The namespace and the nodes were as before the call**: the namespace `fylgja-twin-drv-k8s`
  stood and was not being deleted, and `inspect` answered the three nodes running, each at the
  incarnation (its pod's uid and restart count) and the address it had before the call. That no
  request is made before the refusal is the pure tier's reading of the driver
  (`test_destroy_meets_a_node_no_given_package_runs_before_any_call`); this run read the
  namespace and `inspect`, and nothing else of the cluster.
- **The destroy with the shipped packages**, the module's next test, took 14.16 s, after which
  `inspect` answered `absent` and the namespace was gone.
- **The module's end** asked the deletion of the twin's namespace and of `drv-k8s-taken`'s, the
  twin whose admission was refused, and read each gone, which its fixture asserts. Read by hand
  after it, with `kubectl`, at a time not kept: the same listings as before the run each counted
  no line, the counts again of the lines printed.
- **The rest of the module**, read beside it: the first apply took 69.10 s, its repeat 2.24 s, the
  apply with `reconfigure` 65.51 s, and the residue's destroy 6.08 s.

**fylgja-core, phase 10: the cluster tier and the conformance suite on the cluster, under
packages that list their versions** *(k3s v1.37.1+k3s1, clabernetes 0.10.1, lightkube 1.0.1, the
node images those the shipped packages name, 2026-11-13, the suite ending at 01:06Z the next day;
the three versions were read after the runs, at 01:07Z, from the hosts' kubelets, the manager's
image tag and the venv, `task-5-versions.log`)*

The cluster tier ran whole once, and one of its modules once more after a mend to that module's
test; then the conformance suite ran once against the deployed core. **The tier had no one whole
passing run, and no time of a whole passing tier was measured**: the run below is the only whole
one, and by a ruling it was not made again. Each log named is the run's own output, or a
read-only reading by `kubectl get` and `docker`, kept outside the tree with the records of phase
10's plan 1, Task 5; `local/.env` was loaded in each command, and nothing was scaled, applied or
deleted by hand.

- **The cluster before the tier**, at 23:04:36Z (`task-5-before-cluster.log`): the Deployment
  `fylgja-core` in `fylgja` at no replica, its image's tag `ea4cbde1d213`, and no pod of the
  core's; seven namespaces, none `fylgja-twin-*`; no Topology in any namespace.
- **`make cluster`, whole, at `f337d7c`: 35 passed, 8 errors in 1655.28 s** (27:35 by pytest,
  23:04:48 to 23:32:25Z by the development host's clock), `make`'s exit status 2
  (`task-5-cluster.log`): `test_clabernetes_changes_cluster.py` 14 passed,
  `test_clabernetes_driver_cluster.py` 8, `test_kube_cluster.py` 7, `test_lease_cluster.py` 5,
  `test_capacity_cluster.py` 1, and `test_restore_cluster.py` 8 errors.
- **The eight errors were every test of `test_restore_cluster.py`, by one cause, at the module's
  fixture** (`task-5-cluster.log`, and the loop's own log, `task-5-cluster-restore-loop.log`).
  The fixture runs the loop in the test's process over a driver whose reach into the cluster is
  a wrapper of the module's own, and waits 600 s for the loop's create of the module's twin. The
  create's run started and reached `compiled`; the queue then logged `handling rst-cluster
  failed (AttributeError)` 15 times and the loop `resumed after compiled` 14 times; the run
  stayed `running` and the fixture failed after 600.80 s, `rst-cluster's create: not within
  600 s`. No test of the module ran. That the twin's namespace was never made is an inference,
  and no reading: the run never left `compiled`, the phase before admit, and the module's end
  read the namespace gone 0.0 s after asking its deletion.
  - The log names the exception's type and not the attribute. That the wrapper lacked `nodes`
    and `all_pods`, the two reads the driver's capacity reading makes at each admit
    ([D-073](decisions.md#d-073)), is a reading of the code; that the wrapper is phase 6's, the
    two reads phase 7's, both on `main` and neither changed by phase 10, is the tree's history.
- **The driver's module passed whole within that run**, 8 tests, the destroy refused under
  packages that do not list a node's image among them, in 0.02 s again (the block above), its
  test reading the image it compares through `platform_package.image` for the first time on the
  cluster; and **the changes module passed whole**, 14 tests, its helper `step` mended as the
  live tier's was ("containerlab 0.79.0", phase 10's block) before the run (`task-5-cluster.log`).
- **The cluster after the tier**, at 23:32:33Z (`task-5-after-cluster.log`): the same seven
  namespaces, no Topology, the Deployment still at no replica. The Leases were read at
  23:33:07Z, in the same log: under "the Leases of fylgja" one is listed, `fylgja-core`, made on
  2026-11-07, its holder empty; and under "leases of every namespace whose name holds fylgja",
  that one line alone.
- **`core/tests/cluster/test_restore_cluster.py` alone, at `1d460b4`: 8 passed in 770.61 s**
  (23:41:48 to 23:54:40Z), exit 0 (`task-5-restore-cluster.log`), after the wrapper was given
  the two reads, each passed on to the reach as its other reads are. The loop's create of the
  twin took 77.39 s; four restores each ended `restore ok`, the wait settled 0.30 s, 0.25 s,
  13.32 s and 0.25 s into its 180 s; the step to `three-node-probed` took 66.6 s and the step to
  `steps/three-node-n3-eos` 79.8 s; the teardown's destroy took 46.30 s. No run of this module
  is recorded in this file between phase 6's ("a node's pod deleted behind the core", above) and
  this one. Before it, at 23:41:42Z (`task-5-before-restore-cluster.log`): the Deployment at no
  replica and no pod of the core's, its image's tag not read again; the seven namespaces, none
  `fylgja-twin-*`; no Topology. After it, at 23:54:50Z (`task-5-after-restore-cluster.log`):
  the same seven namespaces, no Topology, the Deployment at no replica, and `kubectl get leases
  -A` through `grep -i fylgja`, with the holder printed, giving `fylgja/fylgja-core` alone, its
  holder empty.
- **The core before the suite**, at 23:58:29Z (`task-5-before-conformance-cluster.log`): the
  Deployment at one replica, ready, its image's tag `1d460b456e9d`, built at `1d460b4`; its pod
  Running since 23:57:21Z with no restart, `FYLGJA_RESYNC_S` 3600; no Topology and no twin's
  namespace. The development host held no running container and none labelled `containerlab`.
- **`make conformance DRIVER=clabernetes`, at `1d460b4`, against that core: 53 passed, 1 skipped
  in 4092.37 s** (1:08:12 by pytest, 23:58:37 to 01:06:51Z), exit 0
  (`task-5-conformance-cluster.log`): 12 tests of `test_lifecycle.py`, 20 of `test_steps.py`, 10
  of `test_step_kills.py`, 5 of `test_many.py`, 3 of `test_restore.py`, 2 of `test_zz_end.py` and
  `test_isolation.py`'s one; `test_restore.py`'s stopped node skipped, `a stopped node is not
  expressible on clabernetes 0.10.1`. The suite printed the tag of the image the core ran,
  `1d460b456e9d`. It killed the core 18 times, the next pod answering 21.46 to 32.84 s after
  each kill. At the session's end the runtime held nothing and no record named a twin, the core
  had logged 2500 lines, each one JSON, holding no token or password, and the suite's namespace
  `fylgja-conformance-probe` was deleted and read gone 6.1 s after.
- **The cluster after the suite**, at 01:07:05Z (`task-5-after-conformance-cluster.log`): the
  same seven namespaces, none `fylgja-twin-*` and no `fylgja-conformance-probe`; no Topology; the
  Deployment at one replica, ready, the same tag; its pod, the one the last kill left, Running
  since 00:51:01Z with no restart and no label of the suite's; the namespace's one NetworkPolicy
  `versity`, the gateway's; the Lease held by that pod, with no annotation. The development host
  held no running container, none labelled `containerlab` and no network named `clab-`.
- **Not shown:** the tier whole and passing in one run, at any commit; the time of such a run.

**fylgja-core, phase 10: the cluster changes module with its step planned on admit's answer**
*(k3s v1.37.1+k3s1 and clabernetes 0.10.1 as the block above read them, not read again;
2026-11-16)*

`core/tests/cluster/test_clabernetes_changes_cluster.py`'s helper `step` admits each step with
the deployment the twin holds, plans the target with the allocation that admit answers, and keeps
that answer as the twin's allocation, as the loop's step does. The script and its log are kept
outside the tree with the records of phase 10's plan 5, Task 5 (`task-5-cluster.sh`,
`task-5-cluster.log`); `local/.env` was loaded in the run's command, and the deployed core was
scaled to nothing before the module and back to one after it, by the script.

- **Before the run**, at 04:45:38Z: no container labelled `containerlab` on the development host;
  no namespace `fylgja-twin-*`; the Deployment `fylgja-core` at 1/1. Scaled to no replica at
  04:45:39Z, it had no pod at 04:45:42Z.
- **`core/tests/cluster/test_clabernetes_changes_cluster.py` alone, `-m cluster`, at `949bfd9`:
  14 passed in 602.05 s** (04:45:42 to 04:55:45Z), exit 0, the tree clean before the run.
- **After the run**: the Deployment scaled back to one replica and rolled out, 1/1 with its one pod
  Running, at 04:55:53Z; no namespace `fylgja-twin-*`; no container labelled `containerlab` on
  the development host.

**fylgja-core, phase 10: the cluster tier and the cluster's conformance suite, each whole, on the
release candidate's code** *(k3s v1.37.1+k3s1 and clabernetes 0.10.1 as the blocks above read
them, not read again; 2026-11-16)*

The core's image was built from `a1feb33` and deployed. Then the cluster tier ran whole at
`a1feb33`, and the conformance suite whole at `f6bcc21`. That commit's `core/src` is
`a1feb33`'s in code: the one file changed since, `clabernetes/changes.py`, differs only in its
module docstring, with the same syntax tree once docstrings are stripped. So the deployed image
ran the suite's code. Each run was one uninterrupted command, timed by `date +%s` and Python's
clock. The scripts and logs are kept outside the tree with the records of phase 10's plan 5,
Task 6 (`task-6-image`, `task-6-cluster`, `task-6-conformance3`, each `.sh` and `.log`);
`local/.env` was loaded in each command. Nothing else ran on the host or the cluster meanwhile,
and Infrahub and NetBox were down.

- **The image**, 06:47:19 to 06:48:09Z: `make imagecheck` passed, and the image tagged
  `a1feb33349d1` was pushed to the cluster's registry and rolled out at 1/1. The deployed core's
  `GET /v1/version` named build `1.0.0rc1 (commit a1feb33349d12d2ef35b5626d7ea3254e78502e2)`,
  API 1 and every format at 1.
- **The cluster before the tier**, at 06:48:24Z: no container labelled `containerlab` on the
  development host; no `fylgja-twin-*` namespace; no Topology; the Deployment at 1/1 on
  `a1feb33349d1`. The script scaled it to no replica, with no pod left by 06:48:28Z.
- **`make cluster` at `a1feb33`: 44 passed in 2109.84 s** (35:09 by pytest, 06:48:28 to
  07:23:42Z, 2114.5 s by Python's clock), exit 0; 44 tests by collection:
  `test_clabernetes_changes_cluster.py` 14, `test_clabernetes_driver_cluster.py` 9 (`test_8`, the
  apply cancelled at its namespace's create, among them), `test_restore_cluster.py` 8,
  `test_kube_cluster.py` 7, `test_lease_cluster.py` 5, `test_capacity_cluster.py` 1.
- **The cluster after the tier**, at 07:23:50Z: the script's exit trap scaled the Deployment back
  to one replica and it rolled out, 1/1 on `a1feb33349d1`; no `fylgja-twin-*` namespace; no
  Topology; no container labelled `containerlab` and no network named `clab-` on the host.
- **The cluster before the suite**, at 12:01:42Z: no `fylgja-twin-*` namespace and no
  `fylgja-conformance-probe`; no Topology; the Deployment at 1/1 on `a1feb33349d1`; the
  namespace's one NetworkPolicy `versity`. On the host: no container running and none labelled
  `containerlab`, no network named `clab-`, and no Infrahub or NetBox container.
- **`make conformance DRIVER=clabernetes` at `f6bcc21`: 53 passed, 1 skipped in 4071.71 s**
  (1:07:51 by pytest, 12:01:45 to 13:09:39Z, 4073.7 s by Python's clock), exit 0; 54 tests by
  collection. `test_steps.py` 20, `test_lifecycle.py` 12, `test_step_kills.py` 10, `test_many.py`
  5, `test_restore.py` 3, `test_zz_end.py` 2 and `test_isolation.py` 1 passed.
  `test_restore.py`'s stopped node was skipped, `a stopped node is not expressible on clabernetes
  0.10.1`.
  - The core ran `a1feb33349d1` with `FYLGJA_RESYNC_S` 3600. The suite killed it 18 times, and
    the next pod answered 21.49 to 23.15 s after each kill. At the end the runtime held nothing
    and no record named a twin. The core had logged 2506 lines, each one JSON, holding no token
    or password. `fylgja-conformance-probe` was deleted and read gone 6.1 s after.
  - The step to the bundle the twin runs took 2.61 s end to end, under `away`'s 5.0 s, with
    `compile` its only phase.
  - The walk stepped 22 times, 12 of them adding or removing a node. No line of the recabled
    node's tolerance ("A recabled node replaced when a step adds or removes a node: a known
    limit", above) was printed: in this run every node the dry run answered `recabled` kept its
    incarnation.
- **The cluster after the suite**, at 13:09:39Z: no `fylgja-twin-*` namespace and no
  `fylgja-conformance-probe`; no Topology; the Deployment at 1/1 on `a1feb33349d1`, its pod the
  one the last kill left, Running with no restart; the one NetworkPolicy `versity`. On the host:
  no container running, none labelled `containerlab`, no network named `clab-`, and no Infrahub
  or NetBox container.

---

## lightkube 1.0.1, against k3s v1.37.1+k3s1

lightkube 1.0.1 with lightkube-models 1.37.0.8, httpx2 2.16.0 and msgspec 0.22.0 on Python
3.14.4, from the development host through the cluster's kubeconfig, on a two-node SR Linux
twin. *(2026-11-05)*

- **Objects.** A Namespace, a NetworkPolicy and a `Topology` (a generic namespaced resource
  of `c9s.run/v1alpha1`) were made from plain mappings. A second create of the Namespace
  answered `409 AlreadyExists`; a server-side apply of the NetworkPolicy twice changed
  nothing and failed nothing. A merge patch set a Service's `externalTrafficPolicy`.
- **A watch outlives the stream's end.** A pod watch with a server timeout of 5 s and
  `on_error_retry` delivered 27 events over 55 s, across a silence of 32 s, to both pods
  `Ready`. A second watch saw a deleted node pod go (`DELETED`) and its replacement come
  (`ADDED`, another uid) within 1 s of each other.
- **A node's pods are `Ready` before its Topology says so**: `status.topologyReady` read
  false in the second both pods turned `Ready`.
- **Exec** in a node's pod, no container named, answered an argument vector's stdout,
  stderr and exit status apart (`out`, `err`, 7).
  - A budget run out raises `httpx2.ReadTimeout` at the budget (3.0 s for `sleep 30`), **and
    the command runs on in the node**; so does one whose output the caller stopped reading
    (a writer that refused past 64 KiB ended the exec with its own error).
  - A binary the node lacks is `ApiError` 500, not an exit status; a pod that does not exist
    is a refused WebSocket upgrade, 404.
- **A Lease** (`coordination.k8s.io/v1`) was created, and created again answered `409
  AlreadyExists`; a replace at the resourceVersion read renewed it, and a replace at the
  one before answered `409 Conflict`.
  - **The core's Lease, taken over and released** *(k3s v1.37.1+k3s1, lightkube 1.0.1,
    2026-11-06)*. `core/tests/cluster/test_lease_cluster.py` holds a Lease in the
    kubeconfig's default namespace by `KubeLeases` (`core/src/fylgja_core/lease.py`), as `a`
    and `b`, two holders in one process; it passed alone three times, each in 25.4 s (5
    tests). Created by `a`, the Lease read back holder `a`, `leaseDurationSeconds` 15, no
    transitions and `acquireTime` equal to `renewTime`; `b` was still waiting 10 s later.
    `a`'s renewals stopped just after one was answered, with no release, and **`b` held it
    15.0 s later** (15.1 s after that renewal was sent), in each run. `b`'s reads fell just
    after `a`'s renewals there, so this is the least the rule allows: a read falling just
    before one adds up to the 5 s between reads. `a`, its clock stood still since it stopped
    (as a suspended host's does: run on, `a` is lost with nothing written), renewed at the
    version it held: answered 409, the Lease read back named `b`. **A release frees it at
    once**: written by `b` with no holder, its transitions kept, it was `a`'s 0.02 s later, at
    `a`'s first read.
  - **A time at a whole second is refused** *(k3s v1.37.1+k3s1, lightkube 1.0.1, msgspec
    0.22.0, 2026-11-06)*. lightkube encodes a time with no microseconds with no fraction
    (`…:00Z`), and a replace carrying one as `renewTime` and `acquireTime` answered `400
    BadRequest` in each run: a Lease's times are `MicroTime`, read with six digits. One write
    in a million would fail so; `KubeLeases` writes such a time a microsecond later.
- **A deleted node pod** was replaced and `Ready` in 63 s, at the same LoadBalancer address,
  its Service still `Local`.

**A kind the API server does not serve, as lightkube raises it** *(lightkube 1.0.2 with httpx2
2.18.1 and msgspec 0.23.0, beside lightkube 1.0.1, k3s v1.37.1+k3s1, 2026-12-23)*

Read from the development host with one `get` of each, no object made.

- **The API server answers a path it does not serve with 404 and plain text**: `404 page not
  found`, `text/plain; charset=utf-8`, no Status document. A kind whose CRD is not installed is
  such a path. An object that is not there, of a kind that is served, is 404 with a Status:
  `status` `Failure`, `reason` `NotFound`, and a message naming the object.
- **lightkube 1.0.1 raised the first as `HTTPStatusError`; 1.0.2 raises it as `ApiError`**, whose
  `status` it makes itself: `code` 404, `message` the body's text, `status` and `reason` `None`.
  The second is `ApiError` with the API's own Status on both. So on 1.0.2 an `ApiError` of code
  404 does not say that an object is absent: its `status.status` has to read `Failure` too.
- **The driver reads both as it did.** With that check, `kube.py`'s `_absent` was false of the
  first and true of the second on either version, and its `_refusal` answered the same for each.

**fylgja-core, phase 6: the driver's reach, over lightkube** *(clabernetes 0.10.1, lightkube
1.0.1, k3s v1.37.1+k3s1, 2026-11-05)*

`core/tests/cluster/test_kube_cluster.py` reads every call of `LightKube`
(`core/src/fylgja_core/clabernetes/kube.py`) from the development host, on the twin `kube-k8s`:
`steps/two-node.json`, two SR Linux nodes and one link, planned by the clabernetes plan on an
allocation holding no registry, its three files applied through `LightKube` alone, the image
cached on every node. The module passed alone three times, in 72.3 s, 104.8 s and 116.5 s (6
tests), the last by `make cluster` with a pull credential set in the environment; a range below is
the three runs'.

- **Applies.** `namespace()` of a name not there answered None. The Namespace applied twice read
  its two labels, with `kubernetes.io/metadata.name` and the pod-security label beside them, and
  not deleting. The policy applied. The Topology applied twice read `metadata.generation` 1, and
  no `status` yet.
- **The Topology's status** came with `conditions`, `kind`, `linkCount`, `nodeCount`,
  `observedGeneration`, `readyNodeCount`, `topologyReady` and `topologyState`.
  `observedGeneration` equalled the generation 2.1 s after the apply, at the second read, and
  more than 50 s before any pod was `Ready`: it says the controller has seen the generation, not
  that the nodes run it. Both pods turned `Ready` and `topologyReady` true within the same 2 s
  poll, 54.7–55.0 s after the apply.
- **A Topology naming a pull secret its namespace lacks gets no pod**, so the driver's `apply`
  makes every pull secret before the Topology. With a pull credential's registry in the
  allocation and no Secret applied, each clabernetes `Node` read `PlanApplied` `False`, reason
  `ImagePullSecretMissing` (`resolving image pull Secret <namespace>/fylgja-pull-<key>: secrets
  "…" not found`), and the Topology `observedGeneration` 1, `topologyReady` false and
  `topologyState` `deploying`, for 300 s. clabernetes resolves the Secret itself, before any
  kubelet would; whether a Secret made later starts the nodes was not read. That namespace,
  holding no pod, was gone 8 s after its delete.
- **Pods and Services.** `pods` by the twin's two labels answered two pods `Running`, each named
  `<node>-<hash>-<suffix>` as a Deployment's are, and labelled `c9s.run/topologyNode` `n1` or
  `n2`. `services` answered `n1` and `n2` of type `LoadBalancer`, each holding an address at the
  first read after the twin was ready and at `externalTrafficPolicy` `Cluster`, and `n1-wire` and
  `n2-wire` of type `ClusterIP`. **No name carries the Topology's name**: a node's Service is
  named for the node. A merge patch set `n1` to `Local` and left `n2` at `Cluster`.
- **An annotation comes and goes by server-side apply, at the same generation.** The Topology
  applied with `fylgja.recreate: "{}"` read the annotation at generation 1; applied again as
  rendered, under the same field manager, it read no annotation, still at generation 1. The
  Topology carries no other annotation.
- **Exec** in `n1`'s pod, no container named:
  - `sh -c "echo out; echo err >&2; exit 7"` answered `Exec(7, "out\n", "err\n")` in 0.12 s;
  - `sleep 30` within 3 s raised `httpx2.ReadTimeout` at 3.05 s, a `KubeFailed` with no status;
  - a binary the node lacks answered `500 InternalError` in 0.11–0.12 s;
  - a pod that does not exist raised `httpx2.websockets.WebSocketUpgradeError` at `404 Not
    Found` in 0.02 s;
  - `yes | head -c 200000` answered its last 65536 bytes in 0.12–0.13 s.
- **A deleted pod, watched.** A watch of pods labelled `fylgja.owner: core` in every namespace
  began with `ADDED` for each pod there. Within 0.1 s of `delete_pod` the old pod read deleting
  and still `Ready`, and its replacement was `ADDED` at another uid, `Pending`: **for about a
  second the node had two pods, the old one terminating and `Ready`.** The old pod's phase turned
  `Failed` at 0.9–1.1 s, and it was `DELETED` at 1.3–1.9 s. A second `delete_pod` of its name
  raised nothing.
- **A namespace deleted.** `delete_namespace` returned in 0.01–0.02 s and `namespace()` then read
  it deleting. A second delete while it was being deleted raised nothing. It was gone 12.1 s,
  44.2 s and 56.3 s after the delete, and a delete of it gone raised nothing.

**fylgja-core, phase 6: a client lightkube cannot make** *(lightkube 1.0.1, httpx2 2.16.0,
Python 3.14.4, 2026-11-05)*

Read on the development host with no cluster: `KubeConfig.from_file` or
`KubeConfig.from_service_account`, then `AsyncClient(config=…)`, over files in a temporary
directory. No request was made. `kubeapi.client()` answers each as `Unconfigured`
(`core/tests/test_drivers.py`).

- **From a kubeconfig.** A file that does not exist is `ConfigError`, and one that is not YAML
  `yaml.YAMLError`, both from `from_file`. YAML whose top is a scalar or a list is
  `AttributeError`, and a member of the wrong shape (`users` a list of strings, `clusters` a
  string) `TypeError`.
- **Raised by `AsyncClient`, not by `from_file`:**
  - a `current-context` naming no context, or none set, is `ConfigError`;
  - a context naming a cluster or a user that is not there is a bare `KeyError`;
  - a client certificate, key or CA file that is missing is `FileNotFoundError`, and a CA
    that is not PEM `ssl.SSLError`, as the client builds its TLS context;
  - `certificate-authority-data` that is not base64 is `binascii.Error`, a `ValueError`.
- **From a service account** holding a token:
  - no `namespace` file beside it is `ConfigError`;
  - `KUBERNETES_SERVICE_HOST` or `KUBERNETES_SERVICE_PORT` unset is a bare `KeyError` naming
    it, both read from the process's environment;
  - a missing `ca.crt` is `FileNotFoundError`, and one that is not PEM `ssl.SSLError`, raised
    by `AsyncClient`.

**fylgja-core, phase 6: the pod watch, as lightkube runs it** *(lightkube 1.0.1, httpx2 2.16.0,
Python 3.14.4, 2026-11-06)*

Read on the development host with no cluster, in lightkube's source
(`lightkube/core/generic_client.py`, `GenericAsyncClient.watch` and `WatchDriver`) and over
httpx2's `MockTransport` (`core/tests/test_clabernetes_kube.py`). None of it was read on the
cluster.

- **`AsyncClient.watch` answers an asynchronous generator**, though it is typed an
  `AsyncIterable`; lightkube's own `wait` closes one with `aclose()`. Its `finally` closes the
  response it streams, so a watch closed while it waits for its next line closes its response
  at once. `LightKube.watch_pods` closed without closing lightkube's watch returned with the
  response still open. What a close does to the API server's side of the watch was not read.
- **How it goes on after a stream, in its source.** It keeps the `resourceVersion` of the last
  object it decoded, none before the first, and sends it with each request. A stream that ends
  cleanly is asked for again at that version, and nothing is delivered again. An `ERROR` line is
  raised as `ApiError` carrying the API's Status, inside the loop that hands a failure to
  `on_error`; one of code 410 drops the version, so the next request carries none and begins as
  a new watch does, with every pod there `ADDED` (the cluster's reading above). The request is
  sent before that loop's `try`, so a failure to send it, a refused connection, is raised out of
  `watch` itself, to `LightKube.watch_pods`' own loop, which starts a fresh watch with no
  version. A response that is not 2xx is raised by httpx's own `raise_for_status`, an
  `HTTPStatusError` and not an `ApiError`, so an HTTP 410, unlike an `ERROR` line of 410, does
  not drop the version and is asked for again at it. Which of the two the API server answers
  for a version too old was not read. *(2026-11-06: read since, on the cluster: the `ERROR`
  line, the bullet below.)*
- **A version too old is answered inside the stream** *(k3s v1.37.1+k3s1, 2026-11-06)*. A pod
  watch asked at `resourceVersion` `1`, through lightkube's client as `kubeapi.client()` makes it
  and its handler that raises, was answered within 0.03 s by an `ERROR` event, raised as
  `ApiError` with code 410 and reason `Expired`, in each of the cluster module's runs
  (`test_restore_cluster.py`). That is the form lightkube's own retry answers by dropping the
  version, so a watch whose version is compacted starts again as a new watch does, and
  `LightKube.watch_pods` needs nothing of its own for it.
- **A line it cannot decode** is msgspec's `DecodeError` (not JSON) or `ValidationError` (JSON
  not shaped as an event), each a `ValueError`, read over `MockTransport`. Neither is an
  `httpx2.HTTPError`, so it is raised out of lightkube's watch and past `LightKube.watch_pods`'
  retries (`kube.FAILURES`), to the clabernetes driver's `events`, which watches again.

**From inside a pod, under the core's service account** *(lightkube 1.0.1, httpx2 2.16.0, Python
3.14.9, k3s v1.37.1+k3s1, clabernetes 0.10.1, 2026-11-07)*

The pod `reading` in `fylgja` ran the core's image, `fylgja-core:73c2f149ef62` pushed to
`<registry>`, under the service account `fylgja-core` of `deploy/rbac.yaml`, its command `sleep
3600`. Its token was projected by hand: `automountServiceAccountToken: false`, and at the service
account's path a projected volume of a `serviceAccountToken` of `expirationSeconds: 600`, the
`kube-root-ca.crt` ConfigMap and the namespace by the downward API. A script fed to `python -` by
`kubectl exec -i` made each client by `kubeapi.client()` and printed one line a call, a refusal by
the status, verb and resource of the API's message. In the pod `lease.identity()` read `reading`,
the pod's name, and `kubeapi.core_namespace()` `fylgja`.

- **Every call of `LightKube`** (`core/src/fylgja_core/clabernetes/kube.py`) was made on a scratch
  twin, `reading`: `steps/two-node.json` less `n2` and its link, planned in the pod by the
  clabernetes plan. In the namespace `fylgja-twin-reading`:
  - the namespace was read absent (None), applied, read, applied again with a label added and
    read with it;
  - a pull secret was applied absent and again with its data changed;
  - the NetworkPolicy and the Topology were applied twice each, and the Topology read at
    generation 1;
  - the node's pod was watched to `Ready`, 54.0–55.4 s after the watch started, and listed;
  - the Services were listed, `n1` patched to `Local` and read so;
  - an exec of `["true"]` answered `Exec(0, "", "")` in 0.10–0.11 s;
  - the pod was deleted: its replacement `ADDED` 0.05–0.06 s after, the pod `DELETED` 1.7–2.1 s
    after;
  - the namespace was deleted, and gone 44.2–48.3 s after.

  Each other call took 0.01–0.04 s. A range is the five whole runs' (in two of them a call was
  refused, below), the exec's the three in which it answered.
- **The rules.** The script ran under the ClusterRole as Task 6 wrote it, and again with it
  changed by hand between runs: a verb added for each refusal, then each verb no call needed
  taken away.
  - **An exec asks `get` and `create` on `pods/exec`.** Under the role as written, with `create`
    alone, the exec was the one call refused: its WebSocket upgrade, a GET, answered 403, as
    `WebSocketUpgradeError`, whose body httpx2 never reads. The same handshake sent raw through
    the client read the API's message: **`get` on `pods/exec`**. With `get` alone, it was refused
    403 again, its message naming no verb (`pods "reading" is forbidden: `). The API server's
    metrics read `AuthorizePodWebsocketUpgradeCreatePermission` enabled, at beta: an upgrade to an
    exec is authorised as `get`, its HTTP verb, and then as `create`.
  - **A server-side apply of an object not there asks `create` beside `patch`.** With `create`
    taken from Secrets, the apply of the absent pull secret answered `403 create secrets`.
  - **The pod watch across every namespace asks `watch` alone.** With `list` taken from pods,
    `pods` answered `403 list pods` in the twin's namespace, while the watch delivered every
    event. `list` is `pods`', in a twin's namespace.
  - **Taken away, every call still answering:** `list` on namespaces; `get` and `delete` on
    Secrets and NetworkPolicies; `list`, `watch` and `delete` on Topologies; `get` on Services;
    and `get` on pods. No call reads a Secret, a NetworkPolicy, a Service or a pod by name, lists
    namespaces or Topologies, or deletes a Secret, a NetworkPolicy or a Topology: each goes with
    its namespace.
  - **The rules as read**, which `deploy/rbac.yaml` holds:

    | Resource | Verbs | Asked by |
    |---|---|---|
    | `namespaces` | `get`, `create`, `patch`, `delete` | `namespace`, `apply` (`create` for one not there), `delete_namespace` |
    | `secrets` | `create`, `patch` | `apply` |
    | `networking.k8s.io` `networkpolicies` | `create`, `patch` | `apply` |
    | `c9s.run` `topologies` | `get`, `create`, `patch` | `topology`, `apply` |
    | `services` | `list`, `patch` | `services`, `patch_service` |
    | `pods` | `list`, `watch`, `delete` | `pods`, `watch_pods` (every namespace), `delete_pod` |
    | `pods/exec` | `get`, `create` | `exec`'s WebSocket handshake |
    | `coordination.k8s.io` `leases`, the Role in `fylgja` | `create`; `get`, `update` on `fylgja-core` | `KubeLeases` |

- **The driver's `events`, the watch, under the role.** `watch_pods` by the owner's label, started
  before the twin's namespace was made, delivered its pod `ADDED` 2.5–4.0 s after it started, then
  `MODIFIED` to `Ready`, the deleted pod's replacement and its `DELETED`.
  - **A 403 on the watch is no `KubeFailed`.** Under the role less `watch` on pods, each request
    of `watch_pods` was refused by an `HTTPStatusError` 403. lightkube hands that to
    `watch_retry`, so it retried after 1, 2, 4 and 8 s, one WARNING each (`HTTPStatusError,
    status 403`), and in 15 s delivered nothing and raised nothing. Under a role without it, the
    driver's `events` would be silent but for those WARNINGs. The consequence, from the code and
    not read further: the retries' pause grows to the seam's 60 s and holds there, no pod is
    renewed at its container's end, and a twin's pass runs at the loop's resync alone. A
    `KubeFailed` raised out of the watch would have been as silent: `events` catches whatever its
    watch raises, logs one WARNING and watches again.
- **The renewal's deletion.** Under the role, `delete_pod` deleted a pod in a twin's namespace,
  which the renewal ([D-070](decisions.md#d-070)) and the hot-add rely on.
- **The Lease** was read by `KubeLeases("fylgja-core")`, in the client's default namespace, the
  service account's: `fylgja`. Under the Role `fylgja-core-lease`:
  - it was read absent (None), created, read, replaced, released (holder empty, transitions 0)
    and read;
  - a create of another name, `fylgja-core-reading`, was allowed, and its read refused, `403 get
    leases`: `get` and `update` are confined to the core's Lease by name.
  - **`create` cannot be confined by name.** A Role whose one rule gave `create`, `get` and
    `update` on `fylgja-core` by name refused the create of `fylgja-core` itself, `403 create
    leases`, as it refused the create of `fylgja-core-reading`.

  Each Lease was deleted by `kubectl` after its run.
- **What the role refuses.** Each was refused 403 at the cluster scope: `list nodes`; `list
  secrets` across every namespace; and the create of a ClusterRoleBinding, sent as a server dry
  run.
- **A Lease's name**, the API's rule against `config.py`'s (`_lease`). Server dry runs from the
  development host created a Lease named by 63 characters, by 64, by a 64-character label then
  `.b`, and by 253; one of 254 was refused, `must be no more than 253 characters`, as the pattern
  refuses it. Neither holds a label of a Lease's name to 63 characters. No name the pattern
  accepts was refused.
- **The token's rotation, and an exec's handshake across it.** lightkube's client made from a
  service account authenticates by `BearerTokenFileAuth` (`lightkube/config/client_adapter.py`):
  it reads the token file at its first request, sends that token until a response is 401, then
  reads the file again and sends the request once more. The WebSocket upgrade of an exec is httpx2's
  `client.stream("GET", …)` and goes through the same flow. In the pod, three clients were made
  and each answered a `get` and an exec on the first token. The script then waited for the token
  file to change and the first token's `exp` (decoded in the pod, never printed) to pass, and
  asked again with the same clients. Whether a call met a 401 was read from its client's cached
  token (compared by digest), which changes only then. Two runs:
  - **The kubelet's new token was issued 541 s and 545 s after the first** (their `iat`), each of
    600 s (`exp` less `iat`), 55–59 s before the first expired; the file held it within the 2 s
    the script read it at.
  - **11 s past `exp`, the first token was still accepted.** Every call answered on it and no
    client read the file again: the API server allows an expired token some leeway. Its length,
    between 11 s and 91 s (the bullet below), and what sets it were not read.
  - **91 s past `exp`, it was refused, and every kind of call followed the rotation.** The client
    that asked in the brief's order had its `get` refused 401 and sent again on the new token,
    answering in 0.03 s; its exec then answered on the new token in 0.17 s, and a watch opened
    anew delivered the pod `ADDED`. **An exec as a client's first call since, its handshake
    refused 401, read the file again and was upgraded, answering in 0.17 s.** So was a
    watch opened anew as a client's first call (0.02 s). `LightKube.exec` needs nothing of its
    own across a rotation.

---

## Versity S3 Gateway v1.10.0

`ghcr.io/versity/versitygw:v1.10.0` under Docker 29.8.1 on the development host, its
`posix` backend over a directory, one process holding 12 MiB. Read with SigV4 signed by
hand over httpx 0.28.1, path-style. *(2026-11-05)*

- **A bucket name** shorter than three characters is refused, `400 InvalidBucketName`.
- **Create only if absent.** A put with `If-None-Match: *` answered 200 on a key that did
  not exist and `412 PreconditionFailed` on one that did, leaving it as it was.
- **Replace only if unchanged.** A put with `If-Match` answered 200 at the object's ETag and
  412 at an earlier one; on a key that does not exist it answered `404 NoSuchKey`. The ETag
  is the body's MD5 in double quotes, and is matched with or without them.
- **One winner.** Of 32 puts started together, five rounds each: with `If-None-Match: *` on
  one new key, one answered 200 and 31 answered 412; with `If-Match` at one ETag, the same.
  The object read back was the winner's each time.
- **A conditional delete** answered 412 at an earlier ETag, the object kept, and 204 at the
  current one. A delete of a key that does not exist answers 204.
- **`ListObjectsV2`** with a `prefix` answered keys in order across pages (`max-keys` 5,
  twelve keys, three pages); `start-after` answered the keys after the one named.
- **An object is a file** under `<directory>/<bucket>/<key>`. After a restart of the gateway
  an object kept its ETag, and both conditions held as before.
- An unsigned request is `403 AccessDenied`; a put to a bucket that does not exist is `404
  NoSuchBucket`; a body of 8 MiB was accepted in one put.

**fylgja-core, phase 6: the object store against it** *(Docker 29.8.1, httpx 0.28.1, 2026-11-05)*

The live module `core/tests/live/test_object_store_live.py` runs the gateway with this line,
two keys made for the run in Docker's own environment, from which it reads each `-e NAME`:

`docker run -d --name fylgja-versity-<8 hex> --user <uid>:<gid> -p 127.0.0.1:<free port>:7070 -e ROOT_ACCESS_KEY -e ROOT_SECRET_KEY -v <data directory>:/data ghcr.io/versity/versitygw:v1.10.0 posix /data`

- **The line.** The image's `--help` names the listen address (`:7070` by default) and the
  root keys' variables (`ROOT_ACCESS_KEY` or `ROOT_ACCESS_KEY_ID`, `ROOT_SECRET_KEY` or
  `ROOT_SECRET_ACCESS_KEY`). `posix --help` gives `--object-lock-mode`, "lock mode for
  conditional object publishes", `flock` unless set. Under `--user` the gateway ran, and the
  module removed its data directory with the container. It answered a listing 0.46–1.10 s
  after `docker run`, and one signed `PUT /fylgja-live` made the bucket, answered 200.
- **The store contract passed whole**, each case under a prefix of its own in the one bucket:
  among them `a`, `a-b` and `a0` listed by name, and `configs/a b+c=é~x.cfg` filed and read
  back the same.
- **Each compare-and-set raced by 32 stores**, each with its own client and its own lock and
  no Lease between them, behind one barrier, five rounds each. Every round of three runs
  answered alike:

  | Raced | Answered | Read back |
  |---|---|---|
  | `create_twin` of one name | 1 accepted, 31 `Conflict` | the winner's record |
  | `update_twin` at revision 1 | 1 accepted, 31 `Conflict` | the winner's generation, at revision 2 |
  | `create_run` of one id | 1 accepted, 31 `Conflict` | the winner's run alone, by `list_runs()` and by its twin |
  | `update_run` from `queued` | 1 accepted, 31 `Conflict` | the winner's run, `running` |
  | `append_event` to one run | 32 accepted, numbered 1 to 32 | `events` in order, each the event its writer was answered |
  | `put_bundle` of one id | one True, 31 False | the whole bundle, by each of the 32 stores after its answer |
  | `delete_twin` at revision 1 | 1 accepted, 31 `NotFound`, no `Conflict` | the twin gone |

  Where the store raises an unsettled refusal (a run's marker, a bundle's file or manifest,
  an event) none was raised: each refusal the gateway gave there was a 412.
- **The edges**, each held equal to the fake endpoint's answer to the same call:
  - A delete with `If-Match` of a key that does not exist is `404 NoSuchKey` (without a
    condition it is 204, above). The fake answered 204 until this reading, and now answers as
    the gateway does; the store reads it as `NotFound`.
  - A put signed 20 minutes behind is `403 RequestTimeTooSkewed`, and nothing is written. The
    window itself was not read.
  - A start with a wrong secret key is `403 SignatureDoesNotMatch` at the proof's first put;
    the error holds neither key.
  - A start against a bucket that does not exist is `404 NoSuchBucket` at the proof's first
    put: an `S3Error`, not `Unconditional`.
- **A listing in pages of five** (`S3(…, page=5)`) over twelve events: the five after event 7
  came in one page, sent with `start-after` and not marked truncated; the ten after event 2 in
  two, `start-after` then `continuation-token`; all twelve in three.
- **A continuation token is the last key of its page**, as it stands. The one after
  `configs/a b+c=é~x.cfg` held its space, `+`, `=`, `é` and `/`; sent percent-encoded (`%20`,
  `%2B`, `%3D`, `%C3%A9`, `%2F`), it was signed as sent and answered.
- **After `docker restart`** the gateway answered a listing again in 1.60–1.71 s, and a new
  store read a twin written before and replaced it at the ETag it read.
- **Wall time** through the store, five of each in each of three runs: `open`, the proof's
  six requests on a new client, medians 21.2–22.9 ms (20.2–83.8); one `append_event`, a get, a
  listing and a put, medians 10.1–11.3 ms (9.6–25.4); `list_twins` over 20 twins, a listing
  and 20 gets, medians 87.0–103.7 ms (68.9–176.2). That is 3.5–5 ms a request.
- The module passed alone, 61 tests in 55.7 s and 60.2 s, after a first run that failed only on
  the conditional delete of a missing key, where the fake differed.

**fylgja-core, phase 6: a bucket made by `mkdir`, and the image's entry point** *(Docker 29.8.1,
2026-11-07)*

The base's StatefulSet (`deploy/versity.yaml`) makes its bucket with an init container of the
gateway's image, `command: ["mkdir", "-p", "/data/fylgja"]`, and starts the gateway with `args:
["posix", "/data"]`. Read on the development host through the live module's helpers and its
`docker run` line (above), with a directory made under the data directory before `docker run`
in place of the signed `PUT /<bucket>`, by the user the gateway then ran as (`--user`), as the
init container is; three runs.

- **A directory made before the gateway starts is a bucket.** `ObjectStore.open` over the bucket
  `fylgja` with no prefix, as the core opens `s3://fylgja`, proved the endpoint in each run, in
  36.3, 31.9 and 36.3 ms. In the second and third runs a listing of the bucket after the proof
  answered no key, and a bucket no directory was made for answered `404 NoSuchBucket` at the
  proof's first put, on the same gateway.
- **What it wrote was under the data directory**: `.vgwlocks/<64 hex>/<2 hex>` beside the bucket,
  and `fylgja/.sgwtmp`. `docker diff` of the container (third run) listed only the mount point
  `/data`: nothing of the image's own filesystem was written.
- **The entry point** is a script, `/usr/local/bin/docker-entrypoint.sh`, read from its layer of
  the image, not run: given arguments it runs `exec /usr/local/bin/versitygw "$@"`, so a pod's
  `args` are the gateway's own and the gateway is the container's process; given none, it builds
  them from `VGW_BACKEND` and the variables beside it. The image's first layer is
  `alpine-minirootfs-3.24.3`, and it sets no user, so it runs as root unless told otherwise.
- **`mkdir` is in the image**: `docker run --rm --entrypoint mkdir
  ghcr.io/versity/versitygw:v1.10.0 -p /tmp/x` exited 0.
- The gateway answered a listing 0.84, 0.53 and 0.79 s after `docker run`. As user 10001 on a
  `local-path` volume, on the cluster, it is not read here.

**fylgja-core, phase 6: the gateway on the cluster** *(k3s v1.37.1+k3s1, local-path, 2026-11-07)*

The base's StatefulSet `versity`, read in its pod (k3s's section, "the core as a pod", holds what
the core did with it).

- **As user 10001 on a `local-path` volume, its root read-only**: `id` reads `uid=10001
  gid=10001`; `/data` is the claim `data-versity-0` (`local-path`, 1 GiB), ext4 mounted `rw`, its
  directory `drwxrwxrwx` and root's, as the provisioner makes it, so the init container's `mkdir -p
  /data/fylgja` as 10001 made the bucket; under it `.vgwlocks` and `fylgja` (`.sgwtmp` and the
  store's prefixes) are 10001's. `/` is an `overlay` mounted `ro`: a `touch` in `/`, `/tmp`, `/var`
  and `/home` answered `Read-only file system`, in `/root` `Permission denied`. **It writes nothing
  but under `/data`**: over 9395 requests its log holds no error, every answer 200, 204, 404 or
  412.
- **Scaled to none and back**, its pod was gone 3.1 s after the scale and Ready 2.9 s after the
  scale back, on its claim, the bucket and every object there.
- **Its process cannot be stopped from inside its container**: `kill -STOP 1` by `kubectl exec`
  answered `can't kill pid 1: Permission denied`.

---

## Versity S3 Gateway v1.12.0

`ghcr.io/versity/versitygw:v1.12.0` (index `sha256:6c597c8e9f7a…`) under Docker 29.10.1 on the
development host, read by the live module `core/tests/live/test_object_store_live.py` with the
`docker run` line of v1.10.0's section, in the live tier's run on Python 3.14. *(2026-12-23)*

- **What the store rests on is answered as v1.10.0 answered it.** The module's 61 tests passed
  unchanged: the store contract whole, and each race of v1.10.0's table, 32 stores and five rounds
  each, answered as its row says, with no unsettled refusal raised.
- **The edges are the same**, each held to the fake endpoint's answer: a delete with `If-Match`
  of a key that does not exist is `404 NoSuchKey`; a put signed 20 minutes behind is `403
  RequestTimeTooSkewed`; a wrong secret key is `403 SignatureDoesNotMatch`; a bucket that does
  not exist is `404 NoSuchBucket`.
- **Pages and the continuation token** are as before: `start-after` then `continuation-token`,
  the token the last key of its page as it stands.
- **After `docker restart`** it answered a listing again in 1.72 s, and a twin written before was
  read and replaced.
- **Wall time**, five of each: `open` median 24.0 ms (23.2–25.0), one `append_event` 11.5 ms
  (11.1–11.7), `list_twins` over 20 twins 102.1 ms (101.6–107.3).
- **The whole live tier** passed under Docker 29.10.1 (client and server, by `docker version`):
  167 passed and 1 skipped in 3601 s.
- **kubectl v1.37.3** answers kustomize v5.8.1 to `kubectl version --client`, and renders the base
  under `deploy/` byte for byte as 1.37.2 does.

**On the cluster, over data v1.10.0 had written** *(k3s v1.37.1+k3s1, `local-path`, 2026-12-23 to
24)*: with the deployed core at none, the StatefulSet's two images were set to v1.12.0 and nothing
else.

- **The data stayed**: 21,571 entries under `/data` before the move and after it, and the core
  started on them.
- **The conformance suite passed** but for `test_many.py`, which was not run: 48 passed and 1 skipped
  in 3734 s. The gateway did not restart, and answered 56,991 requests 200, 37 204, 102 404 and 144
  412, and none otherwise.
- **Going back** to v1.10.0 over data v1.12.0 has written was not read.

---

## uvicorn 0.54.0, Starlette 1.9.0 and Python 3.14.4's `ssl`

Read from their source in the core's venv, with OpenSSL 3.5.5, and held by the pure tier's
`core/tests/test_server_main.py`, which runs `fylgja-core-server`'s `_Server` in a thread on the
development host. *(2026-11-06)*

- **A server's start and stop.** `Server._serve` awaits `startup`, then `main_loop` unless
  `should_exit` is set, then `shutdown` once `started` is, so a subclass's `startup` and
  `shutdown` run at every start and at every stop that follows one. A lifespan that fails at
  startup is `sys.exit(3)` raised from `startup` (`server.py`, line 118) before `started` is
  set: `shutdown` is not called. `main_loop` reads `should_exit` every 0.1 s.
- **`force_exit` skips the waits, not `shutdown`.** Set with `should_exit`, `Server.shutdown`
  still closes the listeners, asks each connection to shut down and sleeps 0.1 s; then it skips
  its waits for open connections and tasks, and the lifespan's shutdown (line 310). It still
  awaits each asyncio server's `wait_closed()` (line 329), within `timeout_graceful_shutdown`,
  which on Python 3.14 waits until every connection has dropped
  (`asyncio.base_events.Server.wait_closed`): a watch held open holds it until its stream ends,
  and a request in flight until its response is done. With a 3 s request in flight, a server so
  stopped began the loop's stop 2.99 s after losing its Lease, and the request answered 200 (Task
  3's review, a probe in the pure tier), so a lost Lease is not left to uvicorn's shutdown (below).
- **After a forced exit the lifespan's task is cancelled as `asyncio.run` closes the loop**, still
  waiting for its shutdown. Starlette's `Router.lifespan` catches the cancellation, runs the
  application's lifespan to its end (the loop's `stop()` in its `finally`), and sends
  `lifespan.shutdown.failed` carrying the traceback (`routing.py`, line 667), which uvicorn logs
  at ERROR on `uvicorn.error`: one line whose message is the traceback of a `CancelledError`.
  So `fylgja-core-server` runs the lifespan's shutdown itself wherever `force_exit` made uvicorn
  skip it, bounded by 2 s (`LOST_STOP_S`): at the loss of its Lease, before uvicorn's shutdown,
  and after a second Ctrl-C, before the Lease is released. The loop stops through its own
  `stop()`, at the cost the loop's close would have had, since that stop only cancels, and
  nothing is logged as failed. Only a stop that does not end within the bound leaves the
  lifespan's task to the loop's close, and the traceback with it; the pure tier holds both.
- **A loop's stop that raises does not raise from `LifespanOn.shutdown`.** Starlette sends
  `lifespan.shutdown.failed` carrying the traceback, uvicorn logs it at ERROR (`on.py`, lines
  128-134) and then "Application shutdown failed. Exiting." (line 73), and the call returns. The
  core's bound therefore warns of a stop that did not end, never of one that raised.
- **What holds a request, and how one cut ends quietly.** The protocol is `H11Protocol` and the
  event loop asyncio's: the core's `_config` names `http="h11"` and `loop="asyncio"`, so an
  installed httptools or uvloop, which `"auto"` would take (`protocols/http/auto.py`,
  `loops/auto.py`), is never picked. An upgrade of uvicorn must read these again.
  - `server_state.connections` holds each connection's protocol, added in `connection_made` and
    discarded in `connection_lost` (`h11_impl.py`, lines 92-108). `server_state.tasks` holds each
    request's task, `RequestResponseCycle.run_asgi`, removed when it is done (lines 250-260).
  - A request task cancelled: `run_asgi` catches the `CancelledError` as any `BaseException`,
    logs "Exception in ASGI application" with its traceback at ERROR, and answers 500, or closes
    the transport where the response has begun (lines 409-420). The core's `_Faults` catches
    `Exception` alone, so this is what a cancelled request does with no layer of the core's.
  - A connection's transport aborted: `connection_lost` runs on a later turn of the event loop
    (one `call_soon` over TCP, two under TLS) and sets the cycle's `disconnected`. From then
    `receive()` answers `http.disconnect`, and an application that returns, having answered
    nothing, is neither answered nor logged: both of `run_asgi`'s later branches test
    `disconnected` (lines 421-433).
  - So at the loss the core closes each listener and aborts every connection it accepted (next
    bullet), aborts every connection uvicorn holds, and then cancels every request; its
    outermost layer, `_Cut`, takes that cancellation alone, once lost: it awaits
    `http.disconnect` and returns, however many turns `connection_lost` takes. Read by a probe
    (a script outside the tree) on uvicorn 0.54.0 and h11 0.16.0, over HTTP and over TLS, 40 runs
    each, with a route held open, a route that would write once the loss was set and a stream in
    flight. In every run nothing was logged at WARNING or above, nothing was written, and each
    client's call failed with `RemoteProtocolError`. The same cancellation with no loss set gave
    500s and one "Exception in ASGI application" ERROR each, as without the layer.
- **What a listener holds that uvicorn does not yet** (Python 3.14.4's `asyncio`,
  `base_events.py` lines 275-360, `selector_events.py` lines 167-262 and 770-799).
  - A transport attaches to its `Server` as it is made (`Server._attach`, from
    `_SelectorTransport.__init__`). It is made by `_accept_connection2`, a task the accept
    starts, a turn after the accept. Under TLS the transport attached is the raw socket's,
    made before the handshake, and uvicorn's protocol has `connection_made` only once the
    handshake is done.
  - `Server.close()` stops the accepts and leaves those connections open; `Server.abort_clients()`
    (Python 3.13 on) aborts every transport attached, a TLS one in its handshake and a client
    that never sends its ClientHello among them.
  - A connection accepted before the close whose transport is made after it fails `_attach`'s
    `assert self._sockets is not None`: it is never served, and its socket closes only when the
    half-made transport, which sits in a reference cycle, is collected or the process ends (a
    `ResourceWarning`, "unclosed transport", and a `TypeError` from its deallocator on stderr):
    dropped, though not under `python -O` or `PYTHONOPTIMIZE`, which strip the assert, where it
    was served and its write answered 200 a few milliseconds after the cut; so the server refuses
    to start optimised (`server.optimised`).
  - So the core, at the loss, closes each listener and calls its `abort_clients()`. The pure tier
    holds it: a client whose TLS handshake ended after the loss was dropped and its `POST` wrote
    nothing, where without `abort_clients()` it was answered 200; a client that connected and
    sent nothing let the lost server end within 1 s, where without it the server waited out
    `GRACE_S` and logged an ERROR.
  - A loss during the lifespan's startup leaves no such window here. `Server.start_serving`'s
    `sleep(0)` queues uvicorn's startup ahead of the listener's first accept in the same turn of
    the loop, and the shutdown that follows closes the listener before any further await,
    cancelling that accept. The pure tier's test of it served no request with the core's second
    drop in `startup` and without it, so that drop is a guard.
- **TLS.** With `ssl_certfile` and `ssl_keyfile`, `Config.load()`, which `_serve` calls before
  `startup`, makes the context by `ssl.SSLContext(PROTOCOL_TLS_SERVER)` and
  `load_cert_chain(certfile, keyfile)`, `verify_mode` `CERT_NONE`, and `startup` serves each
  socket passed in `sockets` with it. So served, the core answered `/v1/version` over TLS,
  verified against its self-signed certificate, and a plain HTTP request to the same port had
  no answer.
- **What a pair or a CA bundle that does not load raises.** `load_cert_chain` on a file that is
  no certificate raises `ssl.SSLError` with no `reason`, its message `[SSL] PEM lib
  (_ssl.c:4160)`; with the key of another certificate, `ssl.SSLError` `KEY_VALUES_MISMATCH`; on a
  file missing, `FileNotFoundError`. `ssl.create_default_context(cafile=…)` on a file holding no
  certificate raises `ssl.SSLError` `NO_CERTIFICATE_OR_CRL_FOUND`, and on a file missing
  `FileNotFoundError`. None of them carries the path or what the file holds.
- **An encrypted key.** `load_cert_chain` with no `password` makes OpenSSL ask for one: it wrote
  "Enter PEM pass phrase:" twice with no terminal and then raised `OSError` `Invalid argument`;
  with a terminal it waits for input, and uvicorn's load would ask again. A `password` callable
  is not called for a key that is not encrypted, and for one that is, what it raises propagates
  unchanged, so the core's check raises its own and names `FYLGJA_TLS_KEY`. An empty password
  instead raises `[SSL] PEM lib`, the same as a file that is no key.

---

## httpx 0.28.1, httpcore 1.0.9 and Python 3.14.4's `ssl`: a client's trust

Read from their source in the core's venv, with OpenSSL 3.5.5, and by a probe (a script outside
the tree) of a server on loopback serving `core/tests/tls.py`'s self-signed certificate, on the
development host; held by the pure tier's `core/tests/test_client.py`. *(2026-11-06)*

- **What httpx trusts.** `verify=True`, its default, is a context made from certifi's bundle
  (`certifi.where()`), or from `SSL_CERT_FILE` or `SSL_CERT_DIR` only where `trust_env` is set
  (`_config.py`, `create_ssl_context`); an `ssl.SSLContext` given as `verify` is used as it is.
  A client given a `transport` sends through it, and its `verify` is not read. So the core's
  client makes its trust itself: the CA file named, or `ssl.create_default_context()`, the
  system's.
- **A CA file it cannot use.** `ssl.create_default_context(cafile=…)` raises an `OSError` for
  each: `FileNotFoundError` for a file missing, `PermissionError` for one it may not read,
  `IsADirectoryError` for a directory, and `ssl.SSLError`, itself an `OSError`,
  `NO_CERTIFICATE_OR_CRL_FOUND` for a file of prose, of binary bytes or empty, and `[X509] PEM
  lib` for a certificate block cut short. None carries the path or what the file holds.
- **A certificate that fails verification** is `httpx.ConnectError`, on a request and on a
  stream's open alike, under the system's trust and certifi's. Its `__cause__` is
  `httpcore.ConnectError`, which httpcore's `map_exceptions` raises `from` the `ssl` error and
  its pool raises again `from None` (`_sync/connection_pool.py`, line 256): that clears its
  `__cause__`, and the `ssl.SSLCertVerificationError` is its `__context__` alone. The error's
  `verify_message` names the fault and holds neither the certificate nor a header: for the
  self-signed certificate under either trust, `self-signed certificate` (`verify_code` 18); with
  its CA trusted and the host named `localhost`, which the certificate does not hold, `Hostname
  mismatch, certificate is not valid for 'localhost'.` (62). `ssl` sets both attributes on the
  error it raises; one made by hand carries neither.

---

## The core's image

`make image` and `make imagecheck` on the development host, Docker 29.8.1 with buildx v0.37.1
(its `docker` driver), from the `Dockerfile` at the root. *(2026-11-06)*

- **The base.** `python:3.14.9-slim`, whose index `docker buildx imagetools inspect` read as
  `sha256:35caba83af2fe6da9a5d922f9b0156f21d1246a48278c58a08bd253303ba42e8`, each platform's
  manifest annotated `3.14.9-slim-trixie` and built 2026-10-21 on `debian:trixie-slim`. Inside
  the image `python --version` is 3.14.9, whose `pydoc_data/topics.py` was generated "as part of
  the release process" on 2026-10-21, 16 days before it was pinned. 3.14.10's, generated
  2026-10-25, was 12 days old, under the two weeks every pin keeps (CONTRIBUTING.md).
- **The image** is 284 MB on disk and 68 MB of content (`docker images --tree`), for
  linux/amd64. Its build context, `.dockerignore`'s allow-list, was 886.70 kB when first sent;
  BuildKit sends only what changed after.
- **The build** took 57.4 s cold, its base pulled and the wheel's dependencies fetched from PyPI
  (59.7 s on 3.14.10's base), and 0.8 s cached, each step `CACHED`.
- **As run** it is `uid=10001 gid=10001`, `HOME=/`. Given only `FYLGJA_STORE=/tmp/store` and
  `FYLGJA_TOKENS=/nonexistent`, it made its store under `/tmp`, owned by 10001, and exited 2 with
  one line on stderr, the token file's refusal. The venv, the packages and `/` are not writable
  to it.
- **What it installed**, `pip freeze --all` in its venv, so two builds of one commit can be
  compared. Only the core's own dependencies are pinned (`core/pyproject.toml`); the rest are
  resolved as it builds: anyio 4.16.0, attrs 26.1.0, certifi 2026.10.23, cffi 2.1.1, click 8.5.1,
  cryptography 50.0.2, dictdiffer 0.10.0, fylgja-core 0.0.0 (the wheel), grpcio 1.84.0, h11
  0.16.0, h2 4.4.1, hpack 4.2.0, httpcore 1.0.9, httpcore2 2.16.0, httpx 0.28.1, httpx2 2.16.0,
  hyperframe 6.1.0, idna 3.20, jsonschema 4.26.0, jsonschema-specifications 2025.9.1, lightkube
  1.0.1, lightkube-models 1.37.0.8, msgspec 0.22.0, pip 26.2.2, protobuf 7.36.2, pycparser 3.12,
  pygnmi 0.8.15, PyYAML 6.0.3, referencing 0.37.0, rpds-py 2026.9.1, starlette 1.9.0, truststore
  0.10.5, typing_extensions 4.16.0, uvicorn 0.54.0, wsproto 1.3.2.
- **Built by uv 0.12.23** *(Docker 29.8.1, buildx v0.37.1, 2026-11-15)*. The build stage copies
  `/uv` from `ghcr.io/astral-sh/uv:0.12.23`, whose index `docker buildx imagetools inspect` read as
  `sha256:61d393e44e249f2e4b526b6c7ddcecce245946826e608e11c93ad4f5bba55b21` (linux/amd64 and
  linux/arm64, each with an attestation manifest), the image built 2026-10-03 with entry point
  `/uv`; the base's index was read again, the digest above unchanged. The build, `make image`,
  took 29.5 s with the base's layers on the host and the uv image pulled by it, and 0.9 s cached.
  The image is 266 MB on disk and 64.1 MB of content (284 MB and 68 MB built by pip), and
  `make imagecheck` passed on it.
  - **What it installed**, `importlib.metadata` in its venv: the 33 distributions of the bullet
    "What it installed" at the same versions, `pip` 26.2.2 not among them and PyYAML 6.0.3 and
    fylgja-core 0.0.0 as before; no other difference. `readlink /opt/fylgja/venv/bin/python` is
    `/usr/local/bin/python3`; the venv's `bin` holds no `pip`, and `command -v uv` in
    the final stage found nothing (next bullet).
  - **The base holds pip.** In the final stage `command -v uv` found nothing, but `command -v pip`
    found `/usr/local/bin/pip`, and `/usr/local/bin/python3 -m pip --version` answered pip 26.2.2
    from `/usr/local/lib/python3.14/site-packages/pip`: the base image's own, which the
    `Dockerfile` does not install or remove.
  - **Bytecode.** The venv holds 835 `.pyc` files, 61 under `fylgja_core`; its directory is not
    writable to 10001 (`touch` answered `Permission denied`), `id` printed `uid=10001 gid=10001`.
  - **The entry point's refusal**, with `FYLGJA_STORE=/tmp/store` and
    `FYLGJA_TOKENS=/nonexistent`, three runs by `docker run --rm`, each exited 2 with the token
    file's refusal as one line: 3.10, 3.30 and 3.75 s, the container's start and removal included.

- **The server is the container's PID 1, which ignores a signal it has no handler for.** In the
  image `python` as PID 1, its SIGTERM handler `SIG_DFL`, went on after
  `signal.raise_signal(SIGTERM)`. So the server installs its own: the console script's
  (`server/entry.py`) once the interpreter has started it, 0.14 to 0.16 s after the process
  starts in the image (the re-review's reading; a SIGTERM in that window is still dropped), then
  `main`'s (`server/__main__.py`).
  - uvicorn 0.54.0's `Server.capture_signals` replaces SIGINT's and SIGTERM's handlers by
    `signal.signal` while it serves, puts back the ones it found once `_serve` has returned, and
    then raises each signal it caught again, the last first (`server.py`, lines 332-349). Python
    3.14's `asyncio.Runner.run`, in the main thread with Python's own SIGINT handler, takes SIGINT
    by cancelling its task, then raises `KeyboardInterrupt` (`runners.py`, `_on_sigint`).
  - Serving, with a directory store under a tmpfs on `/tmp`, a token file and `FYLGJA_LISTEN` on
    loopback, the image of the commit before the server had its handler stopped gracefully on
    `docker kill --signal=TERM` and exited 0: uvicorn's raise again was ignored. With the handler
    the same run exited 143 0.71 s after the kill, `stopped by SIGTERM` its last line, no
    traceback.
  - **SIGTERM during the import of the server is taken by the console script.** The import of the
    server's modules takes 2.06 s inside the image, all of it before `main` runs. With `main`'s
    handler alone, SIGTERMs sent up to 1.9 s into a start were dropped and the start ran on. The
    console script, `fylgja-core-server`, now imports `signal` alone, installs a handler that exits
    143, and only then imports the server. Sent to the serving start above, SIGTERM at 0.3, 1.0
    and 1.9 s after `docker run -d` returned exited 143 within 0.28-0.50 s, nothing logged, three
    runs each; at 2.3 s `main`'s handler took it (143, `stopped by SIGTERM` its one line), and at
    3.0 s uvicorn's graceful stop (143). None hung.
  - **A signal handler's exception is dropped inside a weakref callback** *(Python 3.14.4 on the
    development host, 2026-11-18)*. CPython runs a pending signal handler at its next check, and
    that may fall inside a weakref callback: the one `_get_module_lock` gives each module lock
    (`importlib/_bootstrap.py`, its `cb`, line 448), which runs as an import ends, among them. An
    exception the handler raises there is printed ("Exception ignored while calling weakref
    callback") and dropped. In a sweep of the console script under ten busy loops, SIGTERM sent
    0.10 to 0.80 s into a start, 1 of 284 starts went on to serve: the console script's
    `SystemExit(143)`, raised in that callback, printed as ignored. Read deterministically, each
    in a child of its own: a handler run by `signal.raise_signal(SIGTERM)` inside a `weakref.ref`
    callback that raised `SystemExit(143)`, or `KeyboardInterrupt`, was printed as ignored, and
    the child printed its next line and exited 0; one that called `os._exit(143)` ended the child
    there, 143, nothing after it printed; `SystemExit(143)` raised outside any callback exited 143.
    So the console script's handler exits by `os._exit`, and the start reads the flag `main`'s
    handler sets before it raises (`server/__main__.py`). `uvicorn.loops.asyncio` (uvicorn
    0.54.0) is not imported with the server's modules: `Server.run` imports it, by
    `Config.get_loop_factory`, before `asyncio.run` gives the runner SIGINT. After the change the
    same sweep, 284 starts, another task's load perhaps on the host as well, none hung: 283 exited 143, nothing printed, and one, sent at 0.10 s
    before the console script caught SIGTERM, ended by the signal's default action (-15).
  - **In a pod on the cluster a process may not signal itself** *(k3s v1.37.1+k3s1, containerd
    2.3.4-k3s1, 2026-11-07)*. A signal a process sends itself is refused: in an exec in the core's
    pod, `signal.raise_signal`, `os.kill(os.getpid(), …)` and `signal.pthread_kill` of its own
    thread each raised `PermissionError` 13, `EACCES`. The pod's processes run under the AppArmor
    label `cri-containerd.apparmor.d//&unconfined (enforce)`, the container's profile stacked;
    under Docker 29.8.1 on the development host the image's label is `docker-default (enforce)`,
    and `raise_signal` answered, with `--cap-drop ALL`, `--read-only` and `no-new-privileges` too.
    The stacked label is the likely cause; the refusal's cause was not read (the kernel's log of an
    AppArmor denial was not looked for). So uvicorn's raise again of the SIGTERM it caught, once it
    had stopped gracefully and released the Lease, raised out of `main`: the image
    `0be0fdbacebd`'s pod, deleted, exited 1 with a traceback, not 143. The server now takes that
    refusal, a `PermissionError`, as a raise that reached no handler (`_Server.capture_signals`),
    and exits by the signal it caught; any other `OSError` there is raised.
- **Its Python is not the development host's**, on which the facts above on Python 3.14.4's
  `asyncio` and `ssl` were read. Compared by their syntax trees, what the cut at a lost Lease rests
  on is the same in 3.14.9: `Server`'s `_attach` (its assert), `close`, `abort_clients` and
  `wait_closed`; the accept path (`_accept_connection`, `_accept_connection2`); and the
  transport's `__init__`, `abort`, `_force_close` and `_call_connection_lost`. 3.14.9 differs
  elsewhere, among it: `Server.serve_forever`, which uvicorn does not call, closes its clients
  when cancelled; and a socket transport's write path calls `_call_connection_lost` once at most.
  Its `sslproto.py` is 3.14.4's. The pure tier runs on the host's interpreter, so it holds none of
  this for the image.
  - **Read in a pod** *(k3s v1.37.1+k3s1, 2026-11-07)*. The image `fylgja-core:73c2f149ef62`, run
    as the pod `reading` (the block "From inside a pod, under the core's service account"), is
    Python 3.14.9, and its asyncio still holds the line the cut rests on: `Server._attach`'s
    `assert self._sockets is not None`, at `base_events.py` line 297, the line it holds in the
    host's 3.14.4.
- **The commit the image is built at** *(Docker 29.8.1, uv 0.12.23, 2026-11-15)*. The Dockerfile's
  build stage takes `ARG FYLGJA_BUILD_COMMIT`, with no default, before the wheel's build; `make image`
  passes `--build-arg FYLGJA_BUILD_COMMIT=$(COMMIT)`, the full HEAD with `-dirty` where `git status
  --porcelain` prints anything. Read once, at `5949003` with the change uncommitted:
  - `docker image inspect` of `fylgja-core:5949003a641a-dirty`: `Config.Env` is `PATH`,
    `PYTHON_VERSION`, `PYTHON_SHA256` and `FYLGJA_PACKAGES` and no `FYLGJA_BUILD_COMMIT`: the final
    stage's `Config.Env` does not hold it.
  - the build stage's `RUN` did see it: `fylgja-core --version` and `fylgja-core-server --version`
    in that image each printed `<program> 1.0.0rc1 (commit 5949003a641aba277c092e2a0c23549b31f52254-dirty)`,
    the tag's twelve characters and `-dirty` where the tag has it (`make imagecheck`'s `check_build`
    holds this).
  - built with no argument (`docker build` alone), `fylgja-core-server --version` printed `1.0.0rc1
    (commit unknown)`. The reason is inferred, not read: `.dockerignore`'s allow-list names no `.git`, so
    the build's git is taken to find no repository (whether the image has a `git` was not looked for).
- **The packages in the core's wheel, in an image and outside the tree** *(Docker 29.8.1, uv 0.12.23, 2026-11-15)*.
  `core/setup.py`'s `CORE_PACKAGES = ("psp", "probes")` copies each directory's `*.yaml` to
  `fylgja_core/shipped/<name>/`; the Dockerfile's build stage copies `psp` and `probes` to `/src/` and its final stage
  has no copy of either and no `ENV FYLGJA_PACKAGES`. Read once each, at `8129a6a` with the change uncommitted:
  - `make wheelcheck`, in a copy of `core/`, `formats/`, `psp/` and `probes/` (READMEs among them) built by
    `uv build --wheel`: the wheel's `fylgja_core/shipped/` held 3 files, the tracked YAML of `psp/` and `probes/`
    byte for byte and no README; in the extra's environment, outside the tree, `packages.shipped()` answered
    `<site-packages>/fylgja_core/shipped/psp` and `.../probes`, the same `find_spec` `schemas.formats_dir` rests on.
  - `fylgja-core-server` of that environment, started with `FYLGJA_STORE`, `FYLGJA_TOKENS`, `FYLGJA_LISTEN` on a free
    loopback port, no `FYLGJA_PACKAGES` and a stub `docker` that prints nothing and exits 0 first on `PATH`: its first
    answer of `GET /v1/version` came 1.4 s after the process began (one run), with the build the wheel holds;
    `three-node.json` was filed and its bundle built, 201; SIGTERM ended it with 143, inside 10 s.
  - `make imagecheck` of `fylgja-core:8129a6aac989-dirty`: `/opt/fylgja/psp` and `/opt/fylgja/probes` were absent,
    `FYLGJA_PACKAGES` was in no entry of `Config.Env`, and `packages.shipped()` in the image answered
    `fylgja_core/shipped/psp` and `.../probes` under the installed package, holding 3 files, the tracked YAML by name
    and bytes; with only `FYLGJA_STORE` and an unreadable `FYLGJA_TOKENS` the server exited 2 naming `FYLGJA_TOKENS`,
    so it had loaded the shipped packages first.
- **Pushed, by CONTRIBUTING.md's recipe as written** *(crane 0.22.1, Docker 29.8.1, 2026-11-07)*.
  Its first run, the image `fylgja-core:73c2f149ef62` to the cluster's registry, `<registry>`:
  - `crane auth login` with `--password-stdin`, `DOCKER_CONFIG` a new directory and the registry's
    CA trusted by `SSL_CERT_FILE` alone, wrote `config.json` there at mode `0600` under a umask of
    `0002`: crane makes it so, and the recipe needs no `chmod`.
  - `docker save -o` wrote a tarball of 68 MB at mode `0600`, holding an OCI layout (`oci-layout`,
    `index.json`, `blobs/`) beside Docker's `manifest.json`. `crane push` sent it in 2.2 s, 8
    blobs, as a Docker v2 schema 2 manifest of 7 layers: linux/amd64, user `10001:10001`, entry
    point `fylgja-core-server`.
  - The kubelet pulled it by the pull secret `fylgja-registry`, a `kubernetes.io/dockerconfigjson`
    Secret made from a file, in 10.1 s, at the digest pushed.

---

## SR Linux 24.7.1

**Booting** (one node, an otherwise idle host)

- From deploy start the container runs at 0.6 s and `sr_cli` answers at 2 s, which is
  **not** readiness; `clab deploy` returns at 12.4 s, and gNMI `:57400` opens and
  completes a TLS handshake at 15.2–15.4 s. *(2026-09-15)*
- One booted node holds about 1.57 GiB (cgroup `memory.current`, steady over a minute).
  *(2026-09-15)*
- **The chassis is the `7220 IXR-D2L`**, containerlab's default `type` for
  `nokia_srlinux`. Its front ports are `ethernet-1/1` to `ethernet-1/58`, beside `lo0` and
  `mgmt0`. A push naming `ethernet-1/99` is refused `invalid port 99, max is 58`, and one
  naming `ethernet-2/1` `invalid slot 2`, on that node alone. *(2026-09-19; 26.04, 2026-10-19,
  2026-10-20)* The port-99 refusal was re-exercised on 0.81.0, not the slot's.
  *(0.81.0, 2026-11-03)*
- The node's name for a port is `ethernet-1/1`, not containerlab's endpoint name `e1-1`:
  `set / interface e1-1 admin-state enable` is refused. *(2026-09-15)*
- Every LLDP adjacency forms before `clab deploy` returns, so a read after the twin is
  `ready` never waits for a neighbour. *(2026-09-19)*
- SR Linux writes to containerlab's node directory on its own
  (`clab-fylgja/<node>/config/gnoi/healthz/events/events.data` moves on every node), so a
  digest of the whole twin directory moves with nothing read. *(2026-10-03)*
- It boots on Ubuntu only once AppArmor allows its `rsyslogd`
  ([Ubuntu hosts](#ubuntu-hosts)). *(2026-09-30; 26.04, 2026-10-07, 2026-10-08)*
- **Under memory pressure its own `sr_cli` can segfault**, or refuse containerlab's
  post-deploy checkpoint, failing the deploy. *(2026-09-16, 2026-09-17; 26.04, 2026-10-27)* With about
  10.2 GiB available at a load of 5–6, one node's `sr_cli` segfaulted in containerlab's
  post-deploy (`python3.11` in the kernel log), containerlab cancelled the other two
  nodes' post-deploy and the deploy failed; the run after a rest passed.
  *(0.81.0, 2026-11-03)* CPU contention alone does it too: with 22 GiB available and the
  load at 33, another live tier booting six nodes beside it, `sr_cli` segfaulted in
  containerlab's post-deploy 31 s in (`Segmentation fault (core dumped)` in its bootstrap),
  the deploy failed at 65.9 s with rc 1, and `destroy --cleanup` left nothing. The run on a
  quiet host passed.
- **A node made anew boots the kind's baseline, not what it was pushed.** On clabernetes, an SR
  Linux node's pod deleted and made again by its Deployment came back with `ethernet-1/1` holding
  `admin-state` `enable` alone, where the create had pushed a description and subinterface 0: in
  three readings of three, and once before them (k3s's section, "the conformance suite on the
  cluster"). *(clabernetes 0.10.1, k3s v1.37.1+k3s1, 2026-11-07)* On containerlab a node stopped
  and started by `stop --node` and `start --node` came back the same, in four runs (containerlab's
  section, the phase 6 blocks). *(0.81.0, 2026-11-07)* So a managed node holds nothing of its push
  after a replacement until a restore pushes it again ([D-067](decisions.md#d-067)), and an
  unmanaged one holds the kind's baseline, as [D-048](decisions.md#d-048) and
  [D-023](decisions.md#d-023) assume.

**gNMI**

- gNMI listens in the management namespace: reach it from the host at the node's
  management address, or by name through containerlab's `/etc/hosts` entry, not from
  inside the container. *(2026-09-15)*
- The encoding must be set: gnmic's default JSON gets `Unimplemented` ("Only ASCII,
  PROTO/TYPED_VAL, JSON_IETF, … supported"), so a probe on the default never succeeds;
  `json_ietf` works. *(2026-09-15)*
- The paths: `/system/name/host-name`; `/system/information/version`
  (`v24.7.1-330-g38f237abfe`); `/interface[name=X]/admin-state`;
  `/system/lldp/interface[name=X]/admin-state`; and `…/neighbor`, whose `system-name` is
  the far node and whose `port-id` is the far port under the far node's own name
  (`port-id-type INTERFACE_NAME`). *(2026-09-19)*
- A leaf comes back as one update at the leaf. A subtree comes back as one update at the
  list entry, with the subtree inside its value, the update path's elements carrying
  module prefixes and the keys inside the value carrying none. *(2026-09-19)*
- An absent value is no update and no error: an uncabled port's neighbour, or a port the
  node lacks, gives `updates: []` with exit 0. *(2026-09-19)*
- **Through pygnmi 0.8.15**, verify's reader, in the four runs of
  `core/tests/live/test_verify_live.py`, three alone and one in the whole tier. *(0.81.0,
  2026-11-04)*
  - The dial that works: `gNMIclient(target=(address, 57400), username=…, password=…,
    insecure=False, skip_verify=True, gnmi_timeout=15)`, then `get(path=[…],
    encoding="json_ietf")`. pygnmi fetches the boot-time certificate itself
    (`ssl.get_server_certificate`, with no timeout) and overrides the target name with the
    certificate's names. It logs `ssl_target_name_override is applied, should be used for
    testing only!` at WARNING on every dial, through a stdout handler of its own.
  - **One notification per path asked**, in the order asked, its `prefix` null and each
    update's path carrying every element's module prefix. The host name is one update at
    `srl_nokia-system:system/srl_nokia-system-name:name/host-name`, `n1` on `n1`. An admin
    state is one at `srl_nokia-interfaces:interface[name=ethernet-1/1]/admin-state`, `enable`
    on every cabled port.
  - **A neighbour list comes back at the entry above the path asked**, as gnmic found:
    `/system/lldp/interface[name=ethernet-1/1]/neighbor` is answered by one update at
    `srl_nokia-system:system/srl_nokia-lldp:lldp/interface[name=ethernet-1/1]`, whose value is
    `{"neighbor": [ … ]}`. The list's one entry has unprefixed members: `id` and `chassis-id`,
    the far node's MAC (`chassis-id-type` `MAC_ADDRESS`); `system-name`, `n2`; `port-id`,
    `ethernet-1/1` (`port-id-type` `INTERFACE_NAME`); `port-description`, the far port's;
    `system-description`, `SRLinux-v24.7.1-330-g38f237abfe n2 …`; `capability`,
    `first-message` and `last-update`.
  - **No value is a notification with no `update` member**, and no error: a port cabled to a
    probe host (`ethernet-1/10`; the host speaks no LLDP), an uncabled port's neighbour
    (`ethernet-1/3`), and a port the chassis lacks (`ethernet-1/99`).
  - One node's Get of its 2, 5 or 9 paths, the dial and the certificate fetch included, took
    0.25–0.48 s.
  - **A refused login** answers `UNAUTHENTICATED` in 0.27 s (three runs), its details
    `Username or password is not valid`. pygnmi logs `GRPC ERROR Host: <address>:57400,
    Error: <details>` at CRITICAL, which quotes no login.
  - **A node just stopped holds the dial**, in pygnmi's certificate fetch. Unbounded, a read
    begun at `docker stop` ended with an `OSError` about 71 s later. In another run the
    fetch's thread ended 38.8 s after the stop, and a read begun then failed with `OSError`
    within 5 s. The reader cuts a read at its 15 s budget: `TimeoutError` at 15.01–15.02 s,
    after `docker stop` and after `containerlab stop` alike.

**Readiness (JSON-RPC)** *(0.81.0, 2026-11-03)*

- **`show version` over `cli`**, sent with no output-format, answers HTTP 200 with a
  `result` of one JSON object, `{"basic system info": {…}}`, not text: `Hostname`, `Chassis
  Type` (`7220 IXR-D2L`), `Software Version` (`v24.7.1`), `Build Number`
  (`330-g38f237abfe`), `Last Booted` and memory among its members.
- **It answered at the first attempt, 3.2–3.5 s after the addresses were read from
  `inspect`**, 0.12–0.24 s after the deploy returned (four runs, the cEOS node booting
  beside it): the request itself took those seconds.
- **Every `cli` request costs seconds.** Twelve `show version` requests in a row on a
  fresh node took 3.2–4.4 s each, three of them over 4 s. A replace took 2.0–3.4 s and
  `commit validate` 1.6–2.3 s. A readiness attempt cut at 4 s would miss about one answer
  in four.
- **A wrong password is answered HTTP 401 at once**, in 0.31 s, with a 32-byte body,
  `AuthenticationFailed (status: 1)`, as `text/html; charset=utf-8`. Readiness got it at
  its first attempt and the push got it too (`Unauthorized`). Three refused logins locked
  nothing: the real login answered right after.

**The push (JSON-RPC)**

- The push is JSON-RPC `cli` over HTTPS 443 with basic auth: `enter candidate private`,
  the lines, `commit now`. Without the candidate, `set` is refused. It takes 0.62–0.96 s
  for an 839-byte rendered config, and is idempotent. *(2026-09-18; 0.81.0, 2026-11-03)*
  On 0.81.0 the replace of mixed.json's `s1` (27 commands, `load startup` and `diff flat`
  among them) took 2.0–3.4 s, and its repeat changed nothing.
- **A committed replace answers one `{"text": …}` entry** holding every command's output in
  order: `/system/configuration/checkpoint[id=__startup__]:` and `    Loaded startup
  configuration` (the reset's), a blank line, `diff flat`'s lines, then `All changes have
  been committed. Leaving candidate mode.` With `"output-format": "text"` the entry is a
  bare string. So the device's diff is `diff flat`'s lines alone. *(0.81.0, 2026-11-03)*
- **`info from running / system name host-name`** as a JSON-RPC `cli` request with
  `"output-format": "text"` answers `result` as a list of one bare string:
  `    system {\n        name {\n            host-name n1\n        }\n    }\n` on a node named
  `n1`, after its replace. *(0.81.0, 2026-11-03)*
- **`diff flat` writes `insert /` and `delete /` lines.** A changed leaf is an `insert /`
  line, a removed subtree a `delete /` line, and a changed address a `delete /` and an
  `insert /`. *(0.81.0, 2026-11-03)*
- **A repeat push's answer holds only the reset's lines and the commit's line**, no
  `diff flat` line: its diff is empty. *(0.81.0, 2026-11-03)*
- The baseline's host name is the node's name, yet the first replace's diff holds `insert /
  system name host-name s1` on a node named `s1`: the startup configuration does not state
  it. `#` comment lines are accepted in the request. *(0.81.0, 2026-11-03)*
- A refused line comes back as HTTP 200 with a JSON-RPC error that echoes every command
  sent, the rendered config included, so keep only the reason. *(2026-09-18; 0.81.0,
  2026-11-03)* The error's `code` is `-1`, and its message is `Error: Cli commands '…'
  failed with error 1: …`, the echo holding one command per line.
- A refused line stays in the login's private candidate across requests, and every later
  `commit now` fails on it, until `discard now` or `load startup` clears it. *(2026-09-19,
  2026-10-01; 0.81.0, 2026-11-03)*
- Under a replace, a refusal's message is `At line N: Error: <reason>`, a blank line, then
  the request's output so far, `diff flat`'s `insert /` lines included; the reason ends at
  the first blank line. *(2026-10-01; 0.81.0, 2026-11-03)* On 0.81.0 a commit's reason
  runs two lines, `Error: Error in path: .interface{.name=="ethernet-1/99"}` and
  `    [InvalidArgument] invalid port 99, max is 58`; a schema constraint's second line is
  `[FailedPrecondition] vlan-id only configurable if vlan-tagging enabled on parent
  interface`.
- **A parse error writes no blank line before the output.** `set / bogus thing` answers
  `At line 4: Parsing error: Unknown token 'bogus'. Options are […]`, and the next line is
  already the reset's `/system/configuration/checkpoint[id=__startup__]:`. So a reason
  ends at the first blank line or at that line. *(0.81.0, 2026-11-03)*
- SR Linux cuts that message at about 1 KiB, inside its echo of the commands, so a real
  replace's reason never arrives. `commit validate` after it recovers a schema
  constraint's reason, but answers `All changes are valid.` for the port-range check,
  which only a commit makes. *(2026-10-02; 0.81.0, 2026-11-03)* On 0.81.0 the cut
  message was 1,031 characters, ending `...`, for mixed.json's `s1` with one line
  appended. After a parse error, `commit validate` answered `All changes are valid.` too.
- **`commit validate`'s answers.** *(0.81.0, 2026-11-03)*
  - A valid candidate: `result` `[{"text": "All changes are valid.\n"}]`.
  - A refused one: an error whose message keeps the `At line N:` shape: `Error: Cli
    commands 'enter candidate private\ncommit validate' failed with error 1: At line 2:
    Error in /interface[name=ethernet-1/1]/subinterface[index=0]/vlan/encap/single-tagged/vlan-id::`,
    an indented `vlan-id only configurable if vlan-tagging enabled on parent interface`,
    then `Error: Validate failed`, with no blank line. `At line 2` is the validate
    request's own line, never the configuration's.
- `delete /` as a replace darkens the management plane when the rendered config does not
  restate it; `load startup` resets to the baseline containerlab left and does not.
  *(2026-09-18, 2026-10-01)* The `load startup` half was re-exercised on 0.81.0: the node
  answered every request after each replace. *(0.81.0, 2026-11-03)*
- **A port's address lines are accepted in the replace**: `subinterface 0 ipv4
  admin-state enable` and `subinterface 0 ipv4 address <a/l>` after `subinterface 0
  admin-state enable`. Pushes took 2.8–2.9 s, and `info from running` reads `ipv4 {
  admin-state enable address 10.1.10.1/24 { } }`. A second address is a second plain
  `address` line. *(2026-10-29)* Re-exercised on 0.81.0 by mixed.json's `s1`, whose two
  addressed ports landed (the diff's `insert / … ipv4 address` lines); `info from running`
  was not read again. *(0.81.0, 2026-11-03)*

---

## SR Linux 26.7.2

Read on 2026-11-12 on the development host with containerlab 0.81.0, through a core of this
tree started on a port and a store of its own, with a copy of `psp/nokia_srlinux.yaml` whose
image was `ghcr.io/nokia/srlinux:26.7.2` and no other value changed. The development NetBox
ran beside it, and no other twin. Each line is one run, measured once.
*(0.81.0, 2026-11-12)*

- **The image** is public on `ghcr.io/nokia/srlinux` under the tag `26.7.2`, built on
  2026-08-19 by its own configuration; `docker pull` took 108 s and Docker lists it at
  3.2 GB, beside 24.7.1's 5.19 GB.
- **A twin of three nodes on it was created, pushed and Ready in 79 s**, the image present,
  by the 24.7.1 package's values unchanged: its kind, its JSON-RPC push on port 443, its
  readiness, its gNMI on 57400 over TLS and its `conformance` paths. `three-node-probed`,
  whose configurations were written for 24.7.1, was pushed whole and refused on no line. The
  same twin on 24.7.1, created after it, took 70 s.
- **Its version leaf** `/system/information/version` reads `v26.7.2-519-g94fbd638fa8`
  (`sr_cli`, `info from state`); `show version` gives `v26.7.2` and build
  `519-g94fbd638fa8`. 24.7.1's reads `v24.7.1-330-g38f237abfe`: each begins with `v`, which
  the packages' `versions` entries (`"24.7"`) do not. *(Since 2026-11-13 the entry is the
  version's name, `"24.7.1"`, [D-102](decisions.md#d-102); the reading stands as it was made.)*
- **Verify held on it as on 24.7.1**: 19 assertions held, none failed and 5 skipped, the
  counts 24.7.1 gave on the same blueprint in the same session.
- **One booted node held 1,774 to 1,779 MiB** (cgroup `memory.current`, three nodes, read
  once about 90 s after the create ended, not over a minute), its `memory.peak` 1,928 to
  1,930 MiB. 24.7.1's steady reading was 1,641 MiB; the package's `memory_mb`, 2,048, is
  that reading times 1.25, and 1,779 times 1.25 is 2,224 (a derivation). `docker stats`
  printed `0B / 0B` for each SR Linux container and a figure for each probe host.
- **Stepped through four fixtures, each step `ok` and verify `ok` after it**:
  `three-node-n1-disabled` in 4.9 s, `three-node-unlinked` in 2.7 s, `two-node` in 3.0 s,
  and back to `three-node-probed`, which makes `n3` and the two probe hosts again, in 46.3 s.
  Destroyed in 2.9 s, no container and no network left.
- **One node of a running twin moved from 24.7.1 to 26.7.2 in place.** With a second
  package, a copy under another id naming the 26.7.2 image, a twin of three 24.7.1 nodes was
  stepped to a blueprint that named the second package for `n3` alone. The dry run answered
  `n3: recreated (image)` and every other node `kept`, and without `allow_restart` the step
  was refused, `step.restart.required`. With it the step ended `ok` in 44.8 s: `n3` a new
  container on the 26.7.2 image, its version leaf 26.7.2's, and `n1`, `n2` and both probe
  hosts the containers they were, by their ids. Verify after it held 19 and failed none: a
  24.7.1 node and a 26.7.2 node are LLDP neighbours, and the configuration written for
  24.7.1 was pushed to the 26.7.2 node unchanged.

---

## cEOS 4.32.0.2F

- **The image is account-gated**: downloaded from Arista with an account and imported with
  `docker import`, which leaves one layer and no `Cmd`, and gives each import a new image
  id. containerlab's `ceos` kind boots it with nothing else stated and supplies the
  command. *(2026-09-20; 26.04, 2026-10-07, 2026-10-08)*
- **The file Arista's portal gives, `cEOS-lab-4.32.0.2F.tar`, is xz-compressed** despite
  its name, and `docker import` reads the xz stream as it is. The imported image's one
  layer has the decompressed tar's sha256 as its digest, so a present image can be told
  from the tar it came from without importing again: the tar whose sha256 is `89a567d5…`
  gives the layer `sha256:09ab9635…`. *(2026-10-07; 26.04, 2026-10-07, 2026-10-08, 2026-10-30)*
- **It carries production's names one to one**: `Ethernet1` … `Ethernet511`
  (`/interfaces/interface/name`, beside `Loopback0` and `Management0`), and modular and
  breakout forms such as `Ethernet2/1` and `Ethernet3/1/1` are the node's own names. A
  push naming a port beyond 511 is refused at parse; one inside the range that the node
  lacks is accepted with a warning. *(2026-09-20)* containerlab's topology takes `ethN` names
  alone for it (containerlab, **Interface names**).
- gNMI is plaintext gRPC on 6030, not TLS on 57400 (containerlab's default is `transport
  grpc default` with no SSL profile), and it answers about a second before eAPI does.
  *(2026-09-20, 2026-09-21)*
- The startup-config is the node's whole configuration, not a part merged over a default.
  The kind's default already sets the host name from the node name and brings every port
  up. *(2026-09-20)*
- **The push is eAPI `runCmds`** over HTTPS to `/command-api` with basic auth, in a named
  configuration session, since a committed session name cannot be reused; a refused
  session is aborted before the next attempt. *(2026-09-20; 0.81.0, 2026-11-03)* On 0.81.0
  the replace of mixed.json's `e1` (25 commands) took 2.6–5.3 s, and its repeat 1.6–2.4 s.
- **Readiness: `show version` over `runCmds`** with `format: "json"` answers HTTP 200 with
  a `result` of one object: `mfgName` `Arista`, `modelName` `cEOSLab`, `version`
  `4.32.0.2F-41889544.43202F (engineering build)`, `uptime` among its members.
  *(0.81.0, 2026-11-03)*
  - It first answered 8.1–17.4 s after the addresses were read from `inspect`, 0.12–0.24 s
    after the deploy returned (four runs).
  - In the run read with the core's debug log, the port refused connections for about
    14 s, then `/command-api` answered HTTP 404 once; the next attempt, 2 s later, got the
    first answer, which took about 1.3 s. Later answers took 0.08–0.13 s.
- **A wrong password is answered HTTP 401 at once**, in 0.09–0.10 s, with a 62-byte body,
  `Unable to authenticate user: Bad username/password combination`, as `text/plain`.
  Readiness got it at its first attempt and the push got it too (`Unauthorized`). Three
  refused logins locked nothing: the real login answered right after. *(0.81.0,
  2026-11-03)*
- **A replace's answer** is one `{"output": …}` entry per command, the diff's the entry
  before the commit's (`{"output": ""}`). The diff opens `--- system:/running-config` and
  `+++ session:/<session>-session-config`, then unified lines. **A repeat push's diff
  entry is `""`.** *(0.81.0, 2026-11-03)*
- **A port the node lacks is accepted in the session with a warning**: its `interface`
  entry carries `warnings`, `Interface does not exist. The configuration will not take
  effect until the module is inserted.`, and its lines appear in the diff.
  *(0.81.0, 2026-11-03)* This differs from the `arista_eos` package's `hot_add_ports` note,
  which says a push naming such a port is accepted silently: the node does warn, in an
  answer the push does not read, and the push lands.
- **A refused command** answers HTTP 200 with an error. *(0.81.0, 2026-11-03)*
  - `code` is `1002` and `message` `CLI command 25 of 27 'no such command' failed:
    invalid command`.
  - `data` holds one entry per command run, the refused one last: its index is the
    command's number less one.
  - That entry carries `errors` (`Invalid input (at token 1: 'such')`) beside `output`.
- **eAPI as the conformance suite's step scenarios read it**
  (`core/tests/conformance/test_steps.py`, one run on the local driver), each request
  `runCmds` of one command. *(0.81.0, 2026-11-07)*
  - **A show command about a port the node lacks is refused.** On `mixed`'s `e2`, after its
    create had ended, `show interfaces Ethernet10 status` (`format: "text"`) answered HTTP 200
    with an `error` whose `message` was `CLI command 1 of 1 'show interfaces Ethernet10
    status' failed: invalid command`, the shape of the refused command's above. Its `code` is
    `1002` and its `data` one `{"output": "% Interface does not exist\n", …}` entry (read by
    plan 7's final local run, 2026-11-07). The node's CLI through `docker exec` words the
    same refusal `% Interface does not exist at line 1` (containerlab, **EOS on a port the
    node lacks**).
  - **Once the port exists, the answer is the CLI's table as text**: a `result` of one
    `{"output": …}` entry, a header line (`Port`, `Name`, `Status`, `Vlan`, `Duplex`,
    `Speed`, `Type`, `Flags`, `Encapsulation`), then `Et10` `connected` `routed` `full` `1G`
    `EbraTestPhyPort`, the port by its short name. Both `e1` and `e2` answered so at the first
    ask after `mixed-e2-port`'s step had ended, each in about 0.1 s.
  - **`show lldp neighbors` with `format: "json"`** answered a `result` whose entry holds
    `lldpNeighbors`, one object a neighbour with `port` (the node's own port), `neighborDevice`,
    `neighborPort` and `ttl`. On `three-node-n3-eos`'s `n3` after the kind change it listed
    `Ethernet1` to `n2` on `ethernet-1/2` and `Ethernet2` to `n1` on `ethernet-1/2`, each `ttl`
    `120`, and nothing else, as `show lldp neighbors | json` through `docker exec` listed them
    in phase 5. The result's other members were not printed.
- **A refused session stays `pending`** in `show configuration sessions` (`format:
  "json"`: `sessions` by name, each with a `state`, beside `maxSavedSessions` `1` and
  `maxOpenSessions` `5`). `configure session <name>` then `abort` removes it, and no
  session is left. A committed session is not listed: `sessions` was `{}` after two
  commits. *(0.81.0, 2026-11-03)*
- `#` is refused at token 0, and `!` is read as a comment. *(2026-09-20)* The `!` half was
  re-exercised on 0.81.0: mixed.json's `e1` carries three `!` lines, and its push lands.
  *(0.81.0, 2026-11-03)*
- `show session-config diffs` has no JSON model: `format: "json"` fails the whole request
  with code 1003 and leaves the session pending, and `format: "text"` answers. The diff
  carries its own bare `!` separators, never the rendered config's `!` comment.
  *(2026-10-01, 2026-10-02)* The `format: "text"` half was re-exercised on 0.81.0, its bare
  `!` separators with it; the `json` failure was not tried again. *(0.81.0, 2026-11-03)*
- **Address lines are accepted in the eAPI replace**: `ip routing` after `hostname`, and
  on each addressed port `no switchport` and `ip address <a/l>` after `no shutdown`.
  Pushes took 2.3–2.5 s, and `show running-config` reads them. A second address needs
  `secondary`: a plain second `ip address` replaces the first. *(2026-10-29)* That holds on
  a node with an Ethernet port; one with none refuses `ip routing` (below). *(0.81.0,
  2026-11-03)*
- **A node with no Ethernet port refuses `ip routing`**: `Unavailable command (not
  supported on this hardware platform) (at token 1: 'routing')`. *(0.81.0, 2026-11-03)*
  - With no link, containerlab sets `CLAB_INTFS=0`, and the node lists `Management0` alone.
  - Its forwarding agent, `Etba`, never started: still absent six minutes after boot.
  - The same image with one link ran `Etba` and accepted `ip routing` at once.
  - The rest of mixed.json's `e1` configuration was accepted on the link-less node.
- The paths: `/system/state/hostname`; `/system/state/software-version`
  (`4.32.0.2F-41889544.43202F (engineering build)`);
  `/interfaces/interface[name=X]/state/enabled`; `/lldp/interfaces/interface[name=X]/…`.
  *(2026-09-20)*
- An absent value is not a default: OpenConfig reports nothing where SR Linux reports a
  value. *(2026-09-20)*
- A node restarted in place by a reconcile answers gNMI about 49 s and eAPI about 55 s
  later, on its startup configuration: its push is lost. *(2026-10-01)*
- **A gNMI Set is refused** (`Unavailable desc = system not yet initialized`) more than a
  minute after the node is ready, while its Gets answer. Shut a port through the node's
  own CLI instead: `docker exec clab-fylgja-<node> Cli -p 15 -c 'configure / interface
  Ethernet1 / shutdown'`. *(2026-10-03)*
- A shut port lists a far end as its LLDP neighbour after that end restarted in place,
  while the far end sees none. *(2026-10-03)*

**gNMI** *(pygnmi 0.8.15, 0.81.0, 2026-11-04)*

Verify's reader, in the four runs of `core/tests/live/test_verify_live.py` (three alone, one in
the whole tier) on `mixed`, its `e1` configuration naming the host `leaf-01`.

- The dial that works: `gNMIclient(target=(address, 6030), username=…, password=…,
  insecure=True, gnmi_timeout=15)`, plaintext, then `get(path=[…], encoding="json_ietf")`.
- **One notification per path asked**, in the order asked, its `prefix` null, and an update's
  path carries no module prefix. The host name is one update at `system/state/hostname`:
  `leaf-01` on the configured `e1`, `e2` on `e2`. An admin state is one at
  `interfaces/interface[name=Ethernet1]/state/admin-status`, `UP` on every cabled port,
  `Ethernet2/1` and `Ethernet3/1/1` among them.
- **A neighbour list comes back one update per entry, below the path asked**:
  `/lldp/interfaces/interface[name=Ethernet1]/neighbors/neighbor` is answered at
  `lldp/interfaces/interface[name=Ethernet1]/neighbors/neighbor[id=1]`.
  - The entry's members are prefixed: `openconfig-lldp:id`, `"1"`, the port's own index and
    not the chassis; and `openconfig-lldp:state`.
  - The state holds unprefixed `id`, `system-name`, `port-id` (`port-id-type`
    `INTERFACE_NAME`), `chassis-id` (`MAC_ADDRESS`), `port-description` and
    `system-description`, beside Arista's prefixed `arista-lldp-augments:last-update-time`
    and `arista-lldp-augments:registration-time`.
  - An EOS neighbour's entry also holds `management-address` and `management-address-type`
    (`AFIPv4`); an SR Linux neighbour's does not.
  - An EOS far port's id is its own name, one to one with production on cEOS (`Ethernet2/1`,
    `Ethernet1`), and SR Linux's its own (`ethernet-1/1`).
- **No value is a notification with no `update` member**: a configured port with no link's
  neighbour (`Ethernet10`) and a port the node lacks (`Ethernet99`).
- One node's Get of its 2 or 5 paths took 0.20–0.21 s.
- **A refused login** answers `UNAUTHENTICATED` in 0.12–0.14 s (three runs), its details
  `Authentication failed`, which pygnmi's CRITICAL line quotes; no login is in it.
- **A pushed host name reached both neighbours' LLDP by their first read**: after `e1`'s push
  of `hostname leaf-01`, `e2` and `s1` listed `leaf-01` as `e1`'s system name when first read,
  after `e2`'s and `s1`'s own pushes, under 10 s later.

---

## Infrahub 1.11.11

Read on 2026-11-09 on a throwaway instance on the development host: Infrahub's published
Compose file for 1.11.11 (`https://infrahub.opsmill.io/1.11.11`) under a Compose project of
its own, an empty database, every request sent with curl and no SDK, and all of it removed
afterwards. Each timing is one run unless a range is given. The instance took 4.7 GiB a
minute after its server was healthy and 5.5 GiB at the end; the server answered 2 min 39 s
after its start. *(2026-11-09)*

- **Its version.** `GET /api/info`, with no token, answers `{"deployment_id": …, "version":
  "1.11.11"}`. GraphQL's `InfrahubInfo { version deployment_id }` answers the same two values,
  and its type has no other field.
- **GraphQL over plain HTTP.** `POST /graphql/<branch>` with `X-INFRAHUB-KEY` and a JSON body
  answers 200. A branch that does not exist is HTTP 404, `Branch: <name> not found.`. With
  the published file's defaults a query with no token is answered (anonymous access is on),
  a mutation with no token is refused with `http_status: 401`, and a wrong token is HTTP 401
  `Invalid token`.
- **`at` is honoured.** `POST /graphql/main?at=<time, URL-encoded>` around one tag's creation
  and its update read no tag before the creation, the first value between the two and the
  second after. A malformed `at` is HTTP 400. An `at` before `main` was created is HTTP 422,
  naming both times. Times with eight or nine fractional digits were accepted.
- **A list answers `count` beside `edges`**, and `count` is the filtered total whatever the
  `limit` and `offset`: six tags read two at a time answered `count 6` at every offset,
  the last page with no edge; a three-name filter with `limit: 1` answered `count 3` and one
  edge.
- **The schema over REST.** `GET /api/schema?branch=<branch>` answers the branch's schema,
  its hash under the key `main`, beside `nodes`, `generics`, `namespaces`, `profiles` and
  `templates`. Its OpenAPI document gives it the parameters `branch` and `namespaces` alone,
  and an `at` sent to it changed nothing. An unknown branch is HTTP 400.
  `/api/schema/summary` answers the hashes alone. `POST /api/schema/load?branch=main` loaded
  one kind in 17.9 s; a read of the schema in the second the load returned did not show the
  kind, and reads from 6 s later did.
- **A mark that names its branch as text.** A branch-agnostic kind with Text `branch` and
  `label`, an optional DateTime `as_of`, an optional Text `description` and a uniqueness
  constraint over `[branch__value, label__value]` loaded. Two marks naming a branch were
  written while no proposed change existed, one through `/graphql/main` and one through the
  branch's own endpoint, and `main` read both by `branch__value`. A second mark of the same
  branch and label was refused from either endpoint, `Violates uniqueness constraint`, HTTP
  200 with `http_status: 422`. The same label under another branch's name was accepted, and
  so was a mark naming a branch that does not exist. After `DiffUpdate` the branch's
  `DiffTree` held the one tag made on the branch and no mark.
- **A repository registered from a mounted directory, with nothing pushed.** A git
  repository on the host, mounted read-only into the task workers, registered as a
  `CoreReadOnlyRepository` whose `location` is the mounted path, and equally as a `file://`
  URL of it. `ref` defaults to `main`; another branch, a tag and a full commit hash each
  registered. The first import reached `in-sync` 37 s after the create was sent, with its
  query and its check definition; four later registrations took 11.5 to 21 s. The server
  needs no mount: recreated without it, it registered the repository, ran its check and
  served its files. A `location` that is not there refuses the create, `Unable to clone the
  repository …`, `http_status: 422`. A `ref` that is not there makes the object, which then
  reads `operational_status: error` with nothing imported.
- **A later commit is imported only when asked.** A second commit in the mounted repository
  changed nothing in 75 s. `InfrahubReadOnlyRepositoryImportLastCommit` moved the
  repository's `commit` in 13.8 s, and both workers held the commit 23.9 s after the call.
- **When a proposed change's user checks run.** At its creation, a draft or not: the user
  check concluded 54.8 s after the create was sent on the first proposed change after the
  start, 46.5 s on the first after the server was recreated, and 26.7 s and 28.9 s on two
  others, one of them a draft. Setting `is_draft` to false started nothing: no validator's
  times and no task moved in 100 s. `CoreProposedChangeRunCheck(check_type: USER)` ran the
  user check again alone, concluding 20.6 s and 16.0 s after the call, in the same validator
  and check objects, the data and schema validators not moving.
- **A branch runs the checks it saw when it was made.** A branch made before the
  repository's import read no check definition and no query, and its proposed change got no
  user validator in 120 s, nor after a run-check. After `BranchRebase` it read the
  definition, and a run-check concluded in 25.1 s. A branch made before a later commit was
  imported went on running the earlier commit's check, while a branch made after ran the
  later one's.
- **A thread and its comments by mutation.** `CoreChangeThreadCreate` with `change`, `label`
  and `resolved`, then `CoreThreadCommentCreate` with `thread` and `text`, each sent to
  `/graphql/main`, made a thread on the proposed change. A second and a third comment in the
  same thread were accepted. Neither kind has a `created_at` or `created_by` field; the
  edge's `node_metadata` answers them.
- **A comment's text is at most 4,092 bytes.** 4,092 bytes were accepted, and 4,093 and
  every larger size tried, to 1,000,000, refused: `Text attribute length should be less than
  4096 characters.`, HTTP 200 with `http_status: 422`. The bound is in bytes: 1,364 euro
  signs were accepted and 1,365 refused.
- **What an account needs to post one.** The admin's and the agent's initial tokens are both
  of the group `Super Administrators`, and each posts. A role holding
  `object:Core:ChangeThread:create:allow_default` and
  `object:Core:ThreadComment:create:allow_default` was refused on `/graphql/main` until it
  also held `global:edit_default_branch`; with the three it posted, and was still refused a
  tag. An account of the group `Infrahub Users`, refused on `/graphql/main`, posted the same
  two mutations through the proposed change's source branch's endpoint, and the thread read
  on `main` like the others.
- **Not read:** ~~how a thread renders in the browser: the maintainer's eyes at plan 6~~ (read
  on 2026-11-12, "A proposed change created by the maintainer in the UI, rehearsed through its
  own check, on the local driver").

Read on 2026-11-09 on the development instance: the Compose project `fylgja-core-infrahub`,
Infrahub's published file for 1.11.11 with `infrahub/dev/compose.override.yml`, under Docker
29.8.1 and Docker Compose v5.6.0, started, stopped and purged by `make infrahub-up` and `make
infrahub-down` (`scripts/infrahub_dev.py`, Python 3.14.4). It was started on new volumes, on the
volumes a stop kept, and on new volumes after a purge. Each timing is one run unless two are
given. *(2026-11-09)*

- **The published file's server refuses Python's own User-Agent.** Fetched by `urllib` with
  its default User-Agent, `Python-urllib/3.14`, the file was answered HTTP 403 `Forbidden`;
  the first `make infrahub-up` stopped there, Compose not run. The same request with a
  User-Agent of the script's own, or with curl's, was answered 200 with the file, 20,857 bytes,
  as curl's own request was.
- **A first start did not fail.** On new volumes, twice, Compose's one `up -d --quiet-pull`
  exited 0, and no container restarted (`RestartCount` 0). RabbitMQ's log held no `eacces` and
  no `.erlang.cookie` line after the first, and no `eacces` after the second. Sampled every 2 s
  through the first, RabbitMQ read healthy 20 s after its start and never unhealthy.
- **The time to answer.** `/api/info` answered 158 s and 155 s after Compose's start returned on
  new volumes, and 53 s on the volumes a stop kept. On new volumes, both times, Compose's last
  lines were the server's `Started` and then the two task workers'. `make infrahub-up` took
  3 min 39 s on new volumes with the fetch, 3 min 35 s without it, and 1 min 22 s on kept
  volumes.
- **Its memory**, by `docker stats --no-stream` a minute after the first answer: Neo4j's
  1.68 GiB, the server's 1.43 GiB, the task manager's 402 MiB, the two task workers' 386 and
  396 MiB, RabbitMQ's 116 MiB, Postgres's 79 MiB and Redis's 6 MiB; 4.46 GiB in all, a
  derivation, their sum.
- **The secrets the script made open it.** The first `make infrahub-up` appended its eight
  lines to `local/.env`, the file's earlier 1,661 bytes unchanged. The file's SHA-256, taken just
  before the first `make infrahub-up` that started the project, was compared with the file's
  twice, during the start on kept volumes and after the purge that followed it, and was the
  same both times; it was not compared after the later starts. `AccountProfile` answered
  `admin` to the admin token, read from `FYLGJA_INFRAHUB_WRITE_TOKEN` and from
  `FYLGJA_INFRAHUB_TOKEN`, and `agent` to the agent token; a wrong token was HTTP 401.
  The admin token answered `admin` again after a stop and a start, and on the new database
  after a purge.
- **The mounts.** Both task workers held the main checkout's `.git` at `/srv/fylgja` and
  `local/infrahub/repos/` at `/srv/fylgja-repos`, both bind mounts `rw=false` by
  `docker inspect`; a `touch` in `/srv/fylgja` was refused, `Read-only file system`. The server
  held no bind mount. Neo4j's environment held the override's three memory settings. With
  `FYLGJA_INFRAHUB_REPO` and `FYLGJA_INFRAHUB_REPOS` unset, `docker compose config` exited 1,
  `required variable FYLGJA_INFRAHUB_REPO is missing a value`, and the same for the second.
- **`VERSION` is taken from Compose's environment over its env file.** With an env file
  holding `VERSION=9.9.9`, `config --images` named the Infrahub image `1.11.11` where Compose's
  environment held `VERSION=1.11.11`, and `9.9.9` where it held no `VERSION`.
- **The project's volumes are eight:** the published file's five named ones, and three
  anonymous ones mounted in RabbitMQ at `/var/lib/rabbitmq`, in Redis at `/data` and in
  Postgres at `/var/lib/postgresql`. The anonymous ones carry the label
  `com.docker.volume.anonymous` alone (`docker volume inspect`).
- **A stop keeps it.** `make infrahub-down` as first built, `docker compose stop` under
  Compose's own timeout, took 16.4 s and 16.3 s. Every container read `Exited`, Neo4j last,
  with 137, about 10 s after the others, the task manager with 143 and the others with 0. Ports
  8000, 15692, 2004 and 6362 were free, and the network and the five named volumes were listed.
  The next `make infrahub-up` started the same containers, and `/api/info` answered the same
  `deployment_id`.
- **Compose's own stop kills Neo4j; given longer, it stops by itself.** In Docker's events of
  each of the three stops below, the task workers were signalled first, the server's signal came
  after both workers' `die`, the others' signals after the server's `die`, and Postgres's signal
  after the task manager's `die`. Postgres's signal was SIGINT, and every other container's
  first signal SIGTERM.
  - The default stop, Compose's 10 s: Neo4j logged `Stopping...`, was sent SIGKILL 10.03 s after
    its SIGTERM and exited 137, having logged no `Stopped.`. Every other container exited by
    itself within 3.2 s of its signal.
  - `stop --timeout 300`: Neo4j logged `Stopped.` and exited 0 11.31 s after its SIGTERM. The
    task workers took 3.7 and 4.4 s, the server 1.95 s, RabbitMQ 1.52 s, the task manager 0.57 s,
    exiting 143 with no SIGKILL sent, Postgres 0.32 s and Redis 0.21 s; 18.5 s in all.
  - `stop --timeout 60` (`make infrahub-down`): no SIGKILL was sent. Neo4j logged `Stopped.` and
    exited 0 11.41 s after its SIGTERM. The server took 31.11 s, exiting 0: gunicorn logged
    `Handling signal: term`, three of its four workers `was sent SIGTERM` within 0.6 s, and
    `Shutting down: Master` 30.06 s after the signal. 45.6 s in all.
- **A purge removes it.** `make infrahub-down PURGE=1` (`docker compose down -v`) took 17.9 s
  and left no container, network or volume labelled
  `com.docker.compose.project=fylgja-core-infrahub`; `local/.env` and the fetched file stayed.
  The next start, on new volumes, answered a new `deployment_id`, and after it the only
  volumes listed that were not there before the first start were its five named ones and the
  three anonymous ones it had made.
- **Not read:** a first start that fails, which did not happen in the two here; the headers of
  the 403 answer, the output that printed them not having been kept.

Read on 2026-11-09 on the development instance, started by `make infrahub-up` on the volumes
the run above kept, with no kind of the schema library's and nothing registered: `infrahubctl`
of `infrahub-sdk[ctl]` 1.23.2, in a venv of its own under `local/infrahub/`, run with
`INFRAHUB_ADDRESS` and `INFRAHUB_API_TOKEN` alone of Infrahub's and Fylgja's names in its
environment, and every other request sent with curl. The main checkout had two linked worktrees
(`git worktree list`), and the empty commits below were made on the branch of one of them and
removed again. Each timing is one run. *(2026-11-09)*

- **`infrahubctl` installs under the host's Python.** `pip install -q
  'infrahub-sdk[ctl]==1.23.2'` into a venv of Python 3.14.4 exited 0, the venv made and the
  install done in 42.1 s. PyPI lists the release's two files as uploaded on 2026-09-09, and its
  `requires_python` as `<3.15,>=3.10`. `infrahubctl version` printed `Python: 3.14.4` and
  `Python SDK: v1.23.2`.
- **The library's first load outlasted `infrahubctl`'s wait.** Before it, `GET
  /api/schema?branch=main` listed 87 kinds, none of the 27 the six files' `nodes` and
  `generics` name. `infrahubctl schema load infrahub/schema/dcim --branch main` exited 1 after
  122.6 s, printing `Unable to read from 'http://127.0.0.1:8000/api/schema/load?branch=main'.`
  and `(timeout: 120 sec)`. The installed SDK's files, read and not run, give a load a timeout
  of `max(120, self.client.default_timeout)` (`infrahub_sdk/schema/__init__.py`) and the
  default timeout 60 s (`config.py`). The server logged the load's request at 19:30:18.5,
  `Schema has diff` at 19:32:03.5 and `Schema has been updated` at 19:32:31.8, 133.3 s after the
  request, a derivation. Reads of the schema from 0.5 s to 13.8 s after `infrahubctl` returned
  listed none of the 27, and the read 14.9 s after it listed all of them. Its output was those
  two lines, naming no file of the directory, which holds `LICENSE.txt` and `COMMIT` beside the
  six.
- **A second load of the same files changed nothing.** It exited 0 after 5.1 s, printing `The
  schema in Infrahub was already up to date, no changes were required` and `6 schemas processed
  in 3.343 seconds.`; `/api/schema/summary` answered the same hash before and after. Neither
  load's output held the token.
- **The main checkout's `.git`, mounted, answers git in the task workers.** In each, as root
  under git 2.47.3 with `safe.directory` `*`, `git ls-remote /srv/fylgja` exited 0 and listed
  every branch of the checkout and of its worktrees, `refs/heads/phase-8/2-infrahub-seed` at that
  branch's commit among them, and `HEAD` as `ref: refs/heads/phase-8-integration`, the main
  checkout's branch.
- **A branch whose name holds a slash registers from it.** `CoreStandardGroupCreate` of
  `fylgja-devices` returned in 1.4 s. `CoreReadOnlyRepositoryCreate` with `location`
  `/srv/fylgja` and `ref` `phase-8/2-infrahub-seed` returned `ok` after 9.9 s. From its sending,
  `commit` read the branch's commit at 43.5 s, `sync_status` `syncing` at 44.8 s, the query was
  there at 52.1 s, the transform at 64.1 s and the artifact definition at 73.1 s, and the
  repository read `in-sync` at 79.0 s and `operational_status: online` at 80.3 s. `main` then
  held one `CoreGraphQLQuery` and one `CoreTransformJinja2`, both named `device_config`, the
  transform's query that query; one `CoreArtifactDefinition`, `device-config`, its
  `artifact_name` `device-config` and its targets the group; and no `CoreCheckDefinition`. Each
  worker held `/opt/infrahub/git/<repository id>/` with `branches`, `commits`, `main` and
  `temp`, `commits/` holding the commit and the clone's `origin` `/srv/fylgja`.
- **An import follows the branch forwards and backwards.** After an empty commit on the branch,
  `InfrahubReadOnlyRepositoryImportLastCommit` returned in 0.9 s, `commit` read the new hash
  5.4 s after the call, and worker 1's `commits/` held it at the first read, 5.5 s after, and
  worker 2's 8.3 s after. With the branch then moved back by `git reset --hard HEAD~1`, an
  import returned in 1.8 s and `commit` read the earlier hash at 7.5 s; each worker's clone then
  read its branch and `origin`'s at the earlier commit, its `commits/` holding both.
- **`commit` follows a `ref` changed by `CoreReadOnlyRepositoryUpdate`.** The update of `ref`
  to the empty commit's full hash, a commit the mounted `.git` held and none of its refs named,
  returned `ok` in 4.5 s with `commit` unchanged; 15 s after it, with no import sent, `commit`
  read that hash, and an import then left it there. Both workers' clones held that commit
  already. The update of `ref` back to `phase-8/2-infrahub-seed` returned in 6.4 s; 15 s after
  it `commit` was still the hash and `sync_status` `syncing`, and an import sent then moved
  `commit` to the branch's commit 14.3 s after the call.
- **A stop keeps the workers' clones; a recreate removes them, and an import then can reach
  one worker alone.** After `make infrahub-down` (23 s) and `make infrahub-up` (89 s) each
  worker's `commits/` held both commits as before. `up -d --force-recreate --no-deps
  task-worker`, with the Compose command `infrahub_dev.py` runs, exited 0 after 13.3 s with two
  new containers. At the reads 0 s and 120 s after, the two the saved output keeps, `ls` of each
  worker's `/opt/infrahub/git/<repository id>/commits` answered `No such file or directory`.
  - An import then, `commit` unchanged, ran on worker 1 alone by the workers' logs. Worker 1's
    `commits/` listed the commit at the read 13 s after the call, and worker 2's listed nothing
    at the read 195 s after it. A second import ran on worker 1 again, and worker 2's `ls`
    answered `cannot access` at the read 73 s after it.
  - An import of a new commit ran on worker 2, whose `commits/` listed that commit at the read
    4 s after the call, its log holding `Commit worktree created`; `commit` moved 6 s after the
    call. Worker 1's `Pull latest commit on fylgja` failed with `CommitNotFoundError` at `git
    worktree add` of the new commit, logged at 19:49:08.14, 23.8 s after the call was sent at
    19:48:44.379, a derivation; Infrahub's task list read it and its `Import objects` subflow
    `FAILED`, the pull's time there 19:48:50.403, 17.7 s before that log line, a derivation. A
    count of worker 1's pull flows from 19:49:10, taken at 19:51:18, was 0; and at 19:51:18,
    2 min 34 s after the call, a derivation, its `commits/` listed the earlier commit alone.
  - The next import, of the earlier commit again once the branch was moved back, left both
    workers' `commits/` listing it.
- **Not read:** whether the update of `ref` back to the branch would have moved `commit` without
  the import; why worker 1's pull found no commit; why the task list's time for that pull is
  17.7 s before the worker's log line; what a worker holding no clone does when asked to render
  or check.

Read on 2026-11-09 on the development instance again, after `make infrahub-down PURGE=1` and
`make infrahub-up` on new volumes, through `infrahub/seed/`'s own code: `make infrahub-register`,
whose `hub.py` sends every request over an httpx 0.28.1 client and gives `infrahubctl`
`INFRAHUB_TIMEOUT=600` beside the address and the token; the refusals below sent with curl; and the
last bullet's reads sent through `hub.py` by a script of the reading's own. Each timing is one
run. *(2026-11-09)*

- **The library's first load came within `infrahubctl`'s wait this time.** `make
  infrahub-register`, run as `make infrahub-up` returned (`/api/info` answered 153 s after
  Compose's start returned), found none of the 27 kinds on `main` and loaded the library.
  `infrahubctl` returned 52 s after the load was sent, and the target went on, as it does only on
  an exit of 0. The server logged the request at 20:15:28.9, `Schema has diff` at 20:15:56.1 and
  `Schema has been updated` at 20:16:18.5, 49.6 s after the request, a derivation. The target's
  reads of the schema, 2 s apart, listed all 27 kinds 16 s after `infrahubctl` returned. It then
  made the group and the registration, which read the commit, `in-sync` and `online`, with the
  definition on `main`, 76 s after the target read its clock just before the create; the target
  took 148.8 s in all.
- **`INFRAHUB_TIMEOUT` sets the SDK's timeout.** In the installed SDK, run with no server,
  `INFRAHUB_TIMEOUT=600` in the environment made `Config().timeout` and the client's
  `default_timeout` 600; without it `Config().timeout` was 60.
- **How a refusal is shaped.** A wrong token in `X-INFRAHUB-KEY` was answered HTTP 401,
  `{"data": null, "errors": [{"message": "Invalid token", "extensions": {"code":
  "AUTHENTICATION_REQUIRED", "http_status": 401, "data": {}}}]}`. With the writer's token, a
  second `CoreStandardGroupCreate` of `fylgja-devices` was answered HTTP 200 with
  `CoreStandardGroupCreate` null and one error, `Violates uniqueness constraint 'name'`, its
  `extensions` holding `"http_status": 422`, and the group's count read 1 after it;
  `/graphql/<a branch not there>` was answered HTTP 404 with `errors` a list of one string; and
  `GET /api/schema?branch=<a branch not there>` HTTP 400 with one error object, `extensions`
  holding `"code": 400`.
- **A read 2 s after the last could go unanswered; the server's files give it a keep-alive of
  2 s.** The image's `gunicorn_config.py` sets `bind`, `timeout = 90`, `workers = 4` and
  `worker_class`, and no `keepalive`. Its installed gunicorn gives `keepalive` a default of 2, and
  its uvicorn's `UvicornWorker` sets `timeout_keep_alive` to gunicorn's `keepalive`; all three
  were read in the image's files, not by a run. A `make infrahub-register` whose wait read `main`
  every 2 s over httpx's pooled connections, which httpx kept 5 s, exited 1 after 7.2 s: `POST
  /graphql/main` got `RemoteProtocolError: Server disconnected without sending a response.`. The
  import it had asked completed, and `make contract` passed after it. Through the same client, 60
  reads of `main` 2.0 s apart had 1 fail the same way, the 17th. With the client's
  `keepalive_expiry` at 1 s, 120 reads 2.0 s apart had none fail.
- **Not read:** a load that outlasts 120 s with `INFRAHUB_TIMEOUT` set, none doing so; the
  server's keep-alive by a run, the 2 s being read in its files.

Read on 2026-11-09 on the development instance, started by `make infrahub-up` on the volumes the
run above kept, `main` holding the library, the group and the registration in-sync and no object
of the fixture's: `infrahubctl object load` of `infrahub-sdk[ctl]` 1.23.2, run with
`INFRAHUB_ADDRESS`, `INFRAHUB_API_TOKEN` and `INFRAHUB_TIMEOUT` alone of Infrahub's and Fylgja's
names in its environment, and every other request sent through `hub.py` by scripts of the
reading's own, on a branch `p8-read-objects` made from `main` for the reading and deleted after.
Artifacts were read with 0.5 s between reads, and a read kept where it differed from the one
before. Each timing is one run. *(2026-11-09)*

- **A branch's create once outlasted `hub.py`'s 60 s.** `BranchCreate` of `p8-read-objects`,
  the reading's first write, was not answered within the client's 60 s (`ReadTimeout`). The
  branch was listed with a `created_at` 75.1 s after the send, and the server logged `New branch
  detected` 0.6 s after that time, both derivations. A second `BranchCreate` of the same name,
  sent once the branch was there, had its answer not kept. The third, of `p8-read-branch` 19 min
  49 s after the first with the client given 300 s, answered `ok` in 4.6 s, and a fourth, of
  `p8-read-objects` again 33 min 27 s after the first, in 11.1 s, both spans derivations.
  `BranchDelete` answered `ok` in 20.7 s, 13.7 s and 7.4 s.
- **An object file names each peer by its name.** Each of five files, `apiVersion:
  infrahub.app/v1`, `kind: Object` and a `spec` of `kind` and `data`, was loaded by `infrahubctl
  object load <file> --branch p8-read-objects`, exit 0, in 4.7, 11.4, 6.0, 4.6 and 35.2 s, the
  last the devices'. The branch then held a manufacturer `Nokia`; a platform whose `manufacturer:
  Nokia` read it; a region, a country, a metro and a site, each given as `children` (a `kind`
  and `data`) of the one before and read as its `parent`; a tag; and three devices whose
  `location: lab`, `platform: SR Linux`, `tags: [fylgja]` and `member_of_groups:
  [fylgja-devices]` read the site, the platform, the tag and the group, which counted 3 members.
  Each device's `interfaces`, a `kind` `InterfacePhysical` and `data`, made its five ports, the
  one given `role: management` reading it; each `ip_addresses` under a port, a `kind`
  `IpamIPAddress` and `data`, made an address that read that port as its `interface` and the
  namespace `default`. Fifteen ports and six addresses in all.
- **A cable's ends are its ports nested in it, and its label keeps it apart.**
  - Ends given as each port's device and name, `connected_endpoints: [[n1, ethernet-1/1], [n2,
    ethernet-1/1]]`, exited 1 after 2.5 s: `Unable to lookup node by HFID, schema 'DcimEndpoint'
    does not have a HFID defined.`; no cable was made.
  - Ends given as `connected_endpoints` of a `kind` `InterfacePhysical` and `data` of two ports,
    each its `name` and its `device`, made one cable whose ends were the two ports the devices'
    file had made, their ids unchanged and the ports still fifteen; `infrahubctl` printed
    `Created node` for each port, with its id. A second load of the file left the same cable.
  - A file of two such cables with no `label` left one cable, with the first's id, its ends the
    second's two ports, and the first's two ports with no cable. That cable was deleted
    (`DcimCableDelete`), the branch then holding none. With each cable's `label` set (the library
    gives a cable's `label` as its human-friendly id), the file made two, and a second load left
    the same two ids and moved no port's `node_metadata.updated_at`.
- **A second load of the same files makes no object, and takes each device out of the group the
  first generation joined it to.** Before the first generation each device was a member of
  `fylgja-devices` alone (read at 21:31:06.5); at each of six reads between 21:35:46 and 21:37:42,
  after it, each was a member of a second group too, one per device, named `device_config__<hash>`.
  Over the branch so loaded, its two labelled cables and its artifacts made, the five files loaded
  again, each exit 0 in 3.1 to 13.0 s, left the count of each of the reading's 12 kinds and every
  id as they were, the members of `fylgja-devices` among them, and moved no port's
  `node_metadata.updated_at`; `infrahubctl` printed `Created node` again with the first load's
  ids. Each device was then a member of `fylgja-devices` alone, the one group its file names.
  Each device's `node_metadata.updated_at`, which had read 21:33:29.08 to 21:33:29.09 at those six
  reads, read after the load 21:33:20.89 to 21:33:20.91, each its artifact's `updated_at` when
  first read, `Pending`: earlier, and no time of the load. Six reads over 5.5 s after, a
  derivation, gave the same.
  - Read later on `main`, seeded, through `make infrahub-seed` at `73a7e53`, which loads nothing
    where `main` holds the fixture's devices. Before it, at 22:16:48 and 22:22:03, each device
    was a member of `fylgja-devices` and of `CoreGraphQLQueryGroup`s named
    `device_config__<hash>`, `n2` of three and `n1` and `n3` of two. Those groups had 13, 16 and
    13 members, each the two addresses of one device, ports, one or two cables, two or three
    devices, the platform and the manufacturer. The seed before those reads had loaded the files
    again, at 21:57:34 under `5600988`, and no device's groups were read between. The seed
    printed `main holds the fixture's devices n1, n2, n3 already: loading nothing` and the three
    configurations `Ready` 0 s after the ask, and returned at 22:22:07.23. At reads 0.5 s, 59.3 s
    and 119.3 s after that, derivations, and after a `make contract` that seeded twice more, no
    device's groups or `node_metadata.updated_at`, no group's members, and no artifact's status,
    checksum, its `updated_at` or `storage_id` differed from the read at 22:22:03.
- **Nothing is generated unasked.** With the three devices members of the group, read so at
  21:31:06.5, the branch held no artifact at reads 48.7 s and 73.9 s after that, derivations.
- **A generation is answered before anything is rendered.** `POST /api/artifact/generate/<the
  definition's id>?branch=p8-read-objects` with the body `{"nodes": []}` was answered HTTP 200,
  the body `null`, in 0.71 s. The read at 0.78 s held no artifact; the next that differed, at
  23.75 s, held three, `Pending`, with no checksum and no `storage_id`, their `updated_at` 19.2 s
  after the send; at 27.88 s all three read `Ready`, with a checksum and a `storage_id` whose
  `updated_at` was 26.7 s after the send, both derivations. Each artifact's
  `node_metadata.updated_at` moved again 4.0 s after that, a derivation, no field the read
  selected moving.
- **A second generation with nothing changed writes nothing.** Asked again, it was answered HTTP
  200 `null` in 0.79 s, and in 91 s of reads after it no status, checksum, `storage_id`, their
  `updated_at` or `node_metadata.updated_at` moved, and no `Pending` was read.
- **A regeneration rewrites each artifact in place.** After the two cables, which change each
  device's configuration, a generation was answered HTTP 200 `null` in 0.68 s. Every read showed
  each artifact `Ready`; each one's checksum and `storage_id` moved from one read to the next with
  their `updated_at`, `n3`'s at the read 8.28 s after the send, `n1`'s at 8.92 s and `n2`'s at
  11.45 s; no read showed `Pending`.
- **The stored bytes are the checksum's, and the template renders the fixture.** `GET
  /api/storage/object/<storage_id>`, with no branch, answered 200 with each artifact's bytes,
  whose MD5 was its checksum. `n2`'s 1,327 bytes were `testdata/blueprint/three-node.json`'s `n2`
  configuration byte for byte, and `n1`'s and `n3`'s 1,265 bytes the fixture's less its one
  `description` line of `ethernet-1/2`, the branch lacking the cable between them.
- **Not read:** an artifact reading `Error`, and what a generation does to one; why the first
  create took 75 s; why each device's `node_metadata.updated_at` went back to an earlier time at
  the load that took it out of its `device_config__<hash>` group (that a join moves it is read
  below, **Infrahub's own account**); what moved the artifacts' after the first generation; what
  Infrahub uses those groups for, and what a generation does to a device taken out of one.

Read on 2026-11-09 on the same instance, `main` as the run above left it, through `make
infrahub-seed` (`infrahub/seed/seed.py`, whose `hub.py` sends every request and starts
`infrahubctl`) and `make contract`. Each timing is one run. *(2026-11-09)*

- **The first seed of `main`.** `make infrahub-seed` loaded the six object files, printed the
  three configurations `Ready` 36 s after the generation was asked, and exited 0 in 110.3 s;
  `local/infrahub/seed.json` was not there after it.
- **The contract tier held it.** `make contract` passed its four tests in 76.8 s. Its module
  fixture seeded `main` again; `main` then held three devices tagged `fylgja`, each with one
  artifact `device-config`, `Ready`, the MD5 of its stored bytes its checksum, `n2`'s bytes the
  fixture's and `n1`'s and `n3`'s the fixture's less their one line each; and after one more seed
  it held 3 devices, 15 ports, 6 addresses and 2 cables, each checksum where it was.
- **A seed of a seeded `main`.** `make infrahub-seed` again, at `5600988`, which loaded the
  files again, exited 0 in 27.2 s, printing the configurations `Ready` 0 s after the ask. At
  `73a7e53`, which loads nothing where `main` holds the fixture's devices, it printed `main holds
  the fixture's devices n1, n2, n3 already: loading nothing` and the configurations `Ready` 0 s
  after the ask, and exited 0 in 3.5 s; `make contract` there passed its four tests in 6.49 s.
- **Not read:** a seed of a `main` holding part of the fixture.

Read on 2026-11-09 on the same instance, `main` seeded as the run above left it: every write on a
scratch branch made from it for the reading (`p8-read-1` to `p8-read-4`, each `BranchCreate` with
`sync_with_git: false`) and deleted after, as the admin; schema loads by `infrahubctl` through
`Hub.ctl`, every other request through `hub.py` by scripts of the reading's own, which gave the
client a timeout of 300 s. `main` read no event from the reading's start to its last read of
`main` at 23:14:09, after `make contract` and before `p8-read-4`'s one write; its artifacts read
the same at the start and at that read, and its schema hash the same before the schema loads and
at that read; `make contract` passed, `main`'s stamps reading the same before and after it. A write
was read by the whole stamps read below before it and after its events had been quiet for 10 s,
and by the branch's events, polled about every 0.25 s. The 1.11.2 record is the archived
repository's. Each timing is one run unless two are given. *(2026-11-09)*

- **An artifact through its device.** `DcimDevice { ... on CoreArtifactTarget { artifacts } }`
  answered each device's one `CoreArtifact`, its `name`, `status`, `checksum`, `storage_id` and
  `content_type` each with an `updated_at`, and `definition { node { name artifact_name } }` both
  `device-config`. On the seeded branch point `status`, `checksum` and `storage_id` carried one
  stamp, `name` and `content_type` the artifact's creation, and the edge's `node_metadata` read
  `created_by` the admin and `updated_by` the task workers' account (`agent`). `definition { node {
  transformation { node { query { node { id } } } } } }` answered the query's id from there.
- **The stored bytes, with a token and without.** `GET /api/storage/object/<storage_id>` answered
  200 with the same bytes to the admin's token and to none, with no `Content-Type` header; the MD5
  of each was its artifact's `checksum`, three of three, and `n1`'s again after its rewrite.
- **A generation rewrites in place, `Ready` throughout.** `n1`'s description edited, then a
  generation asked: `n1`'s `checksum.updated_at` was 20.26 s after the ask was sent, a derivation;
  `checksum`, `storage_id` and the edge's `node_metadata.updated_at` moved to that one instant,
  `status.updated_at` did not move and `status` read `Ready` at every read; `n2`'s and `n3`'s
  checksums and stamps did not move. `n1`'s new bytes differed in the one line `# platform Nokia SR
  Linux; FYLGJA-MARKER-read`. Two later generations moved all three checksums, 6.4 to 7.0 s and
  12.8 to 13.7 s after their asks (derivations), `status.updated_at` unmoved through the three, as
  the 1.11.2 record has it. Each rewritten artifact's `node_metadata.updated_by` then read the
  admin, who asked each generation; no other account asked one.
- **Nothing was generated unasked.** After `n1`'s description edit, with no generation asked, no
  artifact's checksum, storage id or stamp moved at the reads from 12.4 s to 121.1 s after the
  write's answer. D-082's Context has Infrahub regenerate "some time after" an edit; here it did
  not.
- **An artifact at a past time.** Pinned at T1, before that generation, the read answered `n1`'s
  earlier checksum, storage id and stamps, and pinned at T2, after it, the new; the earlier storage
  id's object was still served, its MD5 the earlier checksum. Pinned at exactly `n1`'s new
  `checksum.updated_at` it answered the new `checksum` and `storage_id` values with the earlier
  stamps on both and on the edge; a microsecond before, the earlier values; a microsecond after, the
  new values and stamps, `Ready`. The 1.11.2 record had the stamp itself answer the earlier version.
- **Which stamps each write moved.** The stamps read: `node_metadata { created_at updated_at
  created_by updated_by }` on the edge of each tagged `DcimDevice`, of its `interfaces`, its
  `platform` and that platform's `manufacturer`, its `tags`, and each port's `ip_addresses`; each
  cabled port's `connector` through `InterfacePhysical(device__ids:, connector__isnull: false)`;
  each attribute's `updated_at`; and `DcimCable` and `IpamIPAddress` from the root. Each write moved
  what follows and nothing else in that read, each stamp to a time between its send and its answer
  but the one that went back:
  - `n1`'s description edited: its `description.updated_at` and `n1`'s `updated_at`, `updated_by`
    the admin. The same value written again: nothing, and no event.
  - A port's status edited: the attribute and the port's edge; not its device's.
  - A port created on `n1`: the port's edge, `created_at` its `updated_at`, and `n1`'s. That port
    deleted: `n1`'s, forward to the delete.
  - **An `IpamIPAddress` created on a port**: the address's edge under the port's `ip_addresses`,
    and the port's edge; not the device's. The address's `created_by` and `updated_by`, and the
    port's new `updated_by`, read `__system__`, the admin's token having sent it. Its `address`
    edited: the address's `address.updated_at`, and its own `node_metadata.updated_at` 0.26 s and
    0.03 s after that (derivations); not the port's, not the device's. The address's `updated_by`
    read `__system__` before the edit and after it, the edit's event's `account_id` the admin's.
    Deleted: the port's, forward to the delete. Each of the three read twice, on two ports, alike;
    the creates took 9.1 s and 4.3 s.
  - A cable created between `n1:ethernet-1/2` and `n3:ethernet-1/2`: each end port's edge, and its
    `connector { node_metadata }`, the cable's own; not a device's. Deleted: each end port's,
    forward to the delete, as on 1.11.2.
  - The seeded cable `n2:ethernet-1/2|n3:ethernet-1/1` re-ended to `n2:ethernet-1/2` alone
    (`DcimCableUpdate`): the cable's, the remaining port's `connector`, and the former port's edge.
    The 1.11.2 record had a re-ending stamp nothing.
  - A tag made on the branch added to `n1` (`RelationshipAdd`): `n1`'s; removed again
    (`RelationshipRemove`), `n1`'s went back to its value before the add, the port's creation, as
    on 1.11.2.
  - The tag `fylgja`, which `main` gave `n3`, removed on the branch and added again, read through
    `n3` by its name alone (without the tag, `n3` leaves the tag-scoped read): `n3`'s, forward at
    the removal, and forward again at the add.
  - The platform's name edited: the `platform` edge on each device; no device's own.
  - The tag made, and an internal query group's description edited: nothing.
- **Pinned at a write's stamp.** Pinned at exactly `n1`'s new `description.updated_at` the read
  answered the new description with its earlier `updated_at` and the earlier `node_metadata`; a
  microsecond before, the earlier description; a microsecond after, the new value and stamps, as on
  1.11.2. The whole stamps read pinned at T1 answered the unpinned read taken before T1.
- **An uncabled port's `connector { node_metadata }` reads null.** Selected on all five ports of
  `n1`, it answered the cabled port's and `node_metadata: null` for the four others, HTTP 200 with
  no error; the 1.11.2 record had the page refused.
- **The branch's events.** `InfrahubEvent(branches: [<branch>], since: <branched_from>, order:
  DESC, limit:, offset:)` answered `count` and `edges`; `limit: 50` was answered, 51 and 100
  refused `The parameter 'limit' can't be above 50` (HTTP 200, `http_status` 422), and no `limit`
  answered 10. `/graphql/main` and `/graphql/p8-read-1` answered the same 74 events. Every event has
  `id`, `event`, `branch`, `account_id`, `occurred_at`, `level`, `has_children`, `parent_id`,
  `primary_node { id kind }` and `related_nodes`; a `NodeMutatedEvent` `attributes { name action
  value value_previous kind }` and `relationships { name action peer { id kind } }`; an
  `ArtifactEvent` `checksum`, `checksum_previous`, `storage_id`, `storage_id_previous` and
  `artifact_definition_id`; a `GroupEvent` `members` and `ancestors`.
- **What each write's events named**, each under the admin's `account_id`:
  - A description or a port's status edited: `infrahub.node.updated` on the node, the attribute
    `UPDATED`; the port's names its device in `related_nodes`, the device's nothing.
  - A port created or deleted: `node.created` or `node.deleted` on it, and `node.updated` on its
    device (`interfaces` `ADDED` or `REMOVED`).
  - **An address created: no event**, of any branch, from before its send to 5 s after its return,
    nor among the branch's events read after; the second, none in the 12.6 s after its send. Its
    `address` edited: `node.updated` on the address alone, `related_nodes` empty, so naming no port
    and no device. Deleted: `node.deleted` on it (`interface` `REMOVED`), then `node.updated` on its
    port (`ip_addresses` `REMOVED`) and on the namespace.
  - A cable created, deleted or re-ended: an event on the cable, then `node.updated` on each port
    it took or left (`connector` `ADDED` or `REMOVED`).
  - The delete of a node a generation had joined to a query group (the cable, the first address,
    the port): `node.updated` on each such group and `group.member_removed`, besides the above.
  - A tag added or removed: `node.updated` on the device, `tags` `ADDED` or `REMOVED`. A tag made:
    `node.created` on it. The platform's name: `node.updated` on the platform, naming no device. A
    group's description: `node.updated` on it, `attributes` empty.
  - Each write's first event's `occurred_at` was within 4 ms of its mutation's answer and 0.03 to
    2.46 s after its stamp (derivations). Its events were first read 0.49 to 5.92 s after the answer
    (derivations); in reads 0.1 s apart, a write's new value and stamp were read at its answer, a
    read pinned a microsecond after the stamp at the first try 0.17 s on, and its event 3.74 s on.
- **What a generation adds to the events.** For each artifact rewritten, `node.updated` on the
  `CoreArtifact` (`checksum` and `storage_id` `UPDATED`) and `infrahub.artifact.updated`
  (`checksum_previous` and `checksum`, the device in `related_nodes`), under the admin's
  `account_id`, who asked, 0.05 to 1.71 s after the checksum's stamp. For each node that joined a
  query group, `node.updated` on it (`member_of_groups` `ADDED`) and `group.member_added`; for each
  taken out of one, `REMOVED` and `group.member_removed`; both under `agent`. After the first
  generation no node joined or left a group, and it added no group event; no `artifacts` update on
  a device was read.
- **A deleted branch's events.** After `BranchDelete`, `p8-read-1`'s 78 events still read by its
  name since its `branched_from`, the same ids.
- **Infrahub's own account.** After the second generation, the new port, the new cable and the new
  address each joined a query group (`member_of_groups` `ADDED`, by `agent`), and each one's
  `node_metadata.updated_at` moved 7.9 s after the last checksum's stamp (a derivation),
  `updated_by` `agent`, `created_at` and `created_by` unmoved; so did `n1`'s and `n3`'s, each
  joining a group it had not been in. The third generation took eight nodes out of the groups,
  each by `agent`: the stamps of five, `n2`, `n3`, two ports and a cable, moved forward 2.1 to 2.3 s
  after the last checksum (derivations), each having left a group it had not joined on the branch;
  the stamps of the other three, `n1`, `n1:ethernet-1/2` and `n3:ethernet-1/2`, did not move, each
  having left only the group it had joined at the second generation. The three
  `CoreGraphQLQueryGroup(group_type__value: "internal", query__ids: [<the query's id>])` read
  `created_by` and `updated_by` `agent`. The cable that had joined two groups at the second
  generation, deleted by the admin: the two groups it left read `updated_by` the admin,
  `created_by` unmoved; an internal group's description edited by the admin, likewise.
- **Nothing but its name tells the account.** `admin` and `agent` read alike: `account_type`
  `User`, `status` `active`, `is_externally_managed` false, `description` null, each a member of
  `Super Administrators` alone, both created and last updated by `__system__`; they differ in
  `name`, `label` and id. `__system__` is named for the admin's address creates and edits (above).
- **No latest write in what was read of a branch.** `Branch(name:)` answers `id`, `name`,
  `description`, `origin_branch`, `branched_from`, `status`, `graph_version`, `created_at`,
  `sync_with_git`, `is_default` and `schema_differs_from_default_branch`: each read the same at the
  branch's creation and at 23:00:48, before its last three writes, and `branched_from`,
  `created_at` and `status` read the same after each write but the two read through `n3` alone;
  `main`'s answers its `branched_from` too. `InfrahubBranch`'s edge `node_metadata` read the
  branch's creation as `updated_at` at the same reads. `InfrahubInfo` answers `version` and
  `deployment_id`, and the headers are `date` in whole seconds, `server`, `content-length`,
  `content-type`, `x-process-time` and `x-request-id`.
- **The newest stamp, the newest event, and the pin after both.** After each write and generation,
  the branch quiet 10 s, the newest of the read's edges' `node_metadata.updated_at` and the
  artifacts' `checksum.updated_at` was set against the newest event's `occurred_at` (derivations):
  the event was the later, by 0.03 to 2.48 s, after each generation and each write that touched the
  read; by 19.2 s and 27.1 s where it did not (a tag made, a group's description); by 68.5 s where
  the stamp went back (the tag removed). The stamp was the later after each address create, which
  made no event. A read pinned a microsecond after the later answered what the unpinned read did,
  every device, port, cable, address, checksum and stamp, after each of 19 writes and 3 generations.
- **The times' layouts.** In one read at 22:58:43, of the whole stamps read and of every event of
  `p8-read-1` then, each of the 392 times was `+00:00` with six fractional digits; `Branch`'s
  `branched_from` and `created_at` were the `Z` layout with six. Each, sent back unchanged as `at`,
  was answered, and so were nine, seven and no fractional digits.
- **The library's kinds' hashes.** `GET /api/schema/summary?branch=` answers `main`, the branch's
  hash, and `nodes` and `generics`, a hash a kind; 79 and 52 on `main`, the six files' 27 among
  them (`DcimDevice` `74e07e78…`). On a branch just made, after the six files loaded again there
  (`already up to date`) and after an unrelated kind loaded there, the 27 read `main`'s hashes, the
  branch's hash moving at the unrelated kind alone. One attribute added to `DcimDevice` by an
  extension then moved its hash and none of the other 26. On another branch, the attribute added
  and removed again (`state: absent`), `DcimDevice` read `main`'s hash again.
- **A kind's hash is not its file's.** One kind's file loaded on two scratch branches of the one
  instance gave two hashes, and one extension of `DcimDevice` two. The image's
  `HashableModel.get_hash` hashes every field it does not exclude, `id` among them, and a node's
  adds its attributes' and relationships' (`infrahub/core/models.py`, `schema/basenode_schema.py`),
  read in the image's files and not by a run; `/api/schema` gives each kind and attribute an `id`.
- **Nothing answers where a schema came from.** The 27 kinds' entries in `GET /api/schema` hold no
  commit, no `opsmill`, `github`, `schema-library` or `COMMIT`, no path and no URL.
- **A pinned query is checked against the branch's present schema.** With T0 before an extension
  added `p8_read_note` to `DcimDevice`, T1 after it and a value written, and T2 after its removal: a
  query selecting it was refused unpinned and at T0 before the extension (`Cannot query field
  'p8_read_note' on type 'DcimDevice'.`, HTTP 200, `http_status` 500); after it, answered at T0,
  `null`, in 16.7 s, and at T1 the value; after the removal, refused unpinned and at T0, T1 and T2,
  while a query not selecting it answered at T1. So T0 was refused, then answered, then refused;
  the 1.11.2 record has a pinned query checked so. A kind loaded after T1 counted 0 at T0 and at T1
  with no error, in 13.9 s and 13.7 s, as on 1.11.2. `/api/schema` sent `at` T0 listed that kind
  and the attribute, its hash the unpinned one, as an `at` changed nothing there in this section's
  first run.
- **Not read:** a manufacturer's edit, a cable's attribute edit, a device created, and a node read
  at its own creation's stamp; `node_metadata__updated_at__after`; why an address's create makes no
  event and is written as `__system__`, and why its edit leaves `__system__` as `updated_by`; why a
  re-ending and a removal of what `main` made now stamp; why `agent`'s removal of a membership the
  branch's own generation had added moved no stamp; a kind's hash on another instance; an artifact
  reading `Error`; a proposed change's regeneration on 1.11.11; a device's `platform` relationship
  changed; an address moved to another port, its `interface` edited.
- **What a stale rule can be built on**, from the bullets above alone:
  - *A stamp the 1.11.2 rule read shows*, on the device's edge: its own attribute edit, a port made
    or deleted, a tag added, a relationship `main` made removed; on a port's edge: its attribute
    edit, an address made on it or deleted from it, a cable made or deleted at it, and a cable
    re-ended away from it; on the remaining port's `connector`: that re-ending; on the `platform`
    edge: the platform's edit (**Which stamps each write moved**). A rewrite shows on
    `checksum.updated_at` (**A generation rewrites in place, `Ready` throughout**).
  - *Only an event shows*: a relationship removed on the branch that added it, the stamp going back
    (**Which stamps each write moved**, **What each write's events named**); `agent`'s removal of a
    node from the group it had joined at the second generation, and no other, which moved no stamp
    (**Infrahub's own account**, **What a generation adds to the events**); and a write outside the
    read.
  - *Neither such a stamp nor an event naming the device or a port shows* **an address's `address`
    edited**: it moves no stamp of the device's, its ports', platform's, manufacturer's or
    connectors' edges, and its event names the address alone; only the address's own
    `node_metadata` and attribute stamp move, read under its port's `ip_addresses`, its
    `updated_by` reading `__system__`. An address made shows by its port's stamp alone, with no
    event (**Which stamps each write moved**, **What each write's events named**).
  - *Infrahub's own writes*: `agent` writes the query groups' joins and removals, and the stamps
    those move where they move, after a generation, and is the groups' `created_by`, which an
    operator's write did not move; the artifacts' rewrite was written as the admin, who asked; no
    other account asked. `updated_by` and the account's name tell them apart, and nothing else
    does; they do not where `agent`'s restamp leaves an edge naming `agent` over an operator's
    earlier write (`n1` after the admin's port create, at the second generation), nor where
    `__system__` is named for an operator's address create and edit (**Infrahub's own account**,
    **Nothing but its name tells the account**).
  - *The latest write* is no field of what was read (`Branch`, `InfrahubBranch`'s `node_metadata`,
    `InfrahubInfo`, the headers), and was the later of the newest stamp and the newest event: the
    event by 0.03 to 2.48 s after each generation and each write the read touched, by 19.2 to
    68.5 s where it did not or the stamp went back; the stamp the later after an address create.
    A stamp was read at its write's answer; events 0.49 to 5.92 s after it; `agent`'s group writes
    2.1 to 7.9 s after the checksums (**No latest write in what was read of a branch**, **What each
    write's events named**, **The newest stamp, the newest event, and the pin after both**,
    **Infrahub's own account**).
  - *The pin*: at exactly a stamp, the write's values with the earlier stamps; a microsecond after,
    the write; a microsecond after the later of stamp and event, the branch quiet 10 s, what the
    unpinned read answered (**An artifact at a past time**, **Pinned at a write's stamp**, **The
    newest stamp, the newest event, and the pin after both**).

Read on 2026-11-10 on the same instance, `main` seeded as the runs above left it: on a scratch
branch `p8-read-6`, made from `main` by `BranchCreate` with `sync_with_git: false` and
`wait_until_completion: true` and deleted at the end; `infrahubctl object load` through `Hub.ctl`,
and every other request through `hub.py` by a script of the reading's own, which gave the client a
timeout of 300 s. Each timing is one run. *(2026-11-10)*

- **A branch deleted and made again under its name at once.** `p8-read-6`'s first `BranchCreate`
  answered `ok` in 9.6 s. Holding a third cable and an address of its own, and two artifacts
  rewritten on it (below), it was deleted: `BranchDelete` answered `ok` in 8.5 s, and a
  `BranchCreate` of the same name, sent as that answer came, answered `ok` in 12.7 s, with a new id
  and `branched_from`, `status` `OPEN`. The branch then read the artifact definition
  `device-config`, two cables, six addresses, none on `n1:ethernet-1/2`, fifteen ports, and each
  artifact's checksum, its stored bytes and its `checksum.updated_at` as `main` read them before the
  reading. `InfrahubEvent` of its name answered no event since its new `branched_from`, and 24 since
  the deleted branch's. The last `BranchDelete` answered `ok` in 6.1 s. No create failed; the
  1.11.2 record has one that failed with the branch made all the same.
- **`Branch(name:)`** answers HTTP 200 and an empty list for a branch not there, and a list of one
  for a branch there.
- **The two staged edits as object files**, each loaded from a copy outside the tree whose bytes
  `infrahub/seed/stages/` then took.
  - `1-third-link.yml`, one `DcimCable` labelled `n1:ethernet-1/2|n3:ethernet-1/2` with its two
    ports nested in it as `main`'s cables have them, loaded with exit 0 in 9.4 s; `infrahubctl`
    printed `Created node` for each port and for the cable, `n1:ethernet-1/2`'s with the id `main`
    had given it (the other port's id was not read on `main`). The branch then held three cables,
    six addresses and fifteen ports. Generated, `n1`'s and `n3`'s checksums moved and `n2`'s did
    not, all three `Ready` 26 s after the ask, and the three stored configurations were
    `testdata/blueprint/three-node.json`'s byte for byte, 1,327 bytes each.
  - `2-n1-address.yml`, an `InterfacePhysical` named by its `name` `ethernet-1/2` and its `device`
    `n1`, setting nothing else, with one `IpamIPAddress` `192.0.2.1/24` nested under it, loaded with
    exit 0 in 11.5 s, printing `Created node` for the address and for the port, with the port's
    id. The port then read the one address, `status`
    `active` and `mtu` 1500 as before; the branch held seven addresses, three cables and fifteen
    ports. Generated, `n1`'s checksum moved and `n2`'s and `n3`'s did not, all three `Ready` 9 s
    after the ask; `n1`'s 1,465 bytes were the fixture's with `set / interface ethernet-1/2
    subinterface 0 ipv4 admin-state enable` and `set / interface ethernet-1/2 subinterface 0 ipv4
    address 192.0.2.1/24` after `set / interface ethernet-1/2 subinterface 0 admin-state enable`,
    and nothing else changed.
- **A narrower read finds the same newest stamp.** 20 s after the second generation, one query of
  `node_metadata { updated_at }` on the edges of each tagged device, its platform, the platform's
  manufacturer, its tags, its ports, each port's addresses, its connector and the connector's ends,
  and its artifacts, with each artifact's `checksum { updated_at }`, and on the edges of every
  `DcimCable`, every `IpamIPAddress` and each address's `interface`, answered 53 stamps. Its newest,
  `2026-11-10T00:07:35.454154+00:00`, under the new address's edge, was the newest edge stamp or
  checksum of the stamps read the run above describes, taken just before it. The branch's newest
  event, a `group.member_added`, was 0.12 s after that stamp (a derivation), and a read pinned a
  microsecond after the event answered what the unpinned read did.
- **Not read:** a `BranchCreate` that fails or goes unanswered, none doing so here; a branch deleted
  with ~~a proposed change~~ (read for a closed one on 2026-11-12, "The runner, the block and the
  seeds, on the cluster's core") or a mark naming it; an event of the deleted branch's later than the
  new branch's `branched_from`.

Read on 2026-11-10 on the same instance, `main` seeded and the registration as the runs above left
them, through `make infrahub-seed` (`infrahub/seed/seed.py`, whose `hub.py` sends every request and
starts `infrahubctl`) and `make contract`, at `01d387f` unless said. Each timing is one run unless
more are given. *(2026-11-10)*

- **The seeded branch made.** Before that commit, at its tree but for a help text, a signature's
  line breaks and a docstring, `make infrahub-seed` found no `third-link`, loaded nothing on `main`,
  made the branch in 12 s, printed each stage's configurations `Ready` 19 s and 15 s after their
  asks, wrote `local/infrahub/seed.json` and exited 0 in 93.4 s.
- **The branch remade, three times at `01d387f`**: twice by `make contract`'s seeds and once by
  `make infrahub-seed` after them. Each deleted the earlier seed's `third-link`, in 8, 10 and 11 s,
  and made it again, in 20, 25 and 23 s, each create answered; each first stage's configurations
  read `Ready` 17, 9 and 12 s after the ask, and each second's 15, 9 and 9 s after. `make
  infrahub-seed` exited 0 in 113.5 s.
- **The contract tier held it.** `make contract` passed its six tests in 213.2 s, its module
  fixture and its last test each running the seed whole: `main` held two cables and six addresses,
  each configuration `Ready`, the MD5 of its stored bytes its checksum, and the fixture's bytes less
  `n1`'s and `n3`'s one line each; `seed.json` named `third-link`, `tag:fylgja` and the stages
  `third-link` and `n1-address`, the first's time earlier; pinned at the first stage's time, the
  branch held three cables and six addresses, none on `n1:ethernet-1/2`, and the three
  configurations were `testdata/blueprint/three-node.json`'s byte for byte; pinned at the second's,
  seven addresses, `192.0.2.1/24` on `n1:ethernet-1/2`, and `n1`'s configuration the fixture's with
  its two `ipv4` lines, `n2`'s and `n3`'s unchanged; unpinned, the branch read as at the second
  stage's time; and a second seed gave the same counts and bytes at both stages, at later times,
  `main` reading as it had.
- **The checksums at each stage's time were the scratch branch's.** Pinned at the times
  `seed.json` held after the last seed, the branch read three cables and six addresses at the
  first, `n1`'s checksum `28881d3d…` and `n3`'s `95a3a917…`, and seven addresses at the second,
  `n1`'s `6cf1b0c7…`; `n2`'s read `092ca9f6…` at both, as `main`'s read at the start of the run
  above. Those are the checksums that run read on `p8-read-6` after the same stages.
- **Not read:** a seed whose wait lapses on the instance, the pure tier holding it; a seed of a
  `main` holding none of the fixture since the branch was added, the first seed of an empty `main`
  having been read before it was.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the run above
left them: the version and the refusal under 200 sent with curl 8.18.0, with the reader's token in
the header unless a bullet says otherwise; the schema and the reads on a branch sent over httpx
0.28.1 by a script of the reading's own with the reader's token, its writes through the reader's
contract tier's writer (`readers/infrahub/tests/contract/writer.py`, the admin's token) on a branch
`fylgja-contract-89d6bad3`, made from `main` by `BranchCreate` with `sync_with_git: false` and
`wait_until_completion: true` and deleted at the end; and the reader's transport through its
contract module. The branches listed were `main` and `third-link` before the reading and after
it, and `main`'s schema hash, `217c3a81…`, the same. Each timing is one run. *(2026-11-10)*

- **A query refused under HTTP 200 carries its status in each error.** A query selecting a field
  `DcimDevice` lacks, sent to `/graphql/main`, was answered HTTP 200 with `{"data": null,
  "errors": [{"message": "Cannot query field 'fylgja_no_such_field' on type 'DcimDevice'.",
  "locations": [{"line": 1, "column": 52}], "extensions": {"code": "UNDEFINED_ERROR",
  "http_status": 500, "data": {}}}]}`, and the same pinned at `seed.json`'s first stage's time.
  Selecting two such fields gave two errors of that shape, in the order of the selection, each
  with `http_status` 500. The answer's headers were `date`, `server`, `content-length`,
  `content-type`, `x-process-time` and `x-request-id`, none of them a status.
- **`/api/info` refuses a wrong token.** `GET /api/info` with no `X-INFRAHUB-KEY`, and with the
  reader's token, answered HTTP 200 `{"deployment_id": …, "version": "1.11.11"}`; with a token
  `wrong-<8 hex>` it answered HTTP 401 `{"data": null, "errors": [{"message": "Invalid token",
  "extensions": {"code": 401}}]}`. So the reader's `connect`, which reads it first, refused a
  wrong token there, before any query.
- **A nested list is answered whole, with no limit.** On the branch, a device `fc-dense` made, then
  given 120 `InterfacePhysical` by six requests of 20 creates each, 2.0 to 3.2 s a request and
  14.8 s in all: `DcimDevice(name__value: "fc-dense") { count edges { node { id interfaces { count
  edges { node { id } } } } } }`, with no `limit` on either list, answered `interfaces` with
  `count` 120 beside 120 edges of 120 distinct ids. The root list
  `InterfacePhysical(device__ids: [<its id>])` with no `limit` answered `count` 120 and 120 edges;
  with `limit: 100`, offset 0 answered 100 edges and offset 100 answered 20, each beside `count`
  120, their 120 ids the nested list's.
- **An `at` past the microsecond is cut to it.** On the branch, `fc-dense`'s `description` changed
  from `FYLGJA-CONTRACT-before` to `FYLGJA-CONTRACT-after` (`DcimDeviceUpdate`, answered 3.65 s
  after its send, a derivation); unpinned, its `description.updated_at` and its edge's
  `node_metadata.updated_at` then read `T`, `2026-11-10T03:28:40.233308+00:00`. Pinned a
  microsecond before `T`, the read answered the earlier description and the earlier stamps,
  `03:28:08.747163` and `03:28:24.884496`. Pinned
  at `T`; at `T` with a seventh digit `1`, `5` or `9`; and at `T` with the nine digits `…308500`
  and `…308999`: the new description with the earlier stamps, as at `T`. Pinned at the next
  microsecond, `…40.233309+00:00`: the new description and both stamps `T`. Every read was HTTP
  200. So Infrahub cuts every digit past the sixth, neither rounding nor reading it, a derivation.
- **The schema's entries.** `GET /api/schema?branch=main` answered 856,677 bytes, `nodes` a list
  of 70 entries and `generics` of 52, each holding `kind`, which was its `namespace` and its `name`
  joined in every entry. `DcimDevice.name`'s entry held 24 keys, `name`, `kind`, `optional`,
  `choices` (null) and `default_value` among them, and `DcimDevice.platform`'s 24, `name`, `peer`,
  `kind`, `cardinality` and `optional` among them; the first of `DcimDevice.status`'s choices held
  `name`, `label`, `description` and `color`. `DcimInterface`'s entry held `used_by`, and four
  generics' read: `DcimInterface`'s `InterfacePhysical` and `InterfaceVirtual`, `DcimConnector`'s
  `DcimCable`, `DcimGenericDevice`'s `DcimDevice`, `DcimEndpoint`'s `InterfacePhysical`. Three
  Dropdowns read `optional: true`: `DcimDevice.status`, `default_value` `active`, which
  `infrahub/schema/dcim/dcim.yml` declares with `default_value: active` and `optional: false`;
  `InterfacePhysical.status`, `default_value` `active`, its choices holding `disabled`, which
  `InterfacePhysical` inherits from `DcimInterface`, where the file declares it with
  `default_value: "active"` and `optional: false`; and `InterfacePhysical.role`, no default, its
  choices holding `management`, which the file declares on `DcimInterface` with `optional: true`.
- **A schema load answers its hash.** On the branch, `POST /api/schema/load?branch=<it>` of one node
  kind, `FylgjacontractReading`, was answered HTTP 200 in 23.3 s, its body's keys `diff`, `hash`,
  `previous_hash`, `schema_updated` and `warnings`, `previous_hash` the branch's hash that
  `GET /api/schema/summary?branch=<it>` answered before the load. That endpoint answered the load's
  `hash`, listing the kind, at its first read after the load returned. `GET /api/schema` was not
  read after the load; in the bullet **The schema over REST**, "a read of the schema" did not show
  a kind loaded on `main` until 6 s after its load returned.
- **The reader's transport held it.** Its contract module passed its six tests in 23.4 s:
  `connect` read the version `/api/info` answered; `devices` on `fylgja-contract-none` was refused
  with 404, at `2000-01-01T00:00:00.000000+00:00` on `main` with 422 and at `yesterday` with 400;
  a wrong token was refused at the connect with 401; `main` at `seed.json`'s first stage's time
  read three devices `n1`, `n2` and `n3` of `SR Linux` and `Nokia`, each with one artifact
  `device-config`, and 15 ports, four of them on a `DcimCable` of two `InterfacePhysical` ends,
  every list as long as its `count`; and the ports of a device given 120, on a branch of the
  module's own, were read in two requests, 120 distinct.
- **Not read:** a nested list longer than 120, or nested two deep (a port's `ip_addresses` under
  a device's `interfaces`); an `at` past the microsecond in the `Z` layout; the bodies of the 404,
  422 and 400 the transport was answered, which its module did not keep.

Read on 2026-11-10 on the same instance, as the runs above left it: `GET /api/schema?branch=main`
sent over httpx 0.28.1 with the reader's token by a script of the reading's own, which printed, for
each kind and field of the reader's schema table (`readers/infrahub/src/fylgja_infrahub/schema.py`),
the entry's `namespace`, `name`, `used_by` and `inherit_from`; each attribute's `kind`, `optional`,
`default_value`, `inherited` and its choices' names; and each relationship's `peer`, `kind`,
`cardinality`, `optional` and `inherited`. Then the reader's schema check through its contract
module. Each timing is one run. *(2026-11-10)*

- **The table's kinds on `main`.** HTTP 200, 856,677 bytes in 1.12 s, `main` `217c3a81…`; the
  top-level keys `generics`, `main`, `namespaces`, `nodes`, `profiles` and `templates`, with 70
  nodes and 52 generics. Each kind below was its entry's `namespace` and `name` joined, and none of
  the six nodes answered a `used_by`:
  - `DcimDevice`, `inherit_from` `CoreArtifactTarget`, `DcimGenericDevice` and
    `DcimPhysicalDevice`: `name` Text, `optional: false`; `tags` to `BuiltinTag`, `Attribute`,
    `many`; `platform` to `DcimPlatform`, `Attribute`, `one`; `interfaces` to `DcimInterface`,
    `Component`, `many`; `artifacts` to `CoreArtifact`, `Generic`, `many`; the four relationships
    `optional: true`, and all five fields `inherited: true`.
  - `DcimPlatform`, its `inherit_from` empty: `name` Text, `optional: false`; `manufacturer` to
    `OrganizationManufacturer`, `Attribute`, `one`, `optional: true`; neither inherited.
  - `OrganizationManufacturer`, from `OrganizationGeneric`: `name` Text, `optional: false`,
    inherited.
  - `InterfacePhysical`, from `DcimInterface`, `InterfaceLayer2`, `InterfaceLayer3`,
    `DcimEndpoint` and `InterfaceHasSubInterface`, each field below inherited: `name` Text,
    `optional: false`; `role` Dropdown, `optional: true`, its choices `upstream`, `peering`,
    `management`, `customer`, `core` and `access` in that order; `status` Dropdown,
    `optional: true`, `default_value` `active`, its choices `provisioning`, `maintenance`, `free`,
    `disabled` and `active`; `device` to `DcimGenericDevice`, `Parent`, `one`, `optional: false`;
    `connector` to `DcimConnector`, `Attribute`, `one`, and `ip_addresses` to `IpamIPAddress`,
    `Attribute`, `many`, each `optional: true`.
  - `IpamIPAddress`, from `BuiltinIPAddress`: `address` IPHost, `optional: false`, inherited;
    `interface` to `InterfaceLayer3`, `Attribute`, `one`, `optional: true`, not inherited.
  - `DcimCable`, from `DcimConnector`: `label` Text, `optional: true`, not inherited;
    `connected_endpoints` to `DcimEndpoint`, `Attribute`, `many`, `optional: true`, inherited.
  - The generics, none answering an `inherit_from`: `DcimConnector`, `used_by` `DcimCable`, its
    `connected_endpoints` as `DcimCable`'s but not inherited; `DcimGenericDevice`, `used_by`
    `DcimDevice`; `DcimInterface`, `InterfacePhysical` and `InterfaceVirtual`; `DcimEndpoint`,
    `InterfacePhysical`.
- **Of the table's eight attributes**, the one with a `default_value`, `InterfacePhysical.status`,
  read `optional: true`; of the seven with none, the four `name`s and `address` read
  `optional: false`, and `role` and `label` `optional: true`.
- **The reader's schema check held it.** Its contract module passed its one test in 0.85 s:
  `main`'s schema answered a hash of hex digits, and `check` no finding.
- **Not read:** the schema of `third-link`, or of a branch that differs from the table; what
  `namespaces`, `profiles` and `templates` hold.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the runs above
left them, `seed.json` naming `third-link`, `tag:fylgja` and the stages `third-link` and
`n1-address`: the reader's `read` through its contract module, with the reader's token and the
seed's reader document, `infrahub/seed/reader.yaml`, each read pinned at a stage's time. Each
timing is one run. *(2026-11-10)*

- **The reader's read held it.** Its contract module passed its four tests in 17.85 s. `main` at
  the first stage's time read the devices `n1`, `n2` and `n3`, each `nokia_srlinux`, and the
  links `n1:ethernet-1/1` to `n2:ethernet-1/1` and `n2:ethernet-1/2` to `n3:ethernet-1/1`;
  `third-link` at the same time read the same devices and those links with `n1:ethernet-1/2` to
  `n3:ethernet-1/2` between them, its blueprint id `testdata/blueprint/three-node.json`'s. Each
  list was sorted, each blueprint validated with no problem, and no read filed an error. At each
  of the two stages each device's configuration was not empty and its MD5 was the checksum its
  artifact listed, `n1`'s differing between the two; the first stage read again after the last
  gave `n1`'s configuration as first read. `tag:fylgja-contract-none` on `main` was `scope.empty`,
  with no blueprint.
- **Not read:** a read refused for a device's artifact; a stored object Infrahub does not serve.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the run above
left them, `seed.json` unchanged: the reader's stale rule and `head` through its contract module,
with the reader's token and the seed's reader document, its writes through the tier's writer (the
admin's token) on a branch `fylgja-contract-<8 hex>`, made from `main` and deleted at the end; then
the reader's contract modules together. The branches listed after both were `main` and
`third-link`. Each timing is one run. *(2026-11-10)*

- **The reader's stale rule held it.** Its contract module passed its four tests in 107.18 s. Each
  of `third-link`'s two stages, read at its time, filed no error and gave a blueprint, and read
  twice gave two documents equal but for `observed_at`, of one blueprint id. On the writer's
  branch, the address of `n1:ethernet-1/10` edited to `192.0.2.10/24` (`IpamIPAddressUpdate`) and
  `head` asked 10 s after, the read at `head` filed one error, `artifact.stale` for `n1`, and no
  blueprint, `n1`'s artifact reading the status and checksum it read before the edit. A generation
  was then asked (`POST /api/artifact/generate/<the definition's id>?branch=`, `{"nodes": []}`), and
  read every 2 s until `n1`'s checksum moved with its status `Ready`; `head` asked 10 s after was
  later than the first, and the read at it filed no error, `n1`'s configuration holding
  `192.0.2.10/24`. `head` of `third-link` read as a time, and the reads at the last stage's time and
  at `head` gave one blueprint id.
- **The reader's contract modules together** passed their fifteen tests in 142.30 s, the read's
  four among them, whose reads of `main` and `third-link` at the stages' times, each now judging
  the stale rule, filed no error.
- **Not read:** `head` of a branch with no write since it was made; how long the regeneration took,
  which the module did not keep.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the runs above
left them: on a branch `fylgja-contract-<8 hex>` made from `main` by the reader's contract tier's
writer (the admin's token) and deleted at the end, a virtual interface and an address made on `n1`;
then the reader's stamps document, its `ip_addresses` selected on `InterfaceLayer3`, sent with the
reader's token to the branch's endpoint with no time, and the reader's `stamps()` over the same, by a
script of the reading's own. The branches listed after it were `main` and `third-link`. Each timing
is one run. *(2026-11-10)*

- **An address on a virtual interface, read under `InterfaceLayer3`.** `InterfaceVirtualCreate` of
  `lo0` on `n1`, given its name and device, and `IpamIPAddressCreate` of `192.0.2.20/32` given that
  interface, each answered `ok`. The stamps document, `... on InterfaceLayer3 { ip_addresses { count
  edges { node_metadata { updated_at updated_by { id } created_at } node { id } } } }` under each
  device's `interfaces`, was answered HTTP 200 with no error. `n1`'s `interfaces` read `count` 6 and
  six edges, each with its `ip_addresses`: its five ports as before, the two that `main` gave an
  address one each and the others none, and `lo0`, `count` 1, the address made, its
  `node_metadata.updated_at` and `created_at` one instant and `updated_by` `__system__`. `n2` and `n3`
  read five interfaces each. The reader's `stamps()` then held three addresses of `n1`'s, the one
  under `lo0` among them, and both its id and `lo0`'s among `n1`'s ids.
- **Not read:** an address on a virtual interface of a device's but `n1`'s; whether a template
  renders one, the seed's rendering physical ports alone.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the runs above
left them: the reader's stale contract module twice, its rule now reading each cable end's `name`
stamp and its device's, and its schema contract module once, its table now holding the generic
`InterfaceLayer3`; the writes through the tier's writer on a branch `fylgja-contract-<8 hex>` of each
run's own, deleted at its end. The branches listed after each run were `main` and `third-link`. Each
timing is one run. *(2026-11-10)*

- **A generation asked for one device moved nothing in 180 s.** In the first run, on the writer's
  branch, after `n1`'s address was edited, read stale, regenerated with `{"nodes": []}` and read with
  no error, `n1:ethernet-1/1` was renamed `ethernet-1/9` (`InterfacePhysicalUpdate`, answered `ok`).
  `POST /api/artifact/generate/<the definition's id>?branch=` with `{"nodes": [<n1's id>]}` was
  answered below HTTP 400, and `n1`'s checksum, read every 2 s, did not move from the one read before
  it in 180 s, and the test failed there. The module's other three tests passed: each of
  `third-link`'s two stages read with no error, `head` of `third-link` and a read at it gave the last
  stage's blueprint id, and each stage read twice gave one id; 264.15 s in all.
- **A port renamed, nothing regenerated.** In the second run, with that generation taken out, the
  module passed its four tests in 102.09 s. On the writer's branch, the same rename, then 10 s, then a
  read at `head`, filed `artifact.stale` for `n1` and for `n2`, whose cable `n1:ethernet-1/1` ends, and
  no other error, `n2`'s checksum unmoved.
- **The schema check with `InterfaceLayer3`.** Its contract module passed its one test in 0.71 s:
  `check` of `main`'s schema found nothing differing from the table, which now holds `InterfaceLayer3`
  with `ip_addresses` to `IpamIPAddress`, `Attribute`, `many`, used by `InterfacePhysical` and
  `InterfaceVirtual`.
- **Not read:** why the generation asked for `n1` alone moved nothing; whether the task workers'
  restamp moves an attribute's own stamp; whether the far port's `name` stamp, read through
  `connected_endpoints`, moved at the rename, which the read does not tell apart from the rename's own
  event, either of which counts `n2`.

Read on 2026-11-10 on the same instance, as the run above left it: `GET /api/schema?branch=main` sent
with the reader's token by a script of the reading's own, which printed the generics `DcimInterface`'s
and `DcimGenericDevice`'s entries for the fields the stale rule's cable stamps read selects through
them; then the reader's schema check through its contract module. Each timing is one run.
*(2026-11-10)*

- **The generics' own fields.** HTTP 200, 856,677 bytes, `main` `217c3a81…`. `DcimInterface`, used by
  `InterfacePhysical` and `InterfaceVirtual`: `name` Text, `optional: false`, no `default_value`,
  `unique: false`, not inherited; `device` to `DcimGenericDevice`, `Parent`, `one`, `optional: false`,
  not inherited. `DcimGenericDevice`, used by `DcimDevice`: `name` Text, `optional: false`, no
  `default_value`, `unique: true`, not inherited.
- **The schema check with `DcimInterface`'s two fields.** Its contract module passed its one test in
  1.02 s: `check` of `main`'s schema found nothing differing from the table, which now holds
  `DcimInterface`'s `name` and `device` as above.

Read on 2026-11-10 on the same instance, as the run above left it: the reader's schema check through
its contract module, once. *(2026-11-10)*

- **The schema check with `DcimGenericDevice.name`.** Its contract module passed its one test in
  1.23 s: `check` of `main`'s schema found nothing differing from the table, which now holds
  `DcimGenericDevice`'s `name`, Text and required, and has `InterfaceLayer3` used by
  `InterfacePhysical` alone.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the runs above
left them: the reader's kind `FylgjaProbe` (`readers/infrahub/schema/fylgja-probe.yml`) loaded on
`main` by the reader's contract tier's writer (`POST /api/schema/load?branch=main`, the admin's
token), in the first of three runs of a script of the reading's own; in each run, on a branch
`fylgja-contract-<8 hex>` the writer made from `main` and deleted at its end, a probe `fc-<8 hex>`
on the devices `x9` and `x8`, which no scope holds, made and its `a_gateway` changed through the
branch's endpoint and its stamps read, by the writer, and deleted; and the kind asked with the
reader's token through the branch's endpoint and `main`'s, pinned at times around both writes. The
first run stopped on an error of the script's own after the change, deleting the probe on its way
out, before any read was pinned; the second and third read every pin, the third printing each edge
whole. The branches
listed after each run were `main` and `third-link`. Each timing is one run. *(2026-11-10)*

- **The kind loaded on `main`.** The load of the file's one node returned, and
  `GET /api/schema/summary?branch=main` answered the hash the load answered, 28.3 s after it was
  sent; `main`'s hash moved from `217c3a81…` to `3ca51ad1…`. `GET /api/schema?branch=main` then
  listed `FylgjaProbe`, `namespace` `Fylgja`, `name` `Probe`, `branch` `agnostic`,
  `human_friendly_id` and `order_by` `[name__value]` and `uniqueness_constraints`
  `[[name__value]]`; its ten attributes each `kind` `Text` and `branch` `agnostic`, each
  `parameters.regex` the file gave read back there and at the attribute's own `regex`, `name`
  `unique: true`, and each `optional: false` but `format`, declared required with the
  `default_value` `ping`, which read `optional: true`; its relationships `member_of_groups`,
  `profiles` and `subscriber_of_groups`, none of them the file's.
- **A probe of the branch-agnostic kind, at a time.** `FylgjaProbeCreate` through the branch's
  endpoint answered `ok` in 0.14 to 1.03 s, and the probe's edge's `node_metadata` `created_at` and
  `updated_at` and its `a_gateway.updated_at` read one instant, T1; `FylgjaProbeUpdate` of
  `a_gateway` from `192.0.2.1` to `192.0.2.3` answered `ok` in 0.14 to 0.24 s, the edge's
  `updated_at` and `a_gateway.updated_at` then reading T2, 0.30 to 2.24 s after T1 (derivations),
  and `created_at` T1. Asked with the reader's token, every answer HTTP 200, through either
  endpoint: pinned a second before `created_at`, `count` 0 and no edge; at `times.after(T1)`,
  `count` 1 and the probe, under the id the create answered, `a_gateway` `192.0.2.1`; at T2
  itself, at `times.after(T2)` and unpinned, the same id, `192.0.2.3`.
- **The edge's stamp at a pin.** Through the branch's endpoint, the edge's `node_metadata`
  `updated_at` read T1 at `times.after(T1)` and at T2 itself, and T2 at `times.after(T2)` and
  unpinned; through `main`'s it read T2 at every pin from T1 on.
- **Pinned at the create's own stamp.** At T1 itself, the branch's endpoint answered `count` 1 and,
  in the third run, no edge, the second printing none of the probe's name; `main`'s answered the
  probe, `192.0.2.1`.
- **A probe deleted.** `FylgjaProbeDelete` answered `ok` in 0.13 to 1.92 s. Then, through the
  branch's endpoint, unpinned it answered `count` 0, and pinned at `times.after(T2)` the probe,
  `192.0.2.3`.
- **Not read:** a probe made or changed through `main`'s endpoint; a branch made before the kind
  was loaded; where a `FylgjaProbe` write's event lands, in the branch's log or another's; a
  proposed change's diff of a branch holding a probe.

Read on 2026-11-10 on the same instance: `make infrahub-down PURGE=1`, `make infrahub-up`,
`make infrahub-register` (`REF` `phase-8/3-reader`, at `b9a3341`) and `make infrahub-seed`, each run
once, alone and from the plan's worktree, the seed passing the reader's kind as `--schema` and
timing each stage by the reader's `head`; then, against what they left, the reader's probes
contract module, plan 2's contract tier twice with a `make infrahub-seed` between, and the
reader's contract tier whole. At the end the branches listed were `main` and `third-link`, and
`main` held one `FylgjaProbe`, `n1-loop`. Each timing is one run. *(2026-11-10)*

- **The instance made again.** The purge removed the project's eight containers, five volumes and
  network, and `seed.json`; `make infrahub-up` began about 73 s after the purge began, a derivation
  from the purge's saved start and up's saved result, written 208 s after up began, which a stamp
  of Compose's in up's output agrees with. `make infrahub-up` returned in 208 s, Infrahub answering
  1.11.11 148 s after Compose's start returned, `local/.env` holding every name already.
  `make infrahub-register` returned in 134 s: `infrahubctl` returned 36 s after the library's load
  was sent and `main` listed its 27 kinds 3 s after that, and the registration read
  `phase-8/3-reader` at `b9a3341`, `in-sync` and `online`, 83 s on.
- **The seed with the kind.** `make infrahub-seed` on that empty `main` returned in 273 s:
  `FylgjaProbe` listed 29 s after its load was sent; the seven object files loaded in the order of
  their names, the probe's last; `main`'s configurations `Ready` 19 s after the ask; `third-link`
  made in 10 s, and its two stages' configurations `Ready` 33 s and 14 s after each ask. A
  `make infrahub-seed` of the seeded `main` later returned in 97 s, loading nothing on `main`.
- **The reader's probes held it.** Its contract module passed its two tests in 36.94 s: each of
  `third-link`'s two stages, read with the seed's document, filed no error and gave the probes
  `n1-loop` alone, as `testdata/blueprint/three-node-probed.json` has them; and a probe of the
  tier's own on `x9` and `x8`, made and its gateway changed through a branch of the writer's, read
  through that branch at `times.after` of each write's stamp gave each gateway in turn under one id,
  and the read of that branch at the second filed one finding, `omit.probe.outside_scope` for it,
  with a fidelity row `omitted` whose source is `FylgjaProbe`, its blueprint's probes `n1-loop`
  alone.
- **A `head` refused for the event log's count.** In plan 2's contract tier's first run, its first
  five tests passed and the last failed: its seed, the module's second, had made `third-link`,
  loaded the first stage and read its configurations `Ready` 11 s after the ask, then exited 1,
  saying `read.incomplete InfrahubEvent: Infrahub counted 7 in InfrahubEvent on branch third-link
  as it stands and answered 8, so the list is not whole.`: the reader's `head`, asked for the
  stage's time, refused, which of its readings the output does not say. The reader's pager asks the
  log from offset 0, 50 a page, and counts each page's `count` against its edges, so an answer of 8
  events beside a `count` of 7 is what it read, a derivation, no page having been printed. The seed
  removed `seed.json`, as a run that fails does, leaving `third-link` at its first stage.
- **Plan 2's tier and the reader's held it.** Plan 2's contract tier's second run passed its six
  tests in 196.99 s, each of its two seeds timing both stages by `head`; in its first, a
  `BranchCreate` answered HTTP 200 with an error whose message was null, `http_status` 500, and the
  seed read the branch listed 12 s after the create was sent. The reader's contract tier then
  passed its seventeen tests in 171.70 s, `third-link`'s blueprint at the first stage's time
  `three-node-probed.json`'s by id, and each stage, timed by `head`, read with no stale
  configuration.
- **Not read:** how often a `head` asked just after a generation meets the log's count so; whether
  one `InfrahubEvent` answer's `count` and edges are read at one moment.

Read on 2026-11-10 on the same instance, as the runs above left it, once `head` counted every
`FylgjaProbe`'s stamp and the seed read again a `head` refused for a list not whole: plan 2's
contract tier, then the reader's whole, each once. At the end the branches listed were `main` and
`third-link`, and `main` held one `FylgjaProbe`, `n1-loop`. Each timing is one run. *(2026-11-10)*

- **Both tiers held it.** Plan 2's contract tier passed its six tests in 253.02 s, each of its two
  seeds timing both stages by `head`. The reader's contract tier then passed its seventeen in
  167.25 s, among them a `head` of the writer's branch, asked after its probe's gateway was changed,
  later than that change's stamp. Whether either seed's `head` was refused and read again the output
  does not say: the seed names a refusal only where its wait lapses.

Read on 2026-11-10 on the same instance, `main` seeded and `third-link` present as the runs above
left them, with the stale rule as it then stood: by a script of the reading's own, in four runs, the
reader's library with the reader's token and the writes through the reader's contract tier's writer
(the admin's token, whose account is the admin below), each run on a branch `fylgja-contract-<8 hex>`
the writer made from `main` and deleted at its end. The workers' account below is the one the
internal query groups read as their `created_by`. The branches listed after each run were `main` and
`third-link`. Each timing is one run. *(2026-11-10)*

- **`head` of a branch not yet written.** A branch just made, `branched_from`
  `2026-11-10T11:09:03.529502Z`, answered no event since it. `head` of it answered
  `2026-11-10T09:04:10.717210+00:00` in 7.40 s, earlier than its `branched_from` and than `head` of
  `main`, `09:04:14.132821+00:00`. Pinned at it, the branch's endpoint answered `count` 3, `n1`, `n2`
  and `n3`, and the reader's read gave a blueprint with no finding; pinned at `times.after` of
  `branched_from`, a blueprint with no error.
- **`CoreArtifactUpdate` writes a status and a checksum.** `CoreArtifactUpdateInput` lists
  `checksum`, `content_type`, `definition`, `hfid`, `id`, `member_of_groups`, `name`, `object`,
  `parameters`, `status`, `storage_id` and `subscriber_of_groups`. On the same branch, `n1`'s
  artifact's `status` written `Pending` was answered `ok` in 0.24 s, and read `Pending` under a new
  `status.updated_at`, its `checksum`, `storage_id` and `checksum.updated_at` as before; its
  `checksum` then written as 32 zeros, `ok` in 0.17 s, read so under a new `checksum.updated_at`, its
  `storage_id` as before. `main`'s artifact read as before both.
- **A schema load removing `DcimCable.label` is refused.** On the same branch, holding two cables,
  `POST /api/schema/load?branch=` of an extension of `DcimCable` giving `label` `state: absent` was
  answered HTTP 422, `DcimCable: Requested unique constraint not found within node.
  (`label__value`)`, in 1.7 s; and of `infrahub/schema/dcim/cable.yml`'s node with `label` given
  `state: absent`, HTTP 422, `DcimCable.display_label - non Jinja2: label__value is invalid on schema
  DcimCable`, in 1.8 s. The branch's schema hash did not move, and `GET /api/schema?branch=` listed
  `label` among `DcimCable`'s attributes.
- **A cable added on a branch, regenerated, then deleted.** Between `n1:ethernet-1/2` and
  `n2:ethernet-1/11`, each reading `connector { node_metadata }` null: `DcimCableCreate` moved both
  ports' stamps and their `connector` stamps to one instant, `updated_by` the admin. A generation for
  every target had `n1`'s and `n2`'s checksums moved and `Ready` 14.1 s after the ask, `n3`'s
  unmoved; 10 s on, each port's stamp and `connector` stamp read the workers' account, 4.2 s after
  the later checksum's stamp (a derivation), and a read at `head` filed no error. `DcimCableDelete`
  answered `ok` in 2.95 s: both ports' `updated_at` moved forward to one instant, `updated_by` the
  admin, each `connector` null, and read so 10 s on, each later than its device's checksum stamp,
  its `created_at` not. The delete's events, each under the admin's `account_id`, the first 2.86 s
  after that instant (a derivation): `node.deleted` on the cable, its `related_nodes` both ports and
  both query groups; `node.updated` on each group; `node.updated` on each port, of the kind
  `InterfacePhysical`, naming `connector`; and `group.member_removed` twice. The read at `head` filed
  `artifact.stale` for `n1` and for `n2`, each naming its port's `node.updated`, and no other error.
- **The same cable's ends removed instead.** On another branch, the same cable added and the same
  generation, `n1`'s and `n2`'s checksums moved and `Ready` 9.2 s after the ask; 10 s on, each port's
  stamp read the workers' account, after its device's checksum stamp. `RelationshipRemove` of the
  cable's `connected_endpoints`, both ports, was answered `ok` in 4.23 s. 10 s on, neither port's stamp
  had moved, each `connector` read null, and the cable read `connected_endpoints` `count` 0, its
  `updated_at` the instant of `n1`'s port's. The removal's events, each under the admin's
  `account_id`: `node.updated` on the cable, naming both ports under `connected_endpoints` and in its
  `related_nodes`; and `node.updated` on each port, its `primary_node.kind` `DcimEndpoint`, naming
  `connector`. The read at `head` filed `artifact.stale` for `n1` and for `n2`, and no other error.
- **A device made on the scope's platform.** On another branch, `DcimDeviceCreate` of `n9` with the
  tag `fylgja`, the platform `SR Linux` and the location `lab`, answered in 0.21 s, logged three
  events under the admin's `account_id`, the branch's only ones: `node.created` on `n9`, naming the
  attributes `human_friendly_id`, `display_label`, `role`, `status`, `description`, `name`,
  `position`, `rack_face` and `serial_number` and the relationships `tags`, `platform` and
  `location`, its `related_nodes` the tag, the platform and the location; and `node.updated` on the
  platform and on the location, each naming `devices` and `n9` in its `related_nodes`. With the stale
  rule then matching an event's related nodes to every node a device's stamps read, the platform's
  among them, the read at `head` filed `artifact.missing` for `n9` and `artifact.stale` for `n1`,
  `n2` and `n3`, each naming `n9`'s `node.created`.
- **Not read:** a schema load removing `label` that changes the uniqueness constraint, the display
  label, the human-friendly id and the order that name it too, or whether cables alone would refuse
  one; why a delete moves its ports' stamps forward and a removal of the same relationships moves
  none, and why a removal's port events name the kind `DcimEndpoint`; a `RelationshipRemove` of one
  end alone; the related nodes of a device deleted from the platform or moved onto it.

Read on 2026-11-10 on the same instance, as the runs above left it, once the stale rule matched an
event's related nodes to a device's own nodes alone (P3-42): by the same script, twice more, each
run on a branch `fylgja-contract-<8 hex>` the writer made from `main` and deleted at its end, `n9`
made there as above. The branches listed after each run were `main` and `third-link`. Each timing
is one run. *(2026-11-10)*

- **The platform's node stamp moves with a device made on it.** With the rule matching related
  nodes so, the read at `head` filed `artifact.missing` for `n9` and `artifact.stale` for `n1`, `n2`
  and `n3`, each written at `2026-11-10T11:44:16.870584+00:00` and naming no event, earlier than
  `n9`'s `node.created` at `11:44:16.976353`. In the second run, before `n9`, `n1`'s stamps read
  `updated_at` `09:04:10.717209` by the workers' account on its own edge, its `platform` edge and its
  manufacturer edge; the platform read from the root the same `node_metadata`, its
  `name.updated_at` `09:02:46.616896`, its `created_at`, and the manufacturer's `name.updated_at`
  `09:02:34.419556`. 10 s after `DcimDeviceCreate` of `n9` answered `ok`, the platform's
  `node_metadata.updated_at` read `11:45:09.392861` by the admin, on `n1`'s `platform` edge and from
  the root; `n1`'s own stamp, its manufacturer edge's, its interfaces' latest and both `name` stamps
  read as before. Two derivations: `n1`'s `platform` edge read `created_at` `09:02:46.616896`,
  earlier than `n1`'s own, `09:02:57.849688`, so the stamp read on that edge is the platform node's
  own, not one of `n1`'s relationship; and the platform's node stamp read the workers' account at
  `09:04:10.717209` while its `name.updated_at` read its `created_at`, so the write that left that
  account on the platform's node stamp did not move the platform's `name` stamp.
- **Not read:** whether a device re-platformed or deleted moves its platform's node stamp so; a
  platform's attribute other than its name; whether an edit of a platform's or a manufacturer's
  `name` moves its `name.updated_at`, which the rule counts (P3-44). The platform's name edit's own
  event, `node.updated` on the platform, is read (**What each write's events named**).

Read on 2026-11-10 on the same instance, as the runs above left it, once the stale rule counted the
platform and the manufacturer by their `name` stamps (P3-44): the reader's contract tier whole, twice,
as `make contract`'s reader line runs it, at `3ea056e` with its two modules
`test_refusals_contract.py` and `test_cli_contract.py`, its conftest and its writer as the next
commit adds them; then `make infrahub-seed` once, from the plan's worktree. At the end the branches
listed were `main` and `third-link`, `main` held one `FylgjaProbe`, `n1-loop`, and `main`'s schema
hash read `84b9859b…`. Each timing is one run. *(2026-11-10)*

- **The reader's contract tier held it.** It passed its thirty tests in 396.25 s and in 401.70 s.
  Among them each refusal was provoked: `artifact.missing` for a device made in the scope, alone;
  `artifact.unready` naming `Pending` for `n1`'s artifact's status written so, and
  `artifact.checksum.mismatch` for its checksum written as zeros; `artifact.stale` for `n1` alone
  after its `serial_number` was written, and at the same `head`, given as `generated_since`, a
  blueprint whose `n1` configuration's MD5 was the checksum listed before the write;
  `artifact.stale` for `n1` and `n2` alone after a cable's ends were taken off it, the ports' stamps
  as the rule counts them no later than the checksums; `schema.field.missing` for `DcimCable.label`
  alone from `check_schema` and `read` over a schema answer altered in flight, `main` conforming;
  `read.incomplete` for `InterfacePhysical` with each answer of the ports cut by an edge in flight;
  and `platform.unmatched` for each of the three. The command exited 0 for `read`, `schema-check`
  and `head`, and 1 for a scope no device carries; and every request the reader's connections sent
  was a `GET`, or a `POST` to `/graphql/` of a `query`.
- **The seed after it.** `make infrahub-seed` returned 108 s after it began, by its saved start and
  end, loading nothing on `main`: `third-link` deleted in 7 s, its `BranchCreate` answered HTTP 200
  with an error whose message was null, `http_status` 500, and the branch listed 20 s after it was
  sent; each stage's configurations `Ready` 9 s after the ask; the stages timed
  `12:13:45.252223` and `12:14:24.920768`, `seed.json` written.

Read on 2026-11-10 on the same instance, once a branch was judged by `main`'s events up to its
`branched_from` as well as its own, the two logs read in one list from the earliest checksum stamp
among the devices judged (P3-45): the reader's contract tier whole, once, as `make contract`'s
reader line runs it, at `01279dd` with the contract changes `706561c` commits, from 12:56:59Z to
13:09:38Z by its saved start and end. At the end the branches listed were `main` and
`third-link`, and `main` held one `FylgjaProbe`, `n1-loop`. The timing is one run. *(2026-11-10)*

- **The reader's contract tier held it.** It passed its thirty tests in 757.29 s and exited 0,
  `test_the_seeds_stages_are_not_stale`, each refusal and the command's four among them.

Read on 2026-11-10 on the development instance, for phase 8's plan 5: `main` seeded and `third-link`
present as the runs above left them, `seed.json` naming `third-link`, `tag:fylgja` and the stages
`third-link` at `12:13:45.252223+00:00` and `n1-address` at `12:14:24.920768+00:00`. Every request
sent with curl 8.18.0 by scripts of the reading's own, as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`)
unless a bullet names another token; the reader's `fylgja-infrahub head` and `read` run with the
reader's token (`FYLGJA_INFRAHUB_TOKEN`, to which `AccountProfile` answered `admin` in the bullet
**The secrets the script made open it** above) and the seed's reader document. Writes on a scratch
branch `p5-read-a`, made from `main` by `BranchCreate` with `sync_with_git: false` and
`wait_until_completion: true`, and on `main`; the branch, its proposed changes, the marks, the tags,
the threads, and the accounts with their roles, groups and permissions made here were deleted at the
end, the stage kind left loaded. At the end the branches listed were `main` and `third-link`, with
no proposed change, no `FylgjaStage`, the one tag `fylgja`, the accounts `admin` and `agent`, the
instance's own four object permissions and eleven global ones, and `third-link`'s three artifacts at
the checksums the runs above read. Times of the scripts' own clock are given to the second. Each
timing is one run.
*(2026-11-10)*

- **A proposed change by its source branch.** `CoreProposedChangeCreate` on `/graphql/main`, with
  `name`, `source_branch` `p5-read-a`, `destination_branch` `main` and `is_draft` true, answered
  `ok` and an id in 2.8 s. `CoreProposedChange(source_branch__value: "p5-read-a", state__value:
  "open") { count edges { node { id name { value } is_draft { value } source_branch { value }
  destination_branch { value } state { value } } node_metadata { created_at } } }` answered
  `count` 1 and that id, its name, `is_draft` true, `source_branch` `p5-read-a`,
  `destination_branch` `main`, `state` `open`, and `created_at` `21:14:48.463673+00:00`. After
  `CoreProposedChangeUpdate` set `is_draft` false (`ok` in 1.8 s) it answered the same but
  `is_draft` false. For a branch with no proposed change, and for a name that is no branch, it
  answered `count` 0 and no edge.
- **One open proposed change a branch.** A second `CoreProposedChangeCreate` from `p5-read-a`,
  the first open, was refused: HTTP 200, `CoreProposedChangeCreate` null, `An open proposed
  change already exists for branch 'p5-read-a'`, `http_status` 422; the filter then answered the
  first alone. Once the open one was closed, a new one from the branch was accepted.
- **What removes a proposed change from the filter**, each tried on one of its own.
  `CoreProposedChangeDelete` answered `ok` in 3.5 s, and the filter, and the same query with no
  `state__value`, then answered `count` 0. `CoreProposedChangeUpdate` setting `state` to `closed`
  answered `ok`, `state` `closed`; the filter then answered `count` 0, and the query with no
  `state__value` the closed one. `CoreProposedChangeDelete` of the closed one answered `ok`, and it
  was listed no more.
- **A branch deleted under an open proposed change.** `BranchDelete` of `p5-read-a`, one proposed
  change of it open, was not refused: `ok` in 7.4 s, and `Branch(name:)` answered an empty list.
  The proposed change was still listed by `source_branch__value`, `state` `open`. Its delete then
  removed its three threads and their six comments: `CoreChangeThread` and `CoreThreadComment`
  counted 0 after it.
- **The artifact validation of a proposed change.** A proposed change from `third-link`, not a
  draft, was answered in 0.2 s (21:16:51). `CoreArtifactValidator(proposed_change__ids: [$id]) {
  edges { node { id label { value } state { value } conclusion { value } started_at { value }
  completed_at { value } } } }`, sent 135 times over 300 s, about every 2.2 s, beside
  `CoreUserValidator` with the same fields:
  - The artifact validator was first answered at the poll about 46 s after the create, the one
    before answering none; its edge's `created_at` was `21:17:35.125821+00:00`, 44 s after the
    create's answer by the script's clock (a derivation). Its `label` was `Artifact Validator:
    device-config`.
  - Its `state` read `queued`, with `started_at` and `completed_at` null and `conclusion`
    `unknown`; then `in_progress`, `started_at` `2026-11-10T21:17:40.297911Z` and `completed_at`
    the empty string; then `completed`, `conclusion` `success`, `completed_at`
    `2026-11-10T21:17:57.875103Z`, which every later poll answered. Both times were the `Z` layout
    with six digits. `completed_at` was first answered at the poll 1 s after it, 17.6 s after
    `started_at`, and 67 s after the create's answer by the script's clock (derivations). It held
    three `CoreArtifactCheck`s, one a device, each `success`.
  - `CoreUserValidator` answered no validator at any poll, so no `started_at` to set the artifact
    validator's against. The proposed change's `validations` held, beside the artifact validator,
    a `CoreDataValidator`, from `21:17:11.869399Z` to `21:17:12.035619Z`, and a
    `CoreSchemaValidator`, from `21:17:29.370401Z` to `21:17:29.464079Z`.
  - No artifact of `third-link` moved: after the validation, and after its run again below, each
    device's checksum, `checksum.updated_at` and edge `updated_at` read as before it.
- **A head read while the validation runs.** From the create on, `fylgja-infrahub head --branch
  third-link --scope tag:fylgja` and then `read --at <that>`, 30 times about 10 s apart from
  21:16:51 to 21:21:57: before the validator was answered, while it was `queued` and
  `in_progress`, and after `completed`. Each `head` answered `2026-11-10T12:14:24.920768+00:00`,
  the seed's second stage's time, in 2 to 8 s, and each `read` exited 0 with no finding, the
  blueprint `43f6e3f8…` of 3 devices, 3 links and 1 probe. So each `head` answer was earlier than
  the validator's `completed_at` (a derivation). `read --at` and `--generated-since`, both
  `completed_at` as Infrahub answered it, `2026-11-10T21:22:55.722282Z`, exited 0 with the same
  blueprint id.
- **The validation asked again.** `CoreProposedChangeRunCheck(data: {id:, check_type: ARTIFACT})`
  answered `ok` in 0.9 s. The same validator, by its id, read `in_progress` with `started_at`
  `21:22:42.287090Z` and `completed_at` the empty string, then `completed`, `success`,
  `completed_at` `21:22:55.722282Z`, 26 s after the call's answer by the script's clock (a
  derivation); no artifact's bytes or stamps moved. `CheckType` answers `ARTIFACT`, `DATA`,
  `GENERATOR`, `REPOSITORY`, `SCHEMA`, `TEST`, `USER` and `ALL`.
- **A validator at a past time.** The validator query sent to `/graphql/main?at=` answered the
  values then in force: at `21:22:27.622260Z`, 1 s before the run-check was sent by the script's
  clock, `completed` with the first run's `started_at` and `completed_at`; at `21:22:50Z`,
  `in_progress` with the second's `started_at` and an empty `completed_at`; at `21:17:45Z`,
  `in_progress` with the first's `started_at`.
- **A proposed change that changes no device.** The proposed change from `p5-read-a`, which held
  one tag of its own and no other write, had a `CoreDataValidator` and a `CoreSchemaValidator`,
  each `completed` within a minute of its create, and no `CoreArtifactValidator` at a read
  11 min after it.
- **The events' upper bound, and a completion as their floor.** `InfrahubEvent`'s arguments, by
  `__type`, are `limit`, `offset`, `level`, `has_children`, `event_type`, `event_type_filter`,
  `primary_node__ids`, `related_node__ids`, `parent__ids`, `since`, `until`, `branches`,
  `account__ids`, `ids` and `order`; `since` and `until` are `DateTime`. On `third-link`, `since`
  `12:00:00Z` answered 24 events, the newest `12:14:24.920767+00:00`, and with `until`
  `12:14:00Z` 17, the newest `12:13:45.252222+00:00`. `since` given as the validator's
  `completed_at` as answered, `2026-11-10T21:22:55.722282Z`, was answered HTTP 200 with `count` 0
  and no error.
- **A smaller schema read.** With the reader's token: `GET /api/schema?branch=main` answered
  874,183 bytes in 0.83 s, 71 nodes and 52 generics; with `namespaces=Dcim`,
  `namespaces=Organization`, `namespaces=Interface` and `namespaces=Ipam`, 121,068 bytes in
  0.09 s, 11 nodes and 11 generics of those four namespaces alone, the same keys and the same
  `main` hash; with `namespaces=Dcim` alone, 53,599 bytes. The reader's own schema check over the
  four namespaces' answer, by a script of the reading's own, found nothing, as over the whole; and
  the entry of each of the eleven kinds of the reader's schema table (`schema.TABLE`) was the
  whole answer's but for the order of its attributes and relationships. `GET
  /api/schema/summary?branch=main` answered 7,319 bytes, the keys `generics`, `main` and `nodes`,
  hashes alone.
- **The time a branch was cut.** `Branch`'s fields are `id`, `name`, `description`,
  `origin_branch`, `branched_from`, `status`, `graph_version`, `created_at`, `sync_with_git`,
  `is_default` and `schema_differs_from_default_branch`. `Branch(name: "p5-read-a") { name
  branched_from created_at is_default }` answered `branched_from`
  `2026-11-10T21:14:31.872833Z`, `created_at` `21:14:31.872557Z`, 0.28 ms earlier (a
  derivation), and `is_default` false, through `main`'s endpoint and the branch's; for a name that
  is no branch, an empty list. `/graphql/main?at=<branched_from>`, sent as answered, read the
  seed's three devices `n1`, `n2` and `n3`, two cables and the tag `fylgja`, as `main` read
  unpinned.
- **A rebase.** After a tag written on `main` at `21:27:14.892666+00:00`, `BranchRebase(data:
  {name: "p5-read-a"}, wait_until_completion: true)` answered `ok` in 17.7 s. `branched_from`
  then read `21:27:20.557505Z`, and `created_at` as before. `main` pinned at the new
  `branched_from` held the new tag, and at the old one did not. The branch's own tag, written at
  `21:14:35.873711+00:00`, then read its `name.updated_at` and its edge's `created_at` and
  `updated_at` as `21:27:20.557505+00:00`, the new `branched_from`. Pinned at `21:14:40Z`, the
  branch answered the tag `fylgja` alone; pinned at `21:27:17.199819Z`, before the rebase was
  sent, `fylgja` and `main`'s new tag, not its own; pinned at `21:27:40Z` and unpinned, all three.
- **`main`'s head moves with writes of proposed changes, schema loads, marks, accounts and
  threads.** `fylgja-infrahub head --branch main --scope tag:fylgja` answered
  `09:04:14.132821+00:00` before the reading and after `p5-read-a` was made; `21:14:51.173970+00:00`
  after the draft proposed change was made, its `created_at` `21:14:48.463673`;
  `21:15:07.744422+00:00` after it was set to no draft; the schema load's `infrahub.schema.updated`
  after the stage kind's load; `21:28:43.804971+00:00` after a mark with no `as_of`, its event
  `21:28:43.804970`; the event `infrahub.account.logged_in`'s instant after the account below was
  made and logged in; and, started by the script's clock 2 s after the thread's first event,
  `21:32:46.656596`, and under 1 s after its last comment's, `21:32:47.965051` (derivations),
  `21:32:46.659085+00:00`, the instant after the thread's `proposed_change_thread.created` event,
  the comments' two later events not counted. In another run a `head` started by the script's clock
  under 1 s after a thread's last comment's event answered the instant after the login before them,
  none of the thread's events counted, and one sent 22 s later the instant after the newest event
  then, a permission's delete. `main`'s log held each write's events: `node.created` and
  `node.updated` on `CoreProposedChange`, `CoreChangeThread`, `CoreThreadComment`, `FylgjaStage`,
  `CoreAccount`, its group, role and permissions, and the validators' `validator.started` and
  `validator.passed`.
- **The stage kind loaded.** The scratch file's one node, `Stage` in namespace `Fylgja`, `branch:
  agnostic`, Text `branch` and `label` required, DateTime `as_of` and Text `description` optional,
  and `uniqueness_constraints: [[branch__value, label__value]]`, loaded by `POST
  /api/schema/load?branch=main` (`{"schemas": [<the file>]}`), HTTP 200 in 19.3 s, `hash`
  `c287abe6…`, `previous_hash` `84b9859b…`, no warning; `/api/schema/summary` answered that hash
  at its first read, 7 s after. `GET /api/schema?branch=main` then listed `FylgjaStage`, `label`
  `Stage`, `branch` `agnostic`, the constraint as given, `human_friendly_id`, `order_by` and
  `description` null, its four attributes each `branch` `agnostic` and `unique: false`, and the
  relationships `member_of_groups`, `subscriber_of_groups` and `profiles`, none of the file's.
  `p5-read-a`, made and rebased before the load, was answered `Cannot query field 'FylgjaStage'
  on type 'Query'.` through its own endpoint; `main`'s answered.
- **A mark's times.** `FylgjaStageCreate` on `/graphql/main`, each answered `ok`; an `as_of`
  sent as a variable of type `DateTime!` was refused, `Variable '$at' of type 'DateTime!' used in
  position expecting type 'String'.`, and as `String!` accepted. `FylgjaStage(branch__value:) {
  count edges { node { id label { value updated_at } as_of { value } description { value } }
  node_metadata { created_at updated_at } } }` answered `count` 3:
  - The mark with no `as_of`: `as_of` null, and its `label.updated_at`, its edge's `created_at`
    and `updated_at` one value, `2026-11-10T21:28:43.547909+00:00`, the `+00:00` layout with six
    digits.
  - The marks with one: `as_of` answered as written, `2026-11-10T12:14:24.920768+00:00` and
    `2026-11-10T21:17:57.875103Z`, each layout kept; their other times as the first's.
  - The first mark's `description` edited (`FylgjaStageUpdate`, `ok`): its `description.updated_at`
    and its edge's `updated_at` moved to `21:29:29.386021+00:00`; its edge's `created_at` and its
    `label.updated_at` did not.
- **The example's account.** As the admin, on `/graphql/main`, each answered `ok`:
  `CoreObjectPermissionCreate` with `namespace` `Core`, `name` `ChangeThread`, then
  `ThreadComment`, `action` `create` and `decision` 2, read back as
  `object:Core:ChangeThread:create:allow_default` and
  `object:Core:ThreadComment:create:allow_default`;
  `CoreGlobalPermissionCreate` with `action` `edit_default_branch` and `decision` 2,
  `global:edit_default_branch:allow_default`; `CoreAccountRoleCreate` with `name` and
  `permissions`; `CoreAccountCreate` with `name` `fylgja-orchestrator` and a generated `password`,
  answered `account_type` `User` and `status` `active`; and `CoreAccountGroupCreate` with `name`,
  `roles` and `members`. `POST /api/auth/login` with `{"username", "password"}` answered HTTP 200
  with `access_token` and `refresh_token`; `InfrahubAccountTokenCreate(data: {name:}) { ok object
  { token { value } } }`, sent with `Authorization: Bearer <access_token>`, answered a token of 36
  characters. `AccountProfile { id name { value } account_type { value } status { value } }`
  answered `fylgja-orchestrator` to that token and `admin` to the admin's, and a string that is no
  token HTTP 401, `Invalid token`, `AUTHENTICATION_REQUIRED`. Four runs made the account so.
- **What the account may read.** With the three permissions alone, `Branch` and `__type` were
  answered, and every read of a node kind refused, HTTP 403, `PERMISSION_DENIED`, `You do not have
  one of the following permissions:` and, by the query,
  `object:Core:ProposedChange:view:allow_default` (the proposed change's filter),
  `object:Dcim:Device:view:allow_default | object:Builtin:Tag:view:allow_default` (devices at the
  cut), `object:Fylgja:Stage:view:allow_default` (the marks),
  `object:Core:ArtifactValidator:view:allow_default |
  object:Core:UserValidator:view:allow_default` (the validator query, plain and pinned) and
  `object:Core:ThreadComment:view:allow_default` (the thread read back); `fylgja-infrahub read` of
  `third-link` exited 2, `HTTP 403: the token FYLGJA_INFRAHUB_TOKEN holds may not read it`. With a
  fourth, `object:*:*:view:allow_default` (`namespace` and `name` `*`, `action` `view`, `decision`
  2), each of those reads of `main` was answered as the admin's, the validator pinned among them,
  and `DcimDevice` through `third-link`'s endpoint refused, `object:Dcim:Device:view:allow_other`,
  the `read` exiting 2 as before. With the fourth the instance's own `object:*:*:view:allow_all`
  instead (`decision` 6), every read was answered, `third-link`'s devices among them, and the
  `read` of `third-link` at `12:14:24.920768+00:00` exited 0 with the blueprint id `43f6e3f8…`, as
  with the reader's token. In each of the three runs that tried it `BuiltinTagCreate` was
  refused, HTTP 403, `object:Builtin:Tag:view:allow_default |
  object:Builtin:Tag:create:allow_default`. Asked by `namespace__value: "*"`, `name__value: "*"`,
  `action__value: "view"` and `decision__value: 6`, `CoreObjectPermission` answered that
  permission's id with the `identifier` `object:None:None:any:allow_all`; listed unfiltered,
  `object:*:*:view:allow_all`.
- **A thread posted by the example's account.** In each of three runs, `CoreChangeThreadCreate`
  with `change`, `label` `Fylgja rehearsal` and `resolved` false, then two `CoreThreadCommentCreate`
  with `thread` and `text`, sent with its token to `/graphql/main`, each answered `ok`.
  `CoreThreadComment(thread__ids: [$t]) { count edges { node { id text { value } } node_metadata {
  created_at created_by { display_label } } } }`, sent with its token in the two runs whose role
  held a view permission, answered `count` 2 in the order written, each `created_at` later than
  the one before, `created_by` `Fylgja-Orchestrator`. In the run of the three permissions alone it
  was refused (above); read by the admin once the account was deleted, it answered `count` 2 in
  the order written, `created_by` `[Unknown Account]`.
- **A dead token.** After `CoreAccountDelete` of the account (`ok`), its token was answered HTTP
  401, `Invalid token`, `AUTHENTICATION_REQUIRED`, on `AccountProfile` and on the proposed change's
  filter, in each of the four runs. The delete's events were `node.deleted` on `CoreAccount`,
  `InternalRefreshToken` and `InternalAccountToken`.
- **Not read:** a validator that fails or never completes; whether a draft open proposed change
  refuses a second one; a proposed change from a branch made before the kind or the definition
  was; whether a role of per-kind view permissions, the ones the refusals named, would serve the
  reader, only `*` having been read; what a mark older than a rebase reads, beyond the tag above.

Read on 2026-11-10 on the development instance, for phase 8's plan 5: `main` and `third-link` as
the seed left them, the seed's registration `fylgja` and no proposed change. A throwaway git
repository under the main checkout's `local/infrahub/repos/`, which the task workers mount
read-only at `/srv/fylgja-repos`, registered by `CoreReadOnlyRepositoryCreate` as `p5-read`
(`location` `/srv/fylgja-repos/p5-read`, `ref` `main`): an `.infrahub.yml` of one query
(`p5_branch`, `{ Branch { name } }`) and two check definitions, `p5_probe` (class `Probe`) and
`p5_slow` (class `Slow`), both in `infrahub/checks/probe.py` beside a `probe_glue.py`, with no
`__init__.py`. Every request sent with curl as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) by scripts
of the reading's own; scratch branches `p5-read-c`, `p5-read-d` and `p5-read-e`, each made from
`main` by `BranchCreate` with `sync_with_git: false` with one tag written on it, and a proposed
change of each into `main`, not a draft. The registration, its repository, the branches, their
proposed changes and the scratch Compose file were removed at the end, and the task workers
recreated from the tree's Compose files. Times of the scripts' own clock are given to the second;
the others are Infrahub's and the check's. Each timing is one run. *(2026-11-10)*

- **A check's runtime.** `Probe.validate` (async) logged one multi-line entry by `self.log_info` and
  a second by `self.log_error`. It ran in the task worker's Python 3.14.10 with httpx 0.28.1;
  `infrahub_sdk.__version__` answered `1.11.11` (the image's `infrahub_sdk/__init__.py`, read and
  not run, falls back to the `infrahub-server` distribution's version where it finds no
  `infrahub-sdk`). The environment held 156 names of the three prefixes: 149 beginning `INFRAHUB_`,
  `INFRAHUB_ADDRESS` and `INFRAHUB_API_TOKEN` among them, 7 `PREFECT_` (`PREFECT_API_URL` among
  them), and none `FYLGJA_`. `type(self.client)` was `infrahub_sdk.client.InfrahubClient`;
  `self.branch_name` the proposed change's source branch; the module
  `commits.<commit>.infrahub.checks.probe`; and `from .probe_glue import X` answered `X`. `await
  self.client.execute_graphql(query=<the proposed change's filter by source branch, above>,
  variables={"b": self.branch_name}, branch_name="main")` answered a dict whose one key was
  `CoreProposedChange`, `count` 1, `is_draft` `{'value': False}`, `state` `open`.
- **The definitions as imported.** The registration read `in-sync` and `online` at the poll 32 s
  after its create was answered, the poll 28 s after reading `syncing`. `CoreCheckDefinition` then
  answered `p5_probe` with `timeout` 60, the class giving none (the SDK's `InfrahubCheck.timeout`
  is 60 by its source, read and not run), and `p5_slow` with 20, the class's, each
  with its `class_name`, `file_path` `infrahub/checks/probe.py` and the query `p5_branch`. Once a
  commit giving `Slow` `timeout = 4260` was imported (`InfrahubReadOnlyRepositoryImportLastCommit`,
  read `in-sync` at the poll 7 s after its answer, `syncing` at the one 4 s after), `main` answered
  `p5_slow` with `timeout` 4260.
- **The checks of a proposed change.** The two `CoreUserValidator`s, labelled `Check: p5_probe`
  and `Check: p5_slow`, were first answered at the poll 50 s after the create's answer, their
  `started_at` 43 s after it (derivations), `in_progress`, `conclusion` `unknown`, `completed_at`
  the empty string; no `CoreArtifactValidator` was answered. `Probe`'s read `completed`, `failure`,
  10.3 s after its `started_at`, holding one `CoreStandardCheck`, `conclusion` `failure`, `severity`
  `critical`, its `message` both entries whole as `Message: … Level: …` blocks.
- **A timed-out check ends its validator.** `Slow`, `timeout = 20`, sleeping 60 s by `await
  asyncio.sleep` from `22:06:00.367`: its `except BaseException` block was given
  `asyncio.exceptions.CancelledError` at `22:06:18.075`, 17.7 s into the sleep (a derivation); its
  blocking `httpx.get` of Infrahub's `/api/info` (`INFRAHUB_ADDRESS`) answered 200 at
  `22:06:18.132`, and its stderr line was in the worker's log; then Prefect's task read `TimedOut`,
  `Scope timed out after 20.0 second(s)`. Infrahub logged `A check run failed` and set the validator
  `completed`, `failure`, `completed_at` `22:06:19.551054Z`, with no `CoreStandardCheck`; every poll
  read it so until 22:12:20, six minutes on. With `timeout = 4260` and no sleep the check concluded
  `success` in 6.1 s, its one check `success`, `info`, its entry and `Check succesfully completed`
  (sic).
- **A branch keeps the registration's commit it was made with.** After the second import `main`
  read the registration's new commit and `p5_slow`'s 4260; `p5-read-c`, made before it, read the
  first commit and 20. `CoreProposedChangeRunCheck(check_type: USER)` on its proposed change
  answered `ok`; the same two validators (`Found the same validator`) restarted, ran the first
  commit's module, `Slow` timed out at 20 s again, and `Probe`'s one check was rewritten. A branch
  made after the import, `p5-read-d`, read the new commit and ran `Slow` under 4260.
- **A definition whose class has no `query`.** The import of a commit removing `Slow`'s `query`
  answered `ok`; the registration then read `sync_status` `error-import`, `operational_status`
  `online`, its commit and both definitions as before. The tasks `Import last commit from read
  only git repository` and `Import objects` read `FAILED`, each logging `ValueError('At least one
  filter must be provided to get()')`, its traceback through `_apply_python_check_definitions` to
  the SDK's `get` of a `CoreGraphQLQuery`; that the `id` given there is the class's `query`, here
  empty, was read in the source and not run. A commit giving the query back imported `in-sync`.
- **The task workers reaching the host.** `docker network inspect bridge` answered the bridge's
  gateway (Docker 29.8.1, no `/etc/docker/daemon.json`). In each running task worker `getent hosts
  host.docker.internal` exited 2. In a one-off container of Infrahub's image on the Compose network
  `fylgja-core-infrahub_default` with `--add-host host.docker.internal:host-gateway`, `getent`
  answered the bridge's gateway, and an `httpx.get` of `/api/health` at `host.docker.internal:<the
  port>` answered 200 `true`, of `/api/version` with no credential 401, from a Prefect 3.9.2 server
  started with `--host <the bridge's gateway> --port <a free port>`.
- **A recreated task worker.** `docker compose … up -d` with the project's two files and a third
  adding one variable to `task-worker` recreated the two task workers and left the six other
  services running. Each new worker held the variable, no directory under `/opt/infrahub/git` (each
  had held the two registrations' before), and no `host.docker.internal`. A proposed change of a
  branch made after it (`p5-read-e`, whose `BranchCreate` answered in 59 s) had both user validators
  `completed`, `failure`, 6.6 s and 6.7 s after their `started_at`, with no `CoreStandardCheck`,
  `Slow`'s among them: each check's task failed `NodeNotFoundError`, `main | CoreRepository |
  {'name__value': 'p5-read'}`, the read-only registration asked for as a `CoreRepository`. Neither
  worker held a clone at any read over the next six minutes. An import of the registration with no
  new commit (`InfrahubReadOnlyRepositoryImportLastCommit`, read `in-sync`) made a clone on one
  worker alone. Of two `CoreProposedChangeRunCheck(check_type: USER)` after it, the first failed so
  on the worker with none, and the second ran both checks on the worker with the clone, `Slow`
  `success`, `Probe` `failure` by its own entry.
- **Not read:** ~~a check longer than 20 s under a larger `timeout`~~ (read on 2026-11-12, "A seeded proposed
  change rehearsed through its own check, on the local driver"); whether an import, or any other
  call, makes a clone on every task worker; the user checks of the seed's registration, which
  holds none.

Read on 2026-11-10 on the development instance, for phase 8's plan 5's Task 3: `main` and
`third-link` as the seed left them, the registration `fylgja` (`ref` `phase-8/3-reader`, commit
`b9a3341…`) and the two task workers as the reading above recreated them. Every request sent as
the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`), by curl or by `infrahub/seed/`'s own code, but where
the example's account is named. Its token was written into a copy of `local/.env` outside the
tree, removed at the end with the account, its group, its role and the three permissions
`account.py` made. Times of the scripts' own clock are given to the second; the others are
Infrahub's and the task workers' file systems'. Each timing is one run. *(2026-11-10)*

- **A clone on each recreated task worker after the seed's renders.** Before the seed neither task
  worker held a directory under `/opt/infrahub/git`. `make infrahub-seed`, the tree's at
  `afcc6ea`, exited 0 in 154 s, its generations reading `Ready` on `main` 0 s after the ask and on
  the branch 33 s and 11 s after, and every task of the run read `COMPLETED` in Infrahub's task
  log. After it each worker held one directory, named by the registration's id, its `commits/`
  holding `b9a3341…` and `d7762aa…` and its `main/` checked out at `d7762aa…`. `main`'s
  generation (`Trigger Generation of Artifacts for device-config`, created `22:56:21.504659`) ran
  its three `Generate artifact device-config` subflows from `22:56:53.604` on `task-worker-2`
  and from `22:56:56.500` and `22:56:58.198` on `task-worker-1`; the directory's timestamps read
  `22:56:54.454` on `task-worker-2` and `22:56:57.197` on `task-worker-1`, each under 1 s after
  the first render began on that worker (derivations). Which task made each clone was not read.
- **An attribute named `at`.** `POST /api/schema/check?branch=main` of one node whose DateTime
  attribute is named `at` answered HTTP 422, `String should have at least 3 characters`, at
  `attributes`, `1`, `DateTime`, `name`; the same node with `as_of` answered HTTP 202, the kind
  under `diff.added`, no warning. `main`'s schema hash read `c287abe6…` after both.
- **The stage kind as `main` holds it.** `GET /api/schema?branch=main`'s `FylgjaStage`, loaded by
  the reading above, has the namespace, name, `branch`, uniqueness constraint and the four
  attributes' names, kinds and `optional` of `infrahub/schema/fylgja-stage.yml`, and the
  relationships `member_of_groups`, `subscriber_of_groups` and `profiles`. The seed with the file
  passed printed `main holds FylgjaStage of fylgja-stage.yml already` and loaded nothing.
- **The example's account by `account.py`.** Five runs against the copy, mode `0600`:
  - With no line: the permissions `object:Core:ChangeThread:create:allow_default`,
    `object:Core:ThreadComment:create:allow_default` and
    `global:edit_default_branch:allow_default` made, the instance's own
    `object:*:*:view:allow_all` found by `CoreObjectPermission(namespace__value: "*", name__value:
    "*", action__value: "view", decision__value: 6)`, then the role, the account, the group and a
    token, in 20 s; one line appended, the file's earlier 2,171 bytes unchanged, mode `0600`. The
    role, read back with each permission's fields, held those four; read through the role's
    relationship, their `identifier`s answered `object:None:None:any:allow_all` three times and
    `global:none:allow_all`. With the token, `AccountProfile` answered `fylgja-orchestrator`,
    `DcimDevice` through `third-link`'s endpoint `count` 3, and `FylgjaStage` and the proposed
    change's filter on `main` HTTP 200.
  - Again: the line read accepted and nothing made, the file byte for byte as before by `cmp`, in
    0.8 s.
  - After `CoreAccountDelete` of the account (`ok`): its token answered HTTP 401, `Invalid token`,
    and the group `fylgja-orchestrator` `members` `count` 0. The run read the line refused, made
    the account, the group again (the old one deleted) and a token, in 8.5 s, and replaced the line
    in place: one line of the name, at the same line number, and the file less that line equal by
    `cmp`.
  - With a random UUID in the line and the account held: `CoreAccountUpdate(data: {id:, password:
    {value:}})` answered `ok`, `POST /api/auth/login` with the new password HTTP 200, and a token
    was made, in 4.7 s; the line replaced, the rest equal by `cmp`. A fifth run read it accepted.
  - The token the third run made, made before the password was changed, answered `AccountProfile`
    as `fylgja-orchestrator` after it.
  - No run's output held a value of the copy, an earlier token or the dead one.
- **The seed's marks.** `make infrahub-seed` with this task's seed, in 107 s: `FylgjaStage
  (branch__value: "third-link")` answered `count` 2, the stages' labels, each `as_of` its stage's
  time in `seed.json` as written, `+00:00` and six digits, each `created_at` 19 s and 22 s after
  that time (derivations); `CoreProposedChange(source_branch__value: "third-link")`, with no state
  filter, `count` 0. `fylgja-infrahub head --branch third-link --scope tag:fylgja`, answered by
  the script's clock 3 s after the second mark's `created_at`, answered the second stage's time.
- **The seed's proposed change.** With `PROPOSED_CHANGE=1`, in 119 s: the earlier seed's 2 marks
  removed before the branch's delete, 2 new marks, and one proposed change, `Rehearse
  third-link`, `open`, `is_draft` false, into `main`, its `created_at` 0.11 s after the second
  mark's (a derivation), its id the one `seed.json` names. The same again, in 115 s: the earlier
  seed's 2 marks and its open proposed change removed (`CoreProposedChangeDelete`, `ok`) before
  the branch's delete; after it, 2 marks, both times later than the run's before, and the
  proposed changes of the branch, with no state filter, `count` 1, open, of another id. In that
  run `BranchCreate` answered HTTP 200 with one error, its message null and `http_status` 500,
  and the branch was listed 14 s after the create was sent.
  The seed without the flag once more, in 137 s, removed the 2 marks and the open proposed change
  before the branch's delete, and left 2 marks and no proposed change of the branch, with no
  state filter, `count` 0; `main`'s `CoreProposedChange` then answered `count` 0, and
  `CoreAccount` the accounts `admin` and `agent` alone once the example's was removed.
- **Not read:** a mark written by a seed whose stage kind `main` lacked at its start; a user check
  of a registration on a worker that has run no render; what a proposed change's validations do
  when its branch is deleted under it by the next seed.

Read on 2026-11-11 on the development instance, for phase 8's plan 5's Task 8 and its review's first round
(P5-53): `main` and `third-link` as the seed left them, the registration `fylgja` at `ref` `phase-8/5-edge`. Before
the second bullet's run and before each of the third's two, the two task workers were recreated by `docker compose … up -d --force-recreate
--no-deps task-worker` with the project's two files, this task's override among them, as `scripts/infrahub_dev.py`
runs Compose, in 7.1 s, 6.4 s and 6.7 s, after which neither held anything under `/opt/infrahub/git`. Each worker was
then read in repeated passes by `docker exec … test -d`, for the registration's directory and for the commit's tree, and
the flows each worker ran by its log's `Beginning flow run` lines. Every request sent with curl as the admin
(`FYLGJA_INFRAHUB_WRITE_TOKEN`), but where `account.py` or a make target is named. Every output was saved, and each
figure below is one an output shows, or a derivation of two. Times are UTC, the scripts' and the poller's to the
millisecond, and the workers' logs' cut to the millisecond. Each timing is one run. *(2026-11-11)*

- **A commit's tree.** On each worker, `/opt/infrahub/git/<the registration's id>/` held `branches/`, `commits/`,
  `main/` and `temp/`, and `commits/` one directory a commit, named by its 40 hex digits whole
  (`1f5f8d33b01c2805240e41594fe96e25e0e71834` and `a19e64a89cc9cc8fa2bc30e11be994faa97b1de7`), in each of which
  `git rev-parse HEAD` answered its name.
- **A new commit's import after a recreate.** The registration read `1f5f8d3…`, its `ref`'s head `8f59dfb…`.
  `InfrahubReadOnlyRepositoryImportLastCommit`, sent at `03:24:34.324`, answered `ok`. `task-worker-1` began
  `Import last commit from read only git repository` at `03:24:51.469`, and held the registration's directory from
  the read at `03:24:52.229` and `8f59dfb…`'s tree from the read at `03:24:53.429`. The registration read `8f59dfb…`
  `in-sync` at `03:24:55.611`, then `syncing` at `03:25:04.073` and `in-sync` from `03:25:05.308`. `task-worker-2`
  began `Pull latest commit on fylgja` at `03:25:00.433` and `Import last commit…` at `03:25:00.454`, and held the
  tree from the read at `03:25:02.142`, 8.7 s after the first worker (a derivation). `task-worker-2` then
  began `Fetch git repository fylgja on <a worker id>` (flow `refresh-git-fetch`) at `03:25:05.930`, logging `Ignoring
  git fetch request originating from self` with its own id; `task-worker-1`'s log held the same flow at
  `03:25:05.870`, under an id no saved output ties to it. In this run the second worker's tree came from its own pull
  and import, before either fetch began.
- **A settled registration after a recreate, by `make infrahub-register`.** The registration read its `ref`'s head,
  `8f59dfb…`, and the target, with this round's change, asked an import at once and again every 30 s while a worker
  lacked the tree. In the first run it asked five and printed `each of the 2 task workers holds the tree of fylgja at
  8f59dfb, 135 s on`: `task-worker-1` began four imports, at `03:27:08.969`, `03:27:24.710`, `03:27:56.876` and
  `03:28:30.882`, its tree from the read at `03:27:11.794`, and `task-worker-2` one, at `03:29:03.826`, its tree
  from `03:29:05.511`. In the second it asked three, `71 s on`: `task-worker-2` began two, at `03:30:25.661` and
  `03:30:41.308`, its tree from `03:30:27.958`, and `task-worker-1` one, at `03:31:14.945`, its tree from
  `03:31:16.875`. The first import's flow began 18.6 s and 20.8 s after the target began (derivations).
- **`CoreAccountRoleUpdate` replaces a role's permissions.** The role `fylgja-orchestrator` held its four
  permissions. `RelationshipAdd` of a stray, `object:Builtin:Tag:view:allow_default`, to its `permissions` answered
  `ok`, and the role then held five. `account.py`, run against `local/.env`, printed `set the role
  fylgja-orchestrator to its four permissions` and found its line accepted; the role read back held the four, by
  their display labels, the stray no more, which was still listed as a permission of its own and was then deleted.
- **The task workers with this task's override.** Each held, of the names beginning `FYLGJA_`,
  `FYLGJA_ORCHESTRATOR_ADDRESS` (`host.docker.internal:4200`) and `FYLGJA_ORCHESTRATOR_AUTH` alone, the latter
  `local/.env`'s value by its SHA-256; `getent hosts host.docker.internal` answered the bridge's gateway; and from
  each, an `httpx.get` of `/api/health` at that address answered 200 `true`, and of `/api/version` with no
  credential 401, from the server `make prefect-up` started.
- **Not read:** whether a check runs on a worker lacking its branch's commit, the one window, 8.7 s, too short to
  start one; how Infrahub chooses the worker an import runs on, beyond the two runs above; a worker recreated while
  a fetch is in flight.

Read on 2026-11-11 on the development instance, for phase 8's plan 5's Task 9: `main` and `third-link` as the seed left
them, `seed.json` naming no proposed change, the registration `fylgja` at `ref` `phase-8/5-edge` (commit `08306e6…`),
the two task workers' override giving them `host.docker.internal:4200`, and nothing listening on port 4200 of the host.
Requests sent by httpx 0.28.1 from scripts of the reading's own and from `orchestrator/tests/contract/`, as the admin
(`FYLGJA_INFRAHUB_WRITE_TOKEN`) but where the reader's or the example's account's token is named. Every proposed
change made here was deleted at its end. Every output was saved; times are UTC, the scripts' to the millisecond and
the others Infrahub's. Each timing is one run. *(2026-11-11)*

- **A proposed change's validators on a quiet instance.** A proposed change of `third-link`, not a draft, its create
  answered at `04:05:26.314`, its validators read every 1 s for 300 s. Its first task, `Run generators`, was created
  at `04:05:29.062`. The artifact validator was first answered at the poll 25.2 s after the create, `in_progress`,
  `started_at` `04:05:51.109127Z`, `completed_at` the empty string; then `completed`, `success`, `completed_at`
  `04:06:11.107414Z`, first read at the poll 45.7 s after the create; and so at every poll to the end. `Check:
  fylgja-step` and `Check: fylgja-twin` were first answered `in_progress` 40.2 s and 42.4 s after the create, and
  read `completed`, `failure`, at `04:06:24.927962Z` and `04:06:25.737456Z`.
- **One queued behind another's.** In a contract run, a proposed change of `third-link` was made just after another
  of the branch was made a draft, set to no draft and deleted (those three times not saved). Its event
  `infrahub.node.created` was at `04:02:02.965658`, its first task, `Run generators`, created at `04:02:35.627884`,
  32.7 s on, and its `CoreArtifactValidator`'s `infrahub.node.created` at `04:03:13.504798`, 70.5 s on, and its
  `infrahub.validator.passed` at `04:03:37.606700` (derivations, from Infrahub's own times). The change source's
  head read, begun 0.5 s after the create was answered, while the source waited for a validator to appear for no
  more than 60 s, returned 88.0 s on; the validator then read `in_progress`, its `completed_at` the empty string.
- **The head read at the creation.** With nothing queued ahead, in three runs, the last within `make contract`, the
  change source's head read began 1.9 s, 0.3 s and 0.2 s after the create was answered and returned 50.4 s, 72.6 s and
  52.3 s on. Each gave the reader the
  validator's `completed_at` as `generated_since`, and was answered a blueprint with no `artifact.stale` or
  `artifact.unready`.
- **A comment of 4,092 bytes.** `CoreThreadCommentCreate` with the example's account's token and a text of 4,092
  bytes answered `ok`, in four runs, the last within `make contract`, and the comment read back held 4,092 bytes.
  `BuiltinTagCreate` with that token was refused, HTTP 403, `http_status` 403, in each.
- **The threads go with their proposed change.** After those runs and the three of the edge's module, each posting
  threads on a proposed change of its own that its end deleted, `CoreChangeThread` and `CoreThreadComment` on `main`
  each answered `count` 0, and `CoreProposedChange` 0, at `05:42:30`.
- **An idle connection.** An httpx client allowed to keep a connection 30 s idle sent `AccountProfile` with the
  reader's token, slept, and sent it again, three times for each sleep. After 0.5, 1.0, 1.5 and 1.8 s the second
  request was answered 200 on the same connection, all twelve; after 2.0 s, once `httpx.RemoteProtocolError: Server
  disconnected without sending a response.` and twice 200 on a new connection; after 2.2, 2.5, 3.0 and 5.0 s, 200 on
  a new connection, all twelve. Whether the connection was the same was read by the identity of the response's
  `network_stream`.
- **An account's API token, listed and deleted.** After those runs, by scripts of the reading's own on `/graphql/main`.
  The query `InfrahubAccountToken`'s arguments, by introspection, are `limit` and `offset`, none naming an account. A
  query of it with another field before it, sent with the admin's API token in `X-INFRAHUB-KEY`, was answered HTTP 200,
  `data` null and one error at `InfrahubAccountToken`, `This operation requires authentication with a JWT token`,
  `PERMISSION_DENIED`, `http_status` 403. The admin's `CoreAccountUpdate` of `fylgja-orchestrator` with a generated
  `password` answered `ok`, and `POST /api/auth/login` as that account, and as the admin, each answered 200.
  `InfrahubAccountToken { count edges { node { id name expiration } } }`, as the script sent it, with the account's JWT
  (`Authorization: Bearer`), answered `count` 1, the token `fylgja-orchestrator-6cf93077`, `expiration` null. `InfrahubAccountTokenDelete(data: {id:})` of it, sent
  with the admin's JWT, was answered HTTP 200, `InfrahubAccountTokenDelete` null, `Unable to find the node <its id> /
  AccountToken in the database.`, `NODE_NOT_FOUND`, `http_status` 404; sent with the account's JWT, `ok`, after which
  the query answered `count` 0, and the deleted token was answered HTTP 401 on `AccountProfile`, `Invalid token`,
  `AUTHENTICATION_REQUIRED`.
- **Not read:** what makes a proposed change's first task wait, beyond the run above; a validator that never
  appears for a proposed change that changes devices.

Read on 2026-11-12 on the development host and instance, for phase 8's plan 6's Task 2, the dry run on the local
driver: `CONTRIBUTING.md`'s "The acceptance run" followed in its order, with the main checkout as the working
directory at `phase-8-integration`, `37f88df`; the core `fylgja-core-server` at that commit on the host, with
`FYLGJA_DRIVER=containerlab`, `FYLGJA_STORE=local/store` and `FYLGJA_PACKAGES=psp:probes` on its command line, beside
the archived core on another port, untouched; the development Prefect and the runner on the host. Read after the run,
at 01:28: containerlab 0.81.0, Docker 29.8.1, the venv's Prefect 3.9.2 and httpx 0.28.1, and the task workers' Prefect
3.8.6. The proposed change was the seed's (`PROPOSED_CHANGE=1`), and nothing was done to it after its creation.
Requests sent by httpx from scripts of the reading's own, to Infrahub as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) and
to Prefect with the basic auth, but where a make target, the block or a CLI is named. Every output was saved, the
block's exit status at its last run alone, and the versions, the workers' mounts and start times and the override's
checksums as read after the run; times are UTC, Infrahub's, Prefect's, the runner's log's, and the host's clock (`date`)
before and after a seed. The validators were polled every 2 s by a poller started at `01:02:37.743`, whose five
requests were answered HTTP 200 with a GraphQL error for the poller's own malformed variable (an object where an id was
wanted) until it was started again at `01:02:58.779` and read its first record of the proposed change at
`01:02:59.088`, 22.8 s after the creation (a derivation, the poller's clock, the host's, less Infrahub's); three of its
requests after that, at `01:03:13.903`, `01:06:15.354` and `01:07:27.931`, were answered `Server disconnected without
sending a response.`; every validator time below is Infrahub's own. Each timing is one run. *(2026-11-12)*

- **The readiness block, read live.** `make infrahub-up`, run first and then again after `make orchestrator-env`,
  printed each of the project's containers `Running` both times. Read after the run, each task worker's `StartedAt`
  was `2026-11-11T03:29:32`, the day before, and its Compose label named plan 5's worktree's override file, whose
  SHA-256 equalled that of the main checkout's, the file the target passes (`cmp`: identical); each worker mounted
  the main checkout's `.git` read-only at `/srv/fylgja`. `make orchestrator-env` printed that `local/.env` held every
  name already, nothing written, and that the example's Infrahub token was accepted. Before the registration the
  block printed `R1 refused: fylgja reads phase-8/5-edge at 08306e6…, in-sync, online, not 37f88df… in-sync and
  online`. Once the core, Prefect and the runner were up it printed its six lines `R1 ok` to `R6 ok`, R6 reading the
  driver `containerlab`, 1 host, free less pending 10 CPU and 18140 MiB, `twins` 0. With the runner ended by SIGINT
  to its pid, its log's last line `Received KeyboardInterrupt, shutting down...`, it printed `R5 refused: 0 runners of
  this checkout, …/core/.venv/bin/fylgja-orchestrator serve, run, not one: make orchestrator-serve`; with the runner
  started again, the six `ok` lines. With the dry run's proposed change open after its run, it printed `R3 refused:
  1 open proposed change(s) of third-link: Clean up removes it`. Run once more after the work, read-only and into a
  directory of its own, it printed the six `ok` lines and exited 0.
- **How a seed is made again, and how a seeded branch and its proposed change are removed.** *(Infrahub 1.11.11, the
  core at `37f88df`, 2026-11-12)* `make infrahub-register REF=phase-8-integration` printed `moved fylgja from
  phase-8/5-edge to phase-8-integration`, `… at 37f88df, in-sync and online, 33 s on` and `each of the 2 task workers
  holds the tree of fylgja at 37f88df, 8 s on`. Each `make infrahub-seed` then removed the marks of the branch, an
  earlier seed's, and deleted the branch before it made it anew from `main`:
  - Without the flag, after the registration: `removed 2 marks of third-link, an earlier seed's`, the
    branch deleted in 9 s and made in 21 s, `seed.json`'s `proposed_change` null.
  - With `PROPOSED_CHANGE=1`, on the branch so seeded, in 107.9 s by the host's clock (a derivation): the 2 marks
    removed, the branch deleted in 19 s and made in 14 s, and last `made the proposed change <its id>, Rehearse
    third-link, of third-link into main`. After it, `FylgjaStage(branch__value: "third-link")` answered 2 marks,
    `third-link` and `n1-address`, `seed.json`'s, each `as_of` its stage's time there and neither of the ids read
    before the run; `CoreProposedChange` of the branch with `state` `open` answered `count` 1, the id `seed.json`
    names, `is_draft` false, its edge's `created_at` 0.14 s after the second mark's (a derivation), and with no state
    filter `count` 1.
  - Without the flag again, after the dry run, in 127.8 s by the host's clock (a derivation): `removed 2 marks of
    third-link, an earlier seed's`, `removed the open proposed change <its id> of third-link, an earlier seed's`, the
    branch deleted in 13 s and made in 22 s. Before it `main` answered `CoreProposedChange` `count` 1,
    `CoreChangeThread` 1 and `CoreThreadComment` 2; after it, 0, 0 and 0, `FylgjaStage` of the branch the 2 marks
    `seed.json` lists, neither of the dry run's ids, `seed.json`'s `proposed_change` null, and the block printed its
    six `ok` lines.
- **A seeded proposed change rehearsed through its own check, on the local driver** *(Infrahub 1.11.11, Prefect
  3.9.2, containerlab 0.81.0, the core at `37f88df`, 2026-11-12)*. From the proposed change's `created_at`, its
  edge's `node_metadata`, at `01:02:36.304505`:
  - The validators, by Infrahub's times (derivations): `Artifact Validator: device-config` made 39.1 s on, started
    42.1 s on, `completed` `success` 65.5 s on. `Check: fylgja-step` and `Check: fylgja-twin` made 44.3 s on and
    started 44.8 s on; `fylgja-step` `completed` `success` 258.6 s on, 213.7 s after its start, and `fylgja-twin`
    `completed` `success` 352.0 s on, 307.2 s after its start. Their `timeout`s, as `CoreCheckDefinition` on
    `third-link` answered after the run, are 900 s and 4260 s. Both checks ran on `task-worker-1`, whose log began
    `Execute user defined Check 'fylgja-twin'` at `01:03:31.797` and `… 'fylgja-step'` at `01:03:32.372`, and said `The
    check passed` at `01:06:51.404` and `01:08:26.894`; `task-worker-2`'s log over the run held neither, and neither log
    a `NodeNotFoundError`.
  - The flows: one run of `twin-rehearse/main` begun after the creation, `Completed`, from `01:03:45.337`, 69.0 s
    after the creation (a derivation, Prefect's start less Infrahub's `created_at`), to `01:08:24.849`; one of
    `stage-plan/main`, `Completed`, from `01:03:45.244` to `01:06:48.563`, each filing its document. The rehearsal's
    log: the four stages' plans built by `01:06:39.221`, the first at `01:05:23.959`; each of the three to build
    `fits`; the twin's create asked at `01:06:39.762`, `ready` at `01:07:41.812`; stages 2 and 3 stepped and verified,
    `19 hold, 0 fail` each; stage 4 skipped, `head: unchanged`; the twin's destroy asked at `01:08:18.790` and `gone`
    at `01:08:22.924`; `report: posted` at `01:08:24.797`.
  - The document, `fylgja-twin-rehearse-<the run's id>`, of type `fylgja-document`: `status` `passed`, `took_s`
    277.18, `twin` `rh-066724eb-3f05ab59`, the four stages' `result`s `created`, `passed`, `passed` and
    `skipped`, their `took_s` 73.3, 14.7, 10.9 and none; no finding, so no `stage.validation.absent`.
  - Mid-run, at `01:06:52`, `fylgja-core twin list` printed one twin, `rh-066724eb-3f05ab59: generation 1, observed
    0, Ready False (twin.creating), phase planned`, and `docker ps` its three SR Linux 24.7.1 containers and its two
    hosts'. After the run `twin list` answered `[]`.
  - The thread: one `CoreChangeThread`, labelled `Fylgja rehearsal`, of two `CoreThreadComment`s, made at
    `01:08:23.595` and `01:08:24.749`. The summary, 720 bytes, as posted:

    ```text
    ## Rehearsal passed: 4 stages

    Every stage was built on the twin and verified.

    | # | stage | what changed | result | checks |
    |---|---|---|---|---|
    | 1 | branch-point | baseline: 3 nodes, 2 links, 1 probe | created | 15 hold |
    | 2 | third-link | 1 link added (n1 to n3); configuration of n1, n3 | passed | 19 hold |
    | 3 | n1-address | configuration of n1 | passed | 19 hold |
    | 4 | head | nothing | unchanged | not run again |

    **Not modelled on the twin:** none

    **Already failing before this change:** none

    proposed change "Rehearse third-link", branch third-link into main, scope `tag:fylgja`. Stages were read at 2026-11-12T01:03:45Z; later edits are not rehearsed. Took 4m 37s.
    Fidelity is asserted, not measured.
    ```

    Its table holds a row for each of the four stages `fylgja-orchestrator stage list --branch third-link` printed
    after the run, `branch-point`, `third-link`, `n1-address` and `head`. The detail, 1,404 bytes, lists the twin,
    the flow run and the proposed change by their ids; seven approximations, three of `nokia_srlinux` and four of
    `ping`; and each stage with the branch and time it was read at, its blueprint's and bundle's first 12 digits, and
    for the three built the core's run id, its time and its counts, `15 hold, 5 skipped` and `19 hold, 5 skipped`
    twice.
  - From the creation to `fylgja-twin`'s conclusion, 352.0 s by Infrahub's clock (a derivation).
- **Not read:** ~~a proposed change created by a person in the UI, and its thread in a browser~~ (read on 2026-11-12,
  "A proposed change created by the maintainer in the UI, rehearsed through its own check, on the local driver"); a
  check on a worker lacking its branch's commit, both checks running on one that held it; a check concluding `failure`
  from a rehearsal; ~~the run with the core on the cluster~~ (read on 2026-11-12, "A seeded proposed change rehearsed
  through its own check, on the cluster's core").

Read on 2026-11-12 on the development host and instance, for phase 8's plan 6's Task 3, the maintainer's run on the
local driver: the proposed change the maintainer created in Infrahub's UI from the branch Task 2's last seed made, with
the host as Task 2 left it, the main checkout at `phase-8-integration`, `37f88df`, and the core, the development Prefect
and the runner each the process `ps` dated 00:52:43, 00:52:20 and 00:57:30. The block was run a moment before the
request; nothing was read during the run, and every other reading was taken read-only after `fylgja-twin` had concluded,
from 02:20. Read then: containerlab 0.81.0, Docker 29.8.1, the venv's Prefect 3.9.2 and httpx 0.28.1, the task workers'
Prefect 3.8.6, and each task worker's `StartedAt` `2026-11-11T03:29:32`, as Task 2 read it. Requests sent by httpx from
scripts of the reading's own, to Infrahub as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) and to Prefect with the basic
auth, but where the block or a CLI is named. Every output was saved; times are UTC, Infrahub's, Prefect's, the runner's
log's and the task workers' logs'. Each timing is one run. *(2026-11-12)*

- **The readiness block, a moment before the request.** Run in the main checkout, it printed its six `ok` lines: R1
  the registration at `37f88df…`, in-sync and online, and its tree on each of the 2 task workers; R2 both check
  definitions on `third-link`; R3 the branch marked `third-link` and `n1-address` alone, and no open proposed change of
  it; R4 both stages read; R5 the runner and the development Prefect, both deployments `READY` from the host and each
  task worker; R6 the driver `containerlab`, 1 host, free less pending 10 CPU and 18068 MiB, `twins` 0, and `twin list`
  empty.
- **A proposed change created by the maintainer in the UI, rehearsed through its own check, on the local driver**
  *(Infrahub 1.11.11, Prefect 3.9.2, containerlab 0.81.0, the core at `37f88df`, 2026-11-12)*. The proposed change
  `run-trough test`, `third-link` into `main`, `is_draft` false, its edge's `node_metadata` `created_at`
  `02:07:49.998461` and `created_by` `Admin`; after the run its `state` `open` and its `updated_at` equal to its
  `created_at`. From the creation:
  - The validators, by Infrahub's times (derivations): `Artifact Validator: device-config` made 17.3 s on, started
    17.9 s on, `completed` `success` 43.2 s on. `Check: fylgja-step` made 29.2 s on and started 29.3 s on, `completed`
    `success` 215.1 s on, 185.9 s after its start; `Check: fylgja-twin` made 36.8 s on and started 36.9 s on,
    `completed` `success` 348.9 s on, 312.0 s after its start. Both checks ran on `task-worker-1`, whose log began
    `Execute user defined Check 'fylgja-step'` at `02:08:31.938` and `… 'fylgja-twin'` at `02:08:35.934`, and said `The
    check passed` at `02:11:23.621` and `02:13:38.313`; `task-worker-2`'s log over the run held neither, and neither log
    a `NodeNotFoundError`. `CoreCheck` by the validators answered five checks, each `success`: three `Device-Config`, of
    n1, n2 and n3, `Artifact rendered successfully`; `Fylgja-Step`, its message `Plan: 4 of 4 stages build` and `The
    baseline is stage 1, branch-point; 3 stages follow it.`; and `Fylgja-Twin`, its message `Rehearsal passed: 4
    stages`, `Every stage was built on the twin and verified.` and `The report is in this proposed change's thread.`,
    each of the two then `Check succesfully completed`.
  - The flows: one run of `twin-rehearse/main` begun after the creation, `Completed`, from `02:08:50.424`, 60.4 s
    after the creation (a derivation, Prefect's start less Infrahub's `created_at`), to `02:13:34.851`; one of
    `stage-plan/main`, `Completed`, from `02:08:37.520` to `02:11:21.510`, each filing its document, the plan's
    `status` `planned`. The rehearsal's log: the four stages' plans built by `02:11:44.708`, the first at
    `02:10:14.164`; each of the three to build `fits`; the twin's create asked at `02:11:45.445`, `ready` at
    `02:12:55.244`; stages 2 and 3 stepped and verified, `19 hold, 0 fail` each; stage 4 skipped, `head: unchanged`;
    the twin's destroy asked at `02:13:30.203` and `gone` at `02:13:34.322`; `report: posted` at `02:13:34.754`.
  - The document, `fylgja-twin-rehearse-<the run's id>`, of type `fylgja-document`: `status` `passed`, `took_s`
    283.59, `twin` `rh-f69a4f2f-0deec825`, the four stages' `result`s `created`, `passed`, `passed` and `skipped`,
    their `took_s` 81.1, 13.0, 10.5 and none; no finding, so no `stage.validation.absent`.
  - After the run `fylgja-core twin list` printed `no twins`, `twin show rh-f69a4f2f-0deec825` answered `404
    twin.not_found`, and `docker ps` listed no container whose name or image holds `srlinux`.
  - The thread: one `CoreChangeThread`, labelled `Fylgja rehearsal`, made by `Fylgja-Orchestrator`, of two
    `CoreThreadComment`s by that account, in the order of their edges' `created_at`, the summary at `02:13:34.559`
    and then the detail at `02:13:34.698`. The summary, 716 bytes, as posted:

    ```text
    ## Rehearsal passed: 4 stages

    Every stage was built on the twin and verified.

    | # | stage | what changed | result | checks |
    |---|---|---|---|---|
    | 1 | branch-point | baseline: 3 nodes, 2 links, 1 probe | created | 15 hold |
    | 2 | third-link | 1 link added (n1 to n3); configuration of n1, n3 | passed | 19 hold |
    | 3 | n1-address | configuration of n1 | passed | 19 hold |
    | 4 | head | nothing | unchanged | not run again |

    **Not modelled on the twin:** none

    **Already failing before this change:** none

    proposed change "run-trough test", branch third-link into main, scope `tag:fylgja`. Stages were read at 2026-11-12T02:08:50Z; later edits are not rehearsed. Took 4m 44s.
    Fidelity is asserted, not measured.
    ```

    Its table holds a row for each of the four stages `fylgja-orchestrator stage list --branch third-link` printed
    after the run, `branch-point`, `third-link`, `n1-address` and `head`. The detail, 1,404 bytes, lists the twin,
    the flow run and the proposed change by their ids; seven approximations, three of `nokia_srlinux` and four of
    `ping`; and each stage with the branch and time it was read at, its blueprint's and bundle's first 12 digits, and
    for the three built the core's run id, its time and its counts, `15 hold, 5 skipped` and `19 hold, 5 skipped`
    twice.
  - In the thread, in a browser, the maintainer read "the two comments, both in markdown", as they expected, and
    their screenshot showed the thread `Fylgja rehearsal` by `Fylgja-Orchestrator`, the summary's heading `Rehearsal
    passed: 4 stages`, and its table rendered as a table of five columns, #, stage, what changed, result and checks,
    and four rows, branch-point `created`, third-link `passed`, n1-address `passed` and head `unchanged`. *(the
    maintainer, 2026-11-12)*
  - From the creation to `fylgja-twin`'s conclusion, 348.9 s by Infrahub's clock (a derivation).
- **Not read:** a check on a worker lacking its branch's commit, both checks again running on one that held it; a
  check concluding `failure` from a rehearsal; the twin mid-run; ~~the run with the core on the cluster~~ (read on
  2026-11-12, "A proposed change created by the maintainer in the UI, rehearsed through its own check, on the
  cluster's core").

Read on 2026-11-12 on the development host and instance and on the k3s cluster, for phase 8's plan 6's Task 4, the dry
run on the cluster's core: `CONTRIBUTING.md`'s "The acceptance run" followed as its "On the cluster" says, with the
main checkout as the working directory at `phase-8-integration`, `37f88df`; the core the Deployment `fylgja-core` of
the namespace `fylgja` at one replica, its image `fylgja-core:37f88df9be41`, reached over TLS at its Service's address
with the site's CA, and no listener on `FYLGJA_LISTEN`'s port; the development Prefect and the runner on the host.
Read after the run, at 02:51: clabernetes 0.10.1, the image of `clabernetes-manager`; k3s v1.37.1+k3s1 on each of the
cluster's three nodes; kubectl 1.37.2, Docker 29.8.1, the venv's Prefect 3.9.2 and httpx 0.28.1, the task workers'
Prefect 3.8.6 and `StartedAt` `2026-11-11T03:29:32`; and the core's pod at 0 restarts, its `startTime` `02:19:57`. The
proposed change was the seed's (`PROPOSED_CHANGE=1`), and nothing was done to it after its creation. Requests sent by
httpx from scripts of the reading's own, to Infrahub as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) and to Prefect with
the basic auth, but where a make target, the block, a CLI or `kubectl` is named. Every output was saved, each of the
block's exit statuses among them; times are UTC, Infrahub's, Prefect's, the runner's log's, the task workers' logs',
and the host's clock, read by Python, before and after a seed and at each record of the poller's. The validators were
polled every 2 s by a poller started at `02:43:08.887`, which read its first record of the proposed change at
`02:43:09.016`, 1.1 s after the creation (a derivation, the poller's clock, the host's, less Infrahub's), and six of
whose requests, from `02:43:14.481` to `02:50:41.589`, were answered `Server disconnected without sending a
response.`; after each answered request, at most every 5 s, it also read the deployed core's `twin list`, the
cluster's namespaces named `fylgja-twin-*` and the host's `docker ps`, writing a record when one of the three changed.
The cluster's hosts are not named here. Each timing is one run. *(2026-11-12)*

- **The runner, the block and the seeds, on the cluster's core.** The runner was started, detached, by one command
  that loaded `local/.env`, then exported Reach's three, `FYLGJA_API_ADDRESS` from the Service's address as `kubectl`
  read it, `FYLGJA_API_CA`, and `FYLGJA_API_TOKEN` read from its file, then ran `make orchestrator-serve`, which
  printed `fylgja-orchestrator: serving stage-plan/main, twin-rehearse/main at http://<the bridge's gateway>:4200/api`.
  Its process's environment, read from `/proc`, held a `FYLGJA_API_ADDRESS` beginning `https://`, equal to the
  shell's and not to `FYLGJA_LISTEN`; the site's CA as `FYLGJA_API_CA`; and `FYLGJA_ORCHESTRATOR_API_TOKEN` as
  `FYLGJA_API_TOKEN`. `make infrahub-seed`, no flag, then took 113.0 s by the host's clock (a derivation): `removed 2
  marks of third-link, an earlier seed's`, the branch deleted in 6 s and made in 19 s, `seed.json`'s
  `proposed_change` null. The block, run as "On the cluster" says, printed its six `ok` lines and exited 0, R6
  printing `the deployed core, fylgja-core:37f88df9be41, one replica, taking the runner's token, driver clabernetes, 3
  hosts, free less pending 23.31 CPU and 71106 MiB, twins 0, and twin list empty`.
  - With `PROPOSED_CHANGE=1`, on the branch so seeded, in 116.4 s by the host's clock (a derivation): the 2 marks
    removed, the branch deleted in 11 s and made in 19 s, and last `made the proposed change <its id>, Rehearse
    third-link, of third-link into main`. After it, `FylgjaStage(branch__value: "third-link")` answered 2 marks,
    `third-link` and `n1-address`, `seed.json`'s, neither of the ids read before the seed; `CoreProposedChange` of the
    branch with `state` `open` answered `count` 1, the id `seed.json` names, `is_draft` false; and with no state
    filter `count` 2, the other the maintainer's of Task 3, `state` `closed`.
  - With the dry run's proposed change open after its run, the block printed `R1 ok`, `R2 ok` and `R3 refused: 1 open
    proposed change(s) of third-link: Clean up removes it`, and exited 1.
  - Without the flag again, after the dry run, in 117.0 s by the host's clock (a derivation): `removed 2 marks of
    third-link, an earlier seed's`, `removed the open proposed change <its id> of third-link, an earlier seed's`, the
    branch deleted in 12 s and made in 17 s. Before it `main` answered `CoreProposedChange` `count` 2,
    `CoreChangeThread` 2 and `CoreThreadComment` 4; after it 1, 1 and 2, the proposed change left the maintainer's,
    `closed`, of the branch; `FylgjaStage` of the branch the 2 marks `seed.json` lists, neither of the dry run's ids;
    `seed.json`'s `proposed_change` null. The block then printed its six `ok` lines, R6 as above, and exited 0; and
    `twin list` printed `no twins`, the cluster held no namespace named `fylgja-twin-*`, and `docker ps` on the host
    listed no container whose name or image holds `srlinux`.
- **A seeded proposed change rehearsed through its own check, on the cluster's core** *(Infrahub 1.11.11, Prefect
  3.9.2, clabernetes 0.10.1, k3s v1.37.1+k3s1, the core's image `fylgja-core:37f88df9be41`, 2026-11-12)*. From the
  proposed change's `created_at`, its edge's `node_metadata`, at `02:43:07.878191`:
  - The validators, by Infrahub's times (derivations): `Artifact Validator: device-config` made 33.1 s on, started
    34.4 s on, `completed` `success` 50.5 s on. `Check: fylgja-step` made 59.2 s on and started 59.3 s on, `completed`
    `success` 259.3 s on, 200.0 s after its start; `Check: fylgja-twin` made 59.6 s on and started 59.7 s on,
    `completed` `success` 476.4 s on, 416.7 s after its start. Both checks ran on `task-worker-1`, whose log began
    `Execute user defined Check 'fylgja-step'` at `02:44:09.370` and `… 'fylgja-twin'` at `02:44:09.562`, and said `The
    check passed` at `02:47:26.409` and `02:51:03.248`; `task-worker-2`'s log over the run held neither, and neither log
    a `NodeNotFoundError`. `CoreCheck` by the validators answered five checks, each `success`: three `Device-Config`, of
    n1, n2 and n3, `Artifact rendered successfully`; `Fylgja-Step`, its message `Plan: 4 of 4 stages build` and `The
    baseline is stage 1, branch-point; 3 stages follow it.`; and `Fylgja-Twin`, its message `Rehearsal passed: 4
    stages`, `Every stage was built on the twin and verified.` and `The report is in this proposed change's thread.`,
    each of the two then `Check succesfully completed`.
  - The flows: one run of `twin-rehearse/main` begun after the creation, `Completed`, from `02:44:23.609`, 75.7 s
    after the creation (a derivation, Prefect's start less Infrahub's `created_at`), to `02:50:59.659`; one of
    `stage-plan/main`, `Completed`, from `02:44:23.682` to `02:47:21.389`, each filing its document, the plan's
    `status` `planned`. The rehearsal's log: the four stages' plans built by `02:47:24.183`, the first at
    `02:45:55.962`; each of the three to build `fits`; the twin's create asked at `02:47:24.698`, `ready` at
    `02:48:46.962`; stages 2 and 3 stepped and verified, `19 hold, 0 fail` each; stage 4 skipped, `head: unchanged`;
    the twin's destroy asked at `02:50:10.538` and `gone` at `02:50:59.208`; `report: posted` at `02:50:59.572`.
  - The document, `fylgja-twin-rehearse-<the run's id>`, of type `fylgja-document`: `status` `passed`, `took_s`
    395.27, `twin` `rh-aa7ffabf-93fbe5f5`, the four stages' `result`s `created`, `passed`, `passed` and `skipped`,
    their `took_s` 93.1, 61.4, 11.3 and none; no finding, so no `stage.validation.absent`.
  - Mid-run, the poller's record at `02:47:30.966` held the deployed core's `twin list` naming one twin,
    `rh-aa7ffabf-93fbe5f5`, the namespace `fylgja-twin-rh-aa7ffabf-93fbe5f5`, and no SR Linux container on the host;
    its records before, at `02:43:10.383`, and after, at `02:51:01.760`, held no twin, no such namespace and no SR
    Linux container. Its text read from `02:47:30.967`: `twin list` printed `rh-aa7ffabf-93fbe5f5: generation 1,
    observed 0, Ready False (twin.creating), phase planned`, `kubectl get namespaces` the namespace `Active`, `7s`
    old, and `docker ps` the eight containers of the development Infrahub alone. At `02:47:49.498` the namespace held
    five pods, their names beginning `n1-`, `n2-`, `n3-`, `n1-loop-a-` and `n1-loop-b-`, and `docker ps` still no SR
    Linux container.
  - After the run, `fylgja-core twin list` printed `no twins`, `twin show rh-aa7ffabf-93fbe5f5` answered `404
    twin.not_found`, the cluster held no namespace named `fylgja-twin-*`, and `docker ps` on the host listed no
    container whose name or image holds `srlinux`.
  - The thread: one `CoreChangeThread`, labelled `Fylgja rehearsal`, of two `CoreThreadComment`s, made at
    `02:50:59.394` and `02:50:59.513`. The summary, 720 bytes, as posted:

    ```text
    ## Rehearsal passed: 4 stages

    Every stage was built on the twin and verified.

    | # | stage | what changed | result | checks |
    |---|---|---|---|---|
    | 1 | branch-point | baseline: 3 nodes, 2 links, 1 probe | created | 15 hold |
    | 2 | third-link | 1 link added (n1 to n3); configuration of n1, n3 | passed | 19 hold |
    | 3 | n1-address | configuration of n1 | passed | 19 hold |
    | 4 | head | nothing | unchanged | not run again |

    **Not modelled on the twin:** none

    **Already failing before this change:** none

    proposed change "Rehearse third-link", branch third-link into main, scope `tag:fylgja`. Stages were read at 2026-11-12T02:44:24Z; later edits are not rehearsed. Took 6m 35s.
    Fidelity is asserted, not measured.
    ```

    Its table holds a row for each of the four stages `fylgja-orchestrator stage list --branch third-link` printed
    after the run, `branch-point`, `third-link`, `n1-address` and `head`. The detail, 1,406 bytes, lists the twin,
    the flow run and the proposed change by their ids; seven approximations, three of `nokia_srlinux` and four of
    `ping`; and each stage with the branch and time it was read at, its blueprint's and bundle's first 12 digits, and
    for the three built the core's run id, its time and its counts, `15 hold, 5 skipped` and `19 hold, 5 skipped`
    twice.
  - From the creation to `fylgja-twin`'s conclusion, 476.4 s by Infrahub's clock (a derivation).
- **Not read:** ~~the maintainer's run on the cluster's core~~ (read on 2026-11-12, "A proposed change created by
  the maintainer in the UI, rehearsed through its own check, on the cluster's core"); a check on a worker lacking its
  branch's commit, both checks again running on one that held it; a check concluding `failure` from a rehearsal; what
  the twin's pods ran at each stage, `kubectl` reading the namespace and its pods alone.

Read on 2026-11-12 on the development host and instance and on the k3s cluster, for phase 8's plan 6's Task 4, the
maintainer's run on the cluster's core: the proposed change the maintainer created in Infrahub's UI from the branch the
dry run's last seed made, with the host and the cluster as that dry run left them, the main checkout at
`phase-8-integration`, `37f88df`; the core the Deployment `fylgja-core` of the namespace `fylgja` at one replica, its
image `fylgja-core:37f88df9be41`, reached over TLS at its Service's address with the site's CA, and no listener on
`FYLGJA_LISTEN`'s port; the development Prefect and the runner on the host, each the process `ps` dated 00:52:20 and
02:35:04. The block was run before the request; no reading here was taken during the run, and every other one was
taken read-only after `fylgja-twin` had concluded, from 03:34. Read then: clabernetes 0.10.1, the image of
`clabernetes-manager`; k3s v1.37.1+k3s1 on each of the cluster's three nodes; kubectl 1.37.2, Docker 29.8.1, the
venv's Prefect 3.9.2 and httpx 0.28.1, the task workers' Prefect 3.8.6 and `StartedAt` `2026-11-11T03:29:32`; and the
core's pod at 0 restarts, its `startTime` `02:19:57`, as the dry run read them. Requests sent by httpx from scripts of
the reading's own, to Infrahub as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) and to Prefect with the basic auth, but
where the block, a CLI or `kubectl` is named. Every output was saved; times are UTC, Infrahub's, Prefect's, the
runner's log's, the task workers' logs', the core's pod's log's, and the host's clock for the block's log. The
cluster's hosts are not named here. Each timing is one run. *(2026-11-12)*

- **The readiness block before the request, and the runner's environment.** The block, run in the main checkout as
  "On the cluster" says, its log written at 03:07:59 by the host's clock, printed its six `ok` lines: R1 the
  registration at `37f88df…`, in-sync and online, and its tree on each of the 2 task workers; R2 both check
  definitions on `third-link`; R3 the branch marked `third-link` and `n1-address` alone, and no open proposed change of
  it; R4 both stages read; R5 the runner and the development Prefect, both deployments `READY` from the host and each
  task worker; R6 `the deployed core, fylgja-core:37f88df9be41, one replica, taking the runner's token, driver
  clabernetes, 3 hosts, free less pending 23.31 CPU and 71106 MiB, twins 0, and twin list empty`. Read again from
  `/proc` after the run, the runner's environment held a `FYLGJA_API_ADDRESS` beginning `https://`, equal to the
  Service's address as `kubectl` read it then and not to `FYLGJA_LISTEN`; the site's CA as `FYLGJA_API_CA`; and
  `FYLGJA_ORCHESTRATOR_API_TOKEN` as `FYLGJA_API_TOKEN`.
- **A proposed change created by the maintainer in the UI, rehearsed through its own check, on the cluster's core**
  *(Infrahub 1.11.11, Prefect 3.9.2, clabernetes 0.10.1, k3s v1.37.1+k3s1, the core's image `fylgja-core:37f88df9be41`,
  2026-11-12)*. The proposed change `remote rehearsal`, `third-link` into `main`, `is_draft` false, its edge's
  `node_metadata` `created_at` `03:22:21.800848` and `created_by` `Admin`; after the run its `state` `open` and its
  `updated_at` equal to its `created_at`, and `CoreProposedChange` of the branch answered one other, the maintainer's of
  Task 3, `closed`. From the creation:
  - The validators, by Infrahub's times (derivations): `Artifact Validator: device-config` made 37.9 s on, started
    38.3 s on, `completed` `success` 53.6 s on. `Check: fylgja-twin` made 47.6 s on and started 47.7 s on, `completed`
    `success` 484.7 s on, 437.0 s after its start; `Check: fylgja-step` made 48.6 s on and started 48.7 s on,
    `completed` `success` 260.1 s on, 211.5 s after its start. Both checks ran on `task-worker-1`, whose log began
    `Execute user defined Check 'fylgja-twin'` at `03:23:17.168` and `… 'fylgja-step'` at `03:23:17.675`, and said `The
    check passed` at `03:26:40.559` and `03:30:25.642`; `task-worker-2`'s log from the creation to the reading held
    neither, and neither log a `NodeNotFoundError`. `CoreCheck` by the validators answered five checks, each `success`:
    three `Device-Config`, of n1, n2 and n3, `Artifact rendered successfully`; `Fylgja-Step`, its message `Plan: 4 of 4
    stages build` and `The baseline is stage 1, branch-point; 3 stages follow it.`; and `Fylgja-Twin`, its message
    `Rehearsal passed: 4 stages`, `Every stage was built on the twin and verified.` and `The report is in this proposed
    change's thread.`, each of the two then `Check succesfully completed`.
  - The flows: one run of `twin-rehearse/main` begun after the creation, `Completed`, from `03:23:24.533`, 62.7 s
    after the creation (a derivation, Prefect's start less Infrahub's `created_at`), to `03:30:25.380`; one of
    `stage-plan/main`, `Completed`, from `03:23:24.400` to `03:26:39.234`, each filing its document, the plan's
    `status` `planned`. The rehearsal's log: the four stages' plans built by `03:26:39.613`, the first at
    `03:25:02.931`; each of the three to build `fits`; the twin's create asked at `03:26:40.130`, `ready` at
    `03:28:04.110`; stages 2 and 3 stepped and verified, `19 hold, 0 fail` each; stage 4 skipped, `head: unchanged`;
    the twin's destroy asked at `03:29:36.041` and `gone` at `03:30:24.853`; `report: posted` at `03:30:25.268`.
  - The document, `fylgja-twin-rehearse-<the run's id>`, of type `fylgja-document`: `status` `passed`, `took_s`
    419.97, `twin` `rh-f79aaeb1-b9547a15`, the four stages' `result`s `created`, `passed`, `passed` and `skipped`,
    their `took_s` 94.8, 69.6, 11.4 and none; no finding, so no `stage.validation.absent`.
  - The core's pod's log from the creation to the reading named `rh-f79aaeb1-b9547a15` in 142 lines: the first at
    `03:26:39.771`, `fylgja.clabernetes`'s `admit rh-f79aaeb1-b9547a15: namespace fylgja-twin-rh-f79aaeb1-b9547a15;
    registries ARISTA_CEOS`; each of `fylgja.audit`'s naming the `principal` `orchestrator`; and the last at
    `03:30:22.902`, `fylgja.reconcile`'s `rh-f79aaeb1-b9547a15: torn down, and its record deleted`.
  - After the run, `fylgja-core twin list` printed `no twins`, `twin show rh-f79aaeb1-b9547a15` answered `404
    twin.not_found`, the cluster held no namespace named `fylgja-twin-*`, and `docker ps` on the host listed no
    container whose name or image holds `srlinux`.
  - The thread: one `CoreChangeThread`, labelled `Fylgja rehearsal`, made by `Fylgja-Orchestrator`, of two
    `CoreThreadComment`s by that account, in the order of their edges' `created_at`, the summary at `03:30:25.062`
    and then the detail at `03:30:25.196`. The summary, 716 bytes, as posted:

    ```text
    ## Rehearsal passed: 4 stages

    Every stage was built on the twin and verified.

    | # | stage | what changed | result | checks |
    |---|---|---|---|---|
    | 1 | branch-point | baseline: 3 nodes, 2 links, 1 probe | created | 15 hold |
    | 2 | third-link | 1 link added (n1 to n3); configuration of n1, n3 | passed | 19 hold |
    | 3 | n1-address | configuration of n1 | passed | 19 hold |
    | 4 | head | nothing | unchanged | not run again |

    **Not modelled on the twin:** none

    **Already failing before this change:** none

    proposed change "remote rehearsal", branch third-link into main, scope `tag:fylgja`. Stages were read at 2026-11-12T03:23:25Z; later edits are not rehearsed. Took 7m 0s.
    Fidelity is asserted, not measured.
    ```

    Its table holds a row for each of the four stages `fylgja-orchestrator stage list --branch third-link` printed
    after the run, `branch-point`, `third-link`, `n1-address` and `head`. The detail, 1,407 bytes, lists the twin,
    the flow run and the proposed change by their ids; seven approximations, three of `nokia_srlinux` and four of
    `ping`; and each stage with the branch and time it was read at, its blueprint's and bundle's first 12 digits, and
    for the three built the core's run id, its time and its counts, `15 hold, 5 skipped` and `19 hold, 5 skipped`
    twice.
  - Of this run the maintainer said "The rehearsal passed as before", after their reading of the local run's thread
    above; of this thread's rendering they said no more; asked, they confirmed that they had read this rehearsal's
    report in its thread, as in the local run. *(the maintainer, 2026-11-12)*
  - From the creation to `fylgja-twin`'s conclusion, 484.7 s by Infrahub's clock (a derivation).
- **Not read:** the twin mid-run, its namespace and its pods, no reading being taken during the run; how this thread
  rendered, beyond the maintainer's sentence above; a check on a worker lacking its branch's commit, both checks again
  running on one that held it; a check concluding `failure` from a rehearsal.

Read on 2026-11-13 on the development host and instance, for phase 9's plan 4's Task 5, phase 8's rehearsal through
Infrahub's own check made once more on the local driver: `CONTRIBUTING.md`'s "Through Infrahub's check" followed in its
order with the main checkout as the working directory, detached at `6abcef3`, `ref=phase-9-integration` given to the
block; the core `fylgja-core-server` at that commit with `FYLGJA_DRIVER=containerlab`, `FYLGJA_STORE=local/store` and
`FYLGJA_PACKAGES=psp:probes`, as the runbook's command gives them; the development Prefect as it ran, `make prefect-up`
answering that it was up already; the runner by `make orchestrator-serve` with no `SOURCE`; the development NetBox up
beside them and untouched. Read then: containerlab 0.81.0, Docker 29.8.1, the venv's Prefect 3.9.2 and httpx 0.28.1. The
proposed change was the seed's (`PROPOSED_CHANGE=1`), and nothing was done to it after its creation. Requests sent by
httpx from scripts of the reading's own, to Infrahub as the admin (`FYLGJA_INFRAHUB_WRITE_TOKEN`) and to Prefect with
the basic auth, but where a make target, the block or a CLI is named. The validators were polled every 2 s, and the
core's `twin list` and the host's `docker ps` every 5 s, by a poller of the reading's own started with the seed, its
first record 0.4 s after the seed's start; every other reading of the run but the host's load at 15:35:50 was taken
after `fylgja-twin` had concluded. Every output was saved but the database's `Started.` time below, the controller's
reading of its container's log; times are UTC, Infrahub's, Prefect's, the task workers' logs' and the host's clock, read
by Python, before and after each make target. Each timing is one run.
*(2026-11-13)*

- **The start, as the controller read it.** `make infrahub-up` on the volumes kept since phase 8, started at 15:02:25
  and again at 15:03:12, ended each time on `dependency failed to start: container fylgja-core-infrahub-database-1 is
  unhealthy` after the target's own second ask of Compose; the third, started at 15:03:31, said `Infrahub 1.11.11
  answered at … 77 s after Compose's start returned`. The database's container started at 15:02:26; its log said
  `Started.` at 15:03:17.918, 51.6 s on (a derivation). *(the controller, 2026-11-13)* The
  server's container started at 15:03:33.854, 29 min 34.5 s before the proposed change's creation (a derivation).
  *(2026-11-13)*
- **The registration and the seeds.** `make infrahub-register REF=phase-9-integration` printed `moved fylgja from
  phase-8-integration to phase-9-integration`, `… at ea4cbde, in-sync and online, 75 s on` and `each of the 2 task
  workers holds the tree of fylgja at ea4cbde, 25 s on`, exiting 0 in 111.1 s by the host's clock (a derivation);
  phase 8's printed `33 s on` and `8 s on`. The core and the runner ran `6abcef3`; `git diff --name-only` of
  `phase-9-integration` and `6abcef3` over `infrahub` and `.infrahub.yml` printed no name. The task workers, started
  at 15:03:34, each mounted the main checkout's `.git` read-only, and their Compose label named phase 8's worktree's
  override file, which no longer exists. `make infrahub-seed`, no flag, exited 0 in 257.1 s, the branch deleted in
  23 s and made in 33 s; with `PROPOSED_CHANGE=1`, in 215.8 s, deleted in 23 s and made in 38 s, last `made the
  proposed change <its id>, Rehearse third-link, of third-link into main`, `is_draft` false; without the flag after
  the run, in 216.4 s, `removed the open proposed change <its id> of third-link, an earlier seed's`, deleted in 35 s
  and made in 31 s, `seed.json`'s `proposed_change` null, the branch's other proposed changes two, `closed`. Each time
  is the host's clock's, a derivation; phase 8's local seeds took 107.9 s and 127.8 s. *(2026-11-13)*
- **The runner and the block.** The runner's environment, read from `/proc`, held `FYLGJA_ORCHESTRATOR_SOURCE`
  `infrahub`, the runner's own two tokens as `FYLGJA_API_TOKEN` and `FYLGJA_INFRAHUB_TOKEN`, and no `FYLGJA_NETBOX_*`
  name. The block printed its six `ok` lines and exited 0 in 290.4 s by the host's clock (a derivation), R1 the
  registration at `ea4cbde…` in-sync and online with its tree on each of the 2 task workers, R4 the last stage read
  twice to `43f6e3f8b63f…`, R6 `driver containerlab, 1 host, free less pending 10 CPU and 18271 MiB, twins 0`. Phase
  8's cluster dry run's two timed runs of the block, by the times its run directory saved, took 121.2 s and 130.9 s.
  *(2026-11-13)*
- **The seeded proposed change rehearsed through its own check once more, the edge opening the source its setting
  names** *(Infrahub 1.11.11, Prefect 3.9.2, containerlab 0.81.0, the core at `6abcef3`, 2026-11-13)*. From the
  proposed change's `created_at`, its edge's `node_metadata`, at `15:33:08.374310`, beside phase 8's of 2026-11-12
  ("A seeded proposed change rehearsed through its own check, on the local driver"):
  - The validators, by Infrahub's times (derivations): `Artifact Validator: device-config` made 101.1 s on, started
    104.9 s on, `completed` `success` 143.9 s on (phase 8: 39.1, 42.1 and 65.5 s). `Check: fylgja-step` made 131.4 s
    on and `Check: fylgja-twin` 131.7 s on, both started 132.1 s on (phase 8: made 44.3 s and started 44.8 s on).
    The plan's bound, both checks' validators within 120 s of the creation, was passed by 11.4 s and 11.7 s; at
    121.6 s by the host's clock the poller had read the artifact validator alone. The run was left alone and read
    after. `fylgja-step` `completed` `success` 679.3 s on, 547.2 s after its start, of its `timeout` of 900 s (phase
    8: 258.6 s on, 213.7 s); `fylgja-twin` `completed` `success` 777.8 s on, 645.7 s after its start, of its 4260 s
    (phase 8: 352.0 s on, 307.2 s). Both checks ran on `task-worker-1`, whose log began `Execute user defined Check
    'fylgja-twin'` at `15:35:44.121` and `… 'fylgja-step'` at `15:35:44.276`, and said `The check passed` at
    `15:44:24.169` and `15:46:00.932`; `task-worker-2`'s log over the run held neither, and neither log a
    `NodeNotFoundError`. `CoreCheck` by the validators answered five checks, each `success`: three of `device-config`,
    of n1, n2 and n3, `Artifact rendered successfully`; `fylgja-step`'s message `Plan: 4 of 4 stages build` and `The
    baseline is stage 1, branch-point; 3 stages follow it.`; and `fylgja-twin`'s `Rehearsal passed: 4 stages`, `Every
    stage was built on the twin and verified.` and `The report is in this proposed change's thread.`, each of the two
    then `Check succesfully completed`.
  - The flows: one run of `twin-rehearse/main` begun after the creation, `Completed`, from `15:35:53.954`, 165.6 s
    after the creation (a derivation; phase 8: 69.0 s), to `15:45:57.283`; one of `stage-plan/main`, `Completed`,
    from `15:36:04.279` to `15:44:19.609`, 495.3 s (derivations; phase 8: 183.3 s), its document `planned`. The
    rehearsal's log: the first stage's plan built at `15:40:02.588`, 248.6 s after the run's start (derivations; phase
    8: 98.6 s), the second at `15:41:55.190`, the third at `15:43:57.389` and the fourth at `15:44:04.999`; each of the
    three to build `fits`; the twin's create asked at `15:44:05.779`, `ready` at `15:45:14.610`, 68.8 s on
    (derivations; phase 8: 62.0 s); stages 2 and 3
    stepped and verified, `19 hold, 0 fail` each; stage 4 skipped, `head: unchanged`; the twin's destroy asked at
    `15:45:50.608` and `gone` at `15:45:54.813`; `report: posted` at `15:45:57.202`.
  - The document, `fylgja-twin-rehearse-<the run's id>`, of type `fylgja-document`: `status` `passed`, `took_s`
    600.53 (phase 8: 277.18), `twin` `rh-cea01233-3607d7fc`, the four stages' `result`s `created`, `passed`, `passed`
    and `skipped`, their `took_s` 79.5, 14.7, 10.5 and none (phase 8: 73.3, 14.7, 10.9 and none); no finding, so no
    `stage.validation.absent`.
  - Mid-run, at `15:44:07.728`, `fylgja-core twin list` printed one twin, `rh-cea01233-3607d7fc: generation 1,
    observed 0, Ready False (twin.creating), phase planned`, and from `15:44:13.107` `docker ps` its three SR Linux
    24.7.1 containers and its two hosts'. After the run `twin list` printed `no twins`, `twin show
    rh-cea01233-3607d7fc` answered `404 twin.not_found`, and `docker ps` listed no container whose name or image holds
    `srlinux`.
  - The thread: one `CoreChangeThread`, labelled `Fylgja rehearsal`, made by `Fylgja-Orchestrator`, of two
    `CoreThreadComment`s by that account, the summary at `15:45:56.098` and then the detail at `15:45:57.100`. The
    summary, 812 bytes, is phase 8's of 720 bytes byte for byte, by `diff` of the two saved texts, but for its line of
    when the stages were read, which plan 3 restated, and that line's run values:

    ```text
    proposed change "Rehearse third-link", branch third-link into main, scope `tag:fylgja`. The rehearsal read its stages at 2026-11-13T15:35:54Z; one taken earlier is as it was then, at the time its line in the detail gives; later edits are not rehearsed. Took 10m 1s.
    ```

    where phase 8's read `Stages were read at 2026-11-12T01:03:45Z; later edits are not rehearsed. Took 4m 37s.`. The
    detail, 1,404 bytes as phase 8's, differs from it in the twin's, the run's and the proposed change's ids, each
    stage's read time, and the core's run ids and two of their times, `1m 20s` and `10s` where phase 8's read `1m 13s`
    and `11s`; every blueprint's and bundle's first 12 digits, the counts and the seven approximations are phase 8's.
  - From the creation to `fylgja-twin`'s conclusion, 777.8 s by Infrahub's clock (a derivation; phase 8: 352.0 s).
- **The host's containers by `docker stats`.** At 15:35:50, a moment after the 120 s, the host's load average read
  6.14 on 10 CPUs; of Infrahub's containers `message-queue` read 176% of a CPU, `task-manager` 99%, `task-manager-db`
  70% and the database 12%, and NetBox's five containers, up and idle beside them, 0% to 8%. At 15:48:14, after the
  run, while the seed without the flag ran (15:47:31 to 15:51:08), `task-manager` read 101%, `task-manager-db` 107%
  and `message-queue` 0.24%. `task-manager-db`'s database then held 801 MB, and its flow runs by state 9806
  `COMPLETED`, 263 `CANCELLED`, 192 `SCHEDULED`, 23 `FAILED`, 19 `PENDING`, 10 `CRASHED` and 5 `RUNNING`.
  `task-manager`'s log since the creation held no line naming `WARNING` or `ERROR`. *(2026-11-13)*
- **Which steps were slower than phase 8's.** The steps that read Infrahub were, the validators, the registration,
  the seeds, the block and the plans, and the twin's were not: its create to `ready`, its stages' `took_s` and its
  destroy, 4.2 s from asked to `gone` against phase 8's 4.1 s (a derivation). The checks' validators were made at
  `15:35:19.823` and `15:35:20.117`, before `task-worker-1` began either check at `15:35:44.121` and before the
  rehearsal's flow run was created at `15:35:48.574`. *(2026-11-13)*
- **Not read:** whether the containers' load made the run slow, or what else did; whether phase 9's code adds to it.
  The task manager with none of the example's work in Infrahub; the task workers' Prefect; phase 8's block's time on
  the local driver, beside the cluster dry run's two above; ~~the run with NetBox stopped~~ (read on 2026-11-14
  below), and what a tag set on a
  NetBox branch while this runner served would have done, since NetBox's trigger stood installed and its runner was
  stopped; the override file the task workers were created with, which their label names and which no longer exists;
  the proposed change and its thread in a browser; ~~a check concluding `failure` from a rehearsal~~ (read on
  2026-11-14 below, from a rehearsal its runner's stop cancelled; from one that ended `failed` or `not_rehearsed`,
  not read).

**The runbook by hand from a stopped instance on kept volumes, a rehearsal cut short by its runner's stop, and the
proposed change opened again** *(Infrahub 1.11.11, Prefect 3.9.2, containerlab 0.81.0, Docker 29.8.1, the core at
`b2abb81`, 2026-11-14)*. Read on 2026-11-14 on the development host and instance, for phase 10's plan 2: "Running the
example orchestrator"'s commands of `CONTRIBUTING.md`, run in the plan's worktree at `b2abb81` with the main
checkout's `local/`, the development NetBox stopped a moment before and stopped throughout, on the volumes kept since
phase 8; `REF` its default, the worktree's branch `phase-10/2-demonstrations`; the development Prefect left up from
the run under "NetBox 4.7.5 with netbox-branching 1.2.3" that day, and the core as there, on `127.0.0.1:7651` over
the same store, holding no twin; the runner by the words `make orchestrator-serve` runs, in a session of its own and
ended by `SIGTERM` to its one pid; the seed with `PROPOSED_CHANGE=1` once the runner served, and nothing done to a
proposed change after its creation. Watching was read-only, by scripts of the reading's own over `urllib`, a pass
about every 1.5 s: Prefect's listing of each deployment's runs, `fylgja-core twin list --json`, `docker ps`, `docker
ps -a --filter label=containerlab`, and with the admin's token the branch's proposed changes and each one's
validators; the checks, the thread and the task workers' logs (`docker logs`) were read after. Times are the host's
clock, read by Python before and after each command, Infrahub's, Prefect's state timestamps and the runner's, the
core's and the task workers' logs; each timing is one run, and an offset between two clocks is a derivation. Every
output was saved, and none held a credential of `local/.env`. Afterwards the runner and the core were ended by their
pids, Prefect by `make prefect-down` and Infrahub by `make infrahub-down`, its volumes kept; the registration `fylgja`
read `phase-10/2-demonstrations`, and the second proposed change below stood open with its thread. *(2026-11-14)*

- **`make infrahub-up` failed once on the kept volumes, and passed when run again.** The first exited non-zero in 47.1
  s: each of the target's two asks of Compose ended `dependency failed to start: container
  fylgja-core-infrahub-database-1 is unhealthy`, then `the second start of fylgja-core-infrahub exited 1`. The
  database's container had started 1.2 s into the target. The database read `healthy` 62.0 s after that container's
  start, by the stamp of that read's block; the target, run again 0.3 s after that stamp, started the server and the two
  task workers, recreating none, said `Infrahub 1.11.11 answered at … 76 s after Compose's start returned`, and exited 0
  in 79.4 s. It is what the controller read on 2026-11-13, above, where the third run passed. *(2026-11-14)*
- **The other steps.** `make orchestrator-env`, 29.1 s: `holds every name already; nothing written`, and the
  example's token `is accepted by Infrahub: nothing more to do`. `make infrahub-up` again, 1.9 s, `0 s after
  Compose's start returned`, no container recreated. `make infrahub-register`, 233.3 s: `moved fylgja from
  phase-9-integration to phase-10/2-demonstrations, and asked its last commit's import`, `fylgja reads
  phase-10/2-demonstrations at b2abb81, in-sync and online, 224 s on`, and `each of the 2 task workers holds the tree
  of fylgja at b2abb81, 6 s on`, of the 300 s it gives the import. `make prefect-up`, 0.2 s, `is up already`. `make
  infrahub-seed PROPOSED_CHANGE=1`, 252.9 s, the branch deleted in 29 s and made in 30 s, last `made the proposed
  change <its id>, Rehearse third-link, of third-link into main` and `seed.json` written; it returned 4.4 s after the
  proposed change's `created_at` (a derivation). `make infrahub-down`, 20.9 s. *(2026-11-14)*
- **From the proposed change to its flow runs.** From the first proposed change's `created_at`, `03:43:26.9996`, by
  Infrahub's times (derivations): `Data Integrity` made 35.5 s on, `Schema Integrity` 77.4 s, `Artifact Validator:
  device-config` 81.5 s, `completed` `success` 117.0 s on; `Check: fylgja-step` made 103.3 s and started 104.4 s on,
  and `Check: fylgja-twin` made 108.4 s and started 108.6 s on, `fylgja-step` on `task-worker-1` and `fylgja-twin` on
  `task-worker-2`, neither log holding a `NodeNotFoundError`. Prefect's run of `twin-rehearse/main`, `parameters`
  `{"branch": "third-link"}`, had a `created` 120.8 s after the proposed change's, which is 116.4 s after the seed
  returned, and one of `stage-plan/main` 125.9 s after; the watch listed each at its next read, the only run of its
  deployment that its listing before the seed did not hold, and each was the first row of its listing when that was
  asked for by hand after the cut. Both read `Running` 12.5 and 7.2 s after their `created`. The rehearsal's flow
  built its first stage's plan 209.5 s after its `Beginning flow run` line and its second 95.8 s later;
  `stage-plan/main` read `Completed` 411.3 s after its `created`, its document `planned`; and the twin's create was
  logged 405.9 s after the rehearsal's `Beginning flow run` line, 430.9 s after `fylgja-twin`'s validator was made.
  *(2026-11-14)*
- **The runner given SIGTERM as the twin was being created: the check concludes `failure` in seconds, and nothing is
  left waiting.** The signal was sent 0.87 s after the core logged its `containerlab deploy` for the twin, listed
  `Ready False (twin.creating)`. The core's audit log held a `delete` of the twin by the principal `orchestrator`
  0.04 s after the signal, and `torn down, and its record deleted` 0.63 s after it, by the steps given under "NetBox
  4.7.5 with netbox-branching 1.2.3"; the `twin list` answered 1.00 s after the signal listed none, and `docker ps -a
  --filter label=containerlab` listed no container of that lab at any read. The run read `CANCELLED`, `Runner is
  shutting down.`, 3.10 s after the signal, and filed no document; the runner exited with status 0, 3.93 s after it.
  `task-worker-2` logged the check's message 4.47 s after the signal, as a warning, and the `fylgja-twin` check read
  `failure`, severity `critical`, created in that same hundredth of a second: `the rehearsal was stopped (flow run
  <its id>: CANCELLED), and its twin's deletion was asked; re-run the checks to rehearse again`. Its validator read
  `in_progress` with the conclusion `failure` at one pass and `completed` `failure` at the next, its `completed_at`
  8.33 s after the signal, 440.2 s after its start, of the check's `timeout` of 4260 s. `fylgja-step`, whose flow run
  had completed 3.3 s before the signal, concluded `success` 4.45 s after it. Read again 183 s after the signal:
  the run `CANCELLED` as it was, the five validators `completed`, four `success` and `fylgja-twin` `failure`, the
  proposed change `open`, no thread on it, no twin, and no run of either deployment in a state not ended.
  *(2026-11-14)*
- **The seed run again over the proposed change left open.** The core ended and started again and the runner
  started again, `make infrahub-seed PROPOSED_CHANGE=1` began 205.6 s after the old check had concluded. It printed
  `removed 2 marks of third-link, an earlier seed's`, `removed the open proposed change <the first's id> of
  third-link, an earlier seed's`, `deleted third-link, an earlier seed's, in 10 s`, `made third-link from main in
  34 s`, the two stages loaded, read and marked, and `made the proposed change <a new id>, Rehearse third-link, of
  third-link into main`, and exited 0 in 193.6 s, 0.3 s after the new proposed change's `created_at` (a derivation).
  The first proposed change was then no longer among the branch's, which read two `closed`, of earlier phases, and
  the new one `open`. *(2026-11-14)*
- **One new run of each deployment, and the rehearsal passed.** From the second proposed change's `created_at`
  (derivations): `Artifact Validator: device-config` made 60.5 s on and `completed` 89.9 s on; `Check: fylgja-step`
  made 86.1 s and `Check: fylgja-twin` 92.4 s on, both on `task-worker-1`; a run of `stage-plan/main` `created`
  109.4 s on and one of `twin-rehearse/main` 114.0 s on, 113.8 s after the seed returned, each listed at the
  watch's next read. From the seed's start to the rehearsal's end each listing gained that one row, 7 where there
  were 6 and 16 where there were 15, the cancelled run's row as it was. The rehearsal's run read `Running` 14.1 s
  after its `created` and `Completed` 563.1 s after it, 676.9 s after the seed returned; its flow's four plans were
  built 218.3, 327.2, 437.7 and 441.8 s after its `Beginning flow run` line, the twin's create logged at 442.5 s,
  `ready` 60.2 s later, its destroy `asked` and `gone` 6.2 s apart, `report: posted` at 548.9 s. Its document read
  `status` `passed`, `took_s` 545.7, no finding, its stages `created` (72.2 s), `passed` (14.5 s), `passed`
  (10.4 s) and `skipped`. `fylgja-step` concluded `success` 563.7 s after the creation and `fylgja-twin` `success`
  685.8 s after it, its message `Rehearsal passed: 4 stages`, `Every stage was built on the twin and verified.` and
  `The report is in this proposed change's thread.`; the proposed change held one thread, labelled `Fylgja
  rehearsal`, of two comments, 811 and 1,404 bytes. Afterwards the core listed no twin. *(2026-11-14)*
- **Not read:** the first start on new volumes, which no purge was made for (above: answering 155 and 158 s after
  Compose's start); how long after its start the database first reads `healthy`: it read so at the one read above,
  62.0 s after its start, and on 2026-11-13, by the controller's reading of its log, which was not saved, it said
  `Started.` 51.6 s after its start, which is no reading of its health; a runner cut while the check's flow run is
  `SCHEDULED` or `PENDING`, while `stage-plan/main` still runs, or later in the rehearsal; a runner cut so with no
  runner started again before the check's deadline; a check whose runner is ended by SIGKILL; a seed run again while the
  old check still waits, which this run did not meet, the check having concluded 8.3 s after the signal; why the stages'
  reads took as long as they did.

**`make infrahub-demo` end to end on the local driver, again over the proposed change it left open, its refusals, and
`make demo-down`** *(Infrahub 1.11.11, Prefect 3.9.2, containerlab 0.81.0, Docker 29.8.1, `scripts/demo.py` at
`e4212a9`, 2026-11-14)*. Read on 2026-11-14 on the development host, for phase 10's plan 2: the three targets run in the
plan's worktree at `e4212a9` with the main checkout's `local/`, `LOCAL` the targets' default, `REF` its default, the
worktree's branch `phase-10/2-demonstrations`, no make variable and no `FYLGJA_` name set in the shell, and `local/.env`
loaded by the script alone; the development NetBox first brought up by `make netbox-up` with `local/.env` loaded, so
that the first run met it running. Each target was timed as under "NetBox 4.7.5 with netbox-branching 1.2.3" for `make
netbox-demo` the same day, so every step's time below is a derivation, from its `step <n>` line to the next line the
script printed. Prefect's runs and documents and the proposed change's validators, checks and thread were read by hand
after each run, with the credentials read from the environment and sent in a header the reading built. Every output was
saved. A count of each credential of `local/.env` in every log of the reading, taken after the runs, found none in any;
ten files of `local/demo/` were scanned once, 11 s into the second run, `core.pid`, `prefect.pid`, `source`,
`unsettled`, `lock`, `rehearsal.json`, `core.log`, `core.log.1`, `runner.log` and `runner.log.1`, not `tokens`,
`runner.pid` or `store/`, and held none; what the second run and `make demo-down` wrote there after that was not
scanned. No purge was made, so the time from new volumes was not read. *(2026-11-14)*

- **From Infrahub stopped on kept volumes, NetBox up: exit 0 in 1536.4 s, `the rehearsal passed`.** The script said
  `netbox is up: stopping it, its volumes kept, since it starts the same deployments` and ran `make netbox-down` with
  `PURGE=`, which said NetBox `stopped; its containers, network and volumes are kept`, 9.8 s by the stamps (a
  derivation); then `the host's checks passed`, and no line of `local/.env`, of an image pulled or of a make variable
  not passed on. Its steps: `make infrahub-up` 94.3 s at its first ask, the database healthy at the target's first start
  this time, `Infrahub 1.11.11 answered at http://127.0.0.1:8000 62 s after Compose's start returned`; `make
  orchestrator-env` 27.8 s, `nothing written` and the example's token `accepted by Infrahub`; the core answering 1.06 s
  after its step began; `make infrahub-up` again 2.0 s, every container `Running` and none recreated, the two task
  workers holding the container ids and creation times they held before the run (made 2026-11-11); `make
  infrahub-register REF=phase-10/2-demonstrations` 373.9 s over two asks: the first said `fylgja reads b2abb81; asked
  the import of phase-10/2-demonstrations's last commit` and, 300.2 s later by the stamps (a derivation), `the
  repository fylgja in sync at phase-10/2-demonstrations's e4212a9 not within 300 s: commit b2abb81, not e4212a9`, the
  recipe exiting 1 and make 2, and the script said `asking it again, 2 of 2`; the second asked the import again and said
  `in-sync and online, 56 s on` and `each of the 2 task workers holds the tree of fylgja at e4212a9, 5 s on`, and the
  script's next line, `step 6 of 8: make prefect-up`, came 62.3 s after its line of the second ask by the stamps (a
  derivation); `make prefect-up` 8.6 s; the runner serving both deployments 5.65 s after its step began; `make
  infrahub-seed PROPOSED_CHANGE=1` 255.2 s to its last line, which removed the earlier seed's open proposed change,
  deleted `third-link` in 37 s, made it from `main` in 28 s and made the proposed change `Rehearse third-link` 1.8 s
  before that line by the two clocks (a derivation). The run of `twin-rehearse/main` was listed `SCHEDULED` 141.0 s
  after the seed's last line, `RUNNING` 5.0 s later and `COMPLETED` 614.9 s after it was listed, and the verdict said
  0.26 s after that (each a derivation from the stamps); Prefect's row for it was `created` 140.0 s after the seed's
  last line (a derivation). A run of `stage-plan/main` was `created` 0.45 s after it; the script printed no line of it,
  and followed the one run of `twin-rehearse/main`. The document read `passed`, 4 stages, `took_s` 604.7. While the
  rehearsal ran, `docker ps -a` listed `clab-rh-380d0790-c0e81e3a-n1`, `-n2`, `-n3`, `-n1-loop-a` and `-n1-loop-b`, each
  `Up 4 seconds`, and listeners stood on the core's port, on 4200 and on 8000; after it, no container labelled
  `containerlab`. The proposed change's five validators read `completed` `success`, `fylgja-twin`'s check `Rehearsal
  passed: 4 stages`, and it held one thread, labelled `Fylgja rehearsal`, of two comments, 812 and 1,404 bytes, the
  first beginning `## Rehearsal passed: 4 stages`. *(2026-11-14)*
- **What it left under `local/demo/`**, as under "NetBox 4.7.5 with netbox-branching 1.2.3" the same day: the directory
  `0700`; `tokens` `0600`, two lines, the principals `demo` and `orchestrator`; `rehearsal.json` and `lock` `0600`;
  `core.pid`, `runner.pid`, `prefect.pid`, `source`, `unsettled`, `core.log`, `core.log.1`, `runner.log` and
  `runner.log.1` each `0664`; and `store/` `0775`. `local/.env` held 55 lines, the same 37 names, before the runs and
  after them. *(2026-11-14)*
- **`make netbox-demo` with that demonstration up** exited 2 in 0.6 s, its one line `the infrahub demonstration's runner
  is up, pid <its pid>: one Prefect serves one source's runner; run make demo-down first`; what stood, read before and
  after it, was the same. *(2026-11-14)*
- **Again at once, over the proposed change left open: exit 0 in 942.8 s, `the rehearsal passed`.** `settle` said `the
  runner, pid <pid>, ended` 2.26 s and `the core, pid <pid>, ended` 3.64 s into the run, printing no line of a twin; the
  stop of the other source said nothing, the first run having stopped NetBox. `make infrahub-up` 2.3 s; `make
  orchestrator-env` 1.9 s; the core 2.1 s; `make infrahub-up` 2.1 s; `make infrahub-register` 2.1 s at its first ask,
  `fylgja reads phase-10/2-demonstrations at e4212a9 already`; `make prefect-up` 0.4 s, the server up already; the
  runner 5.47 s; `make infrahub-seed PROPOSED_CHANGE=1` 214.8 s, saying `removed the open proposed change <the first
  run's id> of third-link, an earlier seed's`. The run was listed `PENDING` 106.2 s after the seed's last line
  (`created` 101.0 s after it, a derivation), `RUNNING` 5.1 s later and `COMPLETED` 600.5 s after it was listed (each a
  derivation); the document `passed`, `took_s` 596.4. Prefect then listed one run of `twin-rehearse/main` and one of
  `stage-plan/main` more than after the first run, 20 where there had been 19 and 9 where there had been 8, the new
  `stage-plan/main` run `created` 2.0 s before the rehearsal's; the script followed the one new rehearsal and printed no
  line of more than one new run and none of a run not followed. Read again 3.8 min after the run passed, the listings
  were the same, 20 and 9: the first run's proposed change, removed by the seed, started no late run. The branch's
  proposed changes read the new one `open` and two `closed`, of earlier phases; it held one thread, `Fylgja rehearsal`,
  of two comments, 812 and 1,404 bytes. *(2026-11-14)*
- **The maintainer's reading.** The maintainer, signed in to Infrahub where the readout said, read the standing run's
  proposed change at about 14:36Z: "The rehearsal's passing report is lsted under the change's overview tab. It's in two
  messages and the table and lists render correctly." *(the maintainer, 2026-11-14)*
- **A branch not checked out.** In a clone of the worktree outside every checkout, its head detached at `e4212a9`: `make
  -n infrahub-demo` printed the script's words with `--ref=''`, and `python3 -I scripts/demo.py up infrahub --local <an
  empty directory> --main <the clone> --ref ''` exited 2 in 1.3 s with three lines, the venv's four commands missing,
  `<local>/.env` not there, and `no branch is checked out and REF names none: Infrahub registers this repository at a
  branch; check one out, or give REF=<branch>`; it wrote `demo/lock` under the empty directory and nothing else.
  *(2026-11-14)*
- **`make demo-down`** exited 0 in 24.7 s: the runner ended 1.29 s and the core 2.59 s into it, printing no line of a
  twin; `make prefect-down`, the Prefect server the first run had started ended; `make infrahub-down` with `PURGE=`,
  Infrahub `stopped; its containers, network and volumes are kept`, the database the last to stop, 11.3 s after the
  others by the stamps (a derivation); and `the infrahub demonstration is ended: its records stay under <local>/demo`.
  Read after: `docker ps -a --filter label=containerlab` listed nothing; Infrahub's eight containers exited, the task
  manager with 143 and the rest with 0; `docker volume ls` the same 22 names as before the first run; `ss -Hltn` nothing
  on 4200, 7650, 7651, 8000 or 8800; the five pids the two runs recorded checked in `/proc`, the check printing a line
  only for one held and printing none; `local/demo/` holding no pid file and no `unsettled`. `make demo-down` again
  exited 0 in 1.3 s, running `make infrahub-down` once more and saying `the infrahub demonstration is ended` again;
  `source` was read standing in `local/demo/` after the first. *(2026-11-14)*
- **The script's waits against what ran** (each ratio the bound over the slower of the two runs; derivations):
  `CORE_WAIT_S` 60 s over the core's 2.1 s, 28.6 times; `SERVE_WAIT_S` 60 s over the runner's 5.65 s, 10.6 times;
  `APPEAR_WAIT_S` 300 s over 141.0 s from the seed's last line to the run listed, 2.13 times, where 116.4 and 113.8 s
  were read from the seed's return to the run's `created` above; `RUN_WAIT_S` 4200 s over 614.9 s from listed to ended,
  6.8 times; `DOCUMENT_WAIT_S` 60 s over 0.26 s from `COMPLETED` read to the verdict, 231 times, which is under one
  `POLL_S` of 5 s, so the document is inferred read at the first ask both times ("Prefect 3.9.2"); `POLL_S`, 5 s, the
  listings' own interval, `SCHEDULED` to `RUNNING` 5.0 s and `PENDING` to `RUNNING` 5.1 s apart. The registration's own
  bound of 300 s ran out at its first ask in the first run; its second ask, the last the script gives, said `in-sync and
  online, 56 s on`, its own count, and took 62.3 s by the stamps (a derivation). *(2026-11-14)*
- **Not read:** ~~the time from new volumes, since no purge was given~~ (read on 2026-11-17 below, "From new volumes, in a
  fresh clone at the candidates": 17m11.9s of wall time at v1.0.0rc2; the first starts recorded above: answering 155 and
  158 s after Compose's start); a first `make infrahub-up` that needed a second ask, the database being healthy at the
  first this time; a task worker recreated by the second `make infrahub-up`, none being; why the registration's first
  import did not reach `e4212a9` within 300 s; `STOP_WAIT_S` from a signal to the process gone, the signals' times not
  being logged; `DOCKER_TIMEOUT_S` (60 s) and `REQUEST_TIMEOUT_S` (30 s), the reads they bound not being stamped apart;
  `DESTROY_TIMEOUT_S`, `settle` and `make demo-down` printing no line of a twin; `PULL_TIMEOUT_S`, both images being
  held; a `make infrahub-demo` that fails at a step or ends with a verdict other than `passed`; the earlier proposed
  change's check left open while a second run seeds, the seed having removed it. *(2026-11-14)*

**The database's health check on kept volumes, before and after its start period was given 180 s** *(Infrahub
1.11.11, its database `neo4j:2026.05.0-community`, Docker 29.8.1, Docker Compose v5.6.0, the tree at `9466bf1` and then
with the override's mend, 2026-11-16)*. Read on 2026-11-16 on the development host, for phase 10's plan 5's Task 7: six
`make infrahub-up` from the plan's worktree with the main checkout's `local/`, each from stopped on the volumes kept
since phase 8, each followed by `make infrahub-down` with no `PURGE`; no containerlab container, no `clab-` network and
NetBox stopped throughout, Infrahub stopped before the first, its last stop 47 hours before. For the third start on, a
poller of the reading's own read the database's `docker inspect` every 0.5 s from its container's next start, and
printed each probe of `.State.Health.Log` once, with its exit code. Docker's own `health_status` events were read after
each start too, but by the time the second start's were read its event buffer had rolled past them, and it emits none
where the status a stopped container kept is the one it reaches. Each time below is from the container's `StartedAt`
to Neo4j's first `Started.` line, by `docker logs --timestamps`, and to the end of the first passing probe, by Docker's
timestamps, each a derivation; each target's time is by the host's clock, read by Python. Every output was saved.
*(2026-11-16)*

- **The published check:** `wget -O /dev/null http://localhost:7474`, every 2 s, timeout 10 s, 20 retries, start period
  3 s, as `docker inspect --format '{{json .Config.Healthcheck}}'` read it. *(2026-11-16)*
- **Three starts with it.** The first, after 47 hours stopped, failed: Compose said `dependency failed to start:
  container fylgja-core-infrahub-database-1 is unhealthy` at the target's first and second asks, and the target exited
  1, make 2, in 49.3 s; Docker said `health_status: unhealthy` 43.9 s after the start, `FailingStreak` 21, and
  `health_status: healthy` 54.3 s after it, once the target had ended; Neo4j said `Started.` 53.8 s after it. The
  second and third exited 0 at their first ask, in 109.3 s and 90.8 s, `Infrahub 1.11.11 answered at
  http://127.0.0.1:8000 78 s` and `62 s after Compose's start returned`, the database `healthy`, `FailingStreak` 0, at
  the end; Neo4j said `Started.` 27.7 s and 26.1 s after the start, and the third's first passing probe ended 26.6 s
  after it, eleven having failed before it; the second's was not read. So one start in three failed, as the start of
  51.6 s on 2026-11-13 did. *(2026-11-16)*
- **Three starts with `start_period: 180s`** in `infrahub/dev/compose.override.yml`, which Docker then read as
  `"StartPeriod":180000000000` with the published probe, interval, timeout and retries. The first recreated the
  database's container, Compose saying `Recreate` and `Recreated`, on the same named volumes. Each exited 0 at its
  first ask, Compose said no failed dependency, and the database was `healthy`, `FailingStreak` 0, at the end: in
  102.0 s, 92.5 s and 93.1 s, answering 60 s, 62 s and 63 s after Compose's start returned; Neo4j said `Started.`
  32.7 s, 26.8 s and 27.0 s after the start, and the first passing probe ended 36.5 s, 27.1 s and 27.4 s after it,
  after 6, 4 and 4 probes failed. Within the start period the probes came about 5 s apart, not 2 s, which is Docker's
  own `start_interval` default: so a database's first passing probe may come up to about 5 s after its `Started.`.
  *(2026-11-16)*
- **The stops:** each `make infrahub-down` exited 0, in 12.2 s (the failed start's, no server having started), 21.4 s,
  45.5 s, 16.4 s, 45.6 s and 46.1 s, leaving the project's five volumes. *(2026-11-16)*
- **Not read:** ~~a start on new volumes (Task 13's)~~ (read on 2026-11-17 below, "From new volumes, in a fresh clone at
  the candidates": both passed at the first ask, the start period not reached); what made the first start after 47 hours twice as slow as the next
  ones; a start near 180 s, which none came near; the second start's first passing probe. *(2026-11-16)*

**Its API sheds load with a marked 429** *(Infrahub 1.11.11)*

Read on 2026-11-17 in the running server of the instance `make infrahub-demo` started from new volumes in a fresh clone
at v1.0.0rc1: its `/source/backend/infrahub/api/admission/middleware.py`, its CHANGELOG for 1.11.x and its `/metrics`.
*(2026-11-17)*

- **The shape of a shed.** The API's priority-aware backpressure answers a request it sheds with HTTP 429, a
  `Retry-After` header in whole seconds and the header `X-Infrahub-Admission: shed`, written before any handler runs:
  the request did nothing, so it may be sent again, a mutation among them. Through the seed its words were `Server is
  shedding load; retry later.`. The middleware marks the 429 it writes itself, so that a client can tell it from any
  other 429: Infrahub's own comment in `middleware.py`, and its CHANGELOG's "so a client can tell an admission shed
  from any other 429". *(2026-11-17)*
- **On by default,** `INFRAHUB_API_BACKPRESSURE_ENABLED`. A request without `X-Priority` is `medium`. The release
  notes say an initial data load goes through the same back-off. infrahub-sdk 1.23.2 sends `X-Priority`
  (`client.py:300`) and retries a 429 itself (`client.py:335`). *(2026-11-17)*
- **The SDK's bounds,** read by the controller in infrahub-sdk 1.23.2's `infrahub_sdk/config.py`:
  `rate_limit_retry_enabled` defaults to true; `rate_limit_max_retries` is 10; `rate_limit_backoff_base` 0.5 s;
  `rate_limit_backoff_max` 60 s, which also clamps a `Retry-After`; and `max_retry_duration` 300 s, which bounds the
  retries of a transient error where retrying on failure is on. *(2026-11-17)*
- **What sheds it.** The stress floor is the all-time fastest reference query, 3.2 ms, measured on the new, empty
  database; `medium` sheds from 20 times the floor, 20 to 80 % of its requests. The ratio read afterwards was 2.4.
  *(2026-11-17)*
- **Seen on a new instance.** During `make infrahub-register`, after the schema library loaded (42 s and 3 s), the
  group was made and the repository registered, the next `POST /graphql/main` answered `HTTP 429: Server is shedding
  load; retry later.`, and the demonstration's one retry, sent at once, the same. `/metrics` on the worker that
  answered: `infrahub_admission_rejected_total{priority="medium",reason="stress"} 3`. *(2026-11-17)*
- **Not read:** the `Retry-After` a shed carried; how long a new instance sheds; a shed of a reader's read.
  *(2026-11-17)*

**From new volumes, in a fresh clone at the candidates** *(Infrahub 1.11.11)*

Read on 2026-11-17 through `make infrahub-demo`, run by the maintainer in a clone of the public repository at each
tag, on a host emptied first (`make infrahub-down PURGE=1`, `make netbox-down PURGE=1`). *(2026-11-17)*

- **`infrahub-up` passed at its first ask from new volumes, both times.** At v1.0.0rc1 Infrahub answered 159 s after
  Compose's start returned, at v1.0.0rc2 153 s, with no line of a failed first start: the database's 180 s start
  period (above) was not reached. *(2026-11-17)*
- **v1.0.0rc1's demonstration failed at `make infrahub-register`** on the shed above, and v1.0.0rc2's passed in
  17m11.9s of wall time: the schema library's 27 kinds loaded (`infrahubctl` returned 65 s after the load was sent,
  `main` listed them 3 s after), the repository read the clone's branch at the tag's commit, in sync 86 s on, and the
  rehearsal passed, 4 stages in 160.5 s. The maintainer read its thread "Fylgja rehearsal" on the proposed change
  "Rehearse third-link": passed, `branch-point` created 15 hold, `third-link` and `n1-address` passed 19 hold each,
  `head` unchanged, nothing not modelled and nothing failing before. *(2026-11-17)*
- **No shed at v1.0.0rc2.** After the run, `/metrics` held no `infrahub_admission_rejected_total`, and neither the
  core's log, the runner's nor the server's held a 429: the clients' wait was not exercised against a live shed.
  *(2026-11-17)*
- **The published ports on loopback.** With the override's `!override` lists ("Docker Compose v5.6.0"), the
  running instance listened on `127.0.0.1` alone for 8000, 15692, 2004 and 6362. *(2026-11-17)*
- **Not read:** what makes one new instance shed and another not. *(2026-11-17)*

---

## Infrahub 1.12.5

Read on 2026-12-22 on the development Infrahub 1.12.5 on the development host, Compose project
`fylgja-core-infrahub` on new volumes, registered and seeded by `make infrahub-register` and
`make infrahub-seed`, the contract tier having run against it: each bullet of "Infrahub 1.11.11"
the reader's code leans on, read again as closely as the bullet allows. Every request was sent
with Python's urllib, http.client or httpx 0.28.1, with no SDK, but where a bullet's reading was
the reader's own (`head`, and the stale rule's findings), which ran through its command line,
`core/.venv/bin/fylgja-infrahub`, the reader at 34d286e, with the reader's token. Writes went to
branches `reading-11-<n>` and to objects of the reading's own on `main` (a tag
`reading-11-2-tag`, a tag `reading-11-12-tag`, the probe `reading-11-probe` of the
branch-agnostic kind), and every branch and object made was removed after; `third-link` was not
written, and `main`'s fixture objects only by the last reading, **A pin on `main` between an
edit and its regeneration**, after every other. The two pin readings on `main` were made again
the same day on 1.11.11, on new volumes registered and seeded alike, as their bullets say.
The three dated 2026-12-23 were made after those, on `main` too, on the volumes the contract tier
had run on; their addresses were deleted.
The image's files were read with `docker exec … cat` and `python -c`, changing nothing. The
scripts are in `local/maintenance/2026-12/infrahub-1.12.5-reading/`, one per bullet or group of
bullets, with their logs. Each timing is one run unless a range or a count is given. *(2026-12-22)*

- **Its version.** `GET /api/info`, with no token, answered `{"deployment_id": …, "version":
  "1.12.5"}`. `InfrahubInfo { version deployment_id }` answered the same two values, and its type,
  `Info`, has no other field, as on 1.11.11.
- **`/api/info` refuses a wrong token.** With no `X-INFRAHUB-KEY` and with the reader's token it
  answered HTTP 200 with the version; with `wrong-<8 hex>` HTTP 401 `{"data": null, "errors":
  [{"message": "Invalid token", "extensions": {"code": 401}}]}`, the body 1.11.11 answered.
- **GraphQL over plain HTTP.** `POST /graphql/<branch>` with `X-INFRAHUB-KEY` answered 200; a
  branch not there HTTP 404 `{"errors": ["Branch: reading-11-nothere not found."]}`; a query with
  no token was answered (in 2.44 s, the reader's token's 0.30 s); a mutation with no token HTTP
  401, `Authentication is required to perform this operation`, `"code":
  "AUTHENTICATION_REQUIRED", "http_status": 401`; a wrong token HTTP 401 `Invalid token`. As on
  1.11.11. The reader's token here is the admin's, so a mutation sent with it was answered `ok`.
- **`at` is honoured.** On `main`, around `reading-11-2-tag`'s creation and its description's
  edit, pins read no tag before the creation, `first` between and `second` after. A malformed
  `at` was HTTP 400 `Invalid time format for not-a-time`; `2020-01-01T00:00:00+00:00` HTTP 422,
  `Requested time '2020-01-01T00:00:00.000000Z' is before branch 'main' was created at
  '2026-12-22T16:19:10.693233Z'.`, both times named. Seven, eight and nine fractional digits, none,
  and the `Z` layout were accepted. As on 1.11.11 for the values; for the stamps a pin on `main`
  answered, see **A pin on `main` answers the present stamps**.
- **How a refusal is shaped.** A wrong token: HTTP 401 `{"data": null, "errors": [{"message":
  "Invalid token", "extensions": {"code": "AUTHENTICATION_REQUIRED", "http_status": 401, "data":
  {}}}]}`, as on 1.11.11. A second `CoreStandardGroupCreate` of `fylgja-devices` with the writer's
  token, on a branch of the reading's: HTTP 200, `CoreStandardGroupCreate` null, one error
  `Violates uniqueness constraint 'name'` with `locations`, `path` `["CoreStandardGroupCreate"]`
  and `extensions` `{"code": "UNIQUENESS_VIOLATION", "http_status": 422, "data": {"node_kind":
  "CoreStandardGroup", "fields": ["name"]}}`; the group's count read 1 after it.
  `/graphql/<a branch not there>` HTTP 404, `errors` a list of one string; `GET
  /api/schema?branch=<a branch not there>` and `/api/schema/summary?branch=` HTTP 400 with one
  error object, `"extensions": {"code": 400}`. `http_status` sits where 1.11.11 had it; the
  uniqueness error's `code` and `data` are named (**Error shapes (1.12's error catalogue)**).
- **A query refused under HTTP 200 carries its status in each error.** A field `DcimDevice` lacks,
  on `/graphql/main`: HTTP 200 `{"data": null, "errors": [{"message": "Cannot query field
  'fylgja_no_such_field' on type 'DcimDevice'.", "locations": [{"line": 1, "column": 40}],
  "extensions": {"code": "UNDEFINED_ERROR", "http_status": 500, "data": {}}}]}`, and the same
  pinned at `seed.json`'s first stage. Two such fields: two errors of that shape in the order of
  the selection. The headers were `date`, `server`, `content-length`, `content-type`,
  `x-process-time` and `x-request-id`, none a status (urllib's requests, which send `Connection:
  close`, were also answered `connection`; curl's were not). As on 1.11.11.
- **A list answers `count` beside `edges`.** Six tags of the reading's, two at a time: `count 6`
  at offsets 0, 2, 4 and 6, the last with no edge; a three-name filter with `limit: 1`: `count 3`
  and one edge. As on 1.11.11.
- **A nested list is answered whole, with no limit.** On a branch, `fc-dense` made and given 120
  `InterfacePhysical` by six requests of 20 creates, 1.7 to 2.8 s a request, 12.7 s in all:
  the nested `interfaces`, with no `limit`, answered `count` 120 beside 120 edges of 120 distinct
  ids; the root `InterfacePhysical(device__ids:)` with no `limit` `count` 120 and 120 edges, with
  `limit: 100` 100 and then 20, each beside `count` 120, their ids the nested list's. As on 1.11.11.
  A nested `interfaces(limit: 5)` answered 5 edges beside `count` 120.
- **An `at` past the microsecond is cut to it.** On a branch, `n1`'s `description` changed from
  `FYLGJA-CONTRACT-before` to `FYLGJA-CONTRACT-after` (answered 0.15 s after its send); unpinned,
  its `description.updated_at` and its edge's `node_metadata.updated_at` read `T`,
  `16:45:51.099673`. A microsecond before `T`: the earlier description, both stamps the earlier
  write's, `16:45:48.934679`. At `T`, at `T` with a seventh digit `1`, `5` or `9`, and with the
  nine digits `…673500` and `…673999`: the new description, all alike, so every digit past the
  sixth was cut, as on 1.11.11. **Otherwise:** the stamps those pins answered were not the
  earlier write's but `main`'s, from before the branch, `16:25:09.713054` and
  `16:26:26.871824`. At the next microsecond: the new description and both stamps `T`. Every read
  HTTP 200.
- **The times' layouts.** Of the whole stamps read of a branch (69 times), its 2 events and
  `main`'s 165 events of the hour before, each of the 236 times was `+00:00` with six fractional
  digits; `Branch`'s `branched_from` and `created_at` the `Z` layout with six. Sent back unchanged
  as `at` (on the branch's endpoint from its creation, on `main`'s before it), the 184 distinct
  times after `main`'s last schema change were each answered; of the 18 before it, during the
  seed's schema loads (16:22:18 to 16:24:27), 8 were sent and each answered HTTP 200, in 11.96 to
  14.71 s. Nine, seven and no fractional digits were answered. **Otherwise, once:** in a first run,
  `16:22:44.278893+00:00` on `main` was answered HTTP 500, the body the text `Internal Server
  Error`, in 11.76 s, the server logging `ValueError: Schema 'CoreProfile' on branch main has
  incorrect hash`; sent again it was answered 200 in 14.71 s.
- **The schema over REST.** `GET /api/schema?branch=main` answered the hash under `main` beside
  `nodes`, `generics`, `namespaces`, `profiles` and `templates`; its OpenAPI document gives it
  `branch` and `namespaces` alone (`/api/schema/load` takes `branch` and `at`); an `at` sent to it
  left the body byte for byte the same; an unknown branch HTTP 400; `/api/schema/summary` answers
  `main`, `nodes` and `generics`, hashes alone. As on 1.11.11. Loads went to branches, not `main`:
  one kind in 22.4, 13.4, 13.1 and 13.2 s, an extension of `DcimDevice` in 49.2, 40.1, 41.5 and
  28.8 s, each answering `diff`, `hash`, `previous_hash`, `schema_updated` and `warnings`.
  `GET /api/schema` read as each of two kind loads returned listed the kind at once; the summary
  read as each of four loads returned answered the earlier hashes twice (a kind load, the kind not
  listed, and an extension's, `DcimDevice` at `main`'s hash) and the new ones 5 s later.
- **The schema's entries.** `GET /api/schema?branch=main` answered 894,423 bytes (856,677 on
  1.11.11), `nodes` 72 entries and `generics` 52, `kind` its `namespace` and `name` joined in
  every entry. `DcimDevice.name` held 24 keys, `name`, `kind`, `optional`, `choices` (null) and
  `default_value` among them; `DcimDevice.platform` 24, `name`, `peer`, `kind`, `cardinality` and
  `optional` among them; `DcimDevice.status`'s first choice `name`, `label`, `description` and
  `color`. `DcimInterface`'s `used_by` `InterfacePhysical`, `InterfaceVirtual`; `DcimConnector`'s
  `DcimCable`; `DcimGenericDevice`'s `DcimDevice`; `DcimEndpoint`'s `InterfacePhysical`. The three
  Dropdowns read `optional: true`: `DcimDevice.status` and `InterfacePhysical.status`, each
  `default_value` `active`, the latter's choices holding `disabled`, and `InterfacePhysical.role`,
  no default, its choices holding `management`. As on 1.11.11 but in the node count: 72 with
  `FylgjaProbe`, so 71 without it, where 1.11.11 answered 70 before the probe kind's load. Which
  node is the more was not read.
- **The table's kinds on `main`.** HTTP 200, 894,423 bytes in 0.82 s (0.54 s in another read),
  `main` `20a5c49f…`; the same six top-level keys, 72 nodes and 52 generics. Every kind, its
  `inherit_from`, and every field's kind, peer, cardinality, `optional`, `default_value`,
  `inherited` and choices read as the 1.11.11 bullet lists them, none of the six nodes answering a
  `used_by` and none of the generics an `inherit_from`. `InterfaceLayer3`, in the table since,
  read `used_by` `InterfacePhysical` and `InterfaceVirtual`, its `ip_addresses` to
  `IpamIPAddress`, `Attribute`, `many`, `optional: true`, not inherited.
- **Of the table's eight attributes**, `InterfacePhysical.status`, the one with a
  `default_value`, read `optional: true`; the four `name`s and `address` `optional: false`; `role`
  and `label` `optional: true`. As on 1.11.11.
- **The generics' own fields.** `DcimInterface`: `name` Text, `optional: false`, no
  `default_value`, `unique: false`, not inherited; `device` to `DcimGenericDevice`, `Parent`, `one`,
  `optional: false`, not inherited. `DcimGenericDevice`: `name` Text, `optional: false`, no
  `default_value`, `unique: true`, not inherited. As on 1.11.11.
- **A kind's hash is not its file's.** One kind's file loaded on two branches gave two hashes,
  twice (`5f0f81cd…` and `1dfc3508…`; `6562ffad…` and `2070d588…`), each kind a different `id`;
  one extension of `DcimDevice` on two branches gave `993a7398…` and `0c0f434b…`, neither
  `main`'s `70aab8ed…`. The image's `HashableModel.get_hash` (`infrahub/core/models.py`) hashes
  every model field but those `_exclude_from_hash` names, and `basenode_schema.py` excludes
  `attributes` and `relationships` there; read in the files, not by a run. As on 1.11.11.
- **Nothing answers where a schema came from.** The 27 kinds of the library's files in `GET
  /api/schema` hold no `commit`, `COMMIT`, `opsmill`, `github`, `schema-library`, `http` or `.yml`;
  the six `/` in them are descriptions' text (`50/125 µm`, `extensions/vlan`). As on 1.11.11.
- **A pinned query is checked against the branch's present schema.** On a branch, T0 before an
  extension added `reading_11_note` to `DcimDevice`, T1 after it and a value written, T2 after its
  removal (`state: absent`). Before the extension the query selecting it was refused unpinned and
  at T0 (`Cannot query field 'reading_11_note' on type 'DcimDevice'.`, HTTP 200, `http_status`
  500); after it, answered at T0, `null`, in 15.7 s, and at T1 the value; after the removal,
  refused unpinned (in 8.6 s) and at T0, T1 and T2 (17.4, 14.8 and 0.0 s), while a query not
  selecting it answered at T1 in 14.9 s. A kind loaded after T1 counted 0 at T0 and at T1, no
  error, in 22.6 s and 15.4 s. `/api/schema` sent `at` T0 listed that kind and the attribute, its
  hash the unpinned one. As on 1.11.11. The image's `graphql/app.py` now loads the branch's schema
  as of a pin from the database where the branch's schema changed after it, for the query's
  analysis; the field check is still the present schema's, and such pins take 12 to 23 s.
- **An artifact through its device.** On `main`, each device's one `CoreArtifact`, its `name`,
  `status`, `checksum`, `storage_id` and `content_type` each with an `updated_at`, `definition`
  `device-config` for both names; `status`, `checksum` and `storage_id` one stamp
  (`16:26:23.348913` on `n1`), `name` and `content_type` the artifact's creation; the edge's
  `node_metadata` `created_by` the admin, `updated_by` `agent`; `definition { node { transformation
  { node { query { node { id } } } } } }` the query's id. As on 1.11.11.
- **A generation is answered before anything is rendered.** On a branch, `reading-11-n9` made
  with the tag, the platform and the location and joined to `fylgja-devices`: `POST
  /api/artifact/generate/<the definition's id>?branch=` with `{"nodes": []}` answered HTTP 200, the
  body `null`, in 0.17 s. The read at 0.35 s held no artifact of `reading-11-n9`; at 8.76 s one,
  `Pending`, no checksum, no `storage_id`, stamped 6.9 s after the send; at 11.01 s `Ready`, with
  a checksum and a `storage_id` stamped 10.50 s after the send (derivations). Its edge's
  `node_metadata.updated_at` moved again 1.70 s after, by `agent`. As on 1.11.11, in under half
  the time.
- **A generation rewrites in place, `Ready` throughout.** `n1`'s description edited on a branch,
  then a generation asked (answered 0.20 s, `null`): in reads 0.25 s apart, `n1`'s `checksum`,
  `storage_id` and the edge's `node_metadata.updated_at` moved to one instant 14.36 s after the
  send, its `status.updated_at` did not move and `status` read `Ready` at every read; `n2`'s and
  `n3`'s did not move. `n1`'s new bytes differed in one line, `# platform Nokia SR Linux;
  FYLGJA-MARKER-read` for `…; FYLGJA-MARKER-fixture`. The edge's `updated_by` then read the admin,
  who asked. One rewrite was read, not three.
- **The stored bytes, with a token and without.** `GET /api/storage/object/<storage_id>` answered
  200 and the same bytes to the reader's token and to none, with no `Content-Type` header, and
  200 with a `branch` parameter too; the MD5 of each was its checksum, three of three, and `n1`'s
  again after its rewrite. As on 1.11.11.
- **The stored bytes are the checksum's, and the template renders the fixture.** On `main`, `n2`'s
  1,327 bytes were `testdata/blueprint/three-node.json`'s `n2` configuration byte for byte; `n1`'s
  and `n3`'s 1,265 bytes the fixture's less its one `description` line of `ethernet-1/2`, `main`
  lacking that cable. As on 1.11.11.
- **An artifact at a past time.** Pinned before the rewrite, `n1`'s earlier checksum, storage id
  and stamps; after it, the new. Pinned at exactly the new `checksum.updated_at`: the new
  `checksum` and `storage_id` values with the earlier stamps on both and on the edge; a
  microsecond before, the earlier values; a microsecond after, the new values and stamps, `Ready`.
  The earlier storage id's object was still served, its MD5 the earlier checksum. As on 1.11.11.
- **Nothing was generated unasked.** After `n1`'s description edit, with no generation asked, no
  artifact's checksum, storage id, status or stamp moved at reads 10 s apart to 132.6 s after the
  write's answer. As on 1.11.11.
- **What a stale rule can be built on**, from the bullets of this section:
  - *A stamp shows*, on the device's edge: its own attribute edit, a port made or deleted, a tag
    added, a relationship `main` made removed; on a port's edge: its attribute edit, an address made
    on it or deleted from it, a cable made or deleted at it, a cable re-ended away from it; on the
    remaining port's `connector`: that re-ending; on the `platform` edge: the platform's edit and a
    device made on it; on `checksum.updated_at`: a rewrite. As on 1.11.11. New here: on each
    device's `tags` edge, the tag's own stamp moved with the tag removed from or added to another
    device, and with a device made with it (the reader reads no `tags` edge).
  - *Only an event shows*: a relationship removed on the branch that added it, the stamp going
    back, and a cable's ends taken off it; a write outside the read. Removals from the query groups
    at a generation were not read here.
  - *Neither a stamp of the device's or ports' nor an event naming them shows* an address's
    `address` edited: its own `node_metadata` and attribute stamp move, `updated_by`
    `__system__`, and its event names the address alone. An address made shows by its port's stamp
    alone, with no event. As on 1.11.11.
  - *Infrahub's own writes*: `agent` makes the query groups and their joins, and restamps the
    nodes it joins; the artifacts' writes name the admin, who asked. As on 1.11.11.
  - *The latest write* is no field of what was read, and was the later of the newest stamp and the
    newest event, as on 1.11.11 (**No latest write in what was read of a branch**, **The newest
    stamp, the newest event, and the pin after both**).
  - *The pin*: a microsecond after a write's stamp, the write; a microsecond after the later of
    stamp and event, what the unpinned read answered, as on 1.11.11. At exactly a stamp, the
    write's values with earlier stamps, on 1.12.5 `main`'s where the branch's earlier write was on
    an object `main` made (**Pinned at a write's stamp**). On `main` itself a pin answers the
    present stamps (**A pin on `main` answers the present stamps**).
- **The branch's events.** `InfrahubEvent(branches: [<branch>], since: <branched_from>, order:
  DESC, limit:, offset:)` answered `count` and `edges`; `limit: 50` was answered, 51 and 100 refused
  `The parameter 'limit' can't be above 50` (HTTP 200, `http_status` 422), and no `limit` answered
  10 (on `main`, 165 events, and on `third-link`, 78). `/graphql/main` and `/graphql/<branch>`
  answered the same 29 events. The common fields are 1.11.11's; a `NodeMutatedEvent` answers
  `attributes` and `relationships` as listed there and now `payload` beside; an `ArtifactEvent` and
  a `GroupEvent` their 1.11.11 fields. A `limit: null` sent as a variable was refused, `'>' not
  supported between instances of 'NoneType' and 'int'`, `http_status` 500, a reading 1.11.11 did not
  make.
- **An uncabled port's `connector { node_metadata }` reads null.** On `n1`'s five ports: the cabled
  port's, and `node_metadata: null`, `node: null` for the four others, HTTP 200, no error. As on
  1.11.11.
- **An address on a virtual interface, read under `InterfaceLayer3`.** `InterfaceVirtualCreate` of
  `lo0` on `n1` and `IpamIPAddressCreate` of `192.0.2.20/32` on it each answered `ok`. The reader's
  stamps document was answered HTTP 200 with no error: `n1`'s `interfaces` `count` 6 and six edges,
  the two ports `main` gave an address one each, the others none, `lo0` `count` 1, that address's
  `node_metadata` `updated_at` and `created_at` one instant, `updated_by` `__system__`; `n2` and `n3`
  five interfaces each. As on 1.11.11.
- **A port renamed, nothing regenerated.** On a branch, `n1:ethernet-1/1`, the far end of `n2`'s
  cable, renamed `ethernet-1/9`, then 10 s, then the reader's `read` at `head` (5.8 s): exit 1,
  `artifact.stale` for `n1` and for `n2`, each naming the port's `infrahub.node.updated`, and no
  other error; no checksum moved. The rename moved the port's own stamp and its `name.updated_at`
  as read through `n2`'s cable's ends. The contract module was not run. As on 1.11.11.
- **A device made on the scope's platform.** On a branch, `DcimDeviceCreate` of `reading-11-n9`
  with the tag `fylgja`, the platform and the location answered in 0.21 s and logged three events
  under the admin's `account_id`: `node.created` on it naming the attributes `human_friendly_id`,
  `display_label`, `status`, `role`, `description`, `name`, `position`, `rack_face` and
  `serial_number` and the relationships `platform`, `tags` and `location`, its `related_nodes` the
  platform, the tag and the location; and `node.updated` on the platform and on the location, each
  naming `devices` and the device in its `related_nodes`. As on 1.11.11. The reader as it stands,
  its rule changed since that bullet (P3-44), filed `artifact.missing` for `reading-11-n9` alone at
  `head`, 10 s after.
- **The platform's node stamp moves with a device made on it.** The platform's
  `node_metadata.updated_at` moved from `16:26:26.871824` by `agent` to `17:16:54.192274` by the
  admin, the write's, on each device's `platform` edge and from the root; its `name.updated_at`,
  `16:24:59.703476`, its `created_at`, did not; the devices' own stamps and the manufacturer edges
  did not. As on 1.11.11. The tag `fylgja`'s stamp on each device's `tags` edge moved to the same
  instant, with no event on the tag.
- **The same cable's ends removed instead.** On a branch, a cable `n1:ethernet-1/2`–`n3:ethernet-1/2`
  made and a generation asked: `n1`'s and `n3`'s checksums moved, `Ready`, 10.7 s after the ask;
  10 s on, each port's and its connector's stamp read `agent`. `RelationshipRemove` of both
  `connected_endpoints` answered `ok` in 0.93 s; 10 s on, neither port's stamp had moved, each
  `connector` read null, and the cable read `connected_endpoints` `count` 0, its `updated_at`
  unmoved, the instant of `agent`'s restamp of `n3`'s port (1.11.11: of `n1`'s). The removal's
  events, under the admin's `account_id`: `node.updated` on the cable, `connected_endpoints`
  `REMOVED` twice, both ports in its `related_nodes`; `node.updated` on each port, its
  `primary_node.kind` `DcimEndpoint`, naming `connector`. The reader's `read` was not run on it.
- **No latest write in what was read of a branch.** `Branch(name:)` answered the eleven fields
  1.11.11 lists, each the same at the branch's creation and after each of three writes;
  `InfrahubBranch`'s edge `node_metadata` read the creation as `updated_at` before and after them.
  `InfrahubInfo` answered `version` and `deployment_id`; the headers were 1.11.11's, `date` in
  whole seconds. As on 1.11.11.
- **The newest stamp, the newest event, and the pin after both.** After each of 19 writes, the
  branch quiet 10 s: the newest event was the later by 0.017 to 2.33 s after each write that
  touched the read; by 12.26 s and 12.68 s where it did not (a tag made, a query group's
  description); by 36.8 s where the stamp went back (the tag removed). The stamp was the later
  after the address create, which made no event, and the same value written again made neither.
  A read of the whole stamps pinned a microsecond after the later answered what the unpinned read
  did after each of the 19 (two reads of `n3` by its name were not pinned). Generations were not
  set so here. As on 1.11.11.
- **Pinned at a write's stamp.** On a branch, `n1`'s description written twice: pinned at exactly
  the second write's `description.updated_at`, the new description; a microsecond before, the
  first write's description and stamps, `17:11:48.397076`; a microsecond after, the new value and
  stamps. **Otherwise:** at the stamp itself the attribute's and the edge's stamps were `main`'s,
  `16:25:09.713054` and `16:26:26.871824`, not the first write's. For a tag made on the branch,
  at its edit's stamp the stamps were its creation's, as 1.11.11 had it. The whole stamps read
  pinned at T1 answered the unpinned read taken before T1.
- **`Branch(name:)`** answers HTTP 200 and an empty list for a branch not there, and a list of one
  for a branch there. As on 1.11.11.
- **`head` of a branch not yet written.** A branch just made, `branched_from`
  `17:22:21.666456Z`, answered no event since it. The reader's `head` of it answered
  `16:45:44.563980+00:00` in 3.35 s (6.97 s in another run), earlier than its `branched_from`, and
  the same as `head` of `main` (1.11.11: earlier than `main`'s, whose latest write there was
  later). Pinned at it, the branch's endpoint answered `count` 3, `n1`, `n2` and `n3`, in 14.74 s;
  the reader's `read` there gave a blueprint of three devices with no finding but the version
  warning, in 68.38 s, and at `times.after` of `branched_from` likewise in 71.71 s. A read 71.0 s
  long was read again on another such branch; after a write on it, a read at the new `head` took
  5.7 to 5.8 s.
- **The kind loaded on `main`.** Not loaded again: `main` was read as the seed left it. `GET
  /api/schema?branch=main` listed `FylgjaProbe`, `namespace` `Fylgja`, `name` `Probe`, `branch`
  `agnostic`, `human_friendly_id` and `order_by` `[name__value]`, `uniqueness_constraints`
  `[[name__value]]`; its ten attributes each `Text` and `agnostic`, each regex the file gives read
  at `parameters.regex` and at `regex`, `name` `unique: true`, each `optional: false` but `format`,
  `default_value` `ping`, `optional: true`; its relationships `member_of_groups`, `profiles` and
  `subscriber_of_groups`. As on 1.11.11; the load's timing and the hash's move were not read.
- **A probe of the branch-agnostic kind, at a time.** `FylgjaProbeCreate` of `reading-11-probe`
  through a branch's endpoint answered `ok` in 0.59 s, the edge's `created_at`, `updated_at` and
  `a_gateway.updated_at` one instant, T1; `FylgjaProbeUpdate` of `a_gateway` from `192.0.2.1` to
  `192.0.2.5` `ok` in 0.23 s, T2 2.63 s after T1. Through either endpoint, a second before
  `created_at`: `count` 0 and no edge; at `times.after(T1)`: the probe, `192.0.2.1`; at T2 itself,
  at `times.after(T2)` and unpinned: `192.0.2.5`, the same id. As on 1.11.11.
- **The edge's stamp at a pin.** Through the branch's endpoint, `updated_at` read T1 at
  `times.after(T1)` and at T2 itself, and T2 at `times.after(T2)` and unpinned; through `main`'s,
  T2 at every pin from T1 on. As on 1.11.11.
- **Pinned at the create's own stamp.** At T1 itself the branch's endpoint answered `count` 1 and no
  edge; `main`'s answered the probe, `192.0.2.1`. As on 1.11.11.
- **A probe deleted.** `FylgjaProbeDelete` answered `ok` in 1.40 s; then through the branch's
  endpoint, unpinned, `count` 0, and pinned at `times.after(T2)` the probe, `192.0.2.5`. As on
  1.11.11.
- **A read 2 s after the last could go unanswered; the server's files give it a keep-alive of
  2 s.** The image's `backend/infrahub/serve/gunicorn_config.py` sets `bind`, `timeout = 90`,
  `workers = 4` and `worker_class = "infrahub.serve.worker.InfrahubUvicorn"`, a subclass of
  uvicorn's `UvicornWorker`, and no `keepalive`; gunicorn 23.0.0's `keepalive` default is 2, and
  uvicorn 0.32.1's `UvicornWorker` sets `timeout_keep_alive` to it; read in the files. Through
  httpx 0.28.1's pooled connections, 60 reads of `main` 2.0 s apart had 1 fail, the 19th,
  `RemoteProtocolError: Server disconnected without sending a response.`; with `keepalive_expiry`
  at 1 s, 60 reads 2.0 s apart had none fail. Over one http.client connection kept between reads,
  2.0 s apart 26 of 60 failed `RemoteDisconnected`, 3.0 s apart 5 of 10, 1.0 s apart none of 30.
  As on 1.11.11.
- **Which stamps each write moved.** The stamps of the 1.11.11 bullet, read on a branch. Each write
  moved what follows, each stamp to a time between its send and its answer but the one that went
  back:
  - `n1`'s description edited: the attribute's `updated_at` and `n1`'s, `updated_by` the admin.
    The same value again: nothing, and no event.
  - A port's status edited: the attribute and the port's edge, not its device's.
  - A port created on `n1`: the port's edge and `n1`'s. Deleted: `n1`'s, forward.
  - An `IpamIPAddress` created on a port (answered in 7.73 s): the address's edge under the port
    and from the root, and the port's edge, not the device's; the address's and the port's new
    `updated_by` `__system__`. Its `address` edited: its `address.updated_at`, and its own
    `node_metadata.updated_at` 0.038 s after (a derivation), `updated_by` still `__system__`; not
    the port's or the device's. Deleted: the port's, forward, `updated_by` the admin. Read once,
    on one port.
  - A cable created between `n1:ethernet-1/2` and `n3:ethernet-1/2`: each end port's edge and its
    `connector`, the cable's own; not a device's. Deleted: each end port's, forward.
  - The seeded cable `n2:ethernet-1/2|n3:ethernet-1/1` re-ended to `n2:ethernet-1/2` alone: the
    cable's, the remaining port's `connector`, and the former port's edge.
  - A tag made on the branch added to `n1`: `n1`'s; removed, `n1`'s back to its value before the
    add, the port's deletion.
  - The tag `fylgja` removed from `n3` and added again, `n3` read by its name: `n3`'s, forward at
    both. **Otherwise:** the `tags` edge of `n1` and of `n2`, the tag's own stamp, moved forward to
    the same instant at both, where 1.11.11 had nothing else move.
  - The platform's name edited: the `platform` edge on each device, no device's own.
  - The tag made, and an internal query group's description edited: nothing.
- **What each write's events named**, each under the admin's `account_id`, as 1.11.11 lists them:
  a description or a port's status, `node.updated` on the node, the port's naming its device in
  `related_nodes`; a port made or deleted, `node.created` or `node.deleted` and `node.updated` on
  its device (`interfaces`); an address made, no event in the 10 s after its answer; its `address`
  edited, `node.updated` on the address alone, `related_nodes` empty (the attributes `address`,
  `human_friendly_id` and `display_label`); deleted, `node.deleted` on it (`interface` and
  `ip_namespace` `REMOVED`), `node.updated` on its port and on the namespace; a cable made, deleted
  or re-ended, an event on the cable, then `node.updated` on each port it took or left; a tag
  added or removed, `node.updated` on the device; a tag made, `node.created`; the platform's name,
  `node.updated` on the platform, naming no device; a group's description, `node.updated`,
  `attributes` empty. Each write's first event's `occurred_at` was within 3 ms of its mutation's
  answer and 0.017 to 2.33 s after its stamp (derivations).
- **What a generation adds to the events.** `n1`'s rewrite: `node.updated` on the `CoreArtifact`
  (`storage_id` and `checksum` `UPDATED`) and `infrahub.artifact.updated`, both under the admin,
  1.38 s after the checksum's stamp; no group event, `n1` being in its group already. A new
  artifact (`reading-11-n9`'s): under the admin, `node.created` on the artifact, `node.updated` on
  the device and on the definition (`artifacts` `ADDED`), `node.updated` on the artifact
  (`storage_id`, `checksum` `ADDED`, `status` `UPDATED`) and `infrahub.artifact.created`; then
  under `agent`, `node.created` of a new `CoreGraphQLQueryGroup`, `node.updated` on the query
  (`query_groups`), on the manufacturer, the platform and the device (`member_of_groups` `ADDED`),
  `group.member_added`, and `node.updated` on the artifact, its `primary_node.kind` `CoreNode`
  (`subscriber_of_groups` `ADDED`). As on 1.11.11; removals from a group were not read.
- **Infrahub's own account.** After `reading-11-n9`'s generation, `agent` made an internal query
  group of three members, `created_by` and `updated_by` `agent` as the three seeded ones read, and
  the device's edge moved 1.70 s after its checksum's stamp, `updated_by` `agent`, `created_by` the
  admin unmoved. After the cable's generation the two ports' and the cable's stamps moved 2.4 s
  after the checksums', `updated_by` `agent`. The seeded devices' edges on `main` read `updated_by`
  `agent` from the seed's generation. As on 1.11.11; the third generation's removals were not read.
- **Nothing but its name tells the account.** `admin` and `agent` read alike: `account_type`
  `User`, `status` `active`, `is_externally_managed` false, `description` null, each a member of
  `Super Administrators` alone, both created and last updated by `__system__` (its
  `display_label` `[Infrahub System]`); they differ in `name`, `label` and id. `__system__` was
  named for the admin's address create and edit. As on 1.11.11.
- **A pin on `main` answers the present stamps.** On `main`, `reading-11-12-tag` made with the
  description `first`, then edited to `second`: pinned between the two, and a microsecond before
  the edit's stamp, the read answered `first` with the edit's `description.updated_at` and edge
  `updated_at`, the stamps of a write after the pin; at the stamp, after it and unpinned, `second`
  with the same stamps. The same writes on a branch answered at each pin the stamps as they stood.
  The probe's edge through `main`'s endpoint (above) reads alike. On 1.11.11, read again the
  same day by the same script: the same at every pin, on `main` and on the branch.
- **A pin on `main` between an edit and its regeneration.** On `main`, `n1`'s `description` edited
  from `FYLGJA-MARKER-fixture` to `FYLGJA-MARKER-reading-13` (the template renders it in its
  `# platform` line), its stamp T_e `17:44:04.611733`, its event logged at `17:44:04.691196`; T_p
  `17:44:11.686320`. At T_p, read then: the new description, its stamps T_e; the artifact `Ready`,
  `checksum` `f68a0b8b…`, `checksum.updated_at` `16:26:23.348913`, `storage_id` `18f3a02b-18e2…`.
  The reader's `read --branch main --scope tag:fylgja --at T_p` (the seed's reader document)
  exited 1 in 8.9 s, `artifact.stale` for `n1`, naming the edit's event, and wrote no blueprint.
  Then the configurations regenerated as the seed does: `n1` `Ready`, `checksum` `3bb58da4…`,
  stamped T_g `17:44:40.076541`, 18.6 s after the ask, its bytes the new line. At the same T_p, read
  after: the description and its stamps as before; the artifact `Ready`, `checksum` `f68a0b8b…` and
  `storage_id` `18f3a02b-18e2…` as they stood, but `checksum.updated_at` and the artifact edge's
  `updated_at` T_g, later than T_e and than T_p itself; the bytes at that `storage_id` the pre-edit
  configuration, MD5 `f68a0b8b…`. The same reader command then exited 0 in 3.7 s with a blueprint of
  three devices and no finding but the version warning, `n1`'s configuration the bytes from before
  the edit. So on 1.12.5 a read of `main` pinned between an edit and its regeneration, made after
  the regeneration, takes the pre-edit configuration as fresh. One run. On 1.11.11, read again the
  same day by the same script: the same, `checksum.updated_at` at T_p `17:55:08.119637` before the
  regeneration and T_g `17:58:58.623914` after it, the checksum and the storage id as they stood;
  the reader refused `n1` `artifact.stale` before (in 24.4 s) and wrote a blueprint with `n1`'s
  pre-edit configuration after (in 4.7 s). So the reader misreads so on both versions (#29).
- **When a configuration on `main` was generated, by the log.** `n1`'s `description` edited and its
  artifact regenerated, `POST /api/artifact/generate/<definition>?branch=main` with `{"nodes":
  [<the artifact's id>]}`, four times: each logged `infrahub.node.updated` on the artifact
  (`checksum` and `storage_id`) 0.08 to 1.58 s after the checksum's stamp and
  `infrahub.artifact.updated`, its `checksum` the one stored, 0.09 to 1.58 s after it. The artifact
  read `Ready` with the new checksum 6.9, 7.8 and 10.0 s after three of the asks and 55.3 s after
  the first, the instance started minutes before; three more, later, after 4.7, 5.4 and 6.1 s. At a
  pin after each of the first three, read when all four were made, the artifact answered that
  generation's checksum with the last one's stamp, and `InfrahubEvent(branches: ["main"],
  primary_node__ids: [<the artifact>], event_type: ["infrahub.artifact.updated",
  "infrahub.artifact.created"], until: <the pin>, order: DESC, limit: 1)` answered that
  generation's event, with the checksum answered at the pin. A regeneration that stored the same
  bytes moved no stamp and had logged no event of the artifact 20 s on. *(2026-12-23)*
- **An address on `main` edited after a pin.** Made, read at a pin 3 s after its create returned,
  then its `description` edited and read at the same pin again: the `description` as it stood,
  `updated_at` moved to the edit's, later than the pin, `updated_by` from `__system__` to the
  admin, and `created_at` unmoved. The edit's event was 0.17 s after its stamp. The create logged
  no event, nor did two more in 25 s. *(2026-12-23)*
- **How long the log is kept.** In the task manager's container, Prefect's setting
  `server.events.retention_period` read 7 days. Whether an older event is gone was not
  read. *(2026-12-23)*
- **A pin before a branch's creation is answered, and slowly.** `at` a minute before a branch other
  than `main` was made was answered HTTP 200, in 13.6 to 18.2 s (three reads); the image's
  `BranchQueryTimeValidator` holds a branch's `at` to its origin's creation. Where the branch's
  schema changed after the pin, as at any time before a branch was made, each query took 12 to
  23 s, as above. Not read on 1.11.11.
- **Error shapes (1.12's error catalogue).** Every error read carried `extensions.http_status`
  where 1.11.11's did, with `code` and `data` beside it. Under HTTP 200: a field not there, the
  same pinned, and a kind not there (`Cannot query field 'FylgjaNoSuchKind' on type 'Query'.`),
  each `"code": "UNDEFINED_ERROR"`, `http_status` 500, `"data": {}`; `limit` above 50 the same
  `code`, `http_status` 422; the uniqueness refusal `"code": "UNIQUENESS_VIOLATION"`, `"data": {"node_kind":
  …, "fields": […]}`; a wrong token and a mutation with no token, HTTP 401, `"code":
  "AUTHENTICATION_REQUIRED"`, `"data": {}`; a malformed `at` HTTP 400 and an `at` before `main` HTTP
  422, each `"code": "UNDEFINED_ERROR"`, its status in `http_status`, `"data": {}`. Outside it:
  `/api/info`'s 401 `"extensions": {"code": 401}`, `/api/schema`'s 400 `"code": 400`, and the
  404 of a branch not there `{"errors": ["Branch: … not found."]}`, a list of one string, as on
  1.11.11. A query that did not parse (`query { DcimDevice { `) was answered HTTP 500, the body the
  text `Internal Server Error`, not JSON. The mutation with the reader's token was not a refusal
  here, that token being the admin's.
- **A field selected twice.** `{ BuiltinTag { count edges { … } } }` and `{ BuiltinTag { count }
  BuiltinTag { edges { … } } }` were answered alike, one `BuiltinTag` holding `count` 1 and its
  edge; so were `DcimDevice { count }` beside `DcimDevice { edges { … } }`, `count` 3 and three
  edges. The same field twice with differing arguments (`BuiltinTag(limit: 1) { count }` beside
  `BuiltinTag { edges }`) was refused, HTTP 200, `Fields 'BuiltinTag' conflict because they have
  differing arguments. Use different aliases on the fields to fetch both if this was
  intentional.`, `http_status` 500; under two aliases each was answered on its own.
- **Events carry names and are one a peer.** A `NodeMutatedEvent`'s `payload.data.changelog` holds
  `hfid`, `display_label`, `node_id`, `node_kind`, `attributes` and `relationships`, each peer with
  `peer_id`, `peer_kind`, `peer_hfid`, `peer_display_label`, `peer_status` and `properties`, and
  `payload.context` the branch, the `account_id`, `parent_event` and `priority` (null); the typed
  `primary_node`, `related_nodes` and `relationships { peer }` still answer `id` and `kind` alone.
  A group made with `n1` as its member and its subscriber logged one `node.updated` on `n1`, naming
  `member_of_groups` and `subscriber_of_groups`, and one `node.created` on the group naming both,
  `n1` once in its `related_nodes`. Every other write logged the events **What each write's events
  named** lists, so the stale rule's reading of them stands.
- **Which account a generation writes as.** The artifacts' writes and events, made or rewritten,
  named the admin, who asked; the query group made, its joins, and each restamp of a node it joined
  named `agent`; no other account was named. As 1.11.11 had it.
- **No `X-Priority`.** None of the 746 requests sent one, and none was answered 429 or 503; no
  answer carried a header about priority or shedding (the names were `connection`,
  `content-length`, `content-type`, `date`, `server`, `vary`, `x-process-time` and
  `x-request-id`). The image's `api/admission/middleware.py` and `request_priority.py` classify a
  request with no valid `X-Priority` as medium and answer a shed one 429 with `Retry-After` and
  `X-Infrahub-Admission: shed`; the server runs with `INFRAHUB_API_BACKPRESSURE_ENABLED=true`. Read
  in the files and the environment, not by a run; the server was not loaded.
- **The published Compose file.** `https://infrahub.opsmill.io/1.12.5` publishes ports for the
  three services 1.11.11's did, `infrahub-server` (8000), `message-queue` (15692) and `database`
  (2004 and 6362), none bound to an address, and names the same seven services. Beside the
  version, it adds to the Neo4j service `NEO4J_server_jvm_additional: -XX:-UseBASE64Intrinsics`,
  adds the settings `INFRAHUB_BROKER_RPC_TIMEOUT` (120), `INFRAHUB_CACHE_EXCLUSIVE_LOCK_WAIT_SECS`
  (30), `INFRAHUB_CACHE_SHARED_LOCK_TTL_SECS` (60), `INFRAHUB_DB_WRITER_READ_PRIORITIES`,
  `INFRAHUB_GIT_READ_ONLY_REFS_CHECK_INTERVAL_MINS` (15), `INFRAHUB_INSTANCE_COLOR`,
  `INFRAHUB_INSTANCE_LABEL` and `INFRAHUB_TRACE_SAMPLE_RATIO` (0.1), and turns
  `INFRAHUB_SECURITY_SSO_ACCOUNT_NAME_FALLBACK`'s default from true to false. Read in the file.
- **Not read:** a schema load on `main`; three generations in a row and the removals from query
  groups; the contract module's own runs; the reader's `read` after a cable's ends removed; why a
  pin at a stamp answers `main`'s stamps, or why a pin on `main` answers the present ones.

## Prefect 3.9.2

Read on 2026-11-09 on the development host, with Python 3.14.4 and uv 0.12.23: a venv outside
the tree holding the core's wheel and Prefect, a server on loopback with basic auth under a
`PREFECT_HOME` of its own, one flow served by `serve()` as the deployment `demo/main`, and a
caller that used httpx alone and no Prefect client. All of it was stopped afterwards. Each
timing is one run unless a range is given. *(2026-11-09)*

- **It installs beside the core.** The core's wheel and `prefect` installed together, 115
  packages, `uv pip check` finding them compatible, and `prefect`, `fylgja_core.client`,
  `fylgja_core.blueprint` and `fylgja_core.findings` imported in one process. What landed:
  prefect 3.9.2, starlette 1.9.0, fastapi 0.150.0, uvicorn 0.54.0, httpx 0.28.1, pydantic
  2.14.3, whenever 0.11.0, jsonschema 4.26.0, PyYAML 6.0.3. No pin of the core's lowered
  Prefect; its `starlette==1.9.0` holds Starlette one release under the 1.10.0 that Prefect
  alone resolves to.
- **Beside `infrahub-sdk` it does not stay current** (resolution only, `uv pip compile`).
  With the SDK pinned to 1.23.2 or to 1.24.0b1, Prefect resolves to 3.8.8 with whenever
  0.9.5; `prefect==3.9.2` with SDK 1.23.2 has no solution, uv naming the SDK's
  `whenever<0.10` against Prefect's `>=0.10.5`; with the SDK unpinned, Prefect stays 3.9.2
  and the SDK falls to 1.7.2.
- **A deployment started over HTTP.** `GET /api/deployments/name/demo/main` answered 3.2 s
  after the runner's start. `POST /api/deployments/<id>/create_flow_run` answers 201 with a
  run in `SCHEDULED` in 0.04 to 0.10 s; a missing or mistyped parameter is 409, and an
  unknown extra one is accepted. The caller read `RUNNING` 3.4 to 14.3 s after the create,
  over 17 runs. The run's states were Scheduled, Pending, Submitting, Running, Completed.
- **Creates sent at once answer 503.** Of two or of five sent together, one was 201 and the
  rest 503, in each of four rounds; asked again, each was 201. The cause was not read.
- **A document filed by the flow is read back by the run's id.** The flow filed
  `Artifact(type="fylgja-findings", key=…, data=<a dict>)`; `POST /api/artifacts/filter` by
  `flow_run_id` and type answered it 0.01 to 0.04 s after the run's end was read, its `data`
  a JSON string.
- **The flow's own log lines** carry the logger's name the flow gave, and
  `POST /api/logs/filter` held them all 0.07 to 0.34 s after the end was read; at 0.05 to
  0.07 s it held none in three of five runs.
- **No credential or a wrong one** is 401 on every path tried but `/api/health`.
- **A cancel over HTTP.** `POST /api/flow_runs/<id>/set_state` with a state of type
  `CANCELLING` and no `force` answers `ACCEPT` for a running run, `REJECT` for a scheduled
  one, which is `CANCELLED` at once, and `ABORT` for an ended one, which does not change.
- **What runs after a cancel.** The flow's body is given `prefect.exceptions.
  TerminationSignal`, a `BaseException`, 0.06 s after the cancel. An `except` block for it
  runs, then the `finally`, in the flow's process; then the flow's `on_cancellation` hook,
  in the runner's process; then the run reads `CANCELLED`, 3.2 s after `CANCELLING` where
  the clean-up did nothing.
- **The body's clean-up has about 30 s.** A `finally` and an `except` block of 20 s each ran
  whole. Ones of 45 s were cut after their line at 28 s, the process killed. The hook is not
  held to that: it starts once the flow's process is gone, and hooks of 20 s and of 60 s
  ran whole, the run reading `CANCELLING` until they ended.
- **A time limit.** A flow with `timeout_seconds=10` that sleeps 60 s in one blocking call is
  interrupted 10.0 s in and ends `FAILED`, its state named `TimedOut`. Inside the body the
  exception is `prefect._internal.concurrency.cancellation.CancelledError`, a
  `BaseException`. The `except` block, the `finally` and then the `on_failure` hook ran, in
  the flow's process, each 20 s clean-up whole; `on_cancellation` did not run.
- **Called with no server.** Calling the decorated flow in a plain process starts a server
  of its own as a child on a loopback port. A one-second flow took 10.7 and 14.8 s under a
  `PREFECT_HOME` already used and 34.3 s under a fresh one, where the default 20 s start
  timeout had first lapsed with the body never run. With
  `PREFECT_SERVER_EPHEMERAL_ENABLED=false` the call raises `ValueError: No Prefect API URL
  provided`. The flow's `.fn` is the plain function: it ran in 1.00 s, started no child and
  left the home empty. `import prefect` itself took 1.7 to 2.2 s.
- **Not read:** asynchronous flows; tasks; a clean-up longer than 20 s after a time limit; a
  hook longer than 60 s; a hook when the runner itself stops.

Read on 2026-11-10 on the development host, for phase 8's plan 5: a venv outside the tree, made
first, holding `prefect==3.9.2` by pip (with httpx 0.28.1, starlette 1.10.0, uvicorn 0.54.0, fastapi
0.150.0, pydantic 2.14.3 and whenever 0.11.0) and a package `p5probe` of the reading's own installed
editable; a server started as `prefect server start --host 127.0.0.1 --port <a free port> --no-ui`
under a `PREFECT_HOME` of its own, with `DO_NOT_TRACK=1` and
`PREFECT_SERVER_ANALYTICS_ENABLED=false`, its basic auth given by `PREFECT_SERVER_API_AUTH_STRING`
and the runner's by `PREFECT_API_AUTH_STRING` with `PREFECT_API_URL`, the one generated value in a
file of mode `0600` loaded into each process's environment; a loopback listener of the reading's
own; and a caller that used httpx alone. All of it was stopped and removed afterwards. Each timing
is one run; times are the server's state timestamps, the flow's and the listener's own clocks.
*(2026-11-10)*

- **Its start, seen in the session and not saved.** The loopback server, under the fresh
  `PREFECT_HOME`, answered `/api/health` 200 and `/api/version` with no credential 401. The server started afterwards on the bridge's gateway,
  under the same home, answered `/api/health` from the host at the first ask; its 401 with no
  credential, asked from a container, is under "Infrahub 1.11.11" above.
- **Flows of an installed package, served by module path.** The package held two flows `(branch:
  str)`, `p5-cancel`, and `p5-limit` with `timeout_seconds=10`, each sleeping 60 s by `time.sleep`
  inside `try`, its `except BaseException` making two `httpx` requests to the listener and raising
  again, its `finally` calling `Artifact(type="fylgja-document", key=f"fylgja-<flow>-{run id}",
  data={"status": "stopped"}).create()`. `serve(<each>.to_deployment(name="main",
  entrypoint_type=EntrypointType.MODULE_PATH), …, pause_on_shutdown=False,
  print_starting_message=False)`, run as `python -m p5probe.serve` from a directory holding no
  source, accepted both keywords and printed nothing until a run began. `GET
  /api/deployments/name/p5-cancel/main` answered `entrypoint` `p5probe.flows.cancel_flow`, `path`
  null, `paused` false and `status` `READY`, and `p5-limit/main` the same with `limit_flow`; both
  ran. After the runner's SIGTERM (`SIGTERM received, initiating graceful shutdown...`) each read
  `paused` false.
- **A cancel: the clean-up's requests arrive, and the document is filed.** The run read `RUNNING`
  4.3 s after the create's answer (a derivation). `set_state` `CANCELLING` with no `force`, sent
  15 s after the caller read `RUNNING`, answered `ACCEPT`; the state's timestamp was
  `22:08:46.468642`.
  The body was given `prefect.exceptions.TerminationSignal` at `22:08:46.526`; its two requests
  reached the listener at `.555` and `.583`, each answered 200; the `finally`'s `create()` returned
  an `Artifact` in 0.056 s, its `created` `22:08:46.599064Z`. The run read `CANCELLED`, `Flow run
  was cancelled successfully.`, at `22:08:49.606600`, 3.1 s after `CANCELLING` (a derivation). Its
  states were Scheduled, Pending, Submitting, Running, Cancelling, Cancelled.
- **A time limit: the same.** The body began at `22:09:06.853` and was given
  `prefect._internal.concurrency.cancellation.CancelledError` at `22:09:16.852`; its two requests
  reached the listener at `.877` and `.905`, each 200; `create()` returned in 0.058 s, `created`
  `22:09:16.926817Z`; the run read `FAILED`, named `TimedOut`, `Flow run exceeded timeout of 10.0
  second(s)`, at `22:09:16.980975`. It read `RUNNING` 9.8 s after the create's answer (a
  derivation).
- **Each document read back by the run's id.** `POST /api/artifacts/filter` by `flow_run_id` and
  `type` `fylgja-document`, sent 0.02 s after each run's end was read, answered the one artifact,
  its `key` `fylgja-<flow>-<run id>`, `data` the JSON string `{"status": "stopped"}`.
- **Not read:** a `finally` whose request finds no server, or one slower than the clean-up's time;
  an asynchronous flow cut so; a run of a flow of a module served by file path.

Read on 2026-11-11 on the development host, for phase 8's plan 5's Task 8 and its review's first round: the make
targets of this task at `8f59dfb`, run from its worktree with `local/.env` loaded, nothing listening on port 4200
before, under a `local/prefect/` an earlier run had used. Every output was saved; times are UTC, the scripts'. Each
timing is one run. *(2026-11-11)*

- **The development Prefect.** `make prefect-up` returned 8.5 s after it began, saying the server answered at the
  bridge's gateway on port 4200. `ss -Hltn` then showed one listener on port 4200; `ps` showed the server's pid as
  its session's and its group's; its `PREFECT_HOME` was `local/prefect/`, and its environment held `DO_NOT_TRACK`,
  `HOME`, `PATH`, `PREFECT_HOME`, `PREFECT_SERVER_ANALYTICS_ENABLED` and `PREFECT_SERVER_API_AUTH_STRING` alone. Run
  again, it said the server was up already. Run once more with the pid file moved aside (the move not saved), it
  refused, `make` reporting `Error 1`, `port 4200 at <the gateway> is listened on by a process this target did not
  start; it is not this target's to stop, and nothing was started`, the one listener still there.
- **The runner.** `make orchestrator-serve`'s line `fylgja-orchestrator: serving stage-plan/main, twin-rehearse/main
  at http://<the gateway>:4200/api` was read 2.9 s after the target began. `GET
  /api/deployments/name/stage-plan/main` and `…/twin-rehearse/main` with the basic auth, asked 0.1 s after, answered
  200, `entrypoint` `fylgja_orchestrator.edge.flows.stage_plan` and `…twin_rehearse`, `paused` false, `status`
  `NOT_READY`; asked 8.1 s after the line, `READY`. `/api/version` answered 401 with no credential and 200
  `"0.8.4"` with it. The runner's environment held `DO_NOT_TRACK`, `FYLGJA_API_ADDRESS`, `FYLGJA_API_TOKEN`,
  `FYLGJA_INFRAHUB_ADDRESS`, `FYLGJA_INFRAHUB_TOKEN`, `FYLGJA_ORCHESTRATOR_READER`, `_ROOT` and `_SCOPE`, `HOME`,
  `PATH`, `PREFECT_API_AUTH_STRING`, `PREFECT_API_URL`, `PREFECT_HOME` and `PREFECT_SERVER_ANALYTICS_ENABLED`, and no
  other; its two tokens and its auth string were `local/.env`'s `FYLGJA_ORCHESTRATOR_API_TOKEN`,
  `FYLGJA_ORCHESTRATOR_INFRAHUB_TOKEN` and `FYLGJA_ORCHESTRATOR_AUTH`, compared and not shown, and none of its values
  the admin's token or the developer's `FYLGJA_API_TOKEN`. Given SIGTERM by its pid, it logged `SIGTERM received,
  initiating graceful shutdown...` and was gone 0.65 s on; asked 10.9 s after the signal, both deployments read
  `READY` and `paused` false.
- **Its end.** `make prefect-down` ended the server, after which `ss -Hltn` showed no listener on port 4200 and `ps`
  no process of its session; run again, it said there was no pid file.
- **Not read:** ~~a flow run started on this server, from a task worker or the host~~ (from a task worker, read on
  2026-11-12 under "Infrahub 1.11.11"; from the host, on a server of a reading's own and not this target's, read on
  2026-11-12 below); the server's start on a new home (on a server of a reading's own, read on 2026-11-12 below;
  `make prefect-up`'s, not yet).

Read on 2026-11-11 on the development host, for phase 8's plan 5's Task 9: the module
`orchestrator/tests/contract/test_prefect_contract.py`, run alone twice. Each run started `prefect server start --host
127.0.0.1 --port <a free port> --no-ui` under a new `PREFECT_HOME`, its basic auth a value the test made, given as
`PREFECT_SERVER_API_AUTH_STRING`, with `DO_NOT_TRACK=1` and `PREFECT_SERVER_ANALYTICS_ENABLED=false`; then
`fylgja-orchestrator serve` given that server, the core served by plan 4's harness on its fake runtime in the test's
process, and the example's account's Infrahub token. Each was started in a session of its own and ended by its pid at
the module's end, after which nothing listened on the server's port. The checks' glue was run in the test's process,
not on a task worker, against the seeded `third-link` with a proposed change of the module's own, its artifact
validation complete. Every output was saved: the test's, the server's and the runner's. Times are the runner's log's,
the server's state timestamps and the test's own clock. *(2026-11-11)*

- **The start.** The server answered `/api/health` 25.6 s and 29.1 s after its start. Both deployments answered 3.5 s
  after the runner's start, in each run.
- **`fylgja-step`.** It concluded `passed`, `Plan: 4 of 4 stages build`, in 90.8 s and 85.7 s. The flow's last stage
  was built 73.3 s and 76.2 s after its `Beginning flow run` line (derivations). The run's one artifact was of type
  `fylgja-document`, its key `fylgja-stage-plan-<run id>`, its data a plan 1 document with nothing invalid.
- **`fylgja-twin`.** It concluded `passed`, `Rehearsal passed: 4 stages`, in 85.6 s and 90.8 s. The twin's `create`
  was logged 70.6 s and 77.1 s after the flow's `Beginning flow run` line, its four stages read and planned before it
  (derivations). The artifact was keyed `fylgja-twin-rehearse-<run id>`, its data a rehearsal 1 document of status
  `passed` with nothing invalid, and the proposed change held one more thread, of two comments.
- **A cancel at the check's deadline, the apply held.** With the fake runtime's `apply` held and `timeout` 420, the
  check asked the cancel at its deadline, 180 s after it began. The twin's `create` was logged at `04:45:02.334`, and
  the cancel found an `apply` of the change's twin among the runtime's calls. The run's states, by their timestamps
  and against the cancel's send: `SCHEDULED` at −179.811 s, `PENDING` at −179.481 s and −179.427 s, `RUNNING` at
  −176.54 s, `CANCELLING` at +0.043 s and `CANCELLED` at +3.192 s. The runner logged `Flow run was cancelled.` at
  `04:46:36.392` and `Cancelled flow run` at `04:46:39.505`. The check concluded `failure`, its message beginning with
  its deadline's sentence and then `the rehearsal was stopped (flow run <id>: CANCELLED), and its twin's deletion was
  asked`. The core listed no twin of the change at the test's first read after the check concluded, 2.00 s after
  `CANCELLED`.
- **A cancel during a stage's read.** In the run before, `timeout` 300 put the deadline 60 s after the check began, and
  the cancel came while the flow read its second stage, before any `create`: `CANCELLING` at +0.033 s, `CANCELLED` at
  +3.18 s, and no twin of the change listed 2.00 s after.
- **Within `make contract`.** The module run once more as the tier's line runs it, after plan 2's and the reader's
  lines: the server answered `/api/health` 28.6 s after its start; `fylgja-step` passed in 105.9 s and `fylgja-twin`
  in 100.9 s; the held rehearsal's run read `CANCELLING` at +0.044 s and `CANCELLED` at +3.198 s against the cancel's
  send, and the core listed no twin of the change 2.00 s after `CANCELLED`.
- **A draft.** The proposed change made a draft, `fylgja-twin` passed with the draft's sentence and the server's
  `POST /api/flow_runs/filter` listed the same runs as before it.
- **No secret.** None of the basic auth, its password, the example's token, the core's token, the writer's or the
  reader's token was in the four checks' messages or in the server's and the runner's output, 5,574 and 6,392
  characters.
- **Not read:** a cancel while the core is slow or away; the twin's deletion asked by the library, which the runner's
  log did not show (in part read on 2026-11-14 below and under the two sources' sections: for a runner's SIGTERM,
  in the core's audit log, a `delete` by the principal `orchestrator`; for a cancel asked through the API, not
  read); ~~a run started from a task worker~~ (read on 2026-11-12 under "Infrahub 1.11.11").

Read on 2026-11-12 on the development host and instance, for phase 8's plan 6's Tasks 6 and 7: `make contract` run
whole twice in the plan's worktree, at `f62388c` with the cancel test's `timeout` 420 and at `ff0e5d2` with it 660, the
module above run as the tier's line runs it, each run's output saved whole. Times are pytest's and the test's own
clock. Each timing is one run. *(2026-11-12)*

- **The three lines.** At `f62388c` plan 2's took 242.52 s, 7 passed; the reader's 1602.09 s, 30 passed; the example
  orchestrator's 1111.01 s, 1 failed and 10 passed. At `ff0e5d2` they took 254.12 s, 1782.90 s and 1469.00 s, every
  test passing.
- **`fylgja-step` and `fylgja-twin`.** The plan read once in 187.3 s and 211.6 s, and `fylgja-step` concluded `passed`
  in 206.5 s and 236.7 s; `fylgja-twin` concluded `passed` in 201.4 s and 236.6 s.
- **The cancel at `timeout` 420.** The check concluded at its deadline, its message `this check's own deadline, 180 s
  after it began, passed: the run was asked to cancel` and then `the rehearsal was stopped (flow run <id>: CANCELLED),
  and its twin's deletion was asked`. The fake runtime had been called nothing since the tests before it when the
  cancel was asked, and the test failed on its one line `assert ('apply', 'rh-3d570096-836724b8') in []`.
- **The cancel at `timeout` 660.** The check concluded at its deadline, `this check's own deadline, 420 s after it
  began, passed`, and the test passed, its assertion of an `apply` of the rehearsal's twin among the runtime's calls
  at the cancel with it. The run's states against the cancel's send: `SCHEDULED` at −419.824 s,
  `PENDING` at −409.823 s and −409.766 s, `RUNNING` at −406.796 s, `CANCELLING` at +0.041 s and `CANCELLED` at
  +3.222 s. The core listed the twin `rh-541de2eb-dca798e1` no more 1.97 s after `CANCELLED`.
- **Not read:** why the reads took longer.

Read on 2026-11-12 on the development host, for phase 9's plan 3: a venv outside the tree holding
`prefect==3.9.2` by pip (with httpx 0.28.1, starlette 1.10.0, uvicorn 0.54.0, fastapi 0.150.0, pydantic 2.14.3
and whenever 0.11.0) and a package `p3probe` of the reading's own installed editable, its one flow
`twin-rehearse` `(branch: str)` logging its parameter and, where its runner's environment said so, taking a
tag off the branch by NetBox's API at its start; a server started as
`prefect server start --host <the bridge's gateway> --port <a free port> --no-ui` under a `PREFECT_HOME` of
its own, with `DO_NOT_TRACK=1` and `PREFECT_SERVER_ANALYTICS_ENABLED=false`, its basic auth `local/.env`'s
`FYLGJA_ORCHESTRATOR_AUTH` given by `PREFECT_SERVER_API_AUTH_STRING`, and the runner's by
`PREFECT_API_AUTH_STRING` with `PREFECT_API_URL`; the flow served by `serve()` of its
`to_deployment(name="main", entrypoint_type=EntrypointType.MODULE_PATH)`, with `pause_on_shutdown=False` and
`print_starting_message=False`, as `python -m p3probe.serve`, from a directory holding no source; each process
in a session of its own. Runs were started by NetBox's webhook (under "NetBox 4.7.5 with netbox-branching
1.2.3" below) and once by a caller that used httpx alone. All of it was stopped by its pid and removed
afterwards, the home with it, after which `ss -Hltn` listed the listeners of before and no process of the
venv's was left. Each timing is one run unless a range is given. *(2026-11-12)*

- **Its start, on the bridge's gateway.** The server answered `/api/health` 30.7 s after its start, under a
  new home, in each of its two starts. `GET /api/deployments/name/twin-rehearse/main` answered `status` `READY`,
  `entrypoint` `p3probe.flows.twin_rehearse` and `paused` false 4.1 s and 3.7 s after the runner's start;
  `/api/version` answered 200 `"0.8.4"` with the basic auth and 401 with none. What NetBox's worker was
  answered there is under "NetBox 4.7.5 with netbox-branching 1.2.3" below.
- **NetBox's request makes a run.** `POST /api/deployments/<id>/create_flow_run` with
  `Content-Type: application/json`, `Authorization: Basic <base64 of the auth>` and the body
  `{"parameters": {"branch": "p9-read-c"}}`, as NetBox's worker sends it, was answered 201 (as NetBox's
  background task kept it), and the run held `parameters` `{"branch": "p9-read-c"}`; its states were
  Scheduled, Pending, Submitting, Running and Completed, and the flow logged the branch's name. From the host,
  the same body answered 201 with the run `SCHEDULED`.
- **A runner restarted keeps the deployment's id, and a new home gives another.** The runner given SIGTERM and
  started again under the same home, the server left running, answered the same id, under each of the two
  homes. The runner and the server stopped, the home removed and both started again answered another id.
  `create_flow_run` of the first id, sent by NetBox's worker, was answered 404
  `{"detail":"Deployment not found"}`, and neither deployment had a run more.
- **Not read:** ~~the server restarted under the same home~~ (read on 2026-11-13 below); two creates from NetBox
  arriving together; a create while the server starts; a home removed while the server runs.

Read on 2026-11-13 on the development host, for phase 9's plan 4's Task 2, the dry run of the acceptance run on the
local driver: `make prefect-up`, `make prefect-down` and `make orchestrator-serve` as the runbook gives them, run in
the main checkout at `11f7397` under the `local/prefect/` the earlier runs had used, with `local/.env` loaded, and
the readiness block's own reads; and a throwaway script over httpx 0.28.1 with the basic auth read from the
environment in its process and never printed. Times are the scripts' UTC clock and Prefect's state timestamps; each
timing is one run. Afterwards the runner and the server were stopped, by its pid and by `make prefect-down`, and
nothing listened on port 4200. *(2026-11-13)*

- **The server restarted under the same home keeps the deployments' ids.** Started by `make prefect-up` after an
  earlier stop, in 15.5 s, it answered `twin-rehearse/main` by name with the id the installed webhook named, and
  `stage-plan/main` with a `created` of 11:30 that day, before that start, each `NOT_READY` with no runner; the
  task's report gave `twin-rehearse/main` `READY` 4.8 s after the runner's start, polled about once a second, which
  no saved file holds. Stopped by `make prefect-down` in 0.9 s and started again in 13.6 s, the runner left
  running, it answered the same ids again, each `READY` when first asked, 10 s after the start returned.
  *(2026-11-13)*
- **The runner outlives a stop of its server.** The runner serving when the server was stopped kept running: it
  logged `The FlowRunCancellingObserver websocket failed with an exception. Switching to polling mode until it
  reconnects.` and a
  traceback ending `received 1012 (service restart)`, then, 107 s after the server's next start returned,
  `FlowRunCancellingObserver reconnected to the events stream`; it took up the next run made, which completed.
  *(2026-11-13)*
- **A run is deleted by `DELETE /api/flow_runs/<id>`.** A run of `twin-rehearse/main` made by `create_flow_run` with
  the state `SCHEDULED` a day ahead was listed by `POST /api/flow_runs/filter` of the body `{"flow_runs": {"state":
  {"type": {"any_": ["SCHEDULED", "PENDING", "RUNNING", "PAUSED", "CANCELLING"]}}}}`, alone. Its `DELETE` answered
  204 in 0.065 s; then its `GET` answered 404 `{"detail":"Flow run not found"}`, a second `DELETE` 404, and the same
  filter listed no run. A run in another state was not deleted. *(2026-11-13)*
- **A run stayed `SCHEDULED` some seconds.** The two runs NetBox's tag made read `Pending` 12.25 s and 2.92 s after
  their `Scheduled` state, and `Running` 2.32 s and 3.09 s after `Pending`, each a derivation from Prefect's state
  timestamps; why the first waited longer was not read. *(2026-11-13)*
- **A runner of the other source serves the same names.** `make orchestrator-serve` with no `SOURCE`, Infrahub
  stopped, ran `scripts/edge_dev.py serve --source infrahub`, as its log saved the command, and printed the same
  `serving stage-plan/main, twin-rehearse/main` line, under the same `PREFECT_HOME`; the task's report gave its
  process's environment `FYLGJA_ORCHESTRATOR_SOURCE=infrahub`, which no saved file holds. The readiness block's N2
  refused it, `the runner, pid <pid>, serves
  the source infrahub, not netbox: stop it, make orchestrator-serve SOURCE=netbox`, exit 1, a refusal that would
  name `infrahub` for a runner with no such name set too. No run was made while it served. *(2026-11-13)*
- **Not read:** the delete of a run `PENDING`, `RUNNING` or `CANCELLING`; a runner that started after a run was
  made `SCHEDULED` taking it up.

Read on 2026-11-14 on the development host, for phase 10's plan 2: the development Prefect by `make prefect-up`, run
in the plan's worktree at `b2abb81` under the `local/prefect/` the earlier runs had used, with `local/.env` loaded;
the runner started five times by the words `python3 -I scripts/edge_dev.py serve --source <netbox or infrahub> --local
<local> --main <the main checkout>`, as each start's record holds them, which are the words `make -n
orchestrator-serve SOURCE=<netbox or infrahub>` printed in that worktree when asked after the runs, each time in a
session of its own with its pid recorded and its exit waited for; the core on the local driver beside it, and the two
development sources in turn (under "NetBox 4.7.5 with netbox-branching 1.2.3" and "Infrahub 1.11.11"). Requests were
sent by scripts of the reading's own over `urllib` with no proxy, the basic auth read from the environment in the
script's process and sent in a header it built, never printed. Times are the host's clock, read by Python, Prefect's
state timestamps and the runner's log; each timing is one run unless more are given. Every output was saved, and none
held a credential of `local/.env`. Afterwards the runner was ended by its pid and the server by `make prefect-down`.
*(2026-11-14)*

- **`make prefect-up` on a home used before** returned in 9.5 s, saying the server answered, with its pid; run again
  52 minutes on, the server still up, it said `the development Prefect is up already, pid <the same pid>` and returned
  in 0.2 s. *(2026-11-14)*
- **The runner's start, five times.** Its log held its line `fylgja-orchestrator: serving stage-plan/main,
  twin-rehearse/main at …` at a read 2.69, 2.94, 2.70, 2.97 and 2.70 s after its start, the log read every 20 ms. Both
  deployments, asked by name every 0.25 s from that read on, answered `NOT_READY` at the first ask, each time, and
  `READY` 5.11, 3.93, 3.66, 3.94 and 3.70 s after the runner's start, the same two ids each time, under either
  source. *(2026-11-14)*
- **A deployment's runs, listed newest first.** `POST /api/flow_runs/filter` with the body `{"flow_runs":
  {"deployment_id": {"any_": ["<the id of twin-rehearse/main>"]}}, "sort": "EXPECTED_START_TIME_DESC", "limit": 50}`
  answered 200 in 0.04 s with a list of that deployment's 10 runs, in descending `expected_start_time`, which was
  descending `created` too. A row had 36 members, `id`, `created`, `expected_start_time`, `start_time`, `end_time`,
  `parameters`, `deployment_id`, `name`, `state`, `state_type` and `state_name` among them, and its `state` seven,
  `id`, `type`, `name`, `message`, `timestamp`, `data` and `state_details`; `parameters` read `{"branch": "<the
  branch>"}`. The same body with no `sort` answered 200 with the same 10 rows in an order that was neither ascending
  nor descending by `created` or by `expected_start_time`. The first body, its `sort` kept, with `limit` 200 in place
  of 50 answered 200, and with `limit` 201, 422, `{"detail": "Invalid limit: must be less than or equal to 200."}`.
  `POST /api/flow_runs/filter` with the body `{"limit": 1}` and no credential answered 401. At each listing the
  reading asked for by that first body after a run was made, seven of `twin-rehearse/main` and two of
  `stage-plan/main`, the newest run was the first row. *(2026-11-14)*
- **A run's document, asked for as the checks' glue asks.** `POST /api/artifacts/filter` with the body `{"artifacts":
  {"flow_run_id": {"any_": ["<the run's id>"]}, "type": {"any_": ["fylgja-document"]}}, "sort": "CREATED_DESC",
  "limit": 1}`, as `infrahub/checks/fylgja_glue.py`'s `Prefect.document` sends it, answered 200 with a list of one
  artifact for a run that had completed: its members `id`, `key`, `type`, `data`, `description`, `metadata_`,
  `flow_run_id`, `task_run_id`, `created` and `updated`, its `key` `fylgja-twin-rehearse-<the run's id>`, and its
  `data` a JSON string, of 5,735 and of 5,736 characters for two rehearsals, each parsing to a document of `status`
  `passed`; for a run of `stage-plan/main`, a string of 4,973 characters, `status` `planned`. For a run that was
  cancelled before it filed one it answered 200 with an empty list. *(2026-11-14)*
- **A runner given SIGTERM while a flow run of its own runs cancels that run, and exits 0.** Three times, the flow run
  `RUNNING` and a moment into its twin's creation: the runner logged `SIGTERM received, initiating graceful
  shutdown...`; the flow's process logged `Flow run was cancelled.` 0.14, 0.16 and 0.22 s after that line, then
  `Finished in state Running()` and `Execution of flow run '<id>' was terminated.`; the runner logged `Cancelled flow
  run '<name>'` 3.19, 3.17 and 3.19 s after its first line, and exited with status 0, 3.84, 3.85 and 3.93 s after the
  signal was sent. The run read `CANCELLED`, its state's `message` `Runner is shutting down.`, by a state timestamp
  3.11, 3.10 and 3.10 s after the signal (derivations), and its states were Scheduled, Pending, Submitting, Running
  and Cancelled, with no `CANCELLING` among them. The run's row in the listing read the same 28 minutes and 39 minutes
  on, with the server left up, the runner started again and two later runs made. A runner with no run of its own,
  given SIGTERM, exited with status 0 in 0.69 s, and another in 0.77 s. What the core's log and each source held
  of those seconds is under the two sources' sections. *(2026-11-14)*
- **Not read:** the listing where a deployment has more than 50 or more than 200 runs; the body with no `sort` and
  `limit` 200; `offset`; another `sort`; a runner given SIGKILL, or SIGTERM while more than one run of its own runs; a
  run cancelled so later in a rehearsal, its twin ready or a step in flight; the server stopped while a run runs.

Read on 2026-11-14 on the development host, for phase 10's plan 2: the edge's Prefect as `make netbox-demo` brought it
up and `make demo-down` ended it, `scripts/demo.py` at `af0b325` run twice end to end by that target with NetBox as
the change source (under "NetBox 4.7.5 with netbox-branching 1.2.3", which says how each run was timed), and Prefect
read by hand after each run by a script of the reading's own over `urllib` with no proxy, the basic auth read from the
environment and sent in a header it built, never printed: `twin-rehearse/main`'s and `stage-plan/main`'s runs by the
body above, newest first, and each run's `fylgja-document` artifact as the checks' glue asks for it. Every output was
saved, and searched by hand for the credentials of `local/.env`, every count 0; those searches' results were not
saved. *(2026-11-14)*

- **A run's document is filed before the run ends.** For both runs the artifact's `created` was 0.068 s before the
  run's `end_time`, and for the 13 earlier runs with a document that the same listing held, 0.033 to 0.118 s before
  it (derivations); the script read the document at its first ask, 0.20 and 0.21 s after the listing that first gave
  the run `COMPLETED`. `DOCUMENT_WAIT_S`, 60 s, was not reached by either. *(2026-11-14)*
- **The run a NetBox tag starts, as the demonstration lists it.** `created` 0.46 and 0.71 s after `make netbox-change`
  printed its tag's line, by the host's clock (derivations). The script printed the run's first state 5.1 and 5.2 s
  after that line, `SCHEDULED` the first time and already `RUNNING` the second; by the script's code its first list is
  asked at the step's return and the next one `POLL_S`, 5 s, later, so it was the second list that held the run (read
  from the code, not from a line the run printed). From that listing to the listing that gave `COMPLETED`, 105.7 and
  110.7 s; `start_time` to `end_time` 100.3 and 107.0 s (derivations). *(2026-11-14)*
- **A second run over the change left open started one run.** After the second `make netbox-demo`,
  `twin-rehearse/main` listed 18 runs where it had listed 17 after the first, the new one of the branch `third-link`,
  and `stage-plan/main` none newer than before. *(2026-11-14)*
- **The runner's start by the demonstration.** The script said the runner served both deployments 7.47 s and 3.39 s
  after its step began, a time that by the script's code holds its read of Prefect's address by `edge_dev.py api`
  before the start; `make prefect-up` took 16.3 s where it started the server and 0.38 s where the server was up
  already. *(2026-11-14)*
- **Not read:** the runner's and the server's times from a signal to their end by the script's own clock; a document
  filed late, or a run that ends with none, under the demonstration. *(2026-11-14)*

Read on 2026-11-14 on the development host, for phase 10's plan 2: the edge's Prefect as `make infrahub-demo` brought it
up and `make demo-down` ended it, `scripts/demo.py` at `e4212a9` run twice end to end by that target with Infrahub as
the change source (under "Infrahub 1.11.11", which says how each run was timed), and Prefect read by hand after each run
and once more 3.8 min after the second, as for `make netbox-demo` above. Every output was saved, and the count of each
credential of `local/.env` taken over every log of the reading after the runs found none. *(2026-11-14)*

- **A run's document is filed before the run ends.** For the two runs the artifact's `created` was 0.030 and 0.068 s
  before the run's `end_time` (derivations), and the script said its verdict 0.26 s after the listing that first gave
  the run `COMPLETED`, both times, under one `POLL_S`, so the document is inferred read at the first ask. *(2026-11-14)*
- **The runs a proposed change starts, as the demonstration lists them.** Each run started one run of each deployment:
  `twin-rehearse/main` `created` 140.0 and 101.0 s after the seed's last line, by the host's clock and Prefect's
  (derivations), and `stage-plan/main` 0.45 s after it in the first run and 2.0 s before it in the second. The script
  listed the rehearsal 141.0 and 106.2 s after the seed's last line, `SCHEDULED` and `PENDING`, and `COMPLETED` 614.9
  and 600.5 s after (derivations from the stamps); `start_time` to `end_time` 607.5 and 597.5 s (derivations). It
  printed no line of the `stage-plan/main` runs, which are another deployment's. *(2026-11-14)*
- **A second run over the proposed change left open started one run of each.** `twin-rehearse/main` listed 20 runs where
  it had listed 19 after the first, `stage-plan/main` 9 where it had listed 8, and the same 20 and 9 when read 3.8 min
  after the second run passed. *(2026-11-14)*
- **The runner's start by the demonstration.** The script said the runner served both deployments 5.65 and 5.47 s after
  its step began; `make prefect-up` took 8.6 s where it started the server and 0.4 s where it was up already.
  *(2026-11-14)*
- **Not read:** the runner's and the server's times from a signal to their end by the script's own clock; a document
  filed late, or a run that ends with none, under the demonstration. *(2026-11-14)*

---

## NetBox 4.7.5 with netbox-branching 1.2.3

Read on the development host on 2026-11-12, before phase 9 was settled, by two throwaway
scripts over httpx 0.28.1: netbox-docker 5.1.1 (`docker.io/netboxcommunity/netbox:v4.7.5-5.1.1`,
`postgres:18-alpine`, `valkey/valkey:9.1-alpine` twice) as the Compose project `fylgja-netbox`
under `local/netbox/`, on loopback port 8800, with a one-layer image adding
`netboxlabs-netbox-branching==1.2.3` by `uv pip install`, and `configuration/plugins.py`
carrying `PLUGINS`, `DATABASES` in the plugin's `DynamicSchemaDict`, `DATABASE_ROUTERS` and an
`EVENTS_PIPELINE` of `netbox_branching.events.add_branch_context` then
`extras.events.process_event_queue`. The volumes were the archived repository's spike's of
2026-10-29, made by NetBox 4.7.4 with the plugin at 1.2.2 and holding its fixture: three
devices `n1` to `n3` tagged `fylgja`, sixteen interfaces, their cables, and one configuration
template assigned to their platform. The archived repository's facts about 4.7.4 bind nothing
here; what phase 9 leans on of them is below, read again. The install files were not in this
repository when this run was read; the runs below read them, written under
`local/netbox/reading/` first, then tracked under `netbox/dev/` and run by `make netbox-up`.

**Running it**

- **Started on 4.7.4's volumes, the stack was healthy within four minutes.** Compose marked
  `netbox` unhealthy after its start period and did not start `netbox-worker`, whose
  dependency had failed; a second `up -d` once `netbox` was healthy started it. The archived
  repository read a first start on empty volumes at about eleven minutes on 4.7.4, which this
  run did not read again; the runs below read one on 4.7.5 ("A first start on new volumes"
  and "Through the make targets"). *(2026-11-12)*
- **`/api/status/`** names `netbox-version 4.7.5`, `django-version 6.1.3`,
  `python-version 3.14.4` and `plugins {netbox_branching: 1.2.3}`, beside `hostname`,
  `installed_apps`, `netbox-full-version` and `rq-workers-running`. It names no page-size
  limit. *(2026-11-12)*
- **The token the spike provisioned on 4.7.4 was still taken**, presented as
  `Authorization: Bearer nbt_<key>.<token>`. This run did not read provisioning one; the run
  below read it ("Tokens"). *(2026-11-12)*

**A branch**

- **`POST /api/plugins/branching/branches/ {name}`** answers 201 with `status {value: new}`,
  and the branch read `ready` 11.1 s after the request. Its representation's members are
  `comments`, `created`, `custom_fields`, `description`, `display`, `id`, `last_sync`,
  `last_updated`, `merged_by`, `merged_time`, `name`, `owner`, `schema_id`, `status`, `tags`
  and `url`; `schema_id` is eight characters, and `X-NetBox-Branch: <schema_id>` selects the
  branch on a request. `PATCH` wrote its `description`, its `comments` and its `tags`.
  It has no `is_stale` member. `DELETE` of a `ready` branch answered 204. *(2026-11-12)*
- **A branch carries NetBox's own features**: `/api/core/object-types/?app_label=netbox_branching`
  lists for `branch` the features `bookmarks`, `change_logging`, `cloning`, `custom_fields`,
  `custom_links`, `custom_validation`, `event_rules`, `export_templates`, `jobs`,
  `journaling`, `notifications` and `tags`. *(2026-11-12)*
- **Its states and its permissions, read in the installed source and not run**: the statuses
  `new`, `provisioning`, `ready`, `syncing`, `migrating`, `merging`, `reverting`, `merged`,
  `archived`, `pending-migrations` and `failed`; the permissions `sync`, `merge`, `migrate`,
  `revert` and `archive`; and the plugin settings `sync_validators`, `merge_validators`,
  `migrate_validators`, `revert_validators` and `archive_validators`, each a list of dotted
  paths, empty by default, whose functions run before the action and may refuse it.
  *(2026-11-12)*
- **A branch has a changelog of its own.**
  `GET /api/core/object-changes/?limit=1` answered `main`'s count and its latest id (90 rows,
  id 99), and under the header a new branch's, none. An edit made under the header added row
  100 to the branch's and none to `main`'s. A journal entry written with no header on the
  branch object then added row 101 to `main`'s and none to the branch's. **A render added no
  row**: in the first script the branch's changelog held the rows of its six edits alone, ids
  67 to 72 with none between, and eleven requests to render under the header and four with
  none were made among those edits. `/api/plugins/branching/changes/?branch_id=`
  listed one row an object changed on the branch, however many times it was edited (four rows
  beside six in the changelog). *(2026-11-12)*
- **A branch behind `main` was not read** in this run, nor how the API would tell one; a later
  run read what one reads ("What a branch reads of an edit of `main`"). A branch's page,
  signed in, links the tabs `changelog`,
  `changes-ahead`, `changes-behind`, `diff`, `edit`, `jobs`, `journal`, `merge` and `sync`.
  *(2026-11-12)*

**A device's configuration, rendered**

- **`POST /api/dcim/devices/<id>/render-config/` renders the branch the header names.** A branch
  with no change rendered each of the three devices to the bytes `main` rendered. An interface's
  description edited on the branch moved no device's bytes, the template reading none of it;
  `n2 ethernet-1/1` set `enabled: false` on the branch moved `n2`'s bytes alone, and `main`'s
  stayed as they were. Each device was rendered several times with nothing changed between,
  and every render of one state gave the same bytes. *(2026-11-12)*
- **Three devices render in 1.4 to 2.1 s**, a request each, one device in about 0.5 s; each
  configuration here is about 1,350 bytes. `Accept: text/plain` answers the text;
  `Accept: application/json` answers `{configtemplate, content}`, `configtemplate` naming the
  template by `id`, `name` and `url`. *(2026-11-12)*
- **A device with no template is 400**, `{'error': 'No config template found for this device.'}`
  with the content type `text/plain`; a device made on a branch, rendered with no header, is
  404. **A template that fails is 500** with the error as text: a syntax error
  `TemplateSyntaxError: Expected an expression, got 'end of statement block'` with its line,
  and an attribute the device has none of
  `UndefinedError: 'dcim.models.devices.Device object' has no attribute 'nosuch'`. A template
  edited under the header is the branch's alone, and restored there the branch rendered its
  earlier bytes. *(2026-11-12)*

**Lists and their totals**

- **A REST list answers `count`, `next`, `previous` and `results`**: three devices asked two a
  page answered `count 3`, two results and a `next` with `offset=2`; the
  sixteen interfaces of the three devices came on one page with `count 16` and no `next`.
  **No total was found in GraphQL**: `device_list` takes `filters` and `pagination`, and no
  field of `Query` has a name holding `count` or `total` but the circuits' `provider_account`.
  An answer's shape was not read. *(2026-11-12)*
- **What the mapping would read is on REST.** An interface's representation holds `name`,
  `type {value}`, `enabled`, `mgmt_only`, `cable {id, label}`, `cable_end`, `link_peers` (each
  with its `device {name}` and its `name`), `link_peers_type`, `connected_endpoints` and
  `connected_endpoints_type`. A device's holds `platform {id, name, slug}`, with no
  manufacturer; the platform's own representation holds `manufacturer {name}`. A device whose
  template is its platform's reads `config_template: null`. *(2026-11-12)*
- **A platform's row holds no version, and platforms nest.** `GET /api/dcim/platforms/` with
  the reader's token answered the seed's one row: `name`, `slug`, `manufacturer`,
  `config_template`, `description`, `comments`, `tags`, `custom_fields` (empty), `owner`,
  `device_count`, and `parent` (null) with `_depth` 0. No member names a software release.
  A child platform was not made, and what a device of one reads was not read.
  *(2026-11-12)*
- **A configuration context made on a branch is the branch's alone**, 1 by its name under the
  header and 0 on `main`. One with no assignment and `is_active: true` is in every device's
  `config_context`; set `is_active: false` it is in none, and is still listed by its name with
  its `data`. *(2026-11-12)*

**Journal entries**

- **A journal entry attaches to a branch**: `POST /api/extras/journal-entries/` with
  `assigned_object_type: netbox_branching.branch` answers 201 with `id`, `kind`, `created`,
  `created_by` and `display_url`. Its kinds are `info`, `success`, `warning` and `danger`.
  `PATCH` changed its `kind` and its `comments`. Comments of 4,092, of 65,536 and of
  1,048,576 bytes were each kept whole. *(2026-11-12)*
- **Written with no header, it is read with none**: by its id, 200 with no header and 404
  under the branch's. A
  branch's entries are listed by `assigned_object_type` and `assigned_object_id`, and with
  `ordering=created` four came in the order written, their ids rising with it; `kind=` filters
  them. The branch's `journal` tab, signed in, showed an entry's text. *(2026-11-12)*

**Event rules and webhooks**

- **An event rule may name the plugin's events.** `OPTIONS /api/extras/event-rules/` lists
  among `event_types` the choices `object_created`, `object_updated`, `object_deleted`,
  `job_started`, `job_completed`, `job_failed`, `job_errored`, `branch_provisioned`,
  `branch_deprovisioned`, `branch_synced` and `branch_merged`, and a rule naming
  `branch_reverted` too was taken; `action_type` is `webhook`, `script` or `notification`. The
  archived repository read no `branch_*` choice on 4.7.4. *(2026-11-12)*
- **What a rule on `dcim.interface`, `dcim.device`, `netbox_branching.branch` and
  `extras.journalentry` sent**, to a listener on the Compose network's gateway, each within
  the script's waits of 6 to 15 s. A branch made: `created`, then `branch_provisioned`. An
  edit under the header: the object's own event, its `context` holding
  `active_branch {id, name, schema_id}`. A journal entry written, changed or deleted: its own
  event, with `active_branch` null, and no event of the branch's. A branch's `PATCH`:
  `updated`. A sync: `branch_synced` and no `updated`. An object event's members are
  `context`, `data`, `event`, `object_change_ids`, `object_type`, `request`, `snapshots` and
  `timestamp`; a `branch_*` event's are `data`, `event`, `object_type` and `timestamp`.
  *(2026-11-12)*
- **A rule's conditions hold it to a tag.** A rule on `netbox_branching.branch` for
  `object_updated` with `{"and": [{"attr": "tags.slug", "value": <slug>, "op": "contains"}]}`
  sent nothing when the branch was made, provisioned or edited untagged; one request when the
  tag was set; one for an edit while tagged; none for a journal entry on the tagged branch;
  none when the tag was removed; one when it was set again; and none for a sync while tagged.
  A tag may be limited to branches by `object_types`. *(2026-11-12)*
- **A webhook sends the body and the headers it is given.** With
  `http_content_type: application/json`, a `body_template` of
  `{"parameters": {"branch": "{{ data.name }}"}}` and `additional_headers` of two lines, the
  listener received that JSON with the branch's name, both headers, the second rendered from
  the same template context, and `X-Hook-Signature` where a `secret` was set; the path of
  `payload_url` was kept. **The webhook read back over the API shows its headers' text**, to
  the superuser's token that wrote it; its `secret` member read back not empty, and whether
  that is the value was not looked at. *(2026-11-12)*
- **A webhook its receiver refuses is not sent again**, as far as was watched: answered 503,
  one request arrived in 45 s. *(2026-11-12)*
- **A webhook and an event rule written with no header fired for edits made under a
  branch's header**, as the rows above show. One written under a header was not read here. *(2026-11-12)*

Read on 2026-11-12 on the development instance, before phase 9's install files were tracked:
netbox-docker 5.1.1's release, with the three files phase 9's first plan names for
`netbox/dev/` written under `local/netbox/reading/`, as the Compose project
`fylgja-core-netbox` (`-p fylgja-core-netbox --project-directory <release> --env-file
<reading>/.env -f <release>/docker-compose.yml -f <reading>/dev/compose.override.yml`) on
loopback port 8800, under Docker 29.8.1 and Docker Compose v5.6.0, started on new volumes and
run by hand. Every request to NetBox was curl's; the three secrets were
`secrets.token_urlsafe(48)`, 64 characters each, never printed. Scratch objects were named
`p9-read-*`, and the instance and its volumes were removed after. Each timing is one run.
*(2026-11-12)*

**The release and its file**

- **The archive answers Python's own User-Agent.** `urllib`, sending `Python-urllib/3.14`,
  fetched GitHub's archive of netbox-docker's tag `5.1.1` (`archive/refs/tags/5.1.1.tar.gz`)
  with 200, by a redirect to `codeload.github.com`: `application/x-gzip`, 39,636 bytes, its 64
  entries under the one directory `netbox-docker-5.1.1/`. *(2026-11-12)*
- **Its `docker-compose.yml` interpolates `VERSION` alone**, in `netbox`'s image
  (`${VERSION-v4.7-5.1.1}`), which the worker takes by a YAML anchor; every other `$` is `$$`,
  left to the containers' shells. `config --variables` lists `VERSION` for the file alone, and
  for the file with the override the override's seven names, each required, and not `VERSION`.
  `netbox`'s health check is `/opt/netbox/health.sh`, a `curl -sf` of `/login/` on 8080, with
  `start_period: 90s`, `interval: 15s`, `timeout: 3s` and no `retries`; it mounts
  `./configuration:/etc/netbox/config:z,ro` and three named volumes. The worker `depends_on`
  `netbox` `service_healthy` and has a health check of its own, `rqworker` among the
  processes. Postgres and the two Valkeys publish no port. *(2026-11-12)*
- **The names its `env/` files set**, their values not read: `netbox.env` 33, among them
  `SECRET_KEY`, `API_TOKEN_PEPPER_1`, `DB_PASSWORD`, `REDIS_PASSWORD`,
  `REDIS_CACHE_PASSWORD` and `SKIP_SUPERUSER`, and no `SUPERUSER_*`; `postgres.env`
  `POSTGRES_DB`, `POSTGRES_PASSWORD` and `POSTGRES_USER`; `redis.env` and `redis-cache.env`
  `REDIS_PASSWORD` each. *(2026-11-12)*
- **How the configuration is loaded, read in `docker/` and not run apart.**
  `configuration.docker.py` loads `/etc/netbox/config/configuration.py` first, then every other
  `*.py` there in name order, each put first in the list a setting is looked up in, so the last
  loaded answers first. The release's `configuration/` holds `configuration.py`, `extra.py`,
  `logging.py` and a `plugins.py` of comments alone. `super_user.py` makes the superuser from
  `SUPERUSER_NAME`, `SUPERUSER_EMAIL` and `SUPERUSER_PASSWORD`, each read first from
  `/run/secrets/`, only where no user of that name exists and a password is given, and a token
  only where a pepper is set and both `SUPERUSER_API_KEY` and `SUPERUSER_API_TOKEN` are.
  `docker-entrypoint.sh` runs it unless `SKIP_SUPERUSER` is `true`, after migrating where
  `migrate --check` fails. *(2026-11-12)*
- **`docker compose config --format json` with the override** names the image
  `fylgja-core-netbox:4.7.5-1.2.3` and `pull_policy: never` for `netbox` and `netbox-worker`, a
  build for `netbox` alone with its context the override's directory and its three arguments;
  both mount the release's `configuration` and, over it, the override's `plugins.py`, each
  read-only; `netbox` alone publishes `127.0.0.1:8800` to 8080; both hold
  `host.docker.internal=host-gateway`. The rendered file folds `env_file` into `environment`,
  and there `SECRET_KEY` and `API_TOKEN_PEPPER_1` of both services, and `SKIP_SUPERUSER`,
  `SUPERUSER_NAME`, `SUPERUSER_EMAIL` and `SUPERUSER_PASSWORD` of `netbox`, each equal the
  override's value. The worker holds no `SUPERUSER_*`, and its `SKIP_SUPERUSER` is the env
  file's `true`. The volumes are the file's six, named `fylgja-core-netbox_<name>`.
  *(2026-11-12)*

**A first start on new volumes**

- **The build took 4.7 s and added one layer**, 795 kB, `uv pip install` of
  `netboxlabs-netbox-branching==1.2.3` into `/opt/netbox/venv`. The base image
  `netboxcommunity/netbox:v4.7.5-5.1.1` resolved by its digest and came from the build cache,
  its layers on the host from the earlier spike: no pull was read. *(2026-11-12)*
- **The first `up -d` exited 1 after 137.6 s**, its last lines
  `Container fylgja-core-netbox-netbox-1 Error dependency netbox failed to start` and
  `dependency failed to start: container fylgja-core-netbox-netbox-1 is unhealthy`, the worker
  left `created`. Sampled every 15 s by `ps --format json`, whose rows' `Service`, `State`,
  `Health`, `ExitCode` and `Status` were read among 21 members, `netbox` read `running` and
  `starting`, then `unhealthy` from 122 s; Postgres and the two Valkeys read `healthy` from
  the sample at 15 s, the first to list a container. *(2026-11-12)*
- **`/login/` first answered 200 748.7 s after `up -d`, in the sample that first read `netbox`
  `healthy`**; the sample before, at 733.5 s, had its connection reset and read `unhealthy`,
  as every sample had since the first, whose request failed with `URLError`. In NetBox's log,
  each line's timestamp less the container's `StartedAt`, derivations: `Applying database
  migrations` at 34 s, 349 lines holding `Applying` that one among them; the step after the
  migrations, `Running trace_paths`, at 652 s; at 720 s the superuser's lines, `No API token was
  created for the superuser as SUPERUSER_API_TOKEN and SUPERUSER_API_KEY are not set` and
  `Superuser Username: admin, E-Mail: admin@fylgja.example`; and at 721 s
  `Initialisation is done.` and granian's `Listening at: http://:::8080`. *(2026-11-12)*
- **The override's `plugins.py` was the one loaded.** Its SHA-256 in the container was the
  host file's. NetBox logged `loaded config '/etc/netbox/config/plugins.py'` ten times, once a
  Python process (each `manage.py` the entrypoint runs, then granian's), each after
  `configuration.py`, `extra.py` and `logging.py`, and the migrations listed `netbox_branching`
  among the apps. Each process also logged `FutureWarning: LOGIN_REQUIRED is deprecated and will
  be removed in NetBox v5.0`, the release's `configuration.py` setting `LOGIN_REQUIRED`.
  *(2026-11-12)*
- **The second `up -d` exited 0 in 1.5 s**, `netbox` `Healthy` and the worker `Started`, its
  health `healthy` a minute later. **`GET /api/status/` with no token is 403**,
  `{"detail": "Authentication credentials were not provided."}`. *(2026-11-12)*
- **Its memory**, by `docker stats --no-stream` a minute after the worker's start, idle:
  `netbox` 1.036 GiB, the worker 261.1 MiB, Postgres 59.87 MiB, the two Valkeys 5.355 and
  5.18 MiB; 1.36 GiB in all, a derivation, their sum. *(2026-11-12)*

**Tokens**

- **Provisioning answers the token once.** `POST /api/users/tokens/provision/` with
  `{username: admin, password}` and no token answered 201 in 1.68 s with `allowed_ips`,
  `created`, `description`, `display`, `display_url`, `enabled`, `expires`, `id`, `key`,
  `last_used`, `token`, `url`, `user`, `version` and `write_enabled`: `key` 12 letters and
  digits, `token` 40, `version 2`, `write_enabled true`, `enabled true`, `expires null` and
  `allowed_ips []`. Presented as `Authorization: Bearer nbt_<key>.<token>` it was taken, with
  the 64-character secret key and pepper. *(2026-11-12)*
- **`/api/status/` with the token** names `netbox-version 4.7.5`, `netbox-full-version
  4.7.5-Docker-5.1.1`, `plugins {netbox_branching: 1.2.3}` and `rq-workers-running 1`. After
  `stop netbox-worker`, 6 s and exit 0, it read 0 twice, 30 s apart; after `start
  netbox-worker`, 0 three times about 5.5 s apart, then 1. *(2026-11-12)*
- **The refusals.** Provisioning with a wrong password, and with a user that does not exist,
  is 403 `{"detail": "Invalid username/password"}`. A token of the v2 shape that NetBox never
  made is 403 `{"detail": "Invalid v2 token"}`, on `/api/status/` and on `/api/dcim/devices/`.
  *(2026-11-12)*
- **An account that is no superuser.** `POST /api/users/users/` with `{username}` alone is 400
  `{"password": ["This field is required."]}`; with a password it is 201, and its
  representation's members are `date_joined`, `display`, `display_url`, `email`, `first_name`,
  `groups`, `id`, `is_active`, `last_login`, `last_name`, `permissions`, `url` and `username`,
  no password and no `is_superuser` or `is_staff`. The superuser's `POST /api/users/tokens/`
  with `{user: <id>}` answered 201 with the token, `key` 12 and `token` 40, `version 2`,
  `write_enabled true`, its members provisioning's and `pepper_id`. Read again by its id, its
  `token` is `null`, and `GET /api/users/tokens/?key=<key>` lists one row naming the account,
  `token` `null`. The account's own provisioning with its password answered 201 with a token
  too. With no permission granted, each of its tokens read `/api/status/`, 200, and listed the
  account's own tokens, `count 2`. *(2026-11-12)*

**Permissions**

On scratch objects the superuser made, each answered 201: a manufacturer, a platform with a
one-line configuration template reading the device's platform, interfaces, cables and their
peers, a device type, a site, a role, a tag, a device tagged with two interfaces cabled to
each other, an inactive configuration context, a branch, `ready` 7.2 s after its request, and
a journal entry on it. Permissions were granted by `POST /api/users/permissions/` with `name`,
`object_types`, `actions` and `users`, one at a time, each answered 201, every request below
sent after each. *(2026-11-12)*

- **A list the account may not view is 403**,
  `{"detail": "You do not have permission to perform this action."}`, and not an empty page.
  Each of these passed at the grant of `view` on its one type, and not before:
  `dcim/devices/?tag=` on `dcim.device`, `dcim/interfaces/?device_id=` on `dcim.interface`,
  `dcim/cables/?device_id=` on `dcim.cable`, `dcim/platforms/` on `dcim.platform`,
  `dcim/manufacturers/` on `dcim.manufacturer`, `extras/tags/` on `extras.tag`,
  `extras/config-contexts/?name=` on `extras.configcontext`, `core/object-changes/?limit=1` on
  `core.objectchange`, and `plugins/branching/branches/?name=` on `netbox_branching.branch`.
  *(2026-11-12)*
- **`X-NetBox-Branch` asks no grant of its own.** Each list above answered the same status
  under the header as with none at every grant, `view` on `netbox_branching.branch` given
  last; before it, `core/object-changes/?limit=1` answered under the header the branch's
  `count 0` beside `main`'s 19. *(2026-11-12)*
- **A render needs `view` and `render_config` on `dcim.device`, and a token that may write.**
  `POST dcim/devices/<id>/render-config/`, under the header and with none, is 404
  `{"detail": "No Device matches the given query."}` with neither action, and with
  `render_config` alone; with both, given as two permissions or as one, it is 200. An account
  holding those two and nothing else rendered the superuser's bytes: the template's reads
  asked nothing. A token with `write_enabled false` is 403
  `You do not have permission to perform this action.` on a render, and 200 on the device
  list. *(2026-11-12)*
- **The example's writes**, by an account of their own. A journal entry on the branch,
  `POST extras/journal-entries/` with no header, needs `add` on `extras.journalentry` alone,
  answered 201 with its representation. The branch's entries, listed by
  `?assigned_object_type=netbox_branching.branch&assigned_object_id=<id>&ordering=created`,
  need `view` on `extras.journalentry`. A `PATCH` of the branch by its id needs `change` on
  `netbox_branching.branch`: with that alone a `PATCH` of `description`, of `tags []`, and of
  `tags` naming a tag by its id (`[1]` or `[{id: 1}]`) is 200, and one naming it by `slug` or
  `name` is 400 until `view` on `extras.tag` is granted, its `tags` saying
  `Related object not found using the provided attributes: {'slug': 'p9-read-tag'}`. With
  `change` alone, the branch's `GET` by id and its list by `?name=` are 403. Each request
  refused before its grant was 403 `You do not have permission to perform this action.`, as
  was the `PATCH` with a token of `write_enabled false`; the account holding the reader's
  grants was refused the `PATCH` and the journal entry, 403 each. *(2026-11-12)*

**Stopped, started, removed**

- **`docker compose stop`**, under Compose's own timeout, took 10.6 s and exited 0; every
  container exited 0, the worker first, `netbox` 4.5 s after it, then the two Valkeys and
  Postgres within 0.9 s. *(2026-11-12)*
- **On the kept volumes `up -d` exited 0 in 59.2 s**; sampled every 5 s, `netbox` read
  `healthy` and `/login/` answered 200 in the same sample, at 52.5 s. No migration ran, and
  NetBox logged `User with name "admin" already exists.`. The tokens of the first start were
  taken, and `rq-workers-running` read 1. *(2026-11-12)*
- **`docker compose down -v`** took 10 s, exit 0, and left no container, network or volume
  labelled `com.docker.compose.project=fylgja-core-netbox`, and no volume of the day's
  unlabelled; of the three images only Postgres's declares a volume, `/var/lib/postgresql`,
  which is its named one. The image `fylgja-core-netbox:4.7.5-1.2.3` stayed. *(2026-11-12)*
- **Not read:** a pull of the base image, its layers being cached; a first start whose
  `up -d` exits 0; the seconds between Docker's `healthy` and the first 200 of `/login/` at
  finer than a sample; a permission with constraints. *(2026-11-12)*

Read on 2026-11-12 on the development instance, through `make netbox-up` and `make netbox-down` as
this repository's `netbox/dev/` and `scripts/netbox_dev.py` run them, from a worktree against the
main checkout's `local/`, under Docker 29.8.1 and Docker Compose v5.6.0, Infrahub stopped. No
container, network or volume of the project was there, nor `local/netbox/`; the image
`fylgja-core-netbox:4.7.5-1.2.3` and the base's layers were on the host from the run before. Each
time is a target's whole, from before `make` to after it, by Python's clock, one run; the lines
quoted are the script's own. Names in `local/.env` were read by `cut -d= -f1`, and a script
counting the file's values of 16 characters or more but those beginning `http`, which left
`FYLGJA_NETBOX_ADDRESS` out, found none of them in any target's output. *(2026-11-12)*

**Through the make targets**

- **`make netbox-up` on no volumes exited 0 in 748.9 s.** It fetched the release into
  `local/netbox/netbox-docker-5.1.1/`, 63 entries below it, and the build's one layer was
  `CACHED`. The first start exited 1; the script said `netbox healthy 732 s after its start`, asked
  Compose once more, provisioned the superuser's token and read `/api/status/` naming NetBox 4.7.5,
  `netbox_branching 1.2.3` and one worker. `local/.env`, 46 lines before, gained
  `FYLGJA_NETBOX_SUPERUSER_PASSWORD`, `FYLGJA_NETBOX_SECRET_KEY`, `FYLGJA_NETBOX_API_TOKEN_PEPPER`,
  `FYLGJA_NETBOX_ADDRESS` and `FYLGJA_NETBOX_WRITE_TOKEN`, in that order after them, at mode 0600.
  *(2026-11-12)*
- **`make netbox-down` exited 0 in 8.9 s.** Every container exited 0, none 137, as
  `docker inspect` read them: the worker first, `netbox` 3.9 s after it, then the two Valkeys and
  Postgres within 0.5 s, derivations from each `FinishedAt`. Nothing listened on 8800, and the six volumes
  `fylgja-core-netbox_<name>` and the network `fylgja-core-netbox_default` were listed.
  *(2026-11-12)*
- **`make netbox-up` on the kept volumes exited 0 in 73.7 s.** The script printed no line of a
  failed first start or of a second start, and said `netbox healthy 55 s after its start`; it
  printed no line of a refused token or of a token written, and its last line counted one worker.
  `local/.env` was byte for byte a copy of mode 0600 taken before the stop (`cmp`). *(2026-11-12)*
- **`make netbox-down PURGE=1` exited 0 in 10.1 s** and left no container, network or volume
  labelled `com.docker.compose.project=fylgja-core-netbox`; the image, the release and `local/.env`
  stayed. *(2026-11-12)*
- **`make netbox-up` after the purge exited 0 in 764.4 s**, on new volumes with the kept
  `local/.env`. The first start exited 1 and the script said `netbox healthy 744 s after its
  start`; it then said `NetBox refuses the token` the file held as `FYLGJA_NETBOX_WRITE_TOKEN`,
  and provisioned the superuser's again. Against the copy, `local/.env` held 51 lines and differed
  in one, line 51, `FYLGJA_NETBOX_WRITE_TOKEN`. The instance was left up. *(2026-11-12)*

Read on 2026-11-12 on the development instance, through `netbox/seed/box.py` over httpx 0.28.1
with the superuser's token: in `make contract-netbox`'s two runs, and in two scripts beside them,
NetBox up as `make netbox-up` left it, its `main` holding no site and no device. Each time is one
request's or one wait's, by Python's monotonic clock, one run. *(2026-11-12)*

**Through the seed's transport**

- **`core/object-types/` counts 168.** Asked 50 a page by `limit` and `offset`, four pages gave
  168 rows, with 168 distinct ids. *(2026-11-12)*
- **A branch read `ready` 6.2 s after its create**, and two made one after the other in a later
  script 5.8 s and 6.8 s; each `schema_id` was eight characters. In the tier's two runs each
  test's branch read `ready` within the fixture's 60 s. *(2026-11-12)*
- **A site made under a branch's header** was listed by its name under the header, one row with
  the id its create answered, and with no header none. *(2026-11-12)*
- **`DELETE plugins/branching/branches/<id>/` of a `ready` branch answered in 2.83 s**, and in
  3.41 s and 3.31 s in the later script; after each, the next read of the branches by that name
  listed none, and once both were deleted the list held no branch. *(2026-11-12)*
- **`plugins/branching/branches/?name=` answered the branch of that name alone.** With
  `p9-read-a` and `p9-read-b` standing and no other branch, `?name=p9-read-a` answered `count 1`
  and its row, `?name=p9-read-b` `count 1` and its own; `?name=p9-read-none`, `?name=p9-read`,
  a prefix of both, and `?name=P9-READ-A` each answered `count 0`. The unfiltered list counted
  2. *(2026-11-12)*

Read on 2026-11-12 on the development instance, through `netbox/seed/box.py` over httpx 0.28.1
with the superuser's token, by two scripts each under a scratch branch `p9-read-seed`'s header,
`main` holding no device and no manufacturer; the first script was run twice, and the figures
below are its second run's where they differ. The three branches, in the order made, read
`ready` 7.0 s, 6.0 s and 5.8 s after their creates; each was deleted after, the second run's
`DELETE` answering in 3.11 s, and `main` then still counted no device and no manufacturer.
Each time is one request's or one wait's, by Python's monotonic clock. *(2026-11-12)*

**The seed's requests, under a branch**

- **Each create answered 201** with these bodies, each related object named by its id, in this
  order: `dcim/manufacturers/` `{name, slug}`; `extras/config-templates/`
  `{name, template_code}`; `dcim/platforms/` `{name, slug, manufacturer, config_template}`;
  `dcim/device-types/` `{manufacturer, model, slug}`; `dcim/sites/` `{name, slug, status:
  active}`; `dcim/device-roles/` `{name, slug}`; `extras/tags/` `{name, slug}`; two
  `dcim/devices/` `{name, device_type, role, site, platform, status: active, tags: [<id>],
  description}`; four `dcim/interfaces/` `{device, name, type, mgmt_only, enabled}`;
  `ipam/ip-addresses/` `{address, status: active, assigned_object_type: dcim.interface,
  assigned_object_id}`; `dcim/cables/` `{a_terminations, b_terminations, status: connected}`,
  each end `[{object_type: dcim.interface, object_id}]`; and `extras/config-contexts/`
  `{name, data, is_active: false}`, with no assignment. The slowest took 0.94 s, the cable's.
  *(2026-11-12)*
- **What a create answers** names a related object by a row: the platform's `config_template`
  as `{id, url, display, name, description}`, a device's `tags` as rows with `id`, `name` and
  `slug`, `status` as `{value, label}`, an interface's `type` as `{value, label}`. A cable's
  `a_terminations` and `b_terminations` are each `[{object_type, object_id, object}]`, the
  `object` the interface with its `name` and `device {id, name}`. *(2026-11-12)*
- **Each lookup answered one row**: `?name=` of the manufacturer, the platform, the site, the
  role, the tag, the template, a device and the context; a device type by `?model=`; an
  interface by `?device_id=` and `?name=`; an address by `?address=10.1.10.1/24` and
  `?interface_id=`. `dcim/devices/?tag=fylgja` answered the two devices. *(2026-11-12)*
- **The lists beside them**: `dcim/interfaces/?device_id=` answered the device's three ports;
  `ipam/ip-addresses/?device_id=` the one address on the device's ports, and none for the
  device with no address, the row naming `assigned_object_type`, `assigned_object_id` and
  `assigned_object` with its `name` and `device {name}`; `dcim/cables/?interface_id=` the
  cable on that port, and none for a port with no cable; `dcim/cables/?device_id=` the one
  cable, for either of its devices. A cabled interface's row holds `cable {id}`, `link_peers`
  and `connected_endpoints`, each naming the far port and its device. A device's row holds
  `config_template: null`, its template being its platform's, and `config_context {}`.
  *(2026-11-12)*
- **NetBox keeps a template's code with its surrounding whitespace stripped.** Sent `a\n`,
  `a\n\n` and `  a  \n`, each template's `template_code` read `a` in the create's answer, in
  the list by `?name=` and by its id; `a\r\nb\n` read `a\r\nb`, and `a\nb` and `a` read as
  sent. Each template's `environment_params` read `{}`. *(2026-11-12)*
- **`PATCH`** of a template's `template_code`, of a platform's `config_template` and of a
  context's `data` and `is_active` each answered 200 with the value sent. *(2026-11-12)*

**A port's far end, rendered**

- **At once after the cable's create, `link_peers` and `connected_endpoints` each named the far
  port.** A one-line template looping `device.interfaces.all() | sort(attribute='name')`,
  writing each port's `name` and, for each of `link_peers` and of `connected_endpoints`, the
  peer's `device.name` and `name`, rendered `n1` as
  `ethernet-1/1 lp=[n2 ethernet-1/1] ce=[n2 ethernet-1/1];ethernet-1/10 lp=[] ce=[];mgmt0 lp=[] ce=[];`
  and `n2` as `ethernet-1/1 lp=[n1 ethernet-1/1] ce=[n1 ethernet-1/1];`, each request
  answering 200 in under 0.5 s with `configtemplate.name` the template's. *(2026-11-12)*
- **A render's last byte is the template's.** That template, sent with a newline at its end,
  rendered text ending `;`, its code read back with no newline. A template of
  `{% for i in [1] %}{{ device.name }} inside\n{% endfor %}` rendered `n1 inside\n`, ending
  in the newline written inside the loop. *(2026-11-12)*

Read on 2026-11-12 on the development instance, through `make netbox-seed` and `make contract-netbox`
as this repository's `netbox/seed/` runs them, from a worktree against the main checkout's `local/`,
and a script over `netbox/seed/seed.py` and `box.py` beside them, with the superuser's token; `main`
held no device before the first seed. Each target's time is its whole, from
before `make` to after it, and each request's is one request's, by Python's clock, one run; a
script counting `local/.env`'s values of 16 characters or more in each seed's output found none.
*(2026-11-12)*

**The fixture seeded on `main`**

- **`make netbox-seed` on that `main` exited 0 in 25.4 s**, printing 34 lines, each `made` and an
  object's path: the manufacturer, the template, the platform, the device type, the site, the
  role, the tag, three devices, fifteen interfaces, six addresses, two cables and the context, in
  that order. **Run again it exited 0 in 16.4 s**, its 34 lines each `found`, nothing on stderr.
  *(2026-11-12)*
- **A third seed, by the script,** sent 34 requests, each a `GET` answered 200, the slowest
  1.18 s, an interface's lookup; `core/object-changes/?limit=1` on `main` counted 70 before it and
  70 after. Reading `main` back sent 10 `GET`s, the slowest 0.91 s, and found no difference.
  *(2026-11-12)*
- **Each device rendered on `main` in 0.47 s to 0.48 s**, `n1` and `n3` to 1,261 bytes and `n2` to
  1,323. Each configuration was `testdata/blueprint/three-node.json`'s for its device line for
  line after the first, `# <name>: production configuration rendered by NetBox (fylgja-srlinux)`,
  but `n1`'s and `n3`'s line naming the far end of the link `main` lacks, and each ended in a
  newline; `configtemplate.name` was `fylgja-srlinux`. *(2026-11-12)*
- **The change's two steps, under a branch's header**: with the cable `n1 ethernet-1/2` to
  `n3 ethernet-1/2` made, `n1` and `n3` rendered the blueprint's lines exactly after the first and
  `n2` its bytes before; with `192.0.2.1/24` then on `n1 ethernet-1/2`, `n1` gained
  `subinterface 0 ipv4 admin-state enable` and `subinterface 0 ipv4 address 192.0.2.1/24` for that
  port after its `subinterface 0 admin-state enable`, and `n2` and `n3` did not move. After each
  step `main` rendered each device to the bytes it rendered before the first. *(2026-11-12)*
- **The context `fylgja-probes`**, listed by its name, read `is_active false` with the data
  the seed sent, and no device's `config_context` held `probes`. *(2026-11-12)*
- **`make contract-netbox` exited 0 in 80.4 s, 10 tests passed**, and in 79.8 s by the same
  `pytest` run directly with `--durations=0`, whose slowest were the second seed's test, 19.9 s,
  the change's, 17.1 s, and the module's seed of a seeded `main`, 11.9 s. *(2026-11-12)*

Read on 2026-11-12 on the development instance, through `make netbox-seed` with
`netbox/seed/account.py` as its second line, `make contract-netbox`, `make netbox-down PURGE=1` and
`make netbox-up`, from a worktree against the main checkout's `local/`, and a script over
`netbox/seed/box.py` with the superuser's token beside them, on scratch objects named `p9-read-*`,
each deleted after. Each target's time is its whole, from before `make` to after it, by Python's
clock, one run, and each request's one request's. A script counting the values of 16 characters or
more of the environment's `FYLGJA_*` names in each target's output found none in any but `make
netbox-up`'s, which held one, the script then naming none; which it was is read in the run after
this one. `local/.env`'s lines were compared by a Python child holding the file's bytes in memory
around each target, and around the purge by one over a copy of mode 0600 under `local/netbox/`,
removed after, each printing a line's name with `same`, `changed` or `added` and never a value.
*(2026-11-12)*

**Users, permissions and tokens, by the superuser's token**

- **`users/users/?username=` matches the name exactly**: `admin` 1, `adm` 0 and `ADMIN` 0. A
  user's representation holds no `is_superuser`, and `is_superuser` is a filter of the list:
  `?username=admin&is_superuser=true` 1 and `false` 0, and the scratch user's the other way about.
  `POST users/users/` with `{username, password, is_active: true}` answered 201 in 1.48 s, its
  members `date_joined`, `display`, `display_url`, `email`, `first_name`, `groups`, `id`,
  `is_active`, `last_login`, `last_name`, `permissions`, `url` and `username`; a second create of
  that name was 400, its error holding neither the name nor the password. `PATCH` of `is_active`
  false and then true answered each value. *(2026-11-12)*
- **A permission answers `object_types` in an order of its own**: sent `[dcim.device,
  dcim.interface]`, its create answered `[dcim.interface, dcim.device]`. Its members are `actions`,
  `constraints` (`null`), `description`, `display`, `display_url`, `enabled` (`true`), `groups`
  (`[]`), `id`, `name`, `object_types` and `users`, each user a row of `display`, `display_url`,
  `id`, `url` and `username`. `users/permissions/?name=` matched the name exactly, a prefix 0.
  `PATCH` of `object_types`, `actions` and `users` answered 200 with the values sent, and one of
  `users` naming a second user, then the first alone, answered each; the user's own `permissions`
  then named the permission. Deleting the user left the permission standing. *(2026-11-12)*
- **A token made for a user names it as a row.** `POST users/tokens/ {user}` answered 201 in
  0.05 s, `user` as `display`, `id`, `url` and `username`, and `pepper_id` among its members.
  `?key=<key>` answered its one row, `token` `null`; a key of twelve characters NetBox never made,
  and the first six of the key, each answered `count 0`. `?user_id=` and `?user=<username>` each
  counted the user's one token. *(2026-11-12)*

**The two accounts, through `make netbox-seed`**

- **The first, on a seeded `main` and a NetBox holding no account, exited 0 in 21.4 s**: the
  seed's 34 lines each `found`, then `made` the user `fylgja-reader`, its permissions
  `fylgja-reader` and `fylgja-reader-render` and a token of it, the user `fylgja-orchestrator`, its
  four permissions and a token of it, and `appended` each of `FYLGJA_NETBOX_TOKEN` and
  `FYLGJA_ORCHESTRATOR_NETBOX_TOKEN`. `local/.env` went from 51 lines to 53, those two the lines
  added, every other line the same, mode 0600. **The second exited 0 in 18.2 s**, its last line
  `every account, grant and token line is as it should be; nothing written`, and the file's lines
  the same. *(2026-11-12)*
- **A grant narrowed by hand was brought back.** With `dcim.cable` taken out of `fylgja-reader`'s
  `object_types` by the superuser, the reader's token was refused `GET dcim/cables/` 403 `You do
  not have permission to perform this action.`, and the contract test that reads it failed there;
  `make netbox-seed` then exited 0 in 18.4 s printing `brought the permission fylgja-reader to its
  row` alone, the file's lines the same, and the test passed. *(2026-11-12)*

**Each token's reach, through `make contract-netbox`**

- **`make contract-netbox` exited 0 in 151.6 s, 14 tests passed** (pytest's 150.46 s), the four
  of `test_account_contract.py` among them. *(2026-11-12)*
- **The reader's token** listed the three devices by `?tag=fylgja`, their fifteen ports and two
  cables by `?device_id=`, the platform with its manufacturer `Nokia`, the manufacturer, the tag
  and the context `fylgja-probes` by `?name=`, and `core/object-changes/?limit=1` at the
  superuser's `count`; rendered `n1` to the superuser's bytes; and found the test's branch by
  `?name=`, and read the same under its header, `core/object-changes/` at the branch's `count`.
  It was refused 403 each of `POST dcim/sites/`, `POST extras/journal-entries/` on the branch, a
  `PATCH` of the branch's `tags` and a `DELETE` of `n1`, and `main`'s changelog `count` did not
  move. *(2026-11-12)*
- **The example's token** read the same, on `main` and under the branch; made a journal entry of
  kind `info` on the branch, 201, its `kind` answered as `{value: info, …}`, the one row of the
  branch's entries by `?assigned_object_type=netbox_branching.branch&assigned_object_id=`; set the
  branch's `tags` to the tag `fylgja` by its id, answered as a row with its `slug`, and to `[]`,
  each 200, and read the branch by its name with no tag. It was refused 403 each of
  `POST dcim/sites/`, a `PATCH` of `n1`'s `description` and a `DELETE` of `n1`, and `n1` kept its
  description. The superuser deleted the entry after. *(2026-11-12)*
- **`account.ensure` over a file holding the two lines the environment gave** made nothing, the
  file's bytes unmoved, and each account's count of tokens by `?user_id=` was what it was before.
  *(2026-11-12)*

**After a purge**

- **`make netbox-down PURGE=1` exited 0 in 12.3 s** and left no container or volume labelled
  `com.docker.compose.project=fylgja-core-netbox`. **`make netbox-up` then exited 0 in 749.6 s**,
  and `local/.env` differed in one line, line 51, `FYLGJA_NETBOX_WRITE_TOKEN`. *(2026-11-12)*
- **`make netbox-seed` on that NetBox exited 0 in 29.3 s**: the seed's 34 lines each `made`, then
  each account, its permissions and a token `made` again, and `replaced` each of
  `FYLGJA_NETBOX_TOKEN` and `FYLGJA_ORCHESTRATOR_NETBOX_TOKEN`, the file at 53 lines, its lines 52
  and 53 changed and every other the same, mode 0600. Against the copy made before the purge,
  lines 51 to 53 differed, `FYLGJA_NETBOX_WRITE_TOKEN`, `FYLGJA_NETBOX_TOKEN` and
  `FYLGJA_ORCHESTRATOR_NETBOX_TOKEN`, and every other line was the same, lines 47 to 50 among
  them. **`make contract-netbox` then exited 0 in 152.8 s, 14 tests
  passed** (pytest's 151.37 s). The instance was left up and seeded, holding no branch, the users
  `admin`, `fylgja-reader` and `fylgja-orchestrator` and the six permissions. *(2026-11-12)*

Read on 2026-11-12 on the development instance, up and seeded with the two accounts, after the run
above: `make netbox-up` once more, with `local/.env` not loaded; the contract tests of the two
tokens through `pytest` and `make contract-netbox`, with it loaded; a script over
`netbox/seed/box.py` with the superuser's token on a scratch group `p9-read-group`, deleted after;
and the plugin's installed `netbox_branching/api/views.py`, read and not run. Each time is one
run's, by Python's clock. *(2026-11-12)*

**What `make netbox-up` prints of `local/.env`**

- **`make netbox-up` on the running instance exited 0 in 3.7 s**, its output, 48 lines, kept in a
  file of mode 0600 under `local/netbox/` and removed after. A Python child naming each of
  `local/.env`'s 35 variables whose value appeared in that output, with the value's length, named
  one: `FYLGJA_NETBOX_ADDRESS`, 21. *(2026-11-12)*

**A user's groups and permissions**

- **A user's row answers its `groups` and its `permissions` as rows**: a group's with
  `description`, `display`, `id`, `name` and `url`, a permission's with `actions`, `description`,
  `display`, `enabled`, `id`, `name`, `object_types` and `url`. `fylgja-reader`'s named
  `fylgja-reader` and `fylgja-reader-render`, and `fylgja-orchestrator`'s its four, each with
  `groups []`. The group made and set by `PATCH` as the reader's `groups` was answered in its row
  by its name; set `[]` again and deleted, the row's `groups` read `[]` and `?name=` of the group
  `count 0`. *(2026-11-12)*

**A branch's actions, and writes refused under a branch's header**

- **In the plugin's source**, `sync`, `merge`, `revert` and `archive` are each a `POST` to
  `plugins/branching/branches/<id>/<action>/`, taking `{commit}`, that refuses first where the
  user lacks `netbox_branching.sync_branch`, `merge_branch`, `revert_branch` or
  `archive_branch`, with `This user does not have permission to sync branches.` and its like;
  `recover`, of a branch stuck in a transitional status, asks `change_branch` alone. *(2026-11-12)*
- **The example's token was refused a branch's `sync`**: `POST .../sync/` with `{commit: false}`
  on the test's own `ready` branch answered 403 `You do not have permission to perform this
  action.`, NetBox's own words, not the plugin's sentence. *(2026-11-12)*
- **Under the test's own branch's header**, the reader's token was refused 403 each of
  `POST dcim/sites/`, `POST extras/journal-entries/` on the branch and a `DELETE` of `n1`, and the
  example's `POST dcim/sites/` and a `PATCH` and a `DELETE` of `n1`, the tests asserting the
  status alone, so that NetBox's words for these six were not read; `main`'s and the branch's
  changelogs counted after what they counted before, and no site of that name was listed under
  the header. *(2026-11-12)*
- **The four contract tests of the accounts passed** (pytest's 70.46 s); each test's own time
  was not read. A run of `make contract-netbox` before the sync's words were asserted as read
  exited 2 in 148.0 s, its output not kept; the module then run alone failed that one test, on
  those words. **`make contract-netbox` then exited 0 in 149.5 s, 14
  tests passed** (pytest's 148.21 s), no value of 16 characters or more of the environment's in
  its output. *(2026-11-12)*

Read on 2026-11-12 on the development instance, up and seeded with the two accounts, by a
throwaway script over `netbox/seed/box.py` and httpx 0.28.1: every write by the superuser's token
under the header of a branch `fylgja-contract-<8 hex>` the script made, which read `ready` 5.7 s
after its request, a wait over its create and its polls, and deleted after, its `DELETE` answering
in 3.10 s; every read by the reader's token, under that header but the reads of the tag, the
platform, the seeded devices and `main`'s changelog, made on `main` with no header; and the lookups
of the seed's site, device type and role, which the reader's account may not list, by the
superuser's token (a first run, refused 403 on `dcim/sites/` before it wrote anything, made and
deleted its branch the same way). Each time but the wait for `ready` is one request's, by Python's
monotonic clock, one run.
`main`'s changelog counted 122 rows before the second run and 124 after, its latest id 154 before
and 313 after; the branch's own changelog was not read. `seed.differences` then answered `[]`, and
no branch stood. *(2026-11-12)*

**Pages, filters and the shapes of rows**

- **A page of 100 is answered whole.** A device made under the header was given 120 interfaces by
  one `POST dcim/interfaces/` of a list of 120 bodies, answered with 120 rows in 19.15 s.
  `?device_id=<id>&limit=100` answered `count 120`, 100 results and a `next` of
  `/api/dcim/interfaces/?device_id=<id>&limit=100&offset=100` after NetBox's own address; with
  `&offset=100`, `count 120`, the 20 results `p100` to `p119`, no `next` and a `previous`.
  `limit=0` and `limit=5000` each answered the 120 on one page with no `next`, and no `limit` 50
  results and a `next` of `limit=50&offset=50`. Every interface under the header, by `limit=5000`
  and by `limit=0`, answered `count 135` and 135 results. `offset=120` and `offset=500` each
  answered `count 120`, no result and no `next`. *(2026-11-12)*
- **`?name=` on tags and on configuration contexts is exact and case-sensitive**: `fylgja`
  answered 1 tag, `Fylgja` and `FYLGJA` 0; `fylgja-probes` 1 context, `Fylgja-Probes` and
  `FYLGJA-PROBES` 0. *(2026-11-12)*
- **`?tag_id=` on devices is honoured**: the tag `fylgja`'s id answered `count 3`, `n1` to `n3`,
  each holding that id among its `tags`, where the unfiltered list under the header counted 6;
  `?tag=fylgja` answered the same three. An id no tag has is 400,
  `{"tag_id": ["Select a valid choice. 999999 is not one of the available choices."]}`.
  *(2026-11-12)*
- **`?id=` given twice answers the two objects**, on platforms and on cables; given with an id no
  object has beside one that exists, the one, `count 1`; that id alone, `count 0`.
  *(2026-11-12)*
- **`?device_id=` given twice on interfaces answers both devices' ports**: `count 10` for `n1` and
  `n2`, each row's `device` one of the two. An id no device has is 400,
  `{"device_id": ["Select a valid choice. 999999 is not one of the available choices."]}`, and so
  is the id of the device made under the header, asked with no header. *(2026-11-12)*
- **A parameter NetBox does not know is ignored**: `?nosuch=1` answered the whole list, the
  devices `count 6` and the interfaces `count 146`, as each counted unfiltered, and the
  interfaces' `next` carried `nosuch=1`. *(2026-11-12)*
- **A cable's representation**, read by its id (`GET dcim/cables/<id>/`), holds
  `a_terminations`, `b_terminations`, `bundle`, `color`, `comments`, `created`, `custom_fields`,
  `description`, `display`, `display_url`, `id`, `label`, `last_updated`, `length`, `length_unit`,
  `owner`, `profile`, `status`, `tags`, `tenant`, `type` and `url`. Made between two interfaces
  with no label, its `label` is `""`. Each side is a list of
  `{object, object_id, object_type}`, `object_type` `dcim.interface`, the `object` holding
  `_occupied`, `cable`, `description`, `device {id, url, display, name, description}`, `display`,
  which is the port's name, `id`, `name` and `url`. *(2026-11-12)*
- **A cable from an interface to a front port was taken**, the front port made with `rear_port`
  and `rear_port_position 1` of a rear port of one position: read by their ids, its B end's
  `object_type` is `dcim.frontport`, its `object` of the same members; the interface's
  `link_peers_type` read
  `dcim.frontport` and its `link_peers` the front port. **Two interfaces on one side were taken**:
  `a_terminations` two rows, and the B interface's `link_peers_type` `dcim.interface` and its
  `link_peers` both. **A cable with no B side is refused**: `b_terminations []`, and no
  `b_terminations` at all, are each 400
  `{"__all__": ["Must define A and B terminations when creating a new cable."]}`. *(2026-11-12)*
- **A device made with no name**, read by its id, reads `name: null` and `display`
  `Nokia 7220 IXR-D2L (<its id>)`. *(2026-11-12)*
- **A platform made with no manufacturer**, read by its id, reads `manufacturer: null`. Its
  members and the seeded platform's, read by its id, are `_depth`, `comments`, `config_template`,
  `created`, `custom_fields`,
  `description`, `device_count`, `display`, `display_url`, `id`, `last_updated`, `manufacturer`,
  `name`, `owner`, `parent`, `slug`, `tags`, `url` and `virtualmachine_count`: **no member names a
  version**, nor does any of a device's, `n1` read by its id, whose `platform` row holds `id`,
  `url`, `display`, `name`, `slug`, `description`, `device_count`, `virtualmachine_count` and
  `_depth`. *(2026-11-12)*
- **An interface's `type`**, each interface read by its id, reads
  `{value: virtual, label: Virtual}`,
  `{value: lag, label: Link Aggregation Group (LAG)}` and `{value: bridge, label: Bridge}` for
  those three types. *(2026-11-12)*

Read on 2026-11-12 on the development instance, up and seeded with the two accounts, by a
throwaway script run twice over `netbox/seed/box.py` and httpx 0.28.1, every request through a
transport that timed it with its body read: every read by the reader's token, on `main` with no
header but where a branch's header is named; every write by the superuser's token, under the header
of a branch `fylgja-contract-<8 hex>` the script made, which read `ready` 6.77 s and 5.8 s after
its request, waits over its create and its polls, and deleted after, its `DELETE` answering in
2.98 s and 2.89 s. Each time but the waits for `ready` is one request's, by Python's monotonic
clock. `main`'s changelog counted 124 rows before the first run and 128 after the second, its
latest id 313 before and 561 after; `seed.differences` then answered `[]`, and no branch stood.
Then through the reader's own transport, `readers/netbox/src/fylgja_netbox/transport.py`, in its
contract tier, whose branches and writes are the same `Box`'s with the superuser's token.
*(2026-11-12)*

**The reader's lists, by its token**

- **Each list the reader sends answered by the reader's token, none refused**, each with
  `limit=100&offset=0`: `extras/tags/?name=fylgja` `count 1`; `dcim/devices/?tag_id=<its id>`
  `count 3`, `n1` to `n3`; `dcim/platforms/?id=<theirs>` `count 1`, `SR Linux`; the interfaces by
  `?device_id=` given three times, `count 15` on one page with no `next`; `dcim/cables/?id=` given
  twice, `count 2`; and `plugins/branching/branches/?name=fylgja-contract-none` `count 0`.
  *(2026-11-12)*
- **The rows of those lists.** A tag's members are `color`, `created`, `description`, `display`,
  `display_url`, `id`, `last_updated`, `name`, `object_types`, `slug`, `tagged_items`, `url` and
  `weight`. A device's `tags` are rows of `color`, `display`, `display_url`, `id`, `name`, `slug`
  and `url`, each of the three holding the tag's id, and its `platform` a row of `_depth`,
  `description`, `device_count`, `display`, `id`, `name`, `slug`, `url` and
  `virtualmachine_count`. A platform's members are the nineteen its row read by its id holds,
  above, its `manufacturer` a row of `description`, `display`, `id`, `name`, `slug` and `url`,
  named `Nokia`. An interface's `device` is a row of `description`, `display`, `id`, `name` and
  `url`, its `type` of `label` and `value`, and its `cable` of `description`, `display`, `id`,
  `label` and `url` on the four ports cabled and `null` on the rest; `mgmt_only` was true on each
  device's `mgmt0` alone. A cable's members are the twenty-two its row read by its id holds,
  above, `label` `""`, each side one row of `object`, `object_id` and `object_type`, that
  `dcim.interface`, the `object` of `_occupied`, `cable`, `description`, `device`, `display`, `id`,
  `name` and `url`, its `display` its `name`. *(2026-11-12)*
- **A branch listed by its name** to the reader's token is one row of `comments`, `created`,
  `custom_fields`, `description`, `display`, `id`, `last_sync`, `last_updated`, `merged_by`,
  `merged_time`, `name`, `owner`, `schema_id`, `status`, `tags` and `url`, its `status`
  `{value: ready, label: Ready}`. *(2026-11-12)*
- **A header naming a `schema_id` no branch has is 400**: `X-NetBox-Branch: zzzzzzzz` on
  `dcim/devices/`, sent through `netbox/seed/box.py`'s `Box`, answered 400, and `Box` gave
  NetBox's words as `Invalid branch identifier`. `Box` takes the words from a JSON body's `detail`
  and from a body that is no JSON alike, so that run did not read the body's form or its content
  type. *(2026-11-12)*
- **An id no device has, asked by `?device_id=`, is 400 to the reader's token**, its `device_id`
  saying `Select a valid choice`, as the bullet "`?device_id=` given twice on interfaces" above
  records. *(2026-11-12)*
- **A page of 100 under a branch's header.** A device made under the header was given 120
  interfaces by one `POST dcim/interfaces/` of 120 bodies, answered in 18.20 s and 18.77 s;
  `?device_id=` with `limit=100` answered `count 120` and 100 results, and with `offset=100`
  `count 120`, 20 results and no `next`. `n2 ethernet-1/1` set `enabled: false` by a `PATCH` under
  the header read `false` under the header and `true` with none. *(2026-11-12)*
- **The reader's requests took** 0.07 s for `/api/status/`, 0.12 s the tag, 0.81 s the devices,
  0.18 s the platform, 0.70 s the fifteen interfaces, 1.11 s the two cables and 0.09 s and 0.24 s
  a branch by its name, in the second run; the page of 100 under the header 1.21 s and the page of
  20 after it 0.53 s. The slowest of the reader's was 1.04 s in the first run, the devices by their
  tag, and 1.21 s in the second, that page of 100. *(2026-11-12)*

**Through the reader's transport**

- **The reader's contract tier passed, 5 tests**: run alone by its path in 51.87 s and 51.50 s
  (pytest's), and in `make contract-netbox`, after `netbox/`'s 14 tests (154.84 s), in 50.82 s,
  the target exiting 0 in 209 s by the shell's clock. `/api/status/` named NetBox 4.7.5 and
  netbox-branching 1.2.3 to the reader's token; a token of the v2 shape NetBox never made was 403
  at `connect`; each of the fixture's lists was whole, its `count` that of the rows read; a branch
  of the test's own was listed by its name, `ready`, and read under its header; and 120 interfaces
  made on it were read whole in two requests of 100. No request of the reader's token was refused
  in these runs. `main`'s changelog counted 156 rows and latest id 1084 after `make
  contract-netbox`, and 160 and 1210 after the run alone; `seed.differences` answered `[]` after
  each, and no branch stood. *(2026-11-12)*

Read on 2026-11-12 on the development instance, up and seeded with the two accounts, by eight
throwaway scripts over `netbox/seed/box.py` and httpx 0.28.1: every write by the superuser's
token, the `sync` and the `merge` among them; every read the reader will send, the changelog's
and the renders' among them, by the reader's token, and where a row says so by the superuser's
too. `main` was written by hand in three ways alone: `n3 ethernet-1/10` set `enabled: false` and
back, once; a tag `fylgja-contract-<8 hex>` made and deleted; and the merge of the branch
`p9-read-merge`, of one tag `p9-read-merged`, deleted on `main` after. Every other write was a
branch's own, with no header (its create, `PATCH`, `sync`, `merge` and `DELETE`, and a journal
entry on it), or under the header of a branch `p9-read-sync`, `p9-read-merge` or
`fylgja-contract-<8 hex>` the script made, each read `ready` 5.6 s to 8.4 s after its script
started, and deleted after. Each time is
the script's, by Python's monotonic clock, one run. `main`'s changelog counted 160 rows and latest
id 1210 before the first script, 179 and 1230 in the fifth, and 186 and 1424 after the last;
`seed.differences` answered `[]` after each script, and no branch stood after the last.
*(2026-11-12)*

**What a branch reads of an edit of `main`**

- **A branch reads `main` as it stood when the branch was made.** With `p9-read-sync` `ready` and
  its changelog holding no row, `n3 ethernet-1/10` set `enabled: false` with no header added row
  1212, `dcim.interface` `update`, to `main`'s changelog and none to the branch's. Under the
  branch's header the interface read `enabled: true`, in `dcim/interfaces/?device_id=` and by its
  id, by each token; with no header `false`. `n3` rendered under the header, by the reader's token,
  the bytes it rendered there before the edit, 1,261, and with no header other bytes than before.
  The branch's `status` stayed `ready` and its `last_sync` as it was. *(2026-11-12)*

**A sync**

- **A sync adds no row to either changelog, and changes what the branch reads.** With a tag
  `fylgja-contract-<8 hex>` made on `main` (row 1216, `extras.tag` `create`, on `main`'s), the tag
  was listed by `?name=` on `main` and not under the branch's header. `POST
  plugins/branching/branches/<id>/sync/` with `{"commit": true}` answered a job, `status pending`,
  `name` `Sync branch`, `object_type` `netbox_branching.branch`, its members `completed`,
  `created`, `data`, `display`, `display_url`, `error`, `execution_time`, `id`, `interval`,
  `job_id`, `log_entries`, `name`, `notifications`, `object`, `object_id`, `object_type`,
  `queue_name`, `scheduled`, `started`, `status`, `url` and `user`. Read every 0.05 s by
  `core/jobs/<id>/`, the job was `pending`, `running`, then `completed` 0.73 s after the answer,
  with no error and no log entry. Read every 0.03 s, the branch's `status` went `ready`, `syncing`,
  then `ready` again, and its `last_sync`, which had read the time the branch was provisioned,
  then read the sync's. The reader's `extras/tags/?name=` under the header, read every 0.03 s,
  answered `count 0`, then 400 `Selected branch is not ready.` while the branch was `syncing`,
  then `count 1`. After it, neither the branch's changelog nor `main`'s held a row above the latest
  id each held before the sync, each token reading the branch's at `count 0`. *(2026-11-12)*
- **The edit of `main` above, synced**, in `p9-read-sync`: the sync's job answered `pending`, and
  1.54 s after the answer the reader's `dcim/interfaces/?device_id=` under the header read
  `n3 ethernet-1/10` `enabled: false`, the branch's `status` read `ready` at each poll, and its
  `last_sync` had moved. That script failed before it read the changelogs after the sync, on a
  query parameter of its own, and its clean-up then set the interface `enabled: true` on `main`
  (row 1213) and deleted the branch (row 1214, `netbox_branching.branch` `delete`). *(2026-11-12)*

**A merge**

- **A merge adds to `main`'s changelog a row of the object merged.** On `p9-read-merge`, the tag
  `p9-read-merged` made under the header added row 1220, `extras.tag` `create`, to the branch's
  changelog and none to `main`'s. `POST plugins/branching/branches/<id>/merge/` with
  `{"commit": true}` answered a job `pending` named `Merge branch`, `running`, then `completed`
  1.56 s after the answer, with no error. The branch's `status` went `ready`, `merging`, then
  `merged`, its `merged_time` and `merged_by` set at `merged` and its `last_sync` as it was. The
  reader's `extras/tags/?name=p9-read-merged` on `main`, read every 0.03 s, answered `count 0`,
  then `count 1`, nothing else. `main`'s changelog gained one row, 1221, `extras.tag` `create`, the
  branch's status changes none; the tag on `main` had the id it had under the header, 3.
  *(2026-11-12)*
- **A merged branch's header is refused, and the branch can be deleted.** Under the header of the
  `merged` branch `core/object-changes/` answered 400 `Selected branch is not ready.`, to each
  token. The tag deleted on `main` added row 1222, `extras.tag` `delete`; `DELETE` of the merged
  branch answered 2xx, `?name=p9-read-merge` then listed none, and `main`'s changelog gained row
  1223, `netbox_branching.branch` `delete`. *(2026-11-12)*

**The kinds of a changelog's rows**

- **What each write added**, each row's `changed_object_type` and `action`, read by
  `?id__gt=<the id before>&ordering=id` under each changelog after each write: a branch made and
  read `ready`, one row on `main`'s, `netbox_branching.branch` `create`; a journal entry on the
  branch object with no header, written, changed (`kind` and `comments`) and deleted, one row on
  `main`'s each, `extras.journalentry` `create`, `update` and `delete`, and none on the branch's;
  the branch's `PATCH` of `tags` to `[1]`, of `tags` to `[]` and of `description`, one row on
  `main`'s each, `netbox_branching.branch` `update`, and none on the branch's; a branch deleted,
  one on `main`'s, `netbox_branching.branch` `delete`, four times; a tag made under the header, one
  on the branch's, `extras.tag` `create`, and none on `main`'s; a tag made on `main`, one on
  `main`'s, `extras.tag` `create`; three interfaces made under the header, three on the branch's,
  `dcim.interface` `create`. No write added a row of another kind. *(2026-11-12)*
- **The ids of the two changelogs interleave, and no id was in both.** In one script `main`'s rows
  were 1224 to 1230, the branch's 1231 to 1236, and `main`'s next 1237. *(2026-11-12)*
- **A row's members** are `action` (`{value, label}`, `update` `Updated`), `changed_object`,
  `changed_object_id`, `changed_object_type`, a string of the form `<app>.<model>`
  (`netbox_branching.branch`), `display`, `display_url`, `id`, `message`, `object_repr`,
  `postchange_data`, `prechange_data`, `request_id`, `time`, `url`, `user` and `user_name`.
  *(2026-11-12)*

**The changelog's two requests**

- **`?limit=1&ordering=-id` answers the row of the highest id**, and so did `?limit=1` alone, under
  `main`'s changelog (`count 179`, id 1230) and a branch's (`count 6`, id 1236), by each token;
  the changelog listed whole by `ordering=id` held that id as its highest, its ids rising and
  distinct, and `?limit=5` alone answered the five highest, falling. *(2026-11-12)*
- **`?id__gt=<n>&ordering=id` is honoured**: it answered exactly the rows above `n` of the list
  read whole, rising, by each token, under `main`'s (`n` 106, 89 of 179) and the branch's (`n` 1234,
  2 of 6); with `n` the highest id, `count 0` and no result. *(2026-11-12)*

**An edit under a render**

- **In three runs no two loops that opened and closed on one id rendered different bytes.** On a branch, threads set
  `n1 ethernet-1/10`'s `enabled` back and forth under the header by the superuser's token while the
  script looped, by the reader's token, the branch changelog's latest id, a render of `n1` under
  the header with `Accept: text/plain`, and the latest id again, for 60 s. Every `PATCH` answered
  2xx and every render 200 `text/plain; charset=utf-8`. One thread: 50 `PATCH`es, the branch's
  changelog counting 50 rows, 44 loops, 7 closing on the id they opened on, no id two of those 7
  shared, and the 44 renders two distinct byte strings. Four
  threads: 88 `PATCH`es in 61.8 s, the branch's changelog counting 65 rows more, 48 loops, 7
  closing on their id, none shared. Ten threads: 102 in 65.1 s, the changelog counting 62 more,
  55 loops, 14 closing on their id, one id shared by two of them, which rendered the same bytes.
  In the last two runs every render was one of the two `n1` rendered, before the threads began,
  with the interface held `enabled: true` and `false`, which differed; and each loop that closed
  on its id rendered the bytes of the state the changelog's last `dcim.interface` row at or below
  that id records in its `postchange_data.enabled`, 7 of 7 and 14 of 14. *(2026-11-12)*

**An interface's type, in a list**

- **`dcim/interfaces/?device_id=` answers each type's value**: interfaces made on `n1` under a
  branch's header of the types `virtual`, `bridge` and `lag` were listed by the reader's token
  under the header with `type` `{value: virtual, label: Virtual}`, `{value: bridge, label:
  Bridge}` and `{value: lag, label: Link Aggregation Group (LAG)}`. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py`: every read by the reader's token, on `main` and under the header of a branch
`fylgja-contract-<8 hex>` the script made, on which the superuser's token made four tags, and
deleted after; `seed.differences` then answered `[]`, and no branch stood. *(2026-11-12)*

**An upper bound on the id**

- **`?id__lte=<n>` on `core/object-changes/` is honoured, and an unknown parameter is not.** On
  `main`, whose changelog counted 233 rows, latest id 1477, `?id__lte=141` answered `count 117`
  and 117 rows, ids 1 to 141, the rows at or below 141 of the list read whole; `?id__lt=141` 116,
  to 140; and `?id__nosuch=141` `count 233`, the whole list. Under the branch's header, whose
  changelog counted 4, ids 1478 to 1481, `?id__lte=1480` answered `count 3`, `?id__lt=1480` 2 and
  `?id__nosuch=1480` 4. Under each, `?id__lte=<n>&limit=1` answered the same `count`,
  `?id__lte=0` `count 0`, and `?id__gt=<n>&id__lte=<the highest>` the count of the rows between,
  116 and 1. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py` and httpx 0.28.1: every write by the superuser's token, under the header of a
branch `fylgja-contract-<8 hex>` the script made, which read `ready` 6.91 s after its request, a
wait over its create and its polls, and deleted after, its `DELETE` answering in 2.83 s; every
render by the reader's token under that header with `Accept: text/plain`, and one by the
superuser's where the bullet says so. Each render's time is one request's, by Python's monotonic
clock, one run. `main`'s changelog counted 256 rows, latest id 1506, before the script, and 258,
latest id 1517, after it; the branch's counted 0 before the script's writes and 9, latest id
1516, after them. `seed.differences` then answered `[]`, and no branch stood. *(2026-11-12)*

**A render of a template that reads the configuration context**

- **A key of an active context renders, and no key of the inactive `fylgja-probes` is
  defined.** With a context `p9-read-active` made under the header, `is_active: true`, no
  assignment and the data `{"p9_key": "p9-value"}`, and the template `fylgja-srlinux` set under
  the header to
  `key={{ p9_key }} probes={{ probes is defined }} probes_version={{ probes_version is defined }}{{ "\n" }}`,
  `n1` rendered 200 `text/plain; charset=utf-8`, `key=p9-value probes=False probes_version=False`
  and a newline, to the reader's token, and the same bytes to the superuser's. `fylgja-probes`,
  read by its name under the header, was `is_active false` with the keys `probes` and
  `probes_version`, and `n1`'s `config_context`, read by its id under the header, held the key
  `p9_key` alone. *(2026-11-12)*

**A template that renders nothing, and one that fails for one device**

- **A template that renders nothing answers 200 with no byte.** The template set under the header
  to `{# nothing #}`, read back as sent, rendered `n1` 200 `text/plain; charset=utf-8` with an
  empty body; set to `{{ "\n" }}`, read back as sent, 200 with the one byte of a newline; and set
  to `{{ "  \n\t" }}`, 200 with those four bytes. Each render answered in 0.40 s to 0.44 s.
  *(2026-11-12)*
- **A template that fails for one device refuses that device alone.** The template set under the
  header to `{% if device.name == "n2" %}{{ device.nosuch.x }}{% endif %}` before its own code,
  `n2` rendered 500 `text/plain; charset=utf-8`, 77 bytes,
  `UndefinedError: 'dcim.models.devices.Device object' has no attribute 'nosuch'`, and `n1` and
  `n3` 200, each the bytes it rendered before the template was set, 1,261. *(2026-11-12)*
- **A device whose platform has no template is 400.** A platform `p9-read-bare` of `Nokia` made
  under the header with no `config_template`, and a device on it of the seed's device type, role
  `fylgja` and site, rendered 400 `text/plain; charset=utf-8`, 54 bytes,
  `{'error': 'No config template found for this device.'}`. With the template's own code set
  again, `n1`, `n2` and `n3` rendered the bytes each rendered before the script's writes, 1,261,
  1,323 and 1,261, each ending in a newline; those three renders, before the writes, answered in
  0.94 s, 0.51 s and 0.48 s. *(2026-11-12)*

**A name NetBox holds unique**

- **In the installed source, read and not run**, a tag's `name` is `unique=True` in taggit's
  `TagBase`, which NetBox's `Tag` extends, and a branch's `name` is `unique=True` in the
  plugin's `Branch` (`netbox_branching/models/branches.py`). The reader does not rely on either.
  *(2026-11-12)*

**Through the reader's read**

- **The read's contract tests passed, 5**, `readers/netbox/tests/contract/test_read_contract.py`
  run alone by its path with `local/.env` loaded, in 68.95 s (pytest's), its slowest the cable
  made on a branch, 17.26 s. `main` read twice gave one document but for `observed_at`, of `n1`,
  `n2` and `n3` on `nokia_srlinux`, five interfaces each and two links, each `config` the
  `content` the superuser's `render-config` answered with `Accept: application/json`, and
  `source.changelog` `main`'s latest id; a branch with no change gave `main`'s id; a cable made
  under a branch's header gave three links there and two on `main`, `n1`'s and `n3`'s
  configurations moved and `n2`'s not; and the template of the active context, above, rendered
  each device's name, the key's value and `False`. With the renders sent under no header, the
  cable's test and the context's failed, 2 of 2, in 40.07 s. `main`'s changelog counted 268
  rows, latest id 1543, after the two runs; no branch stood. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py` and httpx 0.28.1. The superuser's token made a branch `fylgja-contract-<8 hex>`
and read it by its name until it was `ready`, 5.85 s after its request; looked up `n1` under the
branch's header; deleted the branch, its `DELETE` answering in 3.62 s; and then read
`seed.differences` and the list of branches. The reader's token rendered `n1` and listed the devices
under the branch's header, and read `main`'s changelog before and after. The branch's create, its
reads by name, its `DELETE`, `seed.differences`, the list of branches and both reads of `main`'s
changelog were sent with no header. Each time is one request's, by Python's monotonic clock, one
run. `main`'s changelog counted 268 rows, latest id 1543, before the script, and 270, latest id
1545, after it; `seed.differences` then answered `[]`, and no branch stood. *(2026-11-12)*

**A render under the header of a branch that is gone**

- **A render under the header of a deleted branch is 400 in `text/html`.** `n1`, rendered under
  the branch's header with `Accept: text/plain`, answered 200, 1,261 bytes, in 0.90 s; the branch
  deleted, the same request answered 400 `text/html; charset=utf-8` in 0.03 s, its body the 25
  bytes `Invalid branch identifier`. `dcim/devices/?tag_id=` under that header, with
  `Accept: application/json`, answered the same status, content type and body. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py` and httpx 0.28.1. The superuser's token made a branch `fylgja-contract-<8 hex>`
and read it by its name until it was `ready`, 5.87 s after its request; wrote the context's data and
looked up `n1` under the branch's header; deleted the branch, its `DELETE` answering in 3.16 s; and
then read `seed.differences` and the list of branches. The reader's token listed the context on
`main` and under the branch's header, read the branch's changelog and `n1` by its id under that
header, and read `main`'s changelog before and after. The branch's create, its reads by name, its
`DELETE`, `seed.differences`, the list of branches, the context's lists on `main` and both reads of
`main`'s changelog were sent with no header. Each time is one request's, by Python's monotonic
clock, one run. `main`'s changelog counted 294 rows, latest id 1579, before the script, and 296,
latest id 1582, after it; `seed.differences` then answered `[]`, and no branch stood.
*(2026-11-12)*

**The probes' context, read**

- **The seeded context, listed by its name, is the declaration the seed sent.**
  `extras/config-contexts/?name=fylgja-probes` with `limit=100&offset=0` answered the reader's token
  200 `application/json` in 0.43 s, `count 1` and no `next`, its row's members `cluster_groups`,
  `cluster_types`, `clusters`, `created`, `data`, `data_file`, `data_path`, `data_source`,
  `data_synced`, `description`, `device_types`, `display`, `display_url`, `id`, `is_active`,
  `last_updated`, `locations`, `name`, `owner`, `platforms`, `profile`, `regions`, `roles`,
  `site_groups`, `sites`, `tags`, `tenant_groups`, `tenants`, `url` and `weight`: `id 1`,
  `is_active false`, and `data` `netbox/seed/main.yaml`'s, `probes_version "1"` and the one probe
  `n1-loop`, each end naming `n1`. `?name=fylgja-contract-none` answered `count 0` and no result, in
  0.16 s. *(2026-11-12)*
- **Under a branch's header the context is `main`'s until the branch edits it, and its edit is the
  branch's alone.** Under the new branch's header the context listed `count 1`, of the same id and
  data, in 0.56 s. Its `data` sent by `PATCH` under the header with a second probe, answered in
  0.97 s, it listed both probes under the header, still `is_active false`, and the one on `main`; the
  branch's changelog went from `count 0` to one row, `extras.configcontext` `update`. `n1`, read by its
  id under the header, held no key in its `config_context`. *(2026-11-12)*
- **A context's name is unique, read in the installed source and not run**: `ConfigContext`'s `name`
  is `unique=True` in `extras/models/configs.py`. The reader does not rely on it. *(2026-11-12)*
- **Through the reader's read**: `readers/netbox/tests/contract/test_probes_contract.py` run alone by
  its path with `local/.env` loaded passed, 3, in 35.39 s (pytest's), its slowest the context edited
  on a branch, 12.04 s. `main` read twice with `netbox/seed/reader.yaml` gave `n1-loop` as
  `testdata/blueprint/three-node-probed.json` holds it, no fidelity row of source
  `extras.configcontext`, and one id both times; the context's data given a second probe under a
  branch's header read two probes there and one on `main`; and a document naming
  `fylgja-contract-none` was refused by `probe.context.absent`. With the read still refusing a
  document that names a context, the three failed, 3 of 3, in 10.08 s. **`make contract-netbox` then
  exited 0 in 378.2 s**, by Python's monotonic clock read in the same command before `make` and
  after it: `netbox/`'s tier 14 passed (pytest's 154.58 s) and the reader's 19 (pytest's 221.06 s).
  After it `seed.differences` answered `[]` and no branch stood. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py` and httpx 0.28.1, every request by the superuser's token, the `DELETE`s by a
plain httpx client so that their answers were read whole. Two branches `p9-read-delete` and
`p9-read-delete-2`, then a branch `fylgja-contract-<8 hex>`, were made, and each deleted once it
read `ready`. Each time is one request's, by Python's monotonic clock, one run. `main`'s changelog
counted 344 rows, latest id 1773, before the script, and 350, latest id 1784, after it;
`seed.differences` answered `[]` before it and after it, and no branch stood.
*(2026-11-12)*

**A branch deleted before it is `ready`**

- **A `DELETE` of a branch still provisioning is 500, and the branch stays.** `p9-read-delete`'s
  create answered in 0.16 s with `status new`, and its `GET` by id read `new` 0.25 s after the
  create's request; its `DELETE`, sent at once after, answered 500 `application/json` in 0.20 s,
  `{"error": "A branch in the provisioning status may not be deleted.", "exception":
  "AbortRequest", …}`, with NetBox's version and Python's: words that name provisioning, though
  the branch had been read `new` just before, so which status NetBox held at the `DELETE` was not
  read. `p9-read-delete-2`, read until it left `new`, read `provisioning` 0.31 s after its
  create's request, and its `DELETE` answered the same 500 and words in 0.29 s. After each, the
  branch was listed by its name and answered 200 by its id: `provisioning` at each of the first
  three reads, 0.4 s to 1.9 s after the `DELETE`, and `ready` at each of the last three, 26.7 s to
  28.2 s after it, the reads every 0.5 s with a request's time between; the reads between were not
  printed, so when it first read `ready` is not known closer than that. Once `ready`, each was
  deleted, and then listed none. *(2026-11-12)*

**A device's name, per site**

- **Two devices of one name, letter case aside, are refused on one site and taken on two.**
  Under the branch's header `n1` was renamed `N1` by a `PATCH`, answered with the name `N1`. A
  device `n1` made on `N1`'s site, `lab`, of the seed's device type, role and platform, was 400
  `{"__all__": ["Device name must be unique per site and tenant."]}`; made on a second site,
  `fc-second`, made under the header, it was taken, and the devices under the header held `N1` on
  `lab` and `n1` on `fc-second`. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, through `make contract-netbox` at
the commit `50dc852` and `make netbox-seed`, from a worktree against the main checkout's `local/`,
with it loaded. Each target's time is its whole, by Python's monotonic clock read in the same command
before `make` and after it, one run each. A Python child naming each `FYLGJA_*` variable whose value,
of 16 characters or more, was in a run's output named none, in either run. *(2026-11-12)*

**The reader's whole contract tier**

- **`make contract-netbox` exited 0 in 667.9 s, and again in 655.1 s**: `netbox/`'s tier 14 passed
  (pytest's 147.87 s, then 133.12 s) and the reader's 42 (pytest's 517.19 s, then 519.22 s), the
  test of every connection's requests last. After each run no branch stood, no tag but `fylgja` and
  no journal entry was listed, and `seed.differences` answered `[]`; `main`'s changelog counted 480
  rows, latest id 2241, after the first, and 552, latest id 2520, after the second. *(2026-11-12)*
- **`make netbox-seed` after the second run exited 0**, its 34 lines of the seed each `found` and
  the accounts' line `nothing written`, and `main`'s changelog counted 552 rows, latest id 2520, as
  before it. The reader read `main` with `netbox/seed/reader.yaml` to the blueprint id it read to
  before the second run, `02af0a2973c6ac5d…`, the first sixteen of its 64 hex digits. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, through `make contract-netbox` at
the commit `115e43a`, the tier's sweep waiting for a branch still provisioning, the same way: one
run, its time by Python's monotonic clock read in the same command before `make` and after it.
*(2026-11-12)*

- **`make contract-netbox` exited 0 in 705.3 s**: `netbox/`'s tier 14 passed (pytest's
  150.83 s) and the reader's 43 (pytest's 551.82 s), `-rA`'s summary listing
  `test_the_reader_wrote_nothing` last. No value of a `FYLGJA_*` variable of 16 characters or more
  was in its output. After it no branch stood, no tag but `fylgja` and no journal entry was listed,
  `seed.differences` answered `[]`, and `main`'s changelog counted 632 rows, latest id 2833; the
  reader read `main` with `netbox/seed/reader.yaml` to `02af0a2973c6ac5d…` before the run and
  after it. *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, by one more throwaway script over
`netbox/seed/box.py` and httpx 0.28.1, one run. The superuser's token made a branch
`fylgja-contract-<8 hex>`, read `ready` 5.62 s after its request, wrote under its header, and
deleted it, its `DELETE` answering in 2.58 s; the reader's token read under its header, and once on
`main`. `main`'s changelog counted 632 rows, latest id 2833, before the script, and 634, latest id
2839, after it; `seed.differences` answered `[]` before it and after it, and no branch stood.
*(2026-11-12)*

**A device in a virtual chassis**

- **`dcim/interfaces/?device_id=` of a device in a virtual chassis, its master or another
  member, answered that device's interfaces alone.** Under the branch's header a virtual chassis
  was made by `POST dcim/virtual-chassis/`, `n1` and `n2` were given it by a `PATCH` each, at
  positions 1 and 2, and `n1` was made its master by a `PATCH` of the chassis, which then read
  `member_count 2` and its master `n1`. To the reader's token, with `limit=100`, `n1`'s
  `?device_id=` answered `count 5` and five interfaces, each `n1`'s, before the chassis and after
  it; `n2`'s the same of `n2`'s, before and after; `n3`'s, in no chassis, `count 5`, each `n3`'s;
  and `?device_id=` given both members answered `count 10`. On `main` `n1`'s answered `count 5`.
  *(2026-11-12)*

Read on 2026-11-12 on the same instance, after the runs above, through `make contract-netbox` at
the commit `e97be39`, the same way: one run, its time by Python's monotonic clock read in the same
command before `make` and after it. *(2026-11-12)*

- **`make contract-netbox` exited 0 in 744.0 s**: `netbox/`'s tier 14 passed (pytest's
  153.31 s) and the reader's 45 (pytest's 587.75 s), none skipped, `-rA`'s summary listing
  `test_the_reader_wrote_nothing` last. No value of a `FYLGJA_*` variable of 16 characters or more
  was in its output. After it no branch stood, no tag but `fylgja` and no journal entry was listed,
  `seed.differences` answered `[]`, and `main`'s changelog counted 726 rows, latest id 3144.
  *(2026-11-12)*

Read on 2026-11-12 on the development instance, for phase 9's plan 3, up and seeded with the two
accounts, by eight throwaway scripts over `netbox/seed/box.py` and httpx 0.28.1, every request
through a transport that recorded its status, and by a session of a script's own signed in to
NetBox's pages as the superuser. The superuser's token made the branches `p9-read-a`, `p9-read-b`,
`p9-read-m` and `p9-read-m0`, the tags `p9-read-main`, `p9-read-x` and `p9-read-y` on `main` and
`p9-read-m` under `p9-read-m`'s header, a webhook and a disabled event rule, and sent the sync and
the merges; the example's token, `FYLGJA_ORCHESTRATOR_NETBOX_TOKEN`, wrote every journal entry and
every `PATCH` of a branch's `tags`; each bullet names the token of each request. No seeded object
of `main` was written: `main` was moved by the tag `p9-read-main`. Each branch was deleted once it
was `ready` or merged, and the tags, the webhook and the rule after; each time is one run's, by
Python's monotonic clock. `main`'s changelog counted 726 rows, latest id 3144, before the first
script, and 782, latest id 3201, after the clean-up. No branch then stood, no tag but `fylgja` and
no journal entry, webhook or event rule was listed, `seed.differences` answered `[]`, and `make
netbox-seed` exited 0, its 34 lines of the seed each `found` and the accounts' line `nothing
written`. *(2026-11-12)*

**A branch behind `main`**

- **No member of a branch, and no route of the plugin's API, says that it is behind `main`.**
  `p9-read-a` read `ready` 6.4 s after its request, its `last_sync` 6.1 s after its `created`, a
  derivation. The tag `p9-read-main` made on `main` by the superuser's token (201; row 3146,
  `extras.tag` `create`) moved none of the branch's sixteen members, read by its id.
  `GET plugins/branching/` answered four routes, `branches`, `branch-events`, `branchable-models`
  and `changes`, to each token. To the superuser's token, `changes/?branch_id=<id>` and
  `changes/?branch=<schema_id>` answered `count 0` before `main` moved, after it and after a sync;
  `branch-events/?branch_id=<id>` one row, `type provisioned`, its `time` 12 ms after `last_sync`, a
  derivation, before `main` moved and after it, and a second, `type synced`, after the sync. The
  example's token was refused 403 `You do not have permission to perform this action.` on
  `changes/` by either filter and on `branch-events/`. *(2026-11-12)*
- **`plugins/branching/branchable-models/`** answered 200 to the superuser's token and to the
  example's, a list of 120 rows of `app_label`, `model`, `verbose_name` and
  `verbose_name_plural`, `extras.journalentry` and `extras.tag` among them and
  `netbox_branching.branch` not. In the plugin's installed source, read and not run,
  `Branch.get_unsynced_changes`, what a sync takes, is `main`'s changelog rows of a branchable kind
  whose `time` is later than the branch's `last_sync`, or its `created` where that is null.
  *(2026-11-12)*
- **`?time__gt=` on `core/object-changes/` is not honoured, and `?time_after=` is, counting the
  row of that very time.** To each of the superuser's token and the example's,
  `?time__gt=<last_sync>&limit=1` answered the whole changelog's `count`, 727, as did
  `?time__nosuch=`; `?time_after=<last_sync>` answered `count 0` before `main` moved and `count 1`,
  row 3146, after it, the rows of a later `time` in the list read by `id__gt` and compared in code.
  Given row 3146's own `time`, `time_after` counted that row and the five after it, and one
  microsecond later the five; `time_before` of that time counted 728, and the two together the one
  row. `?time=` and `?time__gte=` were each ignored, the whole list; `+00:00` in place of `Z`
  answered as `Z`; and `time_after=not-a-time` was 400 `{"time": ["Enter a valid date/time."]}`. In
  NetBox's installed source, read and not run, the changelog's `time` filter is a
  `DateTimeFromToRangeFilter`. *(2026-11-12)*
- **`?changed_object_type_id__n=` leaves a kind out, and `?changed_object_type__n=` keeps it.**
  `core/object-types/?app_label=extras&model=journalentry` and
  `?app_label=netbox_branching&model=branch` answered 200, `count 1`, ids 128 and 168, to the
  superuser's token and to the example's, whose account holds no grant on `core.objecttype`.
  `?changed_object_type_id=128` listed `extras.journalentry` rows alone and `=168`
  `netbox_branching.branch` rows alone. With the changelog at 727 rows,
  `?changed_object_type_id__n=128&changed_object_type_id__n=168` answered `count 94`;
  `?changed_object_type=extras.journalentry&changed_object_type=netbox_branching.branch` 633, and
  `?changed_object_type__n=` of the same two 633 too, the rows of those two kinds. `OPTIONS
  core/object-changes/` answered `name`, `description`, `renders` and `parses`, and no filter.
  The example's token was answered each as the superuser's. *(2026-11-12)*
- **What each write did to the count.** With `T` the branch's `last_sync`,
  `?time_after=T&changed_object_type_id__n=128&changed_object_type_id__n=168&limit=1`, by the
  example's token, read 0 before `main` moved; 1 after the tag on `main`; 1 after the example's
  journal entry on the branch, a mark in form (row 3147, `extras.journalentry` `create`), where
  `time_after` alone read 2; 3 after the two tags more made on `main`; and 3 after the example's
  `PATCH` of the branch's `tags` to one tag and then to `[]` (rows 3150 and 3151,
  `netbox_branching.branch` `update`), where `time_after` alone read 6. Each count was that of the
  rows of a later `time` in the list read whole and compared in code, less those two kinds.
  *(2026-11-12)*
- **After a sync the count is 0 from the new `last_sync`.** The superuser's `POST .../sync/` with
  `{"commit": true}` answered 200, a job `pending` named `Sync branch`; read every 0.05 s, the
  branch went `ready`, `syncing` at 0.21 s and `ready` at 1.47 s, and the job read `completed`,
  as the earlier run's "A sync" read and in agreement with it. Across it `last_sync` and
  `last_updated` moved, and no other member. With `T` the new `last_sync`, the count and
  `time_after` alone each read 0, and the list read whole held no row of a later `time`; `main`'s
  changelog counted 733 rows, latest id 3151, before the sync and after it; and `p9-read-main`
  was listed under the branch's header. *(2026-11-12)*

**A branch not yet `ready`, and a merged one**

- **A branch is listed by its name at once, and the example's writes to it are taken while it is
  provisioned.** The superuser's `POST branches/ {name}` answered 201, `status new`, in 0.18 s. By
  the example's token, from the request: `?name=p9-read-b` at 0.33 s answered `count 1`, `new`; a
  `PATCH` of its `tags` to one tag at 0.54 s 200, with that tag and `status provisioning`; and a
  journal entry on it at 0.80 s 201. Read every 0.1 s by `?name=`, the branch read `provisioning`
  until `ready` at 6.13 s, and then held the tag and the entry, which the example's token listed,
  `count 1`. *(2026-11-12)*
- **A merged branch is listed, and the example's writes to it are taken.** `p9-read-m`, holding a
  tag made under its header and an entry the example's token wrote, was merged by the superuser's
  `POST .../merge/ {"commit": true}`: 200, a job `pending` named `Merge branch`; the branch read
  `merging` at 0.34 s and `merged` at 1.44 s, `merged_time` and `merged_by` (`admin`) set, the job
  `completed`, and the tag was listed on `main`, in agreement with the earlier run's "A merge".
  Merged, to the example's token: `?name=p9-read-m`
  200, `count 1`, `status {value: merged, label: Merged}`; its entries listed, 200, the one; an
  entry written on it, 201; and its `tags` set to one tag and then to `[]`, 200 each, the answer's
  `status` `merged` each time. The tag deleted on `main` by the superuser's token answered 204, and
  the merged branch's `DELETE` 204, in agreement with the earlier run's "A merged branch's header
  is refused, and the branch can be deleted", whose refusal of a merged branch's header was not
  read again here. *(2026-11-12)*
- **Deleting a branch deletes its journal entries.** After `p9-read-m`'s `DELETE` its entries
  listed by `assigned_object_id` counted 0, and its two answered 404 by their ids; once the four
  branches were deleted, each of the eleven entries made on them answered 404 by its id, and the
  list of every journal entry counted 0. *(2026-11-12)*
- **A branch with no change does not merge.** `p9-read-m0`, `ready` with nothing made under its
  header, was given the same `merge`: 200, a job `pending`, then `running` and `completed` 0.69 s
  after the answer, with no error and no log entry; the branch read `ready` at each poll and its
  `merged_time` null, and its `DELETE` answered 204. *(2026-11-12)*

**The example's account at a branch's tags and journal**

- **A branch's `tags` are taken by slug, by name and by id.** By the example's token, on
  `p9-read-a` holding `p9-read-x`: a `PATCH` of `tags` to `[{"slug": "p9-read-x"}, {"slug":
  "p9-read-y"}]` answered 200 with both, each a row of `color`, `display`, `display_url`, `id`,
  `name`, `slug` and `url`; then to `[{"slug": "p9-read-x"}]` 200 with `p9-read-x` alone, and the
  branch read by its id held `p9-read-x`. Rows of `{"name"}`, and the tags' ids, were answered the
  same. *(2026-11-12)*
- **A branch's entries, two a page.** Six entries on the branch, the example's own, written one
  after the other, listed by its token with
  `?assigned_object_type=netbox_branching.branch&assigned_object_id=<id>&ordering=created&limit=2`,
  answered `count 6` at offsets 0, 2 and 4, two rows each, the six in the order written and their
  ids rising; offset 6 answered `count 6` and no row. The answer's `next` at offset 0 was
  `/api/extras/journal-entries/` after NetBox's own address, its query the list's own four
  parameters with `limit=2` and `offset=2`; at offset 2 the same with `offset=4`; and at offsets 4
  and 6 none. A page of 100 answered the six in the same order. An entry's members are
  `assigned_object`, `assigned_object_id`, `assigned_object_type`, `comments`, `created`,
  `created_by`, `custom_fields`, `display`, `display_url`, `id`, `kind`, `last_updated`, `tags` and
  `url`; **`created_by` is the writer's user id**, an integer, that of
  `fylgja-orchestrator`, and not a row. *(2026-11-12)*
- **The example's account may not change or delete an entry**: its `PATCH` of an entry's
  `comments` and its `DELETE` of the entry were each 403 `You do not have permission to perform
  this action.`, and the entry read as written. *(2026-11-12)*

**A webhook, to each account**

- **Neither lesser account reads a webhook or an event rule by its list or by its id**; both read
  a webhook's rows of `main`'s changelog, its headers in them (read on 2026-11-13 below). The
  superuser's token made a
  webhook with `additional_headers` `X-P3: not-a-secret` and a `secret`, and an event rule naming
  it, `enabled: false`, 201 each. To the example's token and to the reader's, `GET
  extras/webhooks/`, the webhook by its id, `extras/event-rules/` and the rule by its id were each
  403 `You do not have permission to perform this action.`, no body holding `X-P3`,
  `additional_headers` or `secret`. To the superuser's, each was 200: the webhook's list and its
  row held the header line and **the `secret` member with the value written**, compared in code and
  not printed, and the rule's held neither. *(2026-11-12)*

**A report as a journal entry**

- **A report is kept byte for byte.** `render(drafts.failed_at_four(), limit=None)`'s summary, an
  empty line and its detail, 2,062 bytes in 39 lines, posted by the example's token as an entry of
  kind `danger` on the branch, answered 201; the create's answer, the entry read by its id and its
  row in the branch's list each held `comments` equal to the text sent. *(2026-11-12)*
- **NetBox renders it as Markdown, but its lists.** Signed in as the superuser, the entry's page
  (`/extras/journal-entries/<id>/`) and the branch's `journal` tab
  (`/plugins/branching/branches/<id>/journal/`) each answered 200 and held the whole report, its
  last line's ids among it, in a `rendered-markdown` element: the heading as `<h2>`, the table as a
  `<table>` of a header row and five rows of five cells, `**failed**` and each bold line as
  `<strong>`, and each id in backticks as `<code>`. **The lists are shown as text**: under each of
  `What failed`, `Every finding`, `Approximations` and `Stages`, whose list follows its bold line
  with no empty line between, the bold line and the items rendered as one paragraph, the items'
  `- ` and `1. ` as text, and neither page held an `<li>`. An entry of the same form with an empty
  line before each list rendered a `<ul>` and an `<ol>`, an `<li>` an item. Neither page cut the
  report. *(2026-11-12)*

Read on 2026-11-12 on the development instance, for phase 9's plan 3, up and seeded with the two
accounts, under Docker 29.8.1: a Prefect 3.9.2 server on the Docker bridge's gateway at a free port
and a runner serving one probe flow as `twin-rehearse/main` (under "Prefect 3.9.2" above); a
listener of the reading's own on the bridge's gateway, which answered 200 and kept each request's
method, path, header names and body; and throwaway scripts over `netbox/seed/box.py` and httpx
0.28.1. The superuser's token made the tag `p3-rehearse`, limited by `object_types` to
`netbox_branching.branch`; the branch `p9-read-c`, `ready` 5.7 s after its request; a webhook,
`POST`, `http_content_type: application/json`, the `body_template`
`{"parameters": {"branch": "{{ data.name }}"}}` and `additional_headers` the one line
`Authorization: Basic <base64 of Prefect's basic auth>`, built from `local/.env` in the script and
never printed; and an event rule on `netbox_branching.branch` for `object_updated`, its `conditions`
`{"and": [{"attr": "tags.slug", "value": "p3-rehearse", "op": "contains"}]}`, its action that
webhook. The superuser's token set the tag on the branch and took it off, by a `PATCH` of its
`tags`, and pointed the webhook at each address by a `PATCH` of its `payload_url`; the probe's flow
took the tag off by the example's token. Times are the scripts' UTC clock, the listener's, Prefect's
state timestamps and NetBox's background tasks'; each timing is one run unless a range is given.
Afterwards the rule, the webhook and the tag were deleted, each answering 404 by its id after, the
branch, listed no more by its name, and the four failed background tasks below; no branch then
stood, no tag but `fylgja` and no journal entry, webhook or event rule was listed, the queues
counted no failed job, as before the first failure, and `seed.differences` answered `[]`.
*(2026-11-12)*

**The worker reaching the host**

- **`host.docker.internal` is the bridge's gateway in the worker, and Prefect answers it there.** In
  `netbox-worker` as it ran, `getent hosts host.docker.internal` answered the bridge's gateway, exit
  0. By the worker's own Python (`/opt/netbox/venv/bin/python`, `urllib.request`), `/api/health` at
  `host.docker.internal:<the port>` answered 200 `true` in 0.119 s, and `/api/version` with no
  credential 401 `{"exception_message":"Unauthorized"}`. *(2026-11-12)*

**What the worker sends, and where NetBox keeps the answer**

- **The request as sent.** With the webhook's `payload_url` the listener's, `host.docker.internal`
  at its port with the path `/api/deployments/<id>/create_flow_run`, each setting of the tag sent
  one request, twice: `POST` of that path, `HTTP/1.1`, the headers `Host`, `Accept-Encoding`,
  `User-Agent` (`python-urllib3/2.8.0`), `Content-Type` (`application/json`), `Authorization` and
  `Content-Length`, in that order and no other, `Authorization` equal to the line given (compared in
  code); the body the 39 bytes `{"parameters": {"branch": "p9-read-c"}}`. It arrived 1.251 s and
  0.935 s after the `PATCH` was sent. *(2026-11-12)*
- **Each sending is a background task of the worker's**, `extras.webhooks.send_webhook` on the queue
  `default`, the worker's log naming its event (`event_rule=<EventRule: p3-read-rule>`,
  `event_type='object_updated'`) at its start and, where the receiver answered 2xx,
  `Successfully completed … job in 0:00:00.7…s`, 0.71 to 0.80 s over six. Where it succeeded the log
  held no URL. Where Prefect answered 404 it held Prefect's words and the status, and no URL; where
  the connection was refused or timed out, the URL. No log line held the basic auth, its base64 or
  its password, by a scan in code. In NetBox's installed source, read and not run, the line
  `Sending <method> request to <url>` is `logger.info`, and the request's parameters, its headers
  among them, `logger.debug`. *(2026-11-12)*
- **What the receiver answered is the task's, and not a job's.**
  `GET core/background-tasks/<task id>/` by the superuser's token answered `status` `finished`,
  `result` `Status 201 returned, webhook successfully processed.`, `timeout 300`, and `created_at`,
  `enqueued_at`, `started_at` and `ended_at`; the worker logged `result is kept for 500 seconds`. A
  failed one read `status failed` and `result` null, its words in the worker's log alone, and
  `core/background-queues/` counted it under `failed_jobs`. `core/jobs/` held no row of a webhook,
  its rows of those minutes `Provision branch` and `Search cache update`, and
  `core/background-tasks/` listed none, with `?queue=default`, `?status=failed` or neither. No
  task's representation held the basic auth, its base64 or the word `additional_headers`, compared
  in code. `POST core/background-tasks/<task id>/delete/` answered 2xx with no body; the task by its
  id then answered 500. `core/background-workers/` counted one worker, of the queues `high`,
  `default` and `low`. *(2026-11-12)*

**The tag starting Prefect's deployment**

- **One setting of the tag is one flow run, the branch its parameter.** With the webhook at
  Prefect's `create_flow_run` for `twin-rehearse/main`, each setting's task read
  `Status 201 returned`, and Prefect made one run, `parameters` `{"branch": "p9-read-c"}`, its
  `created` 0.967 s to 1.027 s after the `PATCH`'s send, over four settings. Its states, from that
  send: `Scheduled` within a millisecond of the `created`, `Pending` at 2.67 s to 8.01 s,
  `Submitting` 0.05 s to 0.06 s after it (derivations), `Running` at 5.31 s to 10.71 s and
  `Completed` at 5.68 s to 11.23 s. *(2026-11-12)*
- **The flow's own untagging starts nothing, in the 60 s watched with the webhook at Prefect and the
  30 s after the run's end with it at the listener.** The probe's flow, given the example's token,
  set the branch's `tags` to the rest of its tags by slug, here `[]`, at its start, answered 200 in
  0.13 s to 0.18 s, four times. Set once, the tag started one run, and 60 s on Prefect listed that
  one run more for the deployment; the worker logged one task of the webhook. With the webhook back
  at the listener, the tag set (one request received), a run created from the host by the same body
  untagged the branch, and the listener received nothing from that create to 30 s after the run's
  end. The branch's `description` then edited untagged sent nothing in 20 s, and the tag set again
  made one run more, which untagged it. *(2026-11-12)*
- **A deployment the server no longer holds.** With the webhook naming the id of a deployment whose
  home had been removed, the setting's task failed 0.71 s after its start (a derivation), the worker
  logging `Request failed; response status 404: b'{"detail":"Deployment not found"}'` and
  `requests.exceptions.RequestException: Status 404 returned with content '…'`,
  `webhook FAILED to process.`; no run was made, and the branch kept its tag and gained no journal
  entry. *(2026-11-12)*

**A receiver that does not answer**

- **A port nothing listens on**, of the bridge's gateway: the setting's task failed 0.729 s after
  its start (a derivation, from its `started_at` and `ended_at`), the worker logging the traceback
  to `requests.exceptions.ConnectionError`,
  `Failed to establish a new connection: [Errno 111] Connection refused`. **`192.0.2.1`**: the task
  failed 60.552 s after its start (a derivation), the worker logging
  `Request to http://192.0.2.1:<port>/api/deployments/<id>/create_flow_run`
  `timed out after 60 seconds` and `requests.exceptions.ConnectTimeout: … (connect timeout=60)`. For
  each, in the 120 s watched the worker logged that one task of the webhook and nothing was sent
  again; the task read `status failed`; and the branch kept its tag and gained no journal entry. The
  webhook's `timeout` member read `null`; in NetBox's installed source, read and not run, the
  request's timeout is that member where it is set and `WEBHOOK_DEFAULT_TIMEOUT`, 60 by default,
  where not, and `RQ_RETRY_MAX` is 0 by default. *(2026-11-12)*
- **A setting after a lost one is sent at once where the first has ended, and behind it where it has
  not.** The address restored after the 120 s, the tag taken off and set again: its run's `created`
  0.978 s after the `PATCH`. With the webhook at `192.0.2.1`, the tag set; 10.22 s on, the tag taken
  off; the address restored; and 10.53 s after the first setting the tag set again: the second
  setting's run's `created` was 51.873 s after it and 62.403 s after the first setting, the worker
  logging the second task's start in the second it logged the first's timeout. *(2026-11-12)*

Read on 2026-11-13 on the development instance, for phase 9's plan 3's Task 7, up and seeded with
the two accounts, under Docker 29.8.1, through the make targets of that task at `f43b8d6`, on a tree
that differed from it in one line of a test, run from its worktree with `local/.env` loaded:
`make orchestrator-env SOURCE=netbox`, a core on the local
driver with a new store and no twin, `make prefect-up` on port 4200 of the bridge's gateway under
the `local/prefect/` an earlier run had used, `make orchestrator-serve SOURCE=netbox`, `make
netbox-hook` and `make netbox-change`; then, with the core stopped by its pid so that no twin could
be made, the tag set by a throwaway script over `netbox/seed/box.py` with the superuser's token, as
`change.py --tag` sets it. Times are the scripts' clock and Prefect's state timestamps; each timing
is one run. Afterwards the runner, Prefect and the core were stopped by their pids, the flow run was
deleted from Prefect (404 by its id after), and the branch was deleted (404 by its id after); the
tag `fylgja-rehearse`, its event rule and its webhook were left, as `make netbox-hook` installs them;
no branch and no journal entry was listed, the queues counted no failed job, and
`seed.differences` answered `[]`. *(2026-11-13)*

- **Port 4200 itself, from the worker.** In `netbox-worker` as it ran, `getent hosts
  host.docker.internal` answered the bridge's gateway, and by the worker's own Python
  (`urllib.request`), `/api/health` at `host.docker.internal:4200` answered 200 `true` in 0.045 s
  and `/api/version` with no credential 401 `{"exception_message":"Unauthorized"}`. *(2026-11-13)*
- **The trigger as `make netbox-hook` writes it, read back.** Its first run made the tag, the
  webhook and the rule; the superuser's read of the webhook answered `payload_url` naming the id
  `GET /api/deployments/name/twin-rehearse/main` answered, `http_method` `POST`,
  `http_content_type` `application/json`, the `body_template` as written, and `additional_headers`
  equal to the line written (compared in code). The rule read `event_types` `["object_updated"]`,
  `object_types` `["netbox_branching.branch"]`, `enabled` true, its `conditions` equal to those
  written, `action_object_type` `extras.webhook` and `action_object_id` the webhook's id, and
  `action_type` as the row `{"value": "webhook", "label": "Webhook"}`; the tag read `object_types`
  `["netbox_branching.branch"]`. The second run found all three and wrote the webhook's address and
  header again, and what it read back before was the same, so it said nothing made or changed.
  *(2026-11-13)*
- **The change built and marked, twice.** `make netbox-change` exited 0 in 24.2 s, the branch made,
  its two steps written under its header and each marked by `stage mark` through `edge_dev.py run`;
  `stage list --branch third-link` then answered `main`, `third-link`, `n1-address` and `head`, and
  `stage plan --branch third-link` exited 0 in 12.2 s, `Plan: 4 of 4 stages build`. Run again, it
  deleted the branch, `ready`, which a read by its name straight after the `DELETE` listed no more,
  and built it again in 26.2 s; the branch then held two journal entries, the new build's two marks,
  and the earlier build's were gone with the earlier branch. Each mark of the second build named
  the same blueprint id as the first build's of its label. *(2026-11-13)*
- **The installed trigger starts the rehearsal's own flow run.** The tag set on `third-link` by a
  `PATCH` of its `tags`, answered in 0.214 s: Prefect made one run of `twin-rehearse/main`,
  `parameters` `{"branch": "third-link"}`, its `created` 0.982 s after the `PATCH`'s send (a
  derivation); its states, from that send, `Scheduled` at +0.981 s, `Pending` at +1.265 s and
  +1.313 s, `Running` at +4.210 s and `Completed` at +5.130 s. The worker logged one task of the
  webhook, `event_rule=<EventRule: fylgja-rehearse>`, completed. The flow took the tag off the
  branch, which then held no tag, and filed one journal entry more, of kind `warning`, beginning
  `## Not rehearsed: the core could not be used`, the runner logging `report: posted`. 30 s after the
  run's end, Prefect listed that one run since the `PATCH`. No output of the run, the runner's log,
  Prefect's log or the worker's held the basic auth, its base64, its password or a token, by a scan
  in code of 50 files, 122,391 characters. *(2026-11-13)*

Read on 2026-11-13 on the same instance, for phase 9's plan 3's Task 7's first round of fixes,
by throwaway scripts over httpx 0.28.1 and `netbox/seed/box.py`, each of the three tokens and the
basic auth loaded from `local/.env` in the script's own process and every value compared there and
never printed; and `make netbox-hook` at `f43b8d6` and with this round's fix of
`netbox/seed/hook.py`, `make prefect-up` running for the deployment's id, while the branch
`p9-read-45dba99b`, made and read `ready`, stood. A count is the example source's own
(`NetBoxSource._gained` with the example's token, the filter `stage.main.gained` counts with, from
the branch's `last_sync`). Afterwards the branch was deleted, listed by its name no more, and
Prefect stopped; the rule read as `make netbox-hook` installs it, and `seed.differences` answered
`[]`. *(2026-11-13)*

- **A webhook's rows of `main`'s changelog hold its headers, to either lesser account.**
  `GET core/object-changes/?changed_object_type_id=<extras.webhook's id>` answered 200 to the
  reader's token, to the example's and to the superuser's, the same 13 rows to each, by id, action,
  object and members: the creates, updates and deletes of the three webhooks made on 2026-11-12
  and 2026-11-13. Each row's `prechange_data` and `postchange_data`, but a create's before and a
  delete's after, which were empty, held the members `additional_headers`, `body_template`,
  `ca_file_path`, `custom_fields`, `description`, `http_content_type`, `http_method`, `name`,
  `owner`, `payload_url`, `secret`, `ssl_verification`, `tags` and `timeout`. `additional_headers`
  was there in each and not masked, 73 characters where it was the basic auth's line; `secret` was
  there and not masked, 28 characters where one had been set and empty elsewhere. 11 of the 13
  rows held `FYLGJA_ORCHESTRATOR_AUTH`'s value, its base64 or its password, compared in code, to
  each of the three tokens: those of the webhook Task 2's reading made with it, and the create of
  `fylgja-rehearse`; the two of the webhook whose header was `X-P3: not-a-secret` held none. The
  event rules' 5 rows answered alike to each token, with no `additional_headers`, and held none of
  it. *(2026-11-13)*
- **A `PATCH` that changes nothing added no row.** `make netbox-hook` at `f43b8d6`, which sends
  the webhook's `payload_url` and `additional_headers` again as they stand, added no row to
  `main`'s changelog, and the count for the branch read 0. The webhook `fylgja-rehearse` held one
  row, its create, after the second run of that target in the readings above had sent the same.
  With the fix, which sends nothing where everything stands as it should, the target added no row.
  *(2026-11-13)*
- **A rule's change is counted as a change of `main`.** The rule's `enabled` set to false by the
  superuser's `PATCH` added one row, `extras.eventrule` `update` by `admin`, and the count for the
  branch read 1. `make netbox-hook` with the fix then said `wrote the event rule
  fylgja-rehearse's enabled anew`, one row more of the same kind, and the count read 2; run once
  more, it said nothing made or changed, added no row, and the count stayed 2. *(2026-11-13)*

Read on 2026-11-13 on the development instance, for phase 9's plan 3's Task 8, up and seeded with
the two accounts and the trigger `make netbox-hook` installed, under Docker 29.8.1, through the
example's NetBox contract tier, `orchestrator/tests/contract_netbox/`, run from its worktree with
`local/.env` loaded: the source with the example's token over a core of the module's own on the
fake runtime on loopback, every set-up write `netbox/seed/box.py`'s with the superuser's token,
each branch `fylgja-contract-<8 hex>` deleted at its test's end; and, for the trigger, a Prefect
3.9.2 server of the module's own on the Docker bridge's gateway at a free port under a new home, a
runner of the source `netbox` given that core, and `netbox/seed/hook.py` run as a child with that
server's API and `host.docker.internal:<its port>`. Times are the tests' clock, NetBox's `created`
and Prefect's timestamps. Where three values are given they are, in order, a run of that test's
module alone and two whole runs of the tier, the second through `make contract-netbox`; the
others are one run's. Afterwards no branch
stood and no journal entry, scratch tag, webhook or event rule was listed; the installed webhook
read its `payload_url` and `additional_headers` as before the module, written back by the
superuser's `PATCH`, its header equal to the line of `FYLGJA_ORCHESTRATOR_AUTH` (compared in code)
and its id that of `local/prefect/`'s deployment; the queues counted no failed job; nothing listened
on 4200 or on the module's port; and `seed.differences` answered `[]`. *(2026-11-13)*

- **A branch asked at once after its `POST` is `new` to the source**: `change` refused it
  `branch <name> is new, and only a ready branch is rehearsed`, in each of three runs. A branch
  holding a tag made under its header, merged by the superuser, read `merged`, and `change` refused
  it by that status; the tag the merge took to `main` was deleted there. *(2026-11-13)*
- **Each step marked is read back to its own state.** The change's two steps written under the
  branch's header and each marked by the source: each entry read kind `info`, `created_by` the
  example's user id, its `comments` `mark_text` of the label, the id the core gave and the
  `observed_at` the core's copy of the blueprint holds; the stages read `main`, `third-link`,
  `n1-address` and `head`, each to a blueprint with no error, `main`'s id another than the first
  mark's, each mark's the id the core gave, and the head's the second mark's, nothing having been
  written since. A second mark `third-link` was refused before anything was written. *(2026-11-13)*
- **A mark the rehearsal cannot use, on the instance.** The first mark read under `tag:none` was
  `mark.scope`; read through a second core of the test's own, `mark.unheld` (`The core holds no
  blueprint …`); an entry written by the superuser beginning `Fylgja stage: by-hand` with a
  blueprint line that is no id, `mark.malformed` naming its entry; and `mark` refused the labels
  `main` and `head` with nothing written. *(2026-11-13)*
- **What the count of `stage.main.gained` counts, by the example's token.** On a branch with two
  marks, the tag `fylgja-rehearse` set by the superuser and taken off by `claim`, and a webhook and
  a disabled event rule made on `main` by the superuser, `main`'s read carried no
  `stage.main.gained`, and the rows of `main`'s changelog of the branch's `last_sync` or later,
  listed by `time_after` and judged in code by their time and their `changed_object_type`, counted
  0 of any kind but `extras.journalentry`, `netbox_branching.branch`, `extras.webhook` and
  `extras.eventrule`. A tag made on `main` then: the warning, `main has gained 1 change`, and the
  rows judged in code 1. After the superuser's sync the warning was gone and the rows of the new
  `last_sync` or later judged 0. The object types' ids read 128, 168, 1 and 122 for the four kinds,
  and 114 for `extras.tag`. *(2026-11-13)*
- **`claim` takes the tag off and leaves the others**: the branch holding `fylgja-rehearse` and a
  scratch tag, one `claim` left the scratch tag alone, and a second left `last_updated` where it
  was. *(2026-11-13)*
- **NetBox keeps an entry with the whitespace at its end stripped.** A report whose detail ended
  in a space was read back without it, 100,019 characters the same before it; ended by a full stop,
  a detail of 100,000 bytes was read back whole. The library's report of each status, posted by the
  source with an empty line before each list, was read back equal to that text, of kinds
  `success`, `danger`, `warning` and `warning`, by the example's account, and the stages unmoved.
  *(2026-11-13)*
- **The reports' lists are rendered as lists.** Signed in as the superuser, the branch's `journal`
  page held each of the 39 items of the four reports' lists as the text of an `<li>`, and 5 tables.
  The page holds `<li>` of its own, its menus and each entry's actions: 16 more than the one
  report's 8 items in a reading by a throwaway script. *(2026-11-13)*
- **The example's account writes nothing else**: its `POST dcim/sites/` and its `DELETE` of its own
  mark's entry were each 403, and the entry stood. *(2026-11-13)*
- **A failed sending of a webhook is listed on NetBox's pages and deleted through the API.** Signed
  in as the superuser, `/core/background-queues/<n>/failed/`, `n` 0, 1 and 2 for `default`, `high`
  and `low`, listed each failed task by a link `/core/background-tasks/<id>/`; the task by its id
  read `func_name` `extras.webhooks.send_webhook`, and `POST core/background-tasks/<id>/delete/`
  removed it, the queues counting no failed job after. A run of the tier made 3: the tag set twice
  with the installed webhook at port 4200, where nothing listened, and once at a port that refused.
  *(2026-11-13)*
- **The installed trigger starting a whole rehearsal.** With the webhook at the module's server,
  the tag set by the superuser on a branch of two marks: Prefect made one run of
  `twin-rehearse/main`, `parameters` `{"branch": <its name>}`, `created` 1.004 s, 1.000 s and 1.030 s
  after the setting; the run read `COMPLETED` 25.654 s, 23.351 s and 21.756 s after it, its document
  valid and `passed`; the branch gained one entry, kind `success`, beginning `## Rehearsal passed`,
  by the example's account, `created` 25.482 s, 23.154 s and 21.569 s after the setting, and held
  no tag; 30 s after the run's end Prefect listed that one run since the setting; the webhook
  named the id `GET /api/deployments/name/twin-rehearse/main` answered under that home; and the
  core listed no twin of the change. *(2026-11-13)*
- **A setting lost at a receiver that refuses.** With the webhook at a free port of the gateway,
  the tag set: 45 s on no run, the tag on the branch and no entry. The webhook written back to the
  server, the tag taken off and set again: a run `created` 0.952 s, 1.016 s and 1.074 s after it, which
  answered `REJECT` to `set_state` `CANCELLING` and read `CANCELLED` at the first read. *(2026-11-13)*
- **The server and the runner.** The server answered `/api/health` 30.1 s, 29.6 s and 29.1 s after
  its start, and both deployments 3.5 s, 3.4 s and 3.5 s after the runner's. No output of the
  server, the runner or the hook, and no entry of the module's branches, held the tests' basic auth, its
  password or its base64, a token of NetBox's or the core's, compared in code. *(2026-11-13)*
- **The tier**: 10 tests passed in 339.18 s (pytest's), 341 s by the shell, run alone; and in
  335.37 s in `make contract-netbox`, which exited 0 in 1,074 s by the shell, `netbox/`'s 14 passing
  in 151.35 s and the reader's 45 in 582.43 s before it. *(2026-11-13)*

Read on 2026-11-13 on the same instance, for phase 9's plan 3's Task 8's first round of fixes,
through the same tier at its fixes and by a throwaway script over `netbox/seed/box.py` with the
superuser's token, which counted `main`'s changelog rows of `extras.webhook` by
`changed_object_type_id` before and after a run, and judged each row's `additional_headers`
against the line of `FYLGJA_ORCHESTRATOR_AUTH` in memory, printing counts alone: a run of the hook
module alone; that module killed by `SIGKILL` 45 s after its start and run again; and the tier
whole. Afterwards no branch stood, no process of the runs was listed, the installed webhook named
the installed receiver and deployment with the installed auth's line (compared in code), the
queues counted no failed job, and `seed.differences` answered `[]`. *(2026-11-13)*

- **What a run of the hook module adds to `main`'s changelog.** One run of the module alone added 4
  rows of `extras.webhook`, each an `update` by `admin`: `hook.py`'s three runs and the module's
  write-back. 2 of them held the installed auth's line, the first in its `prechange_data` and the
  last in its `postchange_data`, and 4 held a header that is neither that line nor empty, the
  module's own auth. The whole tier added 6, those 4 and a `create` and a `delete` of the source
  module's scratch webhook, whose header was empty; 2 held the installed auth's line and 4 another
  header. Before the first of these runs the changelog held 35 rows of `extras.webhook`, 19 of them
  holding the installed auth's line. *(2026-11-13)*
- **A run killed before its end.** The hook module killed by `SIGKILL` 45 s after its start, as the
  first test began: the Prefect server and the runner were still running, each listed by `pgrep -x
  prefect` and `pgrep -x fylgja-orchestr`, its `/proc/<pid>/environ` naming a `PREFECT_HOME` under
  `/tmp/pytest-of-<user>/`; the installed webhook named the module's port with another header than
  the installed auth's; and the first test's branch stood, `ready`. Run again, the module's fixture
  refused at its start, `the installed webhook fylgja-rehearse does not send to
  host.docker.internal:4200, as make netbox-hook installs it, so nothing was started`, each of its
  three tests an error and nothing started, and the session's start deleted the branch. The two
  processes were ended by SIGTERM to their sessions, no other process holding such a
  `PREFECT_HOME` was listed after, and the webhook was written back by the superuser's `PATCH` of its
  `payload_url` and `additional_headers` to what they were before the kill, the development Prefect
  being down. *(2026-11-13)*
- **The module's end.** The runner ended 0.8 s after its SIGTERM and the server 0.2 s after its, in
  each of two runs; `hook.py` ran in 1.4 s, 1.4 s and 1.2 s, and in 1.3 s, 1.4 s and 1.2 s.
  *(2026-11-13)*
- **`stage mark`, the example's command, under the runner's environment for `netbox`**: on a branch
  of the test's own with the step `third-link` written, exit 0 and the one line `<branch>
  third-link: blueprint <64 hex>`, the stage `third-link` read back by the source to that id and the
  branch's one entry naming it; the same label again exit 2, nothing on stdout, the source's
  sentence `branch <name> already has a mark labelled third-link: a label is unique within its
  branch` on stderr, and the entries one. *(2026-11-13)*
- **The tier at its fixes**: 11 tests passed in 351.67 s (pytest's), 354 s by the shell. The tag's
  run was `created` 0.950 s after the setting, its report 22.056 s and `COMPLETED` 22.227 s after
  it; the next setting's run 0.976 s; the server answered `/api/health` 29.1 s after its start.
  *(2026-11-13)*

Read on 2026-11-13 on the same instance, for phase 9's plan 3's review, up and seeded with the two
accounts and the trigger `make netbox-hook` installs, under Docker 29.8.1, by a throwaway script
over `netbox/seed/box.py` and httpx with the superuser's token: a scratch tag `p9-read-json`,
limited to branches; two scratch webhooks, each a `POST` of `application/json` with no header and
no `secret`, to a listener of the script's own on a free port of the Docker bridge's gateway,
reached as `host.docker.internal`, which answered 200 `{}` to each request; and two event rules,
each sending one of the two on a branch's update while the branch carries the tag. Every object
made was deleted after, each branch once read `ready`; the trigger was not written, and
`seed.differences` answered `[]`. In NetBox's installed source, read and not run, a webhook's body
template is rendered by `render_jinja2`, in a Jinja2 `SandboxedEnvironment`.

**A branch's name in a webhook's body**

- **The plugin takes a name holding `"` or `\`.** `POST plugins/branching/branches/` of the names
  `p9-read-q"x`, `p9-read-b\x`, `p9-read-plain` and `p9-read-s'<&>` answered 201 each, the name
  answered equal to the one sent; each read `ready` 5.6 s or 5.7 s after its first read, and
  `?name=` of each answered that branch alone. *(2026-11-13)*
- **A body template's `tojson` writes the name as a JSON string.** The webhook of the body template
  `{"parameters": {"branch": {{ data.name | tojson }}}}` was answered 201, the template read back as
  sent. The tag set on each branch, the listener received one `POST` of it, `application/json`:
  `{"parameters": {"branch": "p9-read-q\"x"}}`, `{"parameters": {"branch": "p9-read-b\\x"}}`,
  `{"parameters": {"branch": "p9-read-plain"}}` and
  `{"parameters": {"branch": "p9-read-s\u0027\u003c\u0026\u003e"}}`, each parsing as JSON, in
  code, to `{"parameters": {"branch": <the name as made>}}`. *(2026-11-13)*
- **The template without it writes the name as it is.** The other webhook, of the body template
  `{"parameters": {"branch": "{{ data.name }}"}}`, sent `{"parameters": {"branch": "p9-read-q"x"}}`
  and `{"parameters": {"branch": "p9-read-b\x"}}`, neither parsing as JSON (`Expecting ','
  delimiter` and `Invalid \escape`), and for the other two names the body the first sent for
  `p9-read-plain`, byte for byte, and `{"parameters": {"branch": "p9-read-s'<&>"}}`, each parsing to
  the name. Each of the eight sendings reached the listener 0.682 s to 1.822 s after its tag's
  `PATCH` was sent; the worker logged eight webhook tasks completed and none failed; with each tag
  taken off, the listener received nothing more in the 5 s after the last. *(2026-11-13)*
- **The installed trigger holds the `tojson` body**, read after the readings above and outside
  their method, which wrote no trigger: at the end of that review's fix wave, after
  `netbox/seed/hook.py`'s body became that template, the example's NetBox contract tier run whole
  and then `make netbox-hook`, the webhook `fylgja-rehearse` stood as `make netbox-hook` writes
  it, its body the `tojson` template. *(2026-11-13)*

Read on 2026-11-13 on the development host, for phase 9's plan 4's Task 0b, under Docker 29.8.1 and
Docker Compose v5.6.0, Infrahub stopped and no twin on the host: the development NetBox as plan 3
left it, up, seeded with the two accounts and the trigger `make netbox-hook` installs; then
`make netbox-up` run whole once from the task's worktree, at `510c366` with the override's
`networks` member and `scripts/netbox_dev.py`'s recreate uncommitted beside it, against the main
checkout's `local/`. The local driver's pool was judged by the core's own functions from the
worktree's venv, `ContainerlabDriver._docker_subnets`, its read of every Docker network's subnets,
then `pool.choose` over `DEFAULT_POOL` with no twin reserved; no lab was made and no image booted.
The volumes' names and creation times are `docker volume inspect`'s. The target's time is from
before `make` to after it, by Python's clock, one run; the lines quoted are the script's own.
Prefect was started by `make prefect-up` for the one reading of reach and stopped by
`make prefect-down`, and no runner ran. Afterwards no branch stood, no journal entry was listed,
the tags were `fylgja` and `fylgja-rehearse`, the webhook and the rule stood as `make netbox-hook`
leaves them, nothing listened on port 4200, and `seed.differences` answered `[]`. *(2026-11-13)*

**The project's network and the local driver's lab pool**

- **Docker had given the project the pool whole.** Before the change,
  `docker network inspect fylgja-core-netbox_default` answered the one subnet 172.20.0.0/16, and
  a creation time of 2026-11-12, to the second the six volumes'. The driver read four Docker
  networks' subnets, one overlapping the pool, that one, and `pool.choose` answered None: no /24
  of the pool was free while NetBox was up. *(2026-11-13)*
- **`make netbox-up` recreated it on the kept volumes, and exited 0 in 138.8 s.** The script
  said `fylgja-core-netbox_default stands with 172.20.0.0/16, not the override's
  198.51.100.0/24: removing fylgja-core-netbox's containers and network, its volumes kept, so
  that the start makes the network again`; Compose stopped and removed the five containers,
  the worker first, and removed the network. The build then fetched the base image's layers,
  its `FROM` step done at 51.2 s, and ran the plugin's layer anew in 1.2 s, neither `CACHED`.
  Compose created the network and the five containers and started them; the script printed no
  line of a failed first start, a refused token or a token written, said `netbox healthy 55 s
  after its start`, and its last line named NetBox 4.7.5, netbox_branching 1.2.3 and one
  worker. *(2026-11-13)*
- **After it**, the network answered the one subnet 198.51.100.0/24, its gateway
  198.51.100.1, created that day; the five containers read `healthy`; and the six volumes
  `fylgja-core-netbox_<name>` were listed with the names and the creation time they had before.
  The driver read four Docker networks' subnets, none overlapping the pool, and `pool.choose`
  answered 172.20.0.0/24. *(2026-11-13)*
- **What the volumes kept.** With `local/.env` loaded, `make netbox-seed` exited 0 in 20.9 s:
  34 objects found, none made, and `account: every account, grant and token line is as it
  should be; nothing written`. *(2026-11-13)*
- **The worker still reaches Prefect.** `make netbox-hook` said `the tag, the webhook and the
  event rule fylgja-rehearse stand; nothing made or changed`. In `netbox-worker` on the new
  network, `getent hosts host.docker.internal` answered the default bridge's gateway, as
  `docker network inspect bridge` names it (compared in the shell), and by the worker's own
  Python (`urllib.request`), `/api/health` at `host.docker.internal:4200` answered 200 `true`
  in 0.041 s, and `/api/version` with no credential 401 `{"exception_message":"Unauthorized"}`.
  *(2026-11-13)*
- **Not read:** what Compose's `up` alone does to a standing network whose subnet the override
  changes, the script having removed it first; a recreate with the base image's layers held in
  the build cache; a first start on new volumes with the override's network; the override's
  subnet already held by another network on the host. *(2026-11-13)*

Read on 2026-11-13, after the plan's last fixes changed `scripts/netbox_dev.py`'s start, under
Docker 29.8.1, client and server. *(2026-11-13)*

- **Docker's words for a network that does not stand.** `docker network inspect` of a name no
  network has exits 1 and says on standard error `Error response from daemon: network <name>
  not found`; `scripts/netbox_dev.py` takes "not found" in that text as absent. *(Docker
  29.8.1, client and server, 2026-11-13)*
- **`make netbox-up` on the merged code exited 0 in 77.9 s**, at `937c235`, on kept volumes,
  the network standing at the override's range: the script said neither that it recreated the
  network nor that it could not inspect it. `make netbox-down` then exited 0. *(2026-11-13)*
- **Not read:** the script's line for a network that cannot be inspected, and its failure
  after a recreate, on a real Docker: pure tests alone hold them. *(2026-11-13)*

Read on 2026-11-13 on the development host, for phase 9's plan 4's Task 2, the dry run of the acceptance run on the
local driver, the runbook's commands run as `CONTRIBUTING.md`'s "Through NetBox's tag" gives them, in its order, in
the main checkout at `11f7397`, detached, `make venv` run there: NetBox 4.7.5, netbox-branching 1.2.3 and
netbox-docker 5.1.1 under Docker 29.8.1 and Docker Compose v5.6.0, up and seeded with the two accounts and the trigger
`make netbox-hook` installs; a core on the local driver, containerlab 0.81.0, at that commit over the store
`local/store`; Prefect 3.9.2 by `make prefect-up` under the `local/prefect/` the earlier runs had used; and the runner
by `make orchestrator-serve SOURCE=netbox`; Infrahub stopped. The readiness block was run as the runbook writes it,
and **Read the run** by a throwaway script over httpx 0.28.1, the tokens, the auth and the superuser's password read
from the environment in its process and never printed; nothing of a webhook's row was read. Times are NetBox's
changelog and entries, Prefect's state timestamps and the scripts' UTC clock; each timing is one run. Afterwards the
runner and the core were stopped by their pids and Prefect by `make prefect-down`; no twin, lab or SR Linux
container was left, nothing listened on port 4200 or the core's, the one failed background task was deleted, the
branch `third-link-local` stood untagged with its four entries, the trigger stood as `make netbox-hook` leaves it,
and `seed.differences` answered `[]`. *(2026-11-13)*

**What the run met before the change**

- **`make netbox-up` on an instance already up** built the image again, its build step `CACHED`, and recreated `netbox`
  and `netbox-worker`, `postgres` and the two `redis` left `Running`; it said `netbox healthy 65 s after its start`
  and exited 0 in 83.2 s, its last line naming one worker. *(2026-11-13)*
- **The block before `make netbox-hook`.** Before `make prefect-up` it refused at N2, `0 runners of this checkout`,
  and read nothing of N3. With the server and the runner started it passed N0 to N4: N3 found the installed webhook
  naming the id the server answered for `twin-rehearse/main`, and `GET` of that deployment by its id from inside
  `netbox-worker`, by the worker's own Python with the basic auth, answered 200. `make netbox-hook` then said
  `nothing made or changed`. *(2026-11-13)*
- **The block's refusals seen.** Beside N2's before `make prefect-up`, the block refused three ways more at N2 and
  once at N5, each exit 1 with its refusal and nothing read after it: with the runner
  stopped, `0 runners of this checkout, … serve, run, not one: make orchestrator-serve SOURCE=netbox`; with a runner
  of the source `infrahub` serving, `the runner, pid <pid>, serves the source infrahub, not netbox: …`; with a
  scratch run left `SCHEDULED`, `flow runs not ended, <id> SCHEDULED: When no report comes says what is done with
  each`; and, `branch` set, on a branch whose journal held the two marks and two reports, N5's `the journal of
  third-link-local holds …, not the two marks alone: make netbox-change NETBOX_BRANCH=third-link-local builds it
  again, marked anew`, on two lines. N3 was not seen to refuse. *(2026-11-13)*

**A branch's rows of `main`'s changelog, by whom and with which members**

- **The build.** `make netbox-change NETBOX_BRANCH=third-link-local`, untagged, exited 0 in 23.5 s. `main`'s
  changelog gained, of the branch object, its `create` by `admin` alone, `postchange_data` `status` `new`: the
  status's change to `ready` added no row. It gained besides two `extras.journalentry` `create` rows by
  `fylgja-orchestrator`, the two marks. *(2026-11-13)*
- **An edit of the branch object is one `update` by its writer, its data whole after and nothing of it before.** A
  `PATCH` of the branch's `description` by the superuser's token, and one undoing it, each answered 200 and added one
  row, `update` by `admin`, its `prechange_data` empty and its `postchange_data` every member of the branch, the
  `description` as written; the branch untagged, no flow run was made. The tag set by `admin` and taken off by
  `fylgja-orchestrator` read alike: each an `update` row by its writer, `prechange_data` empty, and in each, the row
  that took the tag off among them, `postchange_data` `tags` `["fylgja-rehearse"]`; the tag taken off by `admin`
  read the same. The script printed a member looked up in `prechange_data`, `tags` None, which cannot tell null from
  `{}`; a setting by a `PATCH` and the run's removal, on the cluster's dry run later that day, each held `{}` as
  listed and as read by its id (below), and no row of a `PATCH` of `description` was read so. *(2026-11-13)*
- **The rebuild.** `make netbox-change NETBOX_BRANCH=third-link-local NETBOX_TAG=1` said `the branch third-link-local
  stands: deleting it, and every journal entry on it, its marks among them, to build it anew from main` and `deleted
  the branch third-link-local`, then built and marked it and set the tag, exit 0 in 26.6 s. `main`'s changelog gained
  two `extras.journalentry` `delete` rows by `admin` and one row of the branch object's type of another id than the
  new branch's, its id and its action not printed; the earlier branch and its two entries each answered 404 by
  their ids. *(2026-11-13)*
- **The worker's log names the row that sent it**: each sending of the webhook was logged with `object_change_ids`
  the one id of the tag's setting row, and `Successfully completed` in the next second. *(2026-11-13)*

**A branch built, marked and tagged by the seed's script, rehearsed from its tag, on the local driver**
*(NetBox 4.7.5, netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect 3.9.2, containerlab 0.81.0, the core at
`11f7397`, 2026-11-13)*

- **From the tag.** Against the time of the tag's row, 14:12:19.350: Prefect made one run of `twin-rehearse/main`,
  `parameters` `{"branch": "third-link-local"}`, `created` +0.905 s, `Pending` +13.158 s, `Running` +15.478 s; the
  tag's removal row by `fylgja-orchestrator` +15.917 s; one `rh-` twin listed by the core and three SR Linux
  containers in `docker ps` while it ran, the twin's lab given 172.20.0.0/24 of the driver's pool with NetBox up on
  its own network; the report's entry `created` +130.991 s and the run `Completed` +131.258 s, each offset a
  derivation from two timestamps. In the 132 s watched
  Prefect listed that one run since the tag, and the branch no tag after the removal. *(2026-11-13)*
- **The rehearsal.** Its document, `fylgja-twin-rehearse-<run id>`, read `status` `passed`, `took_s` 114.8, the twin
  `rh-d074d745-40a62d58` and no finding; its stages' `result`s `created`, `passed`, `passed` and `skipped`, the
  baseline in 75.1 s, the marks in 14.2 s and 9.8 s, and the head, its blueprint and bundle the second mark's, not
  run again; no `stage.main.gained`. Afterwards the core listed no twin. *(2026-11-13)*
- **What NetBox's render pushed, by the core's log.** The baseline pushed each node its configuration by JSON-RPC,
  26, 27 and 26 commands to `n1`, `n2` and `n3`. The step `third-link` pushed `n1` and `n3`, 27 commands each, and
  logged `n2's configuration is the one it runs: nothing pushed`; the step `n1-address` pushed `n1` alone, 29
  commands, and logged nothing pushed for `n2` and `n3`. Each push was logged `pushed … by json_rpc` in 2.5 s to
  3.6 s, and the log held no line of level `WARNING` or `ERROR`. The one kind of check the log lines is the probe's
  two bursts, at every stage the same pings from `n1`'s two hosts to `10.1.11.2` and `10.1.10.2`. What the
  document's counts were made of is a derivation from verify's rules (`core/src/fylgja_core/verify.py`), not a
  reading: each stage read every node over gNMI, which the log does not line, for its host name (reported, so
  skipped, for a configured node), each cabled port's admin state and each link end's neighbour; with each node's
  claim, held against the record, and the two bursts, the baseline's 15 held and 5 skipped are those, and
  `third-link`'s 4 more the new link's two ports' admin state and its two ends' neighbours, read from `n1` and `n3`.
  No rule reads an address; of the configuration pushed, only each port's admin state and the host name are read
  back, so `n1-address`'s 19 held are `third-link`'s checks again, none of them of the address it added.
  *(2026-11-13)*
- **The entry.** The branch's third entry, by `created_by` 3, which `users/users/3/` by the superuser's token named
  `fylgja-orchestrator`, kind `success`, 2,231 bytes in 36 lines, its `comments` as posted:

  ```text
  ## Rehearsal passed: 4 stages

  Every stage was built on the twin and verified.

  | # | stage | what changed | result | checks |
  |---|---|---|---|---|
  | 1 | main | baseline: 3 nodes, 2 links, 1 probe | created | 15 hold |
  | 2 | third-link | 1 link added (n1 to n3); configuration of n1, n3 | passed | 19 hold |
  | 3 | n1-address | configuration of n1 | passed | 19 hold |
  | 4 | head | nothing | unchanged | not run again |

  **Not modelled on the twin:** none

  **Already failing before this change:** none

  branch third-link-local, scope `tag:fylgja`. The rehearsal read its stages at 2026-11-13T14:12:35Z; one taken earlier is as it was then, at the time its line in the detail gives; later edits are not rehearsed. Took 1m 55s.
  Fidelity is asserted, not measured.

  **Rehearsal detail**: twin `rh-d074d745-40a62d58`, run `87008605-2352-4a3c-ac92-fd8632f24e52`, change `8f7mrqfg`.

  **Approximations**

  - `nokia_srlinux`: No linecard model
  - `nokia_srlinux`: No hardware QoS, TCAM or buffer behaviour
  - `nokia_srlinux`: Convergence timing differs from hardware
  - `ping`: The hosts forward in their container's kernel and the twin's devices in theirs: a loss figure is the container's, never a hardware forwarder's.
  - `ping`: Timing is the container's: the interval, a reply's time and a gap are measured on the lab host's scheduler, under its load.
  - `ping`: A host speaks no discovery protocol, so the device port's neighbour is never asserted on a synthesized link.
  - `ping`: IPv4 only: ping and ip are run without -6.

  **Stages**

  1. main: main as it stands when the rehearsal reads it; blueprint `02af0a2973c6`, bundle `0bdd1800f8cb`; run `01M7AM1XKF600Y4DJ65CDW1AHQ`, 1m 15s; 15 hold, 5 skipped
  2. third-link: the mark third-link of branch third-link-local, read at 2026-11-13T14:12:07.011308Z; blueprint `0d53ef90dbda`, bundle `d932fe009a21`; run `01M7AM46Z2KTSCJWJ50RNCGR41`, 14s; 19 hold, 5 skipped
  3. n1-address: the mark n1-address of branch third-link-local, read at 2026-11-13T14:12:14.727295Z; blueprint `d0ad39f13fcd`, bundle `029043425060`; run `01M7AM4MSSVE6ZYYHQFWAWRHB7`, 10s; 19 hold, 5 skipped
  4. head: branch third-link-local as it stands when the rehearsal reads it; blueprint `d0ad39f13fcd`, bundle `029043425060`
  ```

  *(2026-11-13)*
- **The Journal tab** (`/plugins/branching/branches/<id>/journal/`), fetched signed in as the superuser by NetBox's
  login form, answered 200 and listed the newest entry first: the report, then `Fylgja stage: n1-address`, then
  `Fylgja stage: third-link`. Each entry's kind was a badge, `Success` on the report and `Info` on each mark. The
  report's `rendered-markdown` held one `<h2>`, one `<table>` of a header row and four rows of five cells, one `<ul>`
  and one `<ol>` with 11 `<li>` in all, and 22 `<code>`. *(2026-11-13)*

**A request lost and asked again**

- **Prefect stopped, the tag set.** On the same branch, untagged, `make prefect-down`, the runner left running;
  then the tag set by a `PATCH` of the branch's `tags` with the superuser's token, answered 200. The worker logged the
  sending at once and its failure the next second, `Failed to establish a new connection: [Errno 111] Connection
  refused` at `host.docker.internal`, port 4200; the task read `extras.webhooks.send_webhook`, `failed`, 0.80 s from
  its `created_at` to its `ended_at` (a derivation), and the queue `default` counted 1 failed job. 60 s on the branch
  held the tag and three entries. *(2026-11-13)*
- **Not sent again.** `make prefect-up` under the same home; the block then passed N0 to N4, N3 naming the same id.
  No run of the deployment was made from the tag's setting to 133 s after the start returned. *(2026-11-13)*
- **Asked again.** The tag taken off by a `PATCH` of `tags` to none, which sent nothing, and 11.0 s later set again
  the same way: one run, `created` +0.997 s after the setting's row, `Running` +7.010 s, the tag's removal by
  `fylgja-orchestrator` +7.491 s, the entry +109.542 s and `Completed` +109.755 s, each a derivation from two
  timestamps. The document read `passed`,
  `took_s` 101.8, its stages `created`, `passed`, `passed` and `skipped`; the entry, the branch's fourth, kind
  `success`, 2,230 bytes, differed from the first report in its twin, its run, its times and its stages' runs alone.
  The failed task was listed by `/core/background-queues/0/failed/` and deleted by `POST
  core/background-tasks/<id>/delete/`, answered 200, the queues then counting no failed job. *(2026-11-13)*
- **`docker compose ls -a`** listed `fylgja-core-netbox` `running(5)` and the stopped `fylgja-core-infrahub`
  `exited(8)`. *(2026-11-13)*
- **Not read:** ~~a tag set by hand in NetBox's pages~~ (read on 2026-11-13 below, in the branch's edit form; a
  tag set in any other of NetBox's pages was not read); ~~the Journal tab in a browser~~ (the maintainer read the
  report there, below; how its table and lists render in a browser was not read in this run or the next, and is the
  maintainer's sentence of the run on the cluster's core, below); ~~`fylgja-core-netbox` as `docker
  compose ls -a` lists it stopped~~ (read on 2026-11-14 under "Ubuntu hosts": `exited(5)`); the block's N3 refusing; a
  rehearsal from a tag on a real driver ending `failed`, `not_rehearsed` or `stopped`, and so an entry of kind `danger`
  or `warning` on the tab; an edit of the tagged branch before the edge takes the tag off; two branches tagged close
  together. *(2026-11-13)*

**A branch built in steps and marked by the seed's script, tagged by hand, rehearsed from its tag on the local
driver, built while the maintainer watched, and its report as they read it on the Journal tab** *(NetBox 4.7.5,
netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect 3.9.2, containerlab 0.81.0, the core at `6abcef3`,
2026-11-13)*. Read on 2026-11-13 on the development host, for phase 9's plan 4's Task 3: the host Task 2 left up
and started again by the runbook's commands, the main checkout detached at `6abcef3`; the change built by
`make netbox-change NETBOX_BRANCH=third-link-local`, without `NETBOX_TAG=1`, by the controller while the maintainer
watched, as they answered when asked whether they had watched the branch being built *(the maintainer,
2026-11-13)*; the tag set by the maintainer in the branch's edit form in NetBox's pages; then read-only watching, a
script polling every 3 s, and **Read the run** by Task 2's script after the report. Nothing was started, tagged
again or cancelled between the tag and the report. Times are NetBox's changelog and entries and Prefect's state
timestamps. *(2026-11-13)*

- **The build.** `make netbox-change` deleted the dry run's branch and its entries, made the branch anew, id 473,
  and wrote and marked its two steps, each mark naming the blueprint id the dry run's of its label named; it exited
  0 in 24.3 s by the controller's shell, its last line the one that asks for the tag. The readiness block with
  `branch=third-link-local` then exited 0, N5 reading the branch `ready`, untagged, its journal the two marks, and
  N6 its plan `planned`, every stage `built`. *(2026-11-13)*
- **The tag set in the edit form** added one row to `main`'s changelog, `update` by `admin`, at 14:48:38.074, and,
  unlike the rows a `PATCH` adds, it held `prechange_data`: `tags` `[]` before and `["fylgja-rehearse"]` after,
  `status` `ready` in both; read by its id during the cluster's dry run that day, it held 13 members. The worker
  logged one sending, `object_change_ids` that row's id, completed in the same second. The run took the tag off in
  a row by `fylgja-orchestrator` at 14:48:48.762, 10.687 s after the setting's (a derivation), its `prechange_data`
  empty: the script's lookup in it read `tags` None, and its read by id then counted no member, neither of which
  tells null from `{}`. The changelog held no other row of the branch from its `create`. *(2026-11-13)*
- **The run.** One flow run of `twin-rehearse/main`, `parameters` `{"branch": "third-link-local"}`, `created` at
  14:48:38.641, then `Pending` 14:48:45.124, `Running` 14:48:48.200 and `Completed` 14:50:43.906. Its document read
  `status` `passed`, `took_s` 114.6, no finding, its stages `created` (77.3 s, 15 held, 5 skipped), `passed` (12.8 s,
  19 held, 5 skipped), `passed` (9.6 s, 19 held, 5 skipped) and `skipped`. *(2026-11-13)*
- **The journal.** Three entries, each by `created_by` 3, `fylgja-orchestrator`: `Fylgja stage: third-link` and
  `Fylgja stage: n1-address`, kind `info`, 159 bytes each; and the report, kind `success`, 2,231 bytes in 36 lines,
  headed `## Rehearsal passed: 4 stages`, its text the dry run's first report's but for its read time, its twin, its
  run, its change and its stages' runs and times. The report's entry was `created` at 14:50:43.682, 125.608 s after
  the tag's row (a derivation). After it the core's `twin list` answered `[]`. *(2026-11-13)*
- **What the maintainer read**: "The journal includes the rehearsal success report" *(the maintainer, 2026-11-13)*.
  They said nothing of the marks beside it, of its heading or kind as the tab showed them, or of whether its table
  and lists rendered as a table and lists in their browser; none of that is recorded as read. *(2026-11-13)*
- **Not read:** this branch's Journal tab's page, which no script fetched in this run; the marks, the heading, the
  kind and the render as the tab showed them to the maintainer; a tag set by `NETBOX_TAG=1` while the maintainer
  watched. *(2026-11-13)*

**A branch built in steps and marked by the seed's script through the cluster's core, tagged by one `PATCH`,
rehearsed from its tag on the cluster's core** *(NetBox 4.7.5, netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect
3.9.2, clabernetes 0.10.1, k3s v1.37.1+k3s1, the core's image `fylgja-core:ea4cbde1d213`, 2026-11-13)*. Read on
2026-11-13 on the development host, for phase 9's plan 4's Task 4, the dry run on the cluster: NetBox up and seeded
with the trigger installed, Prefect up under the `local/prefect/` the earlier runs had used, Infrahub stopped, no core
on the host and no SR Linux container; the main checkout detached at `6abcef3`; the deployed core one replica of
`fylgja-core:ea4cbde1d213`, its pod started at 15:49:44Z, reached as "Reach" says, and the cluster read by `kubectl
get` alone. The runner was started by **On the cluster**'s command, Reach's three set after `local/.env` was loaded;
the readiness block run as the runbook writes it, `kubectl` the site's; the change built by `make netbox-change
NETBOX_BRANCH=third-link-cluster`, untagged, after the same lines; the tag set by one `PATCH` of the branch's `tags`
with the superuser's token; then read-only watching, a script reading each source in turn, a pass about every 2 s,
and **Read the run** by a throwaway script after the report. Nothing was started, tagged again or cancelled between
the tag and the report. Times are NetBox's changelog and entries, Prefect's state timestamps, the runner's log and the
watching script's UTC clock; each timing is one run. *(2026-11-13)*

- **Before the change.** The block with `branch` unset exited 0, N4 reading `the deployed core,
  fylgja-core:ea4cbde1d213, one replica`, taking the runner's token, `driver clabernetes, 3 hosts`, free less pending
  23.31 CPU and 71106 MiB, `twins 0`. Then N6's command alone, in the block's environment, on the branch marked
  through the local core: `stage plan --branch third-link-local --json` through `scripts/edge_dev.py run --source
  netbox` exited 1, its document `status` `refused`, headed `Plan refused at stage 2 of 4: third-link`, its stages
  `main` `built`, `third-link` `refused`, `n1-address` and `head` `not_read`, its one finding `stage.refused` on
  `third-link`, and its stderr `mark.unheld`: `The core holds no blueprint 0d53ef90dbda, which the mark third-link on
  branch third-link-local names: a mark belongs to the core it was given to. Rehearse through that core, or seed and
  mark the change again for this one.` The deployed core then held no blueprint of that id: the command ran at
  15:59:26, before the build below gave it marks of the same two ids, and was not run again after. `third-link-local`
  was read once, after it: untagged, its three entries, and its `last_updated` 14:48:48, the earlier run's, before
  the command. *(2026-11-13)*
- **The build.** `make netbox-change` made the branch, id 474, and wrote and marked its two steps, each mark naming
  the blueprint id `third-link-local`'s mark of its label names, `0d53ef90dbda…` and `d0ad39f13fcd…`; it exited 0 in
  21.4 s by the shell's clock. The block with `branch=third-link-cluster` then exited 0: N5 the branch `ready`,
  untagged, its journal the two marks, and N6 its plan `planned`, every stage `built`. *(2026-11-13)*
- **The tag.** The `PATCH` answered 200, 0.243 s from its sending (a derivation); `main`'s changelog gained one row,
  `update` by `admin` at 16:01:19.720, its `postchange_data` `tags` `["fylgja-rehearse"]` and its `prechange_data`
  `{}`, an empty object, as listed and as read by its id; the run's removal row, and the branch's `create`, read the
  same way. The worker logged one sending,
  `object_change_ids` that row's id, completed at 16:01:20. *(2026-11-13)*
- **From the tag.** Against the tag's row: Prefect made one run of `twin-rehearse/main`, `parameters` `{"branch":
  "third-link-cluster"}`, `created` +0.663 s, `Pending` +3.069 s, `Running` +6.382 s; the tag's removal row by
  `fylgja-orchestrator` +6.884 s; the report's entry `created` +249.642 s and the run `Completed` +249.914 s (each a
  derivation from two timestamps). Prefect listed that one run since the tag, and the changelog held no row of the
  branch but its `create`, the setting and the removal. *(2026-11-13)*
- **The twin on the cluster.** By the watching script's clock, against the tag's row, each offset a derivation: one
  twin, `rh-6e6a4505-c8b4e76b`, in the deployed core's `twin list`, first listed at +19.9 s and first found absent at
  +248.3 s, and the namespace `fylgja-twin-rh-6e6a4505-c8b4e76b` among the cluster's namespaces, 8 where there had
  been 7, first listed at +20.0 s and first found absent at +248.5 s; `docker ps` on the host listed no SR Linux
  container at any read. Read once at 16:02:05, the namespace held five pods, on three of the cluster's hosts, counted
  and not named. *(2026-11-13)*
- **The rehearsal.** Its document read `status` `passed`, `took_s` 242.5, the twin `rh-6e6a4505-c8b4e76b` and no
  finding; its stages `created` (102.3 s, 15 held, 5 skipped), `passed` (68.9 s, 19 held, 5 skipped), `passed`
  (11.8 s, 19 held, 5 skipped) and `skipped`. The runner's log: the baseline `planned` at 16:01:37.956, `applied` at
  16:02:55.930 and `ready` at 16:03:08.739; `third-link` `pushed` at 16:03:33.362 and `verified` at 16:04:26.138;
  `destroy: … asked` at 16:04:40.380 and `gone` at 16:05:29.153; `report: posted` at 16:05:29.548. After the report
  the deployed core's `twin list` answered `[]`, and the namespace was gone. *(2026-11-13)*
- **The journal.** Three entries, each by `created_by` 3, `fylgja-orchestrator`: the two marks, kind `info`, 159
  bytes each; and the report, kind `success`, 2,240 bytes in 36 lines, headed `## Rehearsal passed: 4 stages`, its
  table the local dry run's first report's row for row. Its text differed from that report's in the branch's name,
  the read time, `Took 4m 2s.`, the twin, the run and the change, and in the stages' runs, times and the marks' read
  times; each stage's blueprint and bundle ids were the same. *(2026-11-13)*
- **Not read:** this branch's Journal tab; the core's own log on the cluster and the twin's pods' names and
  containers; the cause of the stages' times beside the local driver's, `third-link`'s 52.8 s from `pushed` to
  `verified` (a derivation) among them; when the cluster removed the namespace, beyond the script's reads; and a tag
  set by `NETBOX_TAG=1` through the cluster's core. *(2026-11-13)*

**A branch built in steps and marked by the seed's script through the cluster's core, its build's output shown to the
maintainer, tagged by them by hand, rehearsed from its tag on the cluster's core, and its report as they read it on
the Journal tab** *(NetBox 4.7.5, netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect 3.9.2, clabernetes 0.10.1,
k3s v1.37.1+k3s1, the core's image `fylgja-core:ea4cbde1d213`, 2026-11-13)*. Read on 2026-11-13 on the development
host, for phase 9's plan 4's Task 4: the host the dry run on the cluster left up, its runner serving under Reach's
three, the main checkout detached at `6abcef3`; on the maintainer's word the controller ran `make netbox-change
NETBOX_BRANCH=third-link-cluster`, without `NETBOX_TAG=1`, after `local/.env` and Reach's three were loaded, and
showed its whole output to the maintainer before the tag was asked for; the tag set by the maintainer in the branch's
edit form in NetBox's pages; then read-only watching, one script polling the branch's tag and journal every 3 s and
one the cluster's namespaces by `kubectl` and the host's containers every 5 s, each logging a change at the time a
poll saw it, and **Read the run** by the dry run's script after the report. Nothing was started, tagged again or
cancelled between the tag and the report, and no script fetched the Journal tab's page. Times are NetBox's changelog
and entries, Prefect's state timestamps, the flow run's log lines and the watching scripts' clocks. *(2026-11-13)*

- **The build.** `make netbox-change` deleted the dry run's branch of that name and its entries, made the branch
  anew, id 475, and wrote and marked its two steps, each mark naming the blueprint id the dry run's of its label
  named; it exited 0 in 24.2 s by the controller's shell, its last line the one that asks for the tag. The readiness
  block with `branch=third-link-cluster`, after the same lines, then exited 0 by the controller's shell, its saved
  log holding no exit line: N4 `the deployed core,
  fylgja-core:ea4cbde1d213, one replica`, `driver clabernetes, 3 hosts`, `twins 0`; N5 the branch `ready`, untagged,
  its journal the two marks; N6 its plan `planned`, every stage `built`. *(2026-11-13)*
- **The tag set in the edit form** added one row to `main`'s changelog, `update` by `admin`, at 16:18:58.921, its
  `prechange_data` 13 members, `tags` `[]` before and `["fylgja-rehearse"]` after. The worker logged one sending,
  `object_change_ids` that row's id, completed in the same second. The run took the tag off in a row by
  `fylgja-orchestrator` at 16:19:12.071, 13.150 s after the setting's (a derivation), its `prechange_data` `{}`, not
  null and of no member, as the branch's `create` row; the members were read by the rows' ids at about 16:43 that
  day, after the run. The changelog held no other row of the branch from its `create`. *(2026-11-13)*
- **The run.** One flow run of `twin-rehearse/main`, `parameters` `{"branch": "third-link-cluster"}`, `created` at
  16:18:59.852, then `Pending` 16:19:08.868, `Running` 16:19:11.714 and `Completed` 16:22:50.286. Its document read
  `status` `passed`, `took_s` 217.7, the twin `rh-846c7803-4f1dd8b3` and no finding, its stages `created` (108.2 s, 15
  held, 5 skipped), `passed` (40.6 s, 19 held, 5 skipped), `passed` (11.4 s, 19 held, 5 skipped) and `skipped`. Its
  log lines: `destroy: … asked` at 16:22:01.194, `gone` at 16:22:49.891, `report: posted` at 16:22:50.209.
  *(2026-11-13)*
- **The twin on the cluster.** The cluster's watcher first saw the namespace `fylgja-twin-rh-846c7803-4f1dd8b3` at
  16:19:26 and first found no twin's namespace at 16:22:47, each a poll's time; at every read it found no SR Linux
  container and no `clab-` or `rh-` container on the host. After the report the deployed core's `twin list` answered
  `[]`. *(2026-11-13)*
- **The journal.** Three entries, each by `created_by` 3, `fylgja-orchestrator`: `Fylgja stage: third-link` and
  `Fylgja stage: n1-address`, kind `info`, 159 bytes each; and the report, kind `success`, 2,239 bytes in 36 lines,
  headed `## Rehearsal passed: 4 stages`, its text the dry run's on the cluster but for its read time, `Took 3m 38s.`,
  its twin, its run, its change, and its stages' runs and times and the marks' read times. The report's entry was
  `created` at 16:22:50.085, 231.164 s after the tag's row (a derivation). *(2026-11-13)*
- **What the maintainer read**: "The tables and lists render correctly" *(the maintainer, 2026-11-13)*. They said
  nothing of the report standing above the two marks, or of its heading or kind as the tab showed them; none of that
  is recorded as read. *(2026-11-13)*
- **The build's output as the maintainer's watching.** Asked whether the build's whole output shown to them before
  the tag counts as their watching the branch being built, the maintainer answered: "it counts" *(the maintainer,
  2026-11-13)*.
- **Not read:** the marks, the heading and the kind as the Journal tab shows them; the core's own log on the
  cluster. *(2026-11-13)*

**The runbook by hand from a stopped instance on kept volumes, a rehearsal cut short by its runner's stop, and the
change opened again** *(NetBox 4.7.5, netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect 3.9.2, containerlab 0.81.0,
Docker 29.8.1, the core at `b2abb81`, 2026-11-14)*. Read on 2026-11-14 on the development host, for phase 10's plan 2:
"With NetBox"'s commands of `CONTRIBUTING.md` in their order, run in the plan's worktree at `b2abb81` with the main
checkout's `local/`, from both sources stopped, Infrahub stopped throughout; the core `fylgja-core-server` of that
worktree with `FYLGJA_DRIVER=containerlab` and `FYLGJA_PACKAGES=psp:probes`, on `127.0.0.1:7651` as `local/.env` names
it, over a store of the reading's own outside every checkout, new at its first start, and removed by hand at the end,
which no saved output holds; the runner by the words `make orchestrator-serve SOURCE=netbox` runs; the core and the
runner each in a session of its own, its pid recorded and its exit waited for by the process that started it, and each
ended by `SIGTERM` to that one pid. The change was `make netbox-change NETBOX_TAG=1`'s, the branch `third-link`.
Watching was read-only, by a script of the reading's own, a pass about every 1.2 s: Prefect's listing of each
deployment's runs, `fylgja-core twin list --json`, `docker ps`, and the branch's tags and journal with the superuser's
token. Times are the host's clock, read by Python before and after each command, Prefect's state timestamps, NetBox's
and Docker's own, and the core's and the runner's logs; each timing is one run unless more are given, and an offset
between two clocks is a derivation. Every output was saved, and none held a credential of `local/.env`. The rehearsal
cut short was made twice: the reading's own session ended 7 s after the first signal and took the core and the watch
with it, so what follows of the cut rests on the second, and gives the first where its record is whole. Afterwards the
core and the runner were gone, NetBox was stopped by `make netbox-down`, its volumes kept, and the branch `third-link`
stood untagged with its two marks and one report. *(2026-11-14)*

- **Each step, on kept volumes.** `make netbox-up` exited 0 in 81.4 s: it built the image again, its build step
  `CACHED`, recreated `netbox` and `netbox-worker`, started `postgres` and the two `redis`, and said `netbox healthy
  62 s after its start` and one worker running. `make netbox-seed`, 21.4 s, every object `found` and `nothing
  written` for the accounts. `make orchestrator-env SOURCE=netbox`, 0.4 s, `holds every name already; nothing
  written`. `make prefect-up`, 9.5 s. `make netbox-hook`, once the runner served, 2.2 s, `nothing made or changed`,
  naming the deployment's id Prefect answered; and 1.8 s and 1.5 s when run again after each later start of the
  runner, the same words and the same id. `make netbox-change NETBOX_TAG=1`, 29.1 s where no branch of the name
  stood, and 29.6, 31.8 and 29.3 s where one stood. `make netbox-down`, 11.3 s. *(2026-11-14)*
- **The core's start, five times.** `GET /v1/version` was asked with no token, the first ask 0.12 to 0.16 s after
  its process's start, refused the connection each time; the first ask answered 200, the 53rd to the 58th, was sent
  1.30, 1.31, 1.28, 1.20 and 1.24 s after the start and answered 1.32, 1.32, 1.29, 1.23 and 1.26 s after it, the first
  over a store not yet made and the others over the store the one before had left, with and without a twin in it.
  The log prints those two asks of each start and none between them. `ss -Hltn` then listed `LISTEN 0 2048
  127.0.0.1:7651 0.0.0.0:*`, and `ss -Hltnp` the same line with that process's pid. *(2026-11-14)*
- **From the tag to the report.** After `make netbox-change NETBOX_TAG=1` returned, by the host's clock: Prefect's run
  of `twin-rehearse/main`, `parameters` `{"branch": "third-link"}`, had a `created` 0.70 s after the return (0.72,
  0.63 and 0.75 s in the three later runs; derivations), and the watch's first read after the return, 1.1 to 1.5 s
  after it, listed it, where its listing before the change did not hold it; at each listing asked for by hand after,
  the newest run was the first row. In the first run it read `Pending` 6.0 s and `Running` 8.8 s after `Scheduled`; the
  branch read untagged, its `last_updated` 9.2 s after `Scheduled`; the core listed one `rh-` twin, and `docker ps` its
  three SR Linux 24.7.1 containers and its two hosts', `alpine`; and the run read `Completed` 123.2 s after the return,
  its document `passed`, `took_s` 112.8, its stages `created` (77.5 s), `passed` (12.3 s), `passed` (9.5 s) and
  `skipped`, the branch's third journal entry of kind `success`, and the core listing no twin. *(2026-11-14)*
- **The runner given SIGTERM as the twin was being created: the twin is deleted, by the principal `orchestrator`.**
  That the ask is the flow's own clean-up rests on that principal in the core's audit log and on the flow's code,
  where a cancel reaches the rehearsal library's handler, which asks the twin's deletion
  (`orchestrator/src/fylgja_orchestrator/edge/flows.py`); the runner's log holds no line of the ask. Twice, the signal
  sent 0.36 s and 1.08 s after the core logged its `containerlab deploy` for the rehearsal's twin, the twin listed
  `Ready False (twin.creating)`, phase `planned`. The core's audit log then held a `delete` of that twin by the
  principal `orchestrator` 0.06 and 0.07 s after the signal; the core logged the create run `marked cancelling: its
  call on the runtime is stopped`, ran `docker ps -a --filter label=containerlab=<the twin>`, `docker network inspect`
  twice and `docker network rm` of the lab's network, and logged the create run `cancelled` (`run.cancelled`), a
  destroy run `ended ok` and `torn down, and its record deleted`, 0.69 and 1.04 s after the signal. `twin list`, read
  by the CLI, each read taking 0.6 to 1.0 s: the second time, the read answered 1.04 s after the signal still listed
  the twin and the one answered 1.77 s after it listed none; the first time a read begun 0.09 s before the signal
  listed none, its answer's time not recorded. The run read `CANCELLED` 3.1 s after the signal and filed no document
  ("Prefect 3.9.2", above). The branch stood `ready` and untagged, its `last_updated` 10.4 and 15.1 s after the run's
  `created`, before the cut, where the flow takes the tag off; and its journal held the two marks and no report: at a
  read 28 minutes on the first time, and at every read for 6 minutes the second. *(2026-11-14)*
- **The cut left a lab's containers the second time, created and never started, that no twin names.** The first time
  `docker ps -a --filter label=containerlab` listed none, read 28 minutes on. The second time it listed five,
  `clab-<the twin>-n1`, `-n2`, `-n3`, `-n1-loop-a` and `-n1-loop-b`, each `Created`, with a creation time by Docker
  0.18 to 0.23 s after the signal, which is 0.11 to 0.16 s after the delete's line in the core's audit log
  (derivations), a start time of zero, and the lab's network, by then removed, as its network; `docker ps` listed none
  of them at any read, no `containerlab` process ran, and the store's `containerlab/` and `twins/` directories were
  empty. They stood, `Created`, at every later read: 5 minutes 20 s after that core's start, which is past the code's
  default resync interval of 300 s (`core/src/fylgja_core/config.py`), that core's log holding no line since the
  tear-down, of a resync or of anything else; after that core's end; under the core started again on the same store,
  which listed `no twins`, and whose `fylgja-core twin destroy <the twin>` exited 2 in 0.9 s with `404 twin.not_found:
  No twin is named <the twin>.`; through a later rehearsal, which passed beside them, its twin given the same
  172.20.0.0/24; and through NetBox's stop and the runs under "Infrahub 1.11.11", until the reading removed them by
  name. *(2026-11-14)*
- **The core given SIGTERM.** By its pid, with no twin in its store: it exited with status 143, 0.45 s after the
  signal, its log ending `stopped by SIGTERM`, and nothing listened on its port; again 0.55 s, status 143. With a
  twin standing, a twin of the reading's own, since the cut had left none: `fylgja-core twin create p10t1
  --blueprint testdata/blueprint/three-node.json` exited 0 in 69.5 s, `Ready True (twin.ready)`; the core then
  exited with status 143, 0.43 s after its signal, and the lab's three containers read `Up` after its exit and 10 s
  on. The core started again on that store listed `p10t1: generation 1, observed 1, Ready True (twin.ready), phase
  pushed` at its first `twin list`, begun 1.4 s after its start; `fylgja-core twin destroy p10t1` exited 0 in 2.3 s,
  `verdict: ok`, its destroy run 1.7 s from asked to ended; `twin list` then printed `no twins`, and `docker ps -a
  --filter label=containerlab` no container of that lab. *(2026-11-14)*
- **The change opened again over the branch left standing.** The runner started again; `make netbox-hook` as above;
  then `make netbox-change NETBOX_TAG=1`, the branch standing `ready`, untagged, with the cut's two marks: it
  printed `the branch third-link stands: deleting it, and every journal entry on it, its marks among them, to build
  it anew from main`, `deleted the branch third-link`, `made the branch third-link`, each step written and marked
  with the blueprint ids of the builds before, `set the tag fylgja-rehearse on the branch third-link` and its line
  of how the rehearsal is asked, and exited 0 in 29.3 s; the branch had a new id at each build. Prefect then listed
  one run more, 14 where there had been 13, the two cancelled runs' rows as they were; the new run read `Completed`
  128.5 s after the return, its document `passed`, `took_s` 118.1, its stages `created` (80.1 s), `passed` (13.1 s),
  `passed` (9.9 s) and `skipped`; the journal held its two marks and the report, kind `success`; and the core
  listed no twin. *(2026-11-14)*
- **Not read:** ~~the first start on new volumes, which no purge was made for~~ (read through the demonstration on
  2026-11-17 below, "From new volumes, in a fresh clone at the candidates"; above, `make netbox-up` exited 0 in 748.9 s,
  764.4 s and 749.6 s on new volumes, and the script said NetBox healthy 732 s and 744 s after its start);
  why the second cut left containers and the first none, and what removes them short of `docker rm`; a later twin
  of the same name as one whose containers were so left; a runner cut later in a rehearsal, its twin ready or a step
  in flight, or by SIGKILL, and so a twin a cut does leave in the store; the core given SIGTERM while a create or a
  destroy runs; `make netbox-change` over a branch still tagged, or one a rehearsal is reading.

**`make netbox-demo` end to end on the local driver, again over the change it left open, its two refusals, and
`make demo-down`** *(NetBox 4.7.5, netbox-branching 1.2.3, netbox-docker 5.1.1, Prefect 3.9.2, containerlab 0.81.0,
Docker 29.8.1, `scripts/demo.py` at `af0b325`, 2026-11-14)*. Read on 2026-11-14 on the development
host, for phase 10's plan 2: the three targets run in the plan's worktree at `af0b325` with the main checkout's
`local/`, `LOCAL` the targets' default, no make variable and no `FYLGJA_` name set in the shell, and `local/.env` loaded
by the script alone; the development Infrahub first brought up by `make infrahub-up` with `local/.env` loaded, so that
the first run met it running: its first ask exited 2, the database `unhealthy` at both of the target's own starts, and
the second exited 0 in 75.6 s. Each target was run by a script of the reading's own that read its stdout and stderr
from one pipe and stamped each line with the seconds since the command's start by the host's monotonic clock, its exit
the command's own; the script under test prints no times, so every step's time below is a derivation, from its
`step <n>` line to the next line the script printed. Prefect's runs and documents and NetBox's branch and journal were
read by hand after each run, with the credentials read from the environment and sent in a header the reading built.
Every output was saved. The first run's output was searched for ten credentials of `local/.env`, and five of
`local/demo/`'s files, `tokens`, `rehearsal.json`, `core.log`, `runner.log` and `source`, for all twenty, every count
0, and those searches' results were saved; every other saved output was searched for the twenty by hand, every count
0, and those results were not saved. No purge was made, so the time from new volumes was not read. *(2026-11-14)*

- **From NetBox stopped on kept volumes, Infrahub up: exit 0 in 329.5 s, `the rehearsal passed`.** The script said
  `infrahub is up: stopping it, its volumes kept, since it starts the same deployments`, ran `make infrahub-down`
  with `PURGE=` (its words without `--purge`), which said Infrahub `stopped; its containers, network and volumes are
  kept`, 60.4 s; then `the host's checks passed`, and no line of `local/.env`, of an image pulled or of a make
  variable not passed on. Its steps: `make netbox-up` 79.6 s (`netbox healthy 60 s after its start`); `make
  netbox-seed` 17.7 s, every object `found`; `make orchestrator-env SOURCE=netbox` 0.2 s, `nothing written`, then the
  token file given the principals `demo` and `orchestrator` by their hashes; the core answering at its listen address
  1.05 s after its step began; `make prefect-up` 16.3 s; the runner serving both deployments 7.47 s after its step
  began; `make netbox-hook` 1.36 s, `nothing made or changed`; `make netbox-change NETBOX_TAG=1` 32.9 s to its line
  that set the tag, the branch `third-link` standing, as the runbook's run by hand above left it that morning, and
  built anew. The change's run was said `SCHEDULED` 5.1 s after that line (by the script's code, at its second list),
  `RUNNING` 5.0 s later and `COMPLETED` 105.7 s after it was first said, and the verdict 0.20 s after that. Prefect's
  row for it, read after: `created` 0.46 s after the tag's line by the host's clock, `start_time` to `end_time` 100.3 s
  (derivations). While the rehearsal ran the twin's three SR Linux containers and two hosts were up, and listeners
  stood on the core's port, on 4200 and on 8800; after it, no container labelled `containerlab`. The branch's journal
  held three entries: the two marks, kind `info`, and the report, kind `success`, `## Rehearsal passed: 4 stages`.
  *(2026-11-14)*
- **`local/demo/` as read after the first run.** The directory mode `0700`; `tokens` `0600`, two lines, the
  principals `demo` and `orchestrator`; `rehearsal.json` `0600`, 5,736 bytes, the document as Prefect gave it; `lock`
  `0600`; beside them the three pid files, `source`, `unsettled`, the two logs and `store/`. `unsettled` was there
  after the first run, its core still up, and absent after the second refusal below. `local/.env` held the same 55
  lines' names before the runs and after them, the demonstration appending nothing, since it gave
  `FYLGJA_API_ADDRESS` and `FYLGJA_API_TOKEN` values already. *(2026-11-14)*
- **`make infrahub-demo` with that demonstration up** exited 2 in 0.5 s, its one line `the netbox demonstration's
  runner is up, pid <its pid>: one Prefect serves one source's runner; run make demo-down first`; the processes,
  listeners and containers read before and after it were the same. *(2026-11-14)*
- **`FYLGJA_LAB_POOL=198.51.100.0/24 make netbox-demo`**, `local/.env` holding no line of that name, exited 2 in 6.7
  s: `settle` said `the runner, pid <pid>, ended` 2.06 s and `the core, pid <pid>, ended` 3.25 s into the run,
  naming no twin, then `make netbox-up` found NetBox up, recreating nothing, and the script printed `The pool
  198.51.100.0/24 has no /24 that neither a Docker network nor another twin holds. Docker networks holding part of it:
  fylgja-core-netbox_default (198.51.100.0/24). Set FYLGJA_LAB_POOL to an IPv4 network with a free /24, and start the
  core again.`, `netbox is left up: set FYLGJA_LAB_POOL in local/.env, then run make netbox-demo again` and `left up:
  netbox, the edge's Prefect; make demo-down ends what the demonstration started`. Read by hand from the
  demonstration's own logs, since rotated by later runs and not saved: the runner's log held `SIGTERM received` 1.0 s
  before the script said it ended, and the core's `stopped by SIGTERM` 0.32 s before (derivations; the signals' own
  times were not logged). *(2026-11-14)*
- **Again at once, over the change left open: exit 0 in 179.3 s, `the rehearsal passed`.** `settle` and the stop of
  the other source said nothing, nothing being recorded up and Infrahub stopped. `make netbox-up` 3.5 s; `make
  netbox-seed` 19.4 s; the core 2.09 s; `make prefect-up` 0.38 s, the server up already; the runner 3.39 s; `make
  netbox-hook` 2.03 s, the same deployment's id; `make netbox-change NETBOX_TAG=1` 30.4 s to its tag's line, saying
  `the branch third-link stands: deleting it, and every journal entry on it, its marks among them, to build it anew
  from main`. The run was said 5.2 s after that line, already `RUNNING`, and `COMPLETED` 110.7 s after it was first
  said. Prefect then listed one run of `twin-rehearse/main` more than after the first run, 18 where there had been
  17, and no new run of `stage-plan/main`; the one new run was the one the script followed, and it printed no line of
  more than one new run and none of a run not followed. The branch had a new id, untagged, and its journal three
  entries, the report the newest, kind `success`. *(2026-11-14)*
- **The maintainer's reading.** The maintainer, signed in to NetBox where the readout said, the branch `third-link`'s
  Journal tab: "The journal has three entries. The most recent is the rehearsal's passing report, with tables and
  lists rendered correctly." *(the maintainer, 2026-11-14)*
- **`make demo-down`** exited 0 in 14.9 s: `the runner, pid <pid>, ended` 1.44 s and `the core, pid <pid>, ended`
  3.10 s into it, naming no twin; `make prefect-down`, the Prefect server the first run had started ended; `make
  netbox-down` with `PURGE=`, NetBox `stopped; its containers, network and volumes are kept`; and `the netbox
  demonstration is ended: its records stay under <local>/demo`. Read after: `docker ps -a --filter label=containerlab`
  listed nothing; NetBox's five containers `Exited (0)`; `docker volume ls` the same 22 names as before the first
  run; `ss -Hltn` nothing on 4200, 7651, 8000 or 8800; none of the three recorded pids in `/proc`; `local/demo/`
  holding `source`, `tokens`, `rehearsal.json`, `lock`, the logs with the starts' before them as `.1`, and `store/`,
  and no pid file and no `unsettled`. `make demo-down` again exited 0 in 1.1 s: it ran `make netbox-down` once more,
  NetBox's containers `Stopped` at once, and said `the netbox demonstration is ended` again, `source` being kept; it
  said nothing of there being nothing to end. *(2026-11-14)*
- **The script's waits against what ran** (each ratio the bound over the slower of the two runs; derivations):
  `CORE_WAIT_S` 60 s over the core's 2.09 s, 28.7 times; `SERVE_WAIT_S` 60 s over the runner's 7.47 s, which by the
  script's code holds the read of Prefect's address before the start, 8.0 times; `APPEAR_WAIT_S` 300 s over 5.2 s
  from the tag's line to the run said, 58 times; `RUN_WAIT_S` 4200 s over 110.7 s from said to ended, 37.9 times;
  `DOCUMENT_WAIT_S` 60 s over 0.21 s, the document read at the first ask both times, 286 times ("Prefect 3.9.2",
  above). *(2026-11-14)*
- **Not read:** ~~the time from new volumes, since no purge was given~~ (read on 2026-11-17 below, "From new volumes, in
  a fresh clone at the candidates": 17m41s at v1.0.0rc1 and 17m14.6s at v1.0.0rc2; the first starts recorded are above:
  ~~NetBox healthy 748.9 s, 764.4 s and 749.6 s after its start~~ (those are `make netbox-up`'s exit times on new
  volumes; the script said NetBox healthy 732 s and 744 s after its start, and `/login/` first answered 200 748.7 s
  after `up -d`, "Through the make targets" and above it)); `STOP_WAIT_S` from a signal to the process gone, the signals'
  times not being logged; `DESTROY_TIMEOUT_S`, no twin being left for `settle` to destroy; `PULL_TIMEOUT_S`, both
  images being held; `DOCKER_TIMEOUT_S`, 60 s, and `REQUEST_TIMEOUT_S`, 30 s, every read of Docker, `ss` and the CLI
  and every request having answered, but none stamped apart from the lines around it; a `make netbox-demo` that fails
  at a step or ends with a verdict other than `passed`.

**Not read**: what a rule meets after a merge; a sync or a merge that fails; the time a read takes
of a scope beyond a handful of devices; a render under the
header of a branch that is `syncing` or `merged`; a rule's conditions on anything but a tag's slug;
~~port 4200 itself reached from the worker~~ (read on 2026-11-13 above); a receiver that takes a
webhook's connection and answers late; how long
NetBox keeps a failed background task; webhooks sent by more than one worker; the
change-request layer, which the community edition does not install; a merge validator run; a
tag set while Prefect answers and no runner serves `twin-rehearse/main`, and what becomes of the
run made then; a tag set while a runner of the source `infrahub` serves the two deployments; a
tag set on a branch still provisioning, whose write is taken (above), and whether it sends the
webhook; a `DELETE` of a branch NetBox still holds `new`, or one
that is `syncing`, `merging` or `failed`; and `merge`, `revert`, `archive` and `recover` asked with
the example's token, for each of which the plugin's source names a permission, where the one action
run, `sync`, was refused first in NetBox's own words; whether changelog rows commit in the order of
their ids; and what a branch's bracket meets of what lives on `main` alone and is not branched, the
reader account's permissions among them, since a branch's read reads its own changelog and not
`main`'s; and NetBox's retention of its changelog, whether a row can be pruned while a read is
made; a NetBox with no branching plugin; what NetBox answers a platform's row to an account without
`view` on `dcim.manufacturer`; the largest page NetBox gives, `limit=5000` answering 135 rows whole;
a `view` grant with constraints, what a list and its `count` answer under one; on a read of `main`,
a write that adds no row to `main`'s changelog, a change of an account's permissions or of a
group's among those not read; a write NetBox makes outside a request (in part read on 2026-11-13 above: the
worker's provisioning moved a branch `new` to `ready` and added no row to `main`'s changelog), a data source's sync, a
management command or the shell; and a revert of a merged branch, what it writes to `main`'s
changelog, and one made during a read of `main`.

**From new volumes, in a fresh clone at the candidates** *(NetBox 4.7.5, netbox-branching 1.2.3)*

Read on 2026-11-17 through `make netbox-demo`, run by the maintainer in a clone of the public repository at each tag,
on a host emptied first. *(2026-11-17)*

- **Both passed.** At v1.0.0rc1 in 17m41s of wall time, the rehearsal 114.7 s; at v1.0.0rc2 in 17m14.6s, the
  rehearsal 4 stages in 114.9 s. Each Journal's newest entry, as the maintainer read it: passed, `main` created 15
  hold, `third-link` and `n1-address` passed 19 hold each, `head` unchanged. *(2026-11-17)*
- **The first start on new volumes failed again, and the wait held.** At v1.0.0rc2 Compose called `netbox` unhealthy
  122 s into its first start and exited 1; the script said `netbox healthy 793 s after its start` (732 s on
  2026-11-12, above), asked once more and started the worker. That wait is most of the demonstration's time from new
  volumes. NetBox listened on `127.0.0.1:8800` alone. *(2026-11-17)*

## NetBox 4.7.6 with netbox-branching 1.2.4

Read on 2026-12-22 on the development NetBox on the development host, netbox-docker 5.1.2, Compose
project `fylgja-core-netbox` on new volumes, seeded by `make netbox-seed`, the contract tier having
run against it: each bullet of "NetBox 4.7.5 with netbox-branching 1.2.3" the reader's code leans
on, read again as closely as the bullet allows. Every request was sent with httpx 0.28.1; "the
reader's command" is `core/.venv/bin/fylgja-netbox` at 244f1f5, with the reader's token. Writes
went to branches `reading-12-*` and, on `main`, to objects of the reading's own (devices,
interfaces, cables, addresses, tags, a context, an account and its permissions); the seed's objects
were edited under a branch's header alone. Everything made was removed after, `seed.differences`
then answered `[]` and no branch stood; `main`'s changelog, 116 rows and latest id 327 before the
first script, keeps the reading's rows. Files of the images were read with `docker exec` and, for
4.7.5's, a throwaway container of its image. Other test suites ran on the host at times; the load
average was 0.9 to 3.9. The scripts are in `local/maintenance/2026-12/netbox-4.7.6-reading/`, with
their logs; what was read by hand and by no script is in `logs/by-hand.log`. Each timing is one
request's, one run, unless a range or a count is given. *(2026-12-22)*

**The status, the tokens and the account**

- **`/api/status/`** names `netbox-version 4.7.6`, `django-version 6.1.3`, `python-version 3.14.4`
  and `plugins {netbox_branching: 1.2.4}`, beside the same four other members. As on 4.7.5.
- **`/api/status/` with the token** names `netbox-full-version 4.7.6-Docker-5.1.2` and
  `rq-workers-running 1`. As on 4.7.5. The worker was not stopped, so its count without one was not
  read.
- **Provisioning answers the token once.** 201 in 1.47 s, the same fifteen members, `key` 12,
  `token` 40, `version 2`, `write_enabled true`, `enabled true`, `expires null`, `allowed_ips []`;
  presented as `Authorization: Bearer nbt_<key>.<token>` it was taken, and once deleted was 403
  `Invalid v2 token`. As on 4.7.5.
- **The refusals.** A wrong password and a user that does not exist, each 403 `Invalid
  username/password`; a v2 token never made, 403 `Invalid v2 token` on `/api/status/` and
  `/api/dcim/devices/`. As on 4.7.5.
- **A list the account may not view is 403**, `You do not have permission to perform this action.`,
  with no header and under one. Eight of the nine types passed at the grant of `view` on that type
  and not before, `dcim.device` last, with the render's grants. As on 4.7.5.
- **A render needs `view` and `render_config` on `dcim.device`, and a token that may write.** 404
  `No Device matches the given query.` with neither, with `render_config` alone and with `view`
  alone (which 4.7.5's bullet does not name); 200 with both, as two permissions or as one, with
  nothing else granted, the superuser's bytes; 403 with `write_enabled false`, whose device list
  was 200. As on 4.7.5.
- **A platform's row carries its manufacturer without `view` on `dcim.manufacturer`.** With `view`
  on `dcim.platform` and none on `dcim.manufacturer`, `dcim/platforms/` answered the `manufacturer`
  whole, `name` `Nokia`, while `dcim/manufacturers/` was 403. Not read on 4.7.5.
- **An account that is no superuser.** 400 with no password; 201 with one, the same thirteen
  members; the superuser's token for it 201 with provisioning's members and `pepper_id`, its
  `token` `null` when read again and in `?key=`; its own provisioning 201; with no grant each token
  read `/api/status/` and listed the account's own two tokens. As on 4.7.5.

**Lists, filters and rows**

- **A REST list answers `count`, `next`, `previous` and `results`.** Three devices two a page:
  `count 3`, two results, a `next` of `limit=2&offset=2`; the seed's fifteen interfaces on one
  page, no `next`. In GraphQL `device_list` takes `filters` and `pagination`, and the only fields
  of `Query` whose names hold `count` or `total` are `provider_account` and
  `provider_account_list`. As on 4.7.5.
- **A page of 100 is answered whole.** 120 interfaces made by one `POST` under the header in 18.06
  s; `limit=100` answered `count 120`, 100 results and a `next`, in 1.10 s; `offset=100` 20 results
  from `p100`, no `next`, in 0.55 s; `limit=0` and `limit=5000` the 120; no `limit` 50;
  `offset=120` and `500` `count 120` and none; every interface under the header, 135 of 135. As on
  4.7.5.
- **A page of 100 under a branch's header.** The bullet above was read under one, by the reader's
  token. `n2 ethernet-1/1` disabled under the header read `false` there and `true` with none. As on
  4.7.5.
- **A parameter NetBox does not know is ignored**: `?nosuch=1` answered 6 devices of 6 and 135
  interfaces of 135, the `next` carrying it. As on 4.7.5.
- **`?name=` on tags and on configuration contexts is exact and case-sensitive**: 1, 0 and 0 for
  each, in the three cases. As on 4.7.5.
- **`plugins/branching/branches/?name=` answered the branch of that name alone**: with
  `reading-12-rows` and `reading-12-rowsb` standing, each its own row; a prefix, another case and
  an absent name `count 0`. As on 4.7.5.
- **`?tag_id=` on devices is honoured**: 3 of 6, as `?tag=fylgja`; an absent id 400 `Select a valid
  choice. 999999 is not one of the available choices.` As on 4.7.5.
- **`?id=` given twice answers the two objects**, on platforms and on cables; beside an absent id
  the one; the absent id alone `count 0`. As on 4.7.5.
- **`?device_id=` given twice on interfaces answers both devices' ports**, 10; an absent id 400,
  and so a branch's device asked with no header. As on 4.7.5.
- **An id no device has, asked by `?device_id=`, is 400 to the reader's token**, in those words. As
  on 4.7.5.
- **The rows of those lists.** Every member list the 4.7.5 bullet gives, of a tag, a device's
  `tags` and `platform`, a platform (nineteen) and its `manufacturer`, an interface's `device`,
  `type` and `cable`, and a cable (twenty-two) and its sides, was the same; four ports cabled and
  eleven `null`; `mgmt_only` on each `mgmt0` alone. As on 4.7.5.
- **A branch listed by its name** is one row of the same sixteen members, `status` `{value: ready,
  label: Ready}`. As on 4.7.5.
- **A cable's representation**, by its id, has the list row's twenty-two members, `label` `""`,
  each side `{object, object_id, object_type}` with the same `object`. As on 4.7.5.
- **A device made with no name** reads `name: null` and `display` `Nokia 7220 IXR-D2L (<its id>)`.
  As on 4.7.5.
- **A platform made with no manufacturer** reads `manufacturer: null`; its nineteen members are the
  seed's, none naming a version. As on 4.7.5.
- **An interface's `type`**, by its id, reads `virtual`, `lag` and `bridge` with the labels
  `Virtual`, `Link Aggregation Group (LAG)` and `Bridge`. As on 4.7.5.
- **`dcim/interfaces/?device_id=` answers each type's value**, the same three, under the header. As
  on 4.7.5.
- **A cable from an interface to a front port was taken**, `object_type` and `link_peers_type`
  `dcim.frontport`; two interfaces on one side were taken, the B interface's `link_peers` both; a
  cable with no B side, both ways, 400 `Must define A and B terminations when creating a new
  cable.` As on 4.7.5.
- **Each list the reader sends answered by the reader's token, none refused**, with 4.7.5's counts:
  1, 3, 1, 15, 2 and 0, no `next`. As on 4.7.5.
- **The reader's requests took**, five times each on `main` and under a header: `/api/status/` 0.01
  to 0.03 s, the tag 0.09 to 0.13, the devices 0.46 to 0.83, the platform 0.14 to 0.18, the fifteen
  interfaces 0.57 to 0.99, the two cables 0.21 to 0.26, a branch by its name 0.09 to 0.42, the
  context 0.22 to 0.26, the changelog's latest id 0.08 to 0.11. The slowest list read was every
  interface under the header at `limit=0`, 1.29 s, which the reader does not send; a page of 100,
  as the reader asks, took 1.10 s, and the slowest render 1.21 s. As on 4.7.5, the cables quicker
  (1.11 s there).

**A branch**

- **`POST /api/plugins/branching/branches/ {name}`** answers 201 with `status new`, the same
  sixteen members, `schema_id` eight characters, no `is_stale`; `PATCH` wrote its `description` and
  its `tags`; `DELETE` of a `ready` branch 204, in 2.17 to 3.35 s. As on 4.7.5. `comments` was not
  written.
- **A new branch holds what `main` held, and is `ready` in 4.3 to 6.7 s**, one at 8.2 s, made just
  after the branch deleted before it was `ready` (below). Five made one after the other were
  `ready` 6.54, 6.24, 6.14, 5.58 and 4.64 s after their request, and under each header every one of
  the twenty lists `main` holds rows in (274 to 278 rows) was `main`'s, member for member, the
  three renders the same bytes and the changelog empty.
- **`X-NetBox-Branch` asks no grant of its own.** Each list answered the same status under the
  header as with none at every grant; before `view` on `netbox_branching.branch` the changelog
  answered `count 0` under the header beside `main`'s 117. As on 4.7.5.
- **A branch reads `main` as it stood when the branch was made.** A device of the reading's on
  `main`, its port set `enabled: false` there after the branch: `true` under the header, by its id
  and in the list, to each token, and rendered `enable`; `false` and `disable` on `main`; the row
  on `main`'s changelog alone; `status` and `last_sync` unmoved. As on 4.7.5.
- **A configuration context made on a branch is the branch's alone**: 1 under the header, 0 on
  `main`; active with no assignment, in each device's `config_context`; inactive, in none, and
  still listed with its `data`. As on 4.7.5.
- **A header naming a `schema_id` no branch has is 400**: `text/html; charset=utf-8`, the 25 bytes
  `Invalid branch identifier`, the form 4.7.5's bullet did not read.
- **A render under the header of a deleted branch is 400 in `text/html`**, those 25 bytes, in 0.02
  s; the device list and the changelog the same. As on 4.7.5.
- **A merged branch's header is refused, and the branch can be deleted.** 400 `text/html;
  charset=utf-8` `Selected branch is not ready.` to each token, on the changelog and the devices,
  and on a render, not read before; its `DELETE` 204, one `netbox_branching.branch` `delete` row.
  As on 4.7.5.
- **A `DELETE` sent at once after the create was taken, and left the branch's schema behind.**
  Once: 204, 0.15 s after the create by the changelog's times, the branch then listed by none; the
  `Provision branch` job errored on a foreign key, the branch gone, and the PostgreSQL schema
  `branch_<schema_id>` stood until it was dropped by hand. On 4.7.5 two such, sent later, were 500;
  whether the version or the moment made the difference was not read.

**The renders**

- **`POST /api/dcim/devices/<id>/render-config/` renders the branch the header names.** With no
  change, `main`'s bytes for each of three; a description moved none; `n2 ethernet-1/1` disabled
  moved `n2`'s alone and none of `main`'s; four renders of one state gave the same bytes. As on
  4.7.5.
- **Three devices render in 1.44 to 2.21 s**, ten times, one in 0.46 to 1.21 s, 1,261, 1,323 and
  1,261 bytes. `Accept: application/json` answers `{configtemplate, content}`, `configtemplate` of
  `description`, `display`, `id`, `name` and `url`. As on 4.7.5.
- **A device with no template is 400** `text/plain; charset=utf-8`, the same 54 bytes; a branch's
  device with no header 404; a syntax error 500 `TemplateSyntaxError: Expected an expression, got
  'end of statement block'` with its line; a missing attribute 500 `UndefinedError: …`. As on
  4.7.5.
- **A device whose platform has no template is 400**, the same 54 bytes. As on 4.7.5.
- **A template that fails for one device refuses that device alone**: `n2` 500, 77 bytes, `n1` and
  `n3` 200 with their earlier bytes; the template's own code set again, all three as before. As on
  4.7.5.
- **A template that renders nothing answers 200 with no byte**; `{{ "\n" }}` one byte and `{{ "
  \n\t" }}` four. As on 4.7.5, in 0.26, 0.43 and 1.21 s.
- **A render's last byte is the template's.** Code sent with a newline at its end was read back
  without it and rendered text ending `;`; a newline inside a loop was kept. As on 4.7.5.

**The changelog**

- **A branch has a changelog of its own.** A new branch's held none; edits under the header added
  rows to it alone, a journal entry to `main`'s alone; a render added none to either;
  `plugins/branching/changes/` 24 rows beside the changelog's 61. As on 4.7.5.
- **`?limit=1&ordering=-id` answers the row of the highest id**, and `?limit=1` alone, on `main`
  (`count 184`, id 620) and a branch (61, id 627), to each token; ids rising and distinct. As on
  4.7.5.
- **`?id__gt=<n>&ordering=id` is honoured**: exactly the rows above, 91 of 184 and 30 of 61; above
  the highest `count 0`. As on 4.7.5.
- **`?id__lte=<n>` on `core/object-changes/` is honoured, and an unknown parameter is not.** 93 and
  31 rows, the list's own, `id__lt` one fewer, `limit=1` the same `count`, `id__lte=0` `count 0`,
  `id__nosuch` the whole. As on 4.7.5.
- **What each write added**, read at once after each write, again 1.5 s later, and on `main` 8 s
  after the last. A branch made, changed (`tags` set, `description`) and deleted, a journal entry
  written, changed and deleted, a tag made on each side and three interfaces made: one row an
  object on the same side, of the same kind, as on 4.7.5. **Otherwise:** the branch object's
  `PATCH` of `tags` to `[]` cleared them and added no row, where 4.7.5 added one
  `netbox_branching.branch` `update`; sent with a `description` it added one, whose
  `postchange_data` still named the tag; by `remove_tags` one. On a device `tags: []` added its row
  by every route tried (`PATCH`, `PUT`, in bulk, on a branch and on `main`).
- **The ids of the two changelogs interleave, and no id was in both**: a branch's ran 513 to 627
  with 54 of `main`'s between. As on 4.7.5.
- **A row's members** are the same sixteen. As on 4.7.5. Every `update` row of the writes
  `04-changelog.py` made, those of **What each write added** and of the next bullet's cable,
  address and MAC writes, held `prechange_data`; of the branch object's rows by `add_tags` and
  `remove_tags`, sent by another script, whether they held it was not read.
- **Side effects (NetBox #23617): no row came late, and the kinds were the same on `main` and on a
  branch.** A cable made, six rows: `dcim.cable` `create` and `update`, two `dcim.cabletermination`
  `create`, two `dcim.interface` `update`; deleted, five: two terminations and the cable `delete`,
  two interfaces `update`; an end moved, five. A device's primary address set, one, `dcim.device`
  `update`; that address deleted, two, `ipam.ipaddress` `delete` and `dcim.device` `update`. A
  primary MAC set, one. A device deleted, one for each object that went. A write of the value held
  already, none. These were not recorded on 4.7.5, so whether their count changed is not known.
- **No write tried moved what the reader reads without a row.** On a branch, 46 writes were each
  followed by the reader's lists and renders of the scope: tags by each route, names, a platform,
  its manufacturer, types, `mgmt_only`, cables, addresses, a template, contexts' data and
  assignments, local context data, deletes; and five of tags on `main`. Whatever moved had its row.
- **A sync adds no row to either changelog, and changes what the branch reads.** The job, of the
  same members, `pending`, `running`, `completed` 1.01 s after the answer, no error, no log entry;
  the branch `ready`, `syncing`, `ready`, its `last_sync` moved; the reader's tag list `count 0`,
  400 `text/html` `Selected branch is not ready.`, `count 1`; no row on either side. As on 4.7.5.
- **The edit of `main` above, synced**: after that sync the port read `false` under the header, to
  each token. As on 4.7.5.
- **In three runs no two loops that opened and closed on one id rendered different bytes.** 60 s
  each: 1 thread, 94 `PATCH`es, 94 rows, 77 loops, 6 closed on their id; 4 threads, 99, 32 rows, 74
  loops, 51 closed, 19 ids shared; 10 threads, 102, 34 rows, 55 loops, 28 closed, 8 shared. Every
  one of the 85 rendered the bytes of the state its id's last row records. As on 4.7.5, with more
  ids shared. Two opposite `PATCH`es sent together, 80 rounds: the state was the last row's each
  time.

**The probes**

- **The seeded context, listed by its name, is the declaration the seed sent**: `count 1`, the same
  members, `is_active false`, the one probe `n1-loop`; an absent name `count 0`. As on 4.7.5.
- **Under a branch's header the context is `main`'s until the branch edits it, and its edit is the
  branch's alone**: both probes there, one on `main`, one row `extras.configcontext` `update`,
  `n1`'s `config_context` empty. As on 4.7.5.
- **A key of an active context renders, and no key of the inactive `fylgja-probes` is defined**:
  `key=p9-value probes=False probes_version=False` and a newline, to each token. As on 4.7.5.

**The upgrade's leads**

- **The database pool is not on in the development NetBox.** netbox-docker 5.1.2's
  `configuration.py` sets `OPTIONS {pool: True}` and `CONN_MAX_AGE 0`, but `netbox/dev/plugins.py`
  gives a `DATABASES` of its own and the last file loaded answers for the whole setting: in force
  were `CONN_MAX_AGE 300` and `OPTIONS {}`. So the contract tier ran with no pool.
- **With no pool and with one, no answer showed another branch's state.** From 8 connections at
  once, 7 reading and 1 writing to two branches, 560 reads interleaved over `main` and the two (a
  port, a list, tags, the changelog, a render): each 200 and its own side's, in 78.8 s, median 0.56
  s. The same 560 through a second granian of the reading's own in the container (2 workers, 4
  threads, `pool: True`, `CONN_MAX_AGE 0`, the same database): each 200 and its own side's, median
  1.4 s.
- **With the pool on, PostgreSQL's connections rose from 41 to between 66 and 70** with two workers
  and three aliases, `main` and two branches; psycopg's pool opens four connections by default and
  Django keeps one pool an alias a process, so 24 is the derivation. 56 stood a minute after the
  branches were deleted and 32 once that server ended. `max_connections` is 100; it was not
  reached.
- **The server is granian 2.8.8 with 4 workers and 4 blocking threads each**,
  `GRANIAN_BLOCKING_THREADS` being 5.1.2's addition to `launch-netbox.sh`; 5.1.1's names 4 workers
  and no thread count. The 4.7.5 section records neither, nor a keep-alive.
- **An idle connection is kept 30 s.** One left 2, 6, 20 and 28 s was answered again; those left
  longer were closed by the server 30.0 s after the answer.
- **The bracket caught each write its docstring claims to**, by the reader's command through a
  proxy that made one write as a request of the read passed. Refused, `read.moved`, on a branch and
  on `main`: an interface edited, edited and set back, and edited after the last render; an address
  made; the scope's tag taken off a device; and 120 interfaces uncommitted at the open and
  committed during the read, by the latest id and by the count below it both, the first time a late
  row was provoked. On a branch: the template edited, the cable deleted, a device deleted before
  the interfaces' list; a sync whole, one begun at the first render, and one begun after the close
  had read the branch; a delete; a merge. On `main`: a branch merged, and a merge reverted, one
  `dcim.interface` row each. Not refused, with the same blueprint as before and after: a journal
  entry, the branch object's description, `main` edited under a read of a branch, another branch
  deleted.

**Not read:** `rq-workers-running` with the worker stopped; the same requests on 4.7.5 beside
these; the pool under the instance's own four workers, or with more than two branches, and what
NetBox answers once PostgreSQL's connections are spent; what an event rule on the branch's tag does
when `tags: []` clears it with no row; a late row alone, with none above the open's id; a data
source's sync, a management command or any write outside a request; NetBox's retention of its
changelog; a `view` grant with constraints. *(2026-12-22)*

## Nautobot 3.2.8 with Golden Config 3.0.8

Read on the development host on 2026-11-19, before phase 11 was settled, by throwaway scripts over httpx 0.28.1 and by
reading the installed source where a bullet says so. The stack was a Compose project, `fylgja-phase11-spike`, under
`local/phase-11/spike/`:

- `networktocode/nautobot:3.2.8-py3.12`, with one layer adding `nautobot-golden-config==3.0.8` by `pip install`, which
  brought `nautobot_plugin_nornir` 3.4.0;
- `postgres:17-alpine` and `redis:7-alpine`;
- a worker running `nautobot-server celery worker`;
- a Git server, `python -m http.server` over a bare repository made servable by `git update-server-info`, so a
  repository Nautobot clones over plain HTTP from the Compose service `git`, port 8000, path `/templates.git`.

The project's network was 203.0.113.0/24, and Nautobot was published on loopback port 8810.
`nautobot_config.py` was the core settings, `ALLOWED_HOSTS = ["*"]`, and Golden Config with intended configuration and
the SoT aggregation query enabled and its other features off. The fixture was made through the API: two to four
devices tagged `fylgja` on one location, a platform `srl` (`network_driver` `nokia_srl`), one interface each, one
cable and two addresses. No tracked file ran in these readings, and the spike was removed after them. Nautobot's
Version Control app was not installed. *(2026-11-19)*

- **The releases, as PyPI's JSON API answered on 2026-11-19:**
  - `nautobot` 3.2.6 on 2026-09-28, 3.2.7 on 2026-10-13, 3.2.8 on 2026-10-27 and 3.2.9 on 2026-11-09, each beside a
    2.4 release the same day;
  - `nautobot-golden-config` 3.0.8 on 2026-09-28 and 3.1.0 on 2026-11-13, each requiring `nautobot<4.0.0,>=3.1.0`.

  So 3.2.8 and 3.0.8 were each the newest release at least two weeks old that day. *(2026-11-19)*
- **The image holds no `uv`** on its `PATH`, and `pip` 26.2.2. *(2026-11-19)*

**Running it**

- **A first start on new volumes answered `/health/` with 200 after about ten minutes**, nearly all of it
  migrations. The names of the migrations include `dcim.0088_cabletocabletermination`,
  `dcim.0090_remove_cable_old_gfk_fields` and `dcim.0091_cablepath_add_lane_fields`.
  - Docker called `nautobot` unhealthy throughout the readings while `/health/` answered 200.
  - A worker started beside it ran the image's entrypoint and migrated too, and failed with `relation
    "extras_metadatatype" already exists`. Given the entrypoint `nautobot-server celery worker`, it started and
    connected to Redis. *(2026-11-19)*
- **`/api/status/`** names `nautobot-version 3.2.8`, `django-version 5.2.18` and `python-version 3.12.16`.
  - It names `nautobot-apps` and `plugins`, each `{nautobot_golden_config: 3.0.8, nautobot_plugin_nornir: 3.4.0}`,
    and `celery-workers-running`.
  - Every response carried `API-Version: 3.2`.
  - The superuser and a token, presented as `Authorization: Token <key>`, were made at the first start by
    `NAUTOBOT_CREATE_SUPERUSER` and `NAUTOBOT_SUPERUSER_API_TOKEN`. *(2026-11-19)*

**Lists and filters**

- **A filter Nautobot does not know is refused.** It answers 400, `{"<name>": ["Unknown filter field"]}`, and
  `ordering` is answered so too.
  - Devices are scoped by a tag with `?tags=fylgja`; `?tag=` is refused.
  - A tag no tag has is refused as a value: `?tags=nonexistent` answered 400, `{"tags": ["Select a valid choice.
    nonexistent is not one of the available choices."]}`. `/api/extras/tags/?name=` answered `count 1` for `fylgja`
    and `count 0` for a name no tag has.
  - A list answers `count`, `next`, `previous` and `results`; `?limit=1` gave one row and a `next` with
    `offset=1`.
  - `?limit=0` and `?limit=5000` each answered all four rows with no `next`. The page-size limit, which in
    Nautobot 3.2 is no Django setting, was not read. *(2026-11-19)*
- **A cable is made with `termination_a_type`, `termination_a_id`, `termination_b_type` and `termination_b_id`**
  (`dcim.interface` each), answered 201.
  - Its representation holds `termination_a` and `termination_b`, their ids, and `terminations` as a map of lanes,
    `{a1: …, b1: …}`.
  - It also holds `total_lanes 1`, `connected_lanes 1` and `cable_type null`.
  - `?device=r1` lists it. *(2026-11-19)*
- **An address is made in the namespace `Global`** and takes as `parent` the prefix that holds it, `type host`.
  - It is put on an interface by `POST /api/ipam/ip-address-to-interface/ {ip_address, interface}`.
  - Two of the request's changelog rows were updates of the address and of the interface; whether it wrote one for
    the assignment itself was not read. *(2026-11-19)*
- **A configuration context made with `is_active: false`** is listed by `?name=` with `count 1` and `is_active
  false`, its `data` as written. The fixture's device `r1` did not take it, its `config_context` `{}` read over
  GraphQL and over REST with `?include=config_context`. *(2026-11-19)*

- **A platform carries its `manufacturer`**, beside `network_driver`, `network_driver_mappings`, `napalm_driver`
  and `napalm_args`. **An interface carries `enabled` and `mgmt_only`**, as booleans, and `type` as `{value,
  label}`, with `cable`, `cable_peer`, `connected_endpoint`, `ip_address_count`, `lag`, `parent_interface` and
  `module` among its members. *(2026-11-19)*
- **Core's one render takes the template and the data in the request.** `POST /api/core/render-jinja-template/
  {template_code, context}` answered 200 with `rendered_template` and `rendered_template_lines`. A device has no
  render: `POST /api/dcim/devices/<id>/render-config/` and `…/config/` answered 404. *(2026-11-19)*

**The changelog**

- **`/api/extras/object-changes/` lists the newest row first, and a row's `id` is a UUID**, so no id orders the rows.
  - A row carries `time` to the microsecond, `request_id`, which the rows of one request share, `action`,
    `changed_object_type`, `changed_object_id`, `object_repr`, `user_name` and `change_context` (`web` for the API).
  - `?time__gt=` and `?time__gte=` filter by time: `time__gt` of the newest row's time answered `count 0` and
    `time__gte` `count 1`.
  - In the installed source `time` is `auto_now_add`, set when the row is written. ~~When a row written inside a
    longer transaction becomes visible was not read.~~ (Read the same day, below, "A row written inside a longer
    transaction becomes visible at its commit, with the time it was written.") *(2026-11-19)*

**Golden Config's render**

- **The installed app holds one setting, `Default Settings`**, of weight 1000, with no `jinja_repository` and no
  `sot_agg_query`, and with a dynamic group of devices, `GoldenConfigSetting Default Settings scope`, whose filter
  `{}` had 0 members. *(2026-11-19)*
- **A device is rendered only while it is a member of a setting's dynamic group, and the members are stored.**
  - Before the filter was set, a render answered 400 `{"detail": "No Golden Config settings found for this
    device"}`.
  - `PATCH` of the filter to `{"tags": ["fylgja"]}` gave two members.
  - Two devices tagged afterwards were refused in the same words until the group was saved again with the same
    filter. That gave four members and added one changelog row, an update of `extras.dynamicgroup`.
  - In the installed source, membership is recomputed when the group is saved, by `update_cached_members()`, or by
    the job `RefreshDynamicGroupCaches`; ~~what that job writes to the changelog was not read~~ (read the same day,
    below, "A device tagged after the group's save is refused until the group's members are refreshed, and
    `RefreshDynamicGroupCaches` refreshes them writing no changelog row"). *(2026-11-19)*
- **`GET /api/plugins/golden-config/generate-intended-config/?device_id=<id>`** answers 200 with JSON members
  `intended_config`, `intended_config_lines`, `graphql_data`, `diff` and `diff_lines`.
  - `intended_config` is the rendered text; `diff` was `null` with no stored intended configuration.
  - A successful render took 0.45 to 0.90 s.
  - In the installed source the view's only permission class is `IsAuthenticated`, and the device is looked up
    within what the account may view. *(2026-11-19)*
- **What a render answers when it cannot render**, each 400 `{"detail": …}`:
  - a template that raises: `Error rendering Jinja template: Subtask: GENERATE CONFIG (failed)\n`, the cause (here
    Jinja's `UndefinedError`, Golden Config's `E1010`) in Nautobot's log alone;
  - a template file absent from the repository: `Error rendering Jinja template: Jinja template eos.j2 not found in
    git repository templates`;
  - a device id that names no device: `Device with id '<id>' not found`;
  - an account with no permissions, for a device that exists: the same words, so neither is told from the other;
  - read on 2026-11-20 for a well-formed id no device has (`?device_id=00000000-0000-4000-8000-000000000001`): HTTP
    400, `Content-Type: application/json`, a body of one member, `detail`, whose message began `Device with id`; the
    changelog (`/api/extras/object-changes/?limit=1`) read 6296 rows with the same newest row, `81c75f0b…`, at
    `2026-11-20T18:05:35.429101Z`, before and after, so the refusal wrote none.

  A template of whitespace alone answered 200 with `intended_config` `"   \n"`, so an empty render is the reader's
  to tell. A failing render took 10.1 to 11.5 s. *(2026-11-19)*
- **The template is given the query's `device` spread as names, and a top-level `name` is lost.**
  - In the installed source, Golden Config puts the GraphQL data's `device` into the Nornir host's data, and its
    dispatcher calls `task.run(**task.host, …)`.
  - `name` is `task.run`'s own argument, so a query selecting `name` failed with `'name' is undefined` and the log
    said `task 'r1' failed`.
  - Selected as `hostname: name`, it rendered.
  - A template's last newline is dropped: `…{% endfor %}\n` rendered ending in the loop's own newline, and
    `"   \n\n"` as `"   \n"`. *(2026-11-19)*
- **A render writes nothing of Golden Config's and starts no job.** The count of `GoldenConfig` rows and of job
  results stayed 0 over every render. *(2026-11-19)*

**The template repository**

- **A Git repository registered over the API** with `provided_contents ["nautobot_golden_config.jinjatemplate"]`
  answered 201 with `current_head ""`, and no job was started (job results: 0). *(2026-11-19)*
- **Every render fetches the repository's branch first, and records a new head in the changelog.**
  - In the installed source, the view calls `ensure_git_repository(repository)` with no `head`, which checks out the
    branch's latest commit and saves `current_head` where it differs.
  - Run against that:
    - the first render, of a repository never synced, cloned it, moved `current_head` from `""` to the commit, and
      added one changelog row, `update extras.gitrepository templates` by the rendering account;
    - after each push, the next render moved `current_head` to the commit pushed and added one such row;
    - a render with nothing new to fetch added none.
  - A superuser's token with `write_enabled` false rendered, and its render moved `current_head` and added the row.
  - So did an account that is no superuser and whose one permission was `view` on `dcim.device`. The row it
    caused was written under its name.
  - No response names the commit it rendered from. *(2026-11-19)*
- **The query runs with the rendering account's grants, and a render of what the account cannot see is answered
  200 without it.** That same account rendered `r1` with 200, but the template's loop over the device's interfaces
  rendered none: `intended_config` held the hostname and no `interface` line. The superuser's render of the same
  device, one push earlier, held it. *(2026-11-19)*
- **Golden Config's `branch` names a branch of the template repository.** In the installed source, the view clones
  the repository's `branch` into a directory and renders from it, and refuses the parameter below Nautobot 2.4.2.
  It was not run. *(2026-11-19)*

Read on 2026-11-19 on the development instance, before phase 11's install files were tracked: the three files phase
11's first plan names for `nautobot/dev/` written under `local/nautobot/reading/dev/`, as the Compose project
`fylgja-core-nautobot` (`-p fylgja-core-nautobot --project-directory <reading> --env-file <reading>/.env -f
<reading>/dev/compose.yml`, the three versions and the two directories in Compose's environment) on loopback port
8810, under Docker 29.8.1 and Docker Compose v5.6.0, started on new volumes and run by hand. Requests were curl's and
throwaway scripts over httpx 0.28.1; the three passwords and key were `secrets.token_urlsafe(48)` and the superuser's
token `secrets.token_hex(20)`, never printed, and no value of them was found in any container's log. The templates
were a bare repository made by `git init --bare --initial-branch=main`, commits and `git update-server-info`. Scratch
objects were named `p11-read-*`; the instance and its volumes were removed after, and the image kept. Each timing is
one run. *(2026-11-19)*

**The image and its pins**

- **Network to Code publishes `networktocode/nautobot:3.2.8-py3.11`, `-py3.12`, `-py3.13` and `-py3.14`**, each an
  index of `linux/amd64` and `linux/arm64` built 2026-10-27; `-py3.15` is not found.
  - `-py3.14`'s index is `sha256:7818c7a0d0a9ca3eeb5af4e379f432653dceabcd9ccf654dea4458b547a6f6f9`, its Python
    3.14.10; `-py3.12`'s is `sha256:1145d53abc59eab14fe9494ad2e209901627280ec7be1ac2f587b49abdd0862f`, its Python
    3.12.16.
  - Every reading below was made on `-py3.14`. *(2026-11-19)*
- **The newest Postgres 17 and Redis 7 alpine tags whose index was pushed two weeks before**, as Docker Hub's tag API
  and `docker buildx imagetools inspect` answered on 2026-11-19:
  - `postgres:17.10-alpine`, index `sha256:742f40ea20b9ff2ff31db5458d127452988a2164df9e17441e191f3b72252193`, its
    images built 2026-07-07 and the tag pushed 2026-07-08. `17.11-alpine`'s images were built 2026-11-05, but its
    tag was pushed 2026-11-11, and `17.12-alpine`'s on 2026-11-19.
  - `redis:7.4.11-alpine`, index `sha256:d9436322172a5b482c187bf1f363d3c4fea086fcca6b9c8a94de8f0f39ed3193`, its
    images built 2026-10-21 and the tag pushed 2026-10-26. `7.4.12-alpine`'s images were built 2026-11-09.
    *(2026-11-19)*
- **The image runs as `nautobot` (uid 999), and its Python is no virtual environment.** `python` is
  `/usr/local/bin/python`, `sys.prefix` `/usr/local`; Nautobot 3.2.8 is installed in
  `/usr/local/lib/python3.14/site-packages`, owned by root and not writable by `nautobot`, and no
  `EXTERNALLY-MANAGED` marker is there.
  - The image exposes 8080 and 8443. Its entrypoint is `/docker-entrypoint.sh` and its command `nautobot-server start
    --ini /opt/nautobot/uwsgi.ini`.
  - Its health check is `nautobot-server health_check`, interval 10 s, timeout 10 s, start period 300 s, 3 retries.
  - `git` 2.47.3 is at `/usr/bin/git`. The `-py3.12` image answered alike. *(2026-11-19)*
- **The entrypoint makes the superuser on every start where `NAUTOBOT_CREATE_SUPERUSER` is `true`**, as its script
  reads: it runs `nautobot-server post_upgrade`, then `check --deploy`, then a Python block that makes the user and a
  token of `NAUTOBOT_SUPERUSER_API_TOKEN`'s key where no user of that name exists, and otherwise sets the email and
  the password again and gives the user's first token that key where it differs. The values are written into the
  block's text; only the name and the email are printed. *(2026-11-19)*
- **uv adds Golden Config to the image's Python with neither `--system` nor `--break-system-packages`.** `uv pip
  install --no-cache --python /usr/local/bin/python nautobot==3.2.8 nautobot-golden-config==3.0.8`, run as root,
  said `Using Python 3.14.10 environment at: /usr/local`, resolved 183 packages and installed 24, removing none.
  - Among the 24: `nautobot-golden-config` 3.0.8, `nautobot-plugin-nornir` 3.4.0, `nornir` 3.6.1, `nornir-nautobot`
    5.0.1, `nautobot-capacity-metrics` 4.1.1, `pynautobot` 3.2.0 and `httpx` 0.28.1. Nautobot stayed 3.2.8.
  - The build of `nautobot` exited 0 in 19.8 s, the image 1,422,981,314 bytes against the base's 1,292,894,587.
  - A build argument declared before `FROM` is out of scope after it, so the Dockerfile declares `NAUTOBOT_VERSION`
    again after `FROM` for the install's pin. *(2026-11-19)*
- **In the installed source, Nornir's app merges `nornir_settings` over its defaults**: the ORM inventory, the
  env-vars credentials class and the threaded runner of 20 workers. Golden Config's default Jinja environment is
  `StrictUndefined` with `trim_blocks`. *(2026-11-19)*

**Starting it**

- **A first start on new volumes.** `up -d` exited 0 in 20.6 s. Polled from the host every 15 s, `/health/` reset the
  connection until it answered 200 at 660 s from the start.
  - Docker said `nautobot` and `worker` were `starting` until about 386 s and `unhealthy` from then to the end.
    `.State.Health` said `Health check exceeded timeout (10s)` each time; the check run by hand in `nautobot` exited 0
    after 21 s.
  - About 40 minutes after the start, a health check held one CPU at about 100 % in `nautobot` and another in
    `worker`, which inherits it; each container ran one, a new one as the last ended. *(2026-11-19)*
- **The worker, given the entrypoint `nautobot-server celery worker`,** applied no migration; its log was Celery
  5.6.3's banner, its transport the Compose service `redis` on port 6379, `concurrency: 10 (prefork)`, and no
  line after. *(2026-11-19)*
- **`/api/status/` with the superuser's token** answered 200: `nautobot-version 3.2.8`, `django-version 5.2.18`,
  `python-version 3.14.10`, `nautobot-apps` and `plugins` each `{nautobot_golden_config: 3.0.8,
  nautobot_plugin_nornir: 3.4.0}`, `celery-workers-running 1`, `API-Version: 3.2`.
  - With no token it answered 403, `{"detail":"Authentication credentials were not provided."}`.
  - After `stop worker` it said `celery-workers-running 0`; after `start worker`, 0 at once and 1 17 s later.
    *(2026-11-19)*
- **The alias resolves inside the project.** `git ls-remote http://templates.fylgja.example:8000/templates.git` from
  `nautobot` exited 0 naming `HEAD` and `refs/heads/main`. *(2026-11-19)*
- **The stack's memory**, `docker stats --no-stream` about 40 minutes after the start, before the fixture, while the
  health checks ran: `nautobot` 616 MiB, `worker` 2.08 GiB, `db` 52 MiB, `git` 22 MiB, `redis` 5 MiB; summed, about
  2,828 MiB. A second read gave `nautobot` 645 MiB and `worker` 1.87 GiB, the others the same; summed,
  about 2,638 MiB. *(2026-11-19)*
- **`stop --timeout 60` took 60.6 s.** `db`, `nautobot`, `redis` and `worker` exited 0; `git` exited 137, killed at
  the timeout: `python -m http.server` as the container's first process did not stop on Docker's SIGTERM.
  - `up -d` on the kept volumes exited 0 in 2.6 s, and `/health/` answered 200 at 109.4 s. The superuser's token was
    still taken. *(2026-11-19)*
- **A new token line is taken, and the old key refused.** With `FYLGJA_NAUTOBOT_WRITE_TOKEN` replaced by a new
  `token_hex(20)`, `up -d` recreated `nautobot` alone, in 4.8 s, and `/health/` answered 200 at 111.5 s.
  - The new key read `/api/status/` with 200 and listed one token of its own; the old key was answered 403,
    `{"detail":"Invalid token"}`. `admin` stayed a superuser.
  - The reader's token was still taken. A render after the recreate cloned the repository again, in 9.26 s.
    *(2026-11-19)*
- **`down -v` exited 0 in 11 s** and left no container, network or volume labelled
  `com.docker.compose.project=fylgja-core-nautobot`; the image stayed. *(2026-11-19)*

**The fixture**

- **Every create of `three-node.json`'s network answered 201** by the superuser's token, in the seed's order: the
  manufacturer; the platform with `manufacturer` and `network_driver`; the device type; the location type with
  `content_types ["dcim.device"]`; the location with `status`; the role and the tag, each with `content_types
  ["dcim.device"]`; three devices; fifteen interfaces with `device`, `name`, `type`, `mgmt_only`, `enabled` and
  `status`; six prefixes with `namespace`, `type network` and `status`; six addresses with `namespace`, `parent`,
  `type host` and `status`; six assignments; three cables; the context; the repository; the query.
  - A status is taken by its name, `"status": "Active"` and a cable's `"Connected"`, and answered as `{id,
    object_type, url}`.
  - `1000base-t` and `25gbase-x-sfp28` were each accepted, answered `{value, label}`.
  - Each lookup the seed finds an object by answered `count 1`: `?name=` of manufacturer, platform, location type,
    location, role, tag, device, context, repository, query, the statuses and the namespace `Global`; `?model=` of
    the device type; an interface by `?device_id=` or `?device=` with `?name=`; a prefix by `?prefix=` and
    `?namespace=`; an address by `?address=` and `?namespace=`, the namespace's id or its name; an assignment by
    `?ip_address=` and `?interface=`. `dcim/cables/` by `?device=` or `?device_id=` answered each device's two.
    *(2026-11-19)*
- **A device has no description, and a create that names one drops it without a word.** The three devices' creates
  named `description` and answered 201; no device's representation holds a `description`, and GraphQL's `DeviceType`
  has no such field (a query of it answered 400, `Cannot query field 'description' on type 'DeviceType'`). A device
  carries `comments`, which GraphQL names too; `PATCH {comments}` answered 200. *(2026-11-19)*
- **A cable's far interface is GraphQL's `cable_peer_interface`**, which named the far port and its device, `{name,
  device {name}}`, at once after each cable's create, as did `connected_interface`. `InterfaceType` also has
  `cable_peer`, `connected_endpoint`, `path`, `cable` and `cable_termination`. *(2026-11-19)*
- **The installed `Default Settings` is found by `?slug=default`**, weight 1000, its `dynamic_group` an object.
  `PATCH` of `jinja_repository`, `jinja_path_template` and `sot_agg_query` answered 200, and of its group's `filter`
  to `{"tags": ["fylgja"]}` 200. The group's `members/` then listed the three devices. *(2026-11-19)*

**Golden Config's render on the fixture**

- **A query that selects a field its type lacks is stored, and its render fails at the template.** The query
  selecting `description` on the device answered 201 to its create. Each render answered 400 `Error rendering Jinja
  template: Subtask: GENERATE CONFIG (failed)\n`, the log naming `'description' is undefined`.
  - In the installed source, Golden Config's `graph_ql_query` parses and executes the query without validating it,
    and keeps the data's `device`.
  - With `description: comments` in the query and the devices' `comments` `FYLGJA-MARKER-fixture`, every render
    answered 200. *(2026-11-19)*
- **Each device's render is `three-node.json`'s configuration for it after its first line.** The first line read `#
  <name>: production configuration rendered by Golden Config (fylgja-templates)`.
  - Every later line equalled the fixture's, and `intended_config` ended in one `\n`.
  - `graphql_data` is the query's `device` itself, its members the query's (`config_context`, `description`,
    `hostname`, `interfaces`, `platform`), with no `device` member.
  - A render took 0.32 to 0.48 s. The first, failing, render cloned the repository in 2.19 s; the first after a
    push took 8.17 s once, and 0.42 to 0.47 s three times. *(2026-11-19)*
- **The configuration context reaches the template as the query's `config_context`, the inactive one absent.** A
  pushed line `{{ config_context | tojson }}` rendered `{}` for `n1` beside `fylgja-probes` (`is_active false`).
  Beside an active context `p11-read-active` of no assignment it rendered `{"p11_read": "active"}`. Both were then
  removed, and the renders were the fixture's again. *(2026-11-19)*
- **A device tagged after the group's save is refused until the group's members are refreshed, and
  `RefreshDynamicGroupCaches` refreshes them writing no changelog row.**
  - A fourth device tagged `fylgja` was refused, 400 `{"detail": "No Golden Config settings found for this device"}`.
  - The job, found by `extras/jobs/?job_class_name=RefreshDynamicGroupCaches`, was installed and already enabled.
    `POST extras/jobs/<id>/run/ {"data": {}}` answered 201, and its result was `SUCCESS` 1.2 s later. Its log said
    `Cache refreshed successfully, now with 4 members`.
  - The changelog's count was 73 before the run and 73 after, no row newer than the run's start.
  - The group's members were then the four, and the device rendered with 200. After its delete, saving the group
    with the same filter wrote one row, an update of `extras.dynamicgroup`, and left the three. *(2026-11-19)*
- **Of two settings over one device, the heavier's template is rendered, and neither is refused.** Settings
  `p11-read-heavy` (weight 2000) and `p11-read-light` (weight 500) were made, each with its own group of filter
  `{"tags": ["fylgja"]}`, made first, and its own path template.
  - Each device rendered `p11-read-heavy`'s file.
  - With it deleted, `n1` rendered the default's (1000) over `p11-read-light`'s.
  - A setting's group could not be deleted before the setting: 409, `Unable to delete object. 1 dependent objects
    were found`. *(2026-11-19)*

**The reader's account and its token**

- **An account is made by `POST users/users/ {username}` alone**, answered 201 with `is_superuser` and `is_staff`
  false and `is_active` true, and no `password` member. *(2026-11-19)*
- **A token is the requesting account's, whoever it names.** The superuser's `POST users/tokens/ {user: <the
  account's id>, write_enabled: false}` answered 201, but the token was the superuser's: its own list held it and
  the answer has no `user` member. *(2026-11-19)*
- **The account makes its own token under HTTP Basic, given a grant to add one.**
  - The superuser's `PATCH users/users/<id>/ {password}` answered 200.
  - With no permission, the account's own `POST users/tokens/` under Basic answered 403, `You do not have permission
    to perform this action.`
  - With a permission of `users.token`, `actions ["add"]`, `constraints {"user": "$user"}`, it answered 201: `key`,
    40 lowercase hex characters, `write_enabled false`, `expires null`, `created`, `description`, `id`. The key
    kept working after the permission was deleted. *(2026-11-19)*
- **Only the token's own account can tell its owner and `write_enabled`.**
  - The superuser's `users/tokens/` lists its own alone; `users/tokens/<the account's token>/` answered 404.
    `?user=` answered 400, and GraphQL has no `users`.
  - The account's key read `users/tokens/` with 403 until it was granted `users.token` `view` under `{"user":
    "$user"}`. It then listed its one token, with `write_enabled` and `key`. *(2026-11-19)*
- **The least grants under which the account reads what the superuser reads and renders what it renders are `view`
  on twelve types**: `dcim.device`, `dcim.interface`, `dcim.cable`, `dcim.platform`, `dcim.manufacturer`,
  `ipam.ipaddress`, `extras.tag`, `extras.configcontext`, `extras.objectchange`, `extras.gitrepository`,
  `extras.dynamicgroup` and `nautobot_golden_config.goldenconfigsetting`, one permission each, removed one at a time.
  - Under the twelve, each list read the superuser's count. Those lists were `extras/tags/?name=`,
    `dcim/devices/?tags=`, `dcim/interfaces/` and `dcim/cables/` by `?device_id=`, `dcim/platforms/`,
    `dcim/manufacturers/`, `extras/config-contexts/?name=`, `extras/object-changes/?limit=1`, Golden Config's
    settings, `extras/git-repositories/`, `extras/dynamic-groups/` and the default group's `members/`.
  - Each device's render equalled the superuser's in `intended_config` and in `graphql_data`. `status/` answered 200
    with no grant.
  - With no grant each list answered 403, `You do not have permission to perform this action.`, and each render 400,
    `Device with id '<id>' not found`.
  - Without any one of the twelve, the lists of its type answered 403. Without `dcim.device`, the default group's
    `members/` also answered `count 0` and each render `not found`.
  - Without `dcim.interface`, `dcim.platform`, `dcim.manufacturer` or `ipam.ipaddress`, each render answered 200 and
    differed from the superuser's. From those removals, one at a time, the renders needed five of the twelve, and no
    `view` on `dcim.cable` for the far port, and the other seven are the lists' (a derivation). A set from which no one
    grant can be taken is the least, since a grant adds only what an account sees (a derivation). *(2026-11-19)*
- **The account's token writes nothing.** Under the twelve, its `POST dcim/locations/`, `PATCH` of `n1` and
  `DELETE` of `n1` each answered 403, `You do not have permission to perform this action.` The changelog's count
  stayed 123. *(2026-11-19)*

Read on 2026-11-19 on the development instance, with the three files as they stand under `nautobot/dev/` and the
image's health check disabled on `nautobot` and `worker` (`healthcheck: {disable: true}`) and `init: true` on `git`:
`make nautobot-up` and `make nautobot-down` (`scripts/nautobot_dev.py`) run in order against the main checkout's
`local/`, under Docker 29.8.1 and Docker Compose v5.6.0, on Python 3.14 (`NAUTOBOT_PYTHON`'s value), with nothing of the
project on Docker but the image `fylgja-core-nautobot:3.2.8-3.0.8-py3.14` and no `local/nautobot/`. No Infrahub, NetBox
or containerlab ran. Each timing is one run, taken around the `make` command. *(2026-11-19)*

- **`make nautobot-up` on nothing exited 0 in 690.1 s.** It added the five names of `local/.env` in its order,
  `FYLGJA_NAUTOBOT_SECRET_KEY`, `FYLGJA_NAUTOBOT_DB_PASSWORD`, `FYLGJA_NAUTOBOT_SUPERUSER_PASSWORD`,
  `FYLGJA_NAUTOBOT_WRITE_TOKEN` and `FYLGJA_NAUTOBOT_ADDRESS` (names printed by `cut -d= -f1`; the file's mode was 600
  and every byte it held before was still its first bytes), and made `local/nautobot/git`. `/health/` answered 200
  685 s after the start, and `/api/status/` with the token line named Nautobot 3.2.8, `nautobot_golden_config` 3.0.8
  and one worker. No value was in the command's output. With the checks disabled, one sample of
  `docker stats --no-stream` read 0.49%, 0.01%, 0.16%, 1.47% and 0.02% of a core for `worker`, `nautobot`, `db`, `redis`
  and `git`, and 1.78 GiB, 361.5 MiB, 51.74 MiB, 4.05 MiB and 20.03 MiB of memory. *(2026-11-19)*
- **`make nautobot-down` exited 0 in 5.9 s.** `docker ps -a` then read `worker`, `nautobot`, `db` and `redis` as
  `Exited (0)` and `git` as `Exited (143)`: none exited 137. Nothing listened on port 8810. *(2026-11-19)*
- **`make nautobot-up` again exited 0 in 112.1 s**, `/health/` answering 200 108 s after the start. It wrote nothing to
  `local/.env`: `cmp` against a copy of mode 600 found the file identical. *(2026-11-19)*
- **`make nautobot-down PURGE=1` exited 0 in 6.5 s.** No container, network or volume labelled
  `com.docker.compose.project=fylgja-core-nautobot` remained; `local/.env` was identical to the copy, and
  `local/nautobot/git` and the image stayed. *(2026-11-19)*
- **`make nautobot-up` after the purge exited 0 in 723.0 s**, `/health/` answering 200 720 s after the start, and
  `/api/status/` with the unchanged token line named both versions and a worker. `local/.env` was identical to the
  copy. The project was left up, five containers, and the copy was removed. *(2026-11-19)*

Read on 2026-11-19 on the development instance, left up by the run above and nothing seeded (no device, the changelog
two rows): `make nautobot-seed` (`nautobot/seed/seed.py`) run twice, then `make contract-nautobot`, against the main
checkout's `local/`, the templates' repository `local/nautobot/git/templates.git` absent before the first run. The
state between runs was read by a script beside the run over `nautobot/seed/box.py`. Each timing is one run, taken
around the `make` command. *(2026-11-19)*

- **`make nautobot-seed` on an empty Nautobot exited 0 in 46.9 s.**
  - It made the bare repository and its first commit, then made 49 objects in its order and found the namespace
    `Global`, the installed `Default Settings` and its dynamic group.
  - One `PATCH` pointed the setting at the repository, the path template and the query, and one gave the group its
    filter. The group's `members/` then listed `n1`, `n2` and `n3`.
  - Each device's render was `three-node.json`'s configuration after its first line, and the repository's
    `current_head` was the commit. The changelog went from 2 rows to 66. *(2026-11-19)*
- **`make nautobot-seed` again exited 0 in 24.2 s and wrote nothing.** Every line said `found`, and the templates
  were not committed. The counts of the seed's kinds, the changelog's count and newest time, the head, the setting and
  the group's filter and members read as they had before it. *(2026-11-19)*
- **A GraphQL query's text is kept with its last newline dropped.** Phase 11's plan 1, Task 1, Step 7's create sent
  `sotagg.graphql` ending `}\n` and was answered with `query` ending `}`. The seed sends the text stripped, and its
  second run sent no `PATCH` of the query. *(2026-11-19)*
- **An interface's row names its cable and the far port**, `cable` and `cable_peer`, each `{id, object_type, url}`
  (with `cable_peer_type` `dcim.interface`), as phase 11's plan 1, Task 1's saved reads show; a cable listed by
  `?device_id=` carries `termination_a_id` and `termination_b_id`. The seed finds a cable by these, and its read back
  over them, with `ipam/ip-address-to-interface/` and `ipam/ip-addresses/` listed whole, found no difference.
  *(2026-11-19)*
- **`make contract-nautobot` passed its 11 tests in 111.5 s.**
  - Renders right after a whole `seed.py` run moved no head and added no changelog row.
  - A template committed was not fetched until the next render, which moved `current_head` to it and held the
    line it added. Committed back, the tracked templates' tree made a new commit, which the next renders fetched.
  - The changelog's count went from 66 to 70 over the run, in which the tier made and deleted one tag and two
    renders moved the head.
  - After it, a script found no object named `p11-read-*` or `fylgja-contract-*`. *(2026-11-19)*

Read on 2026-11-19 on the development instance (Nautobot 3.2.8 with Golden Config 3.0.8, as `make nautobot-up`
started it), while phase 11's plan 1, Task 5 built `nautobot/seed/account.py`, each run by `make nautobot-seed` or
`make contract-nautobot` against the main checkout's `local/`:

- **Nautobot's API shows no membership of a user.** A permission's row has no `users` or `groups` member; a list of
  permissions is filtered by `?users=<id or username>` (answered 400 `Unknown filter field` for `user` and `user_id`).
  A user's row has no `groups` member, a `PATCH` of its `groups` answered 200 and `users/groups/<id>/` then read
  `user_count 1`, and `users/groups/` has no filter by user. So a group that holds an account cannot be read from it.
  *(2026-11-19)*
- **The account's token under its own grants.** `make nautobot-seed` made the account, its thirteen permissions, set a
  password, made and deleted the temporary `add` permission and a token of `write_enabled false`, appended the line,
  and a second run wrote nothing. After `make nautobot-down PURGE=1` and `make nautobot-up`, the next seed replaced the
  line, and the other five `FYLGJA_NAUTOBOT_` names read `same`. `make contract-nautobot` passed 15 tests both times.
  *(2026-11-19)*
- **A render by the reader after a push moves the head and writes one changelog row.** With a template commit pushed,
  the reader's render answered 200 with the added line; `current_head` moved and the changelog's count rose by one, 93
  to 94. Pushed back, the superuser's render moved it again, to 95. *(2026-11-19)*

Read on 2026-11-19 on the development instance, as `make nautobot-seed` left it, while phase 11's plan 2, Task 3 built
the Nautobot reader's transport: throwaway scripts over httpx 0.28.1 and `nautobot/seed/box.py`, outside the tree,
writing by the superuser's token and reading by the reader's, `fylgja-reader` under its thirteen grants. Scratch objects
were named `fylgja-contract-<8 hex>`; the instance was left with no such object and the seed's 3 devices, 15
interfaces and 3 cables. Each timing is one run. *(2026-11-19)*

**Pages, filters and the rows' shapes**

- **A page of 100 is whole.** A scratch device's 120 interfaces, listed by `?device_id=`, read twice:
  - with no `limit`, 50 results, `count 120` and a `next` of `limit=50&offset=50`;
  - `limit=100&offset=0`, 100 results and a `next` of `offset=100`; `offset=100`, 20 and no `next`, 120 distinct ids
    over the two;
  - `limit=1000`, `limit=2000` and `limit=0`, each the 120 and no `next`. The installed source's `MAX_PAGE_SIZE`
    default is 1000, which 120 rows do not reach.
  - The page of 100 took 3.79 to 3.90 s and the whole list 4.2 to 4.4 s. *(2026-11-19)*
- **`?name=` of a tag or a configuration context is exact, letter case included.**
  - `fylgja` answered `count 1`, and `FYLGJA` and `Fylgja` 0; `fylgja-probes` 1, and `FYLGJA-PROBES` and
    `Fylgja-Probes` 0.
  - A tag named as a scratch tag in capitals was taken beside it, and `?name=` of each answered that one alone.
    `?name=` given twice answered both. *(2026-11-19)*
- **Devices are listed by `?tags=` with a tag's name or its id.**
  - Each answered the same count, 3 for `fylgja`.
  - A name or a UUID no tag has, `fylgja-contract-none` among them, and `FYLGJA` were each 400, `{"tags": ["Select a
    valid choice. <value> is not one of the available choices."]}`. A tag carried by no device answered `count 0`.
  - Given two tags, `?tags=` answered the devices that carry both (`count 0` for `fylgja` and a tag on another
    device).
  - `?tag=` and `?tags_id=` were 400, `Unknown filter field`. *(2026-11-19)*
- **`?id=` of platforms, manufacturers and cables answers no row, and no error, for an id no object has.**
  - Two ids answered both, `count 2`; a known id beside an unknown one answered the known one, `count 1`; an unknown
    one alone, `count 0`.
  - A value that is no UUID was 400, `{"id": ["Enter a valid UUID."]}`. *(2026-11-19)*
- **Interfaces are listed by `?device_id=` or `?device=`, and an unknown device is 400.**
  - Each, given two devices' ids, answered their ten interfaces, and `?device=` given their names did too.
  - An id no device has was 400 to each, `Select a valid choice. <id> is not one of the available choices.`
  - `?device_id=n1` was 400, `is not a valid UUID`, and `?device=N1` 400. *(2026-11-19)*
- **Cables by device.** `dcim/cables/?device_id=` of the three seeded devices answered `count 3`, three distinct, and
  `?device=` of their names alike; of two scratch devices joined by 60 cables, 60, each once. `?cable=` on cables was
  400 `Unknown filter field`; on interfaces it answered the cable's two. *(2026-11-19)*
- **A request too long is dropped unanswered.**
  - Every request whose path and query held 1825 bytes or more was closed with no response, httpx's
    `RemoteProtocolError: Server disconnected without sending a response.`; 1824 bytes were answered.
  - The bound was the same for `?id=` on interfaces and on cables and `?device_id=` on interfaces. Requests of 3000
    and 4097 bytes were dropped alike.
  - Nautobot's log said `invalid request block size: <n> (max 4096)...skip`, 4098 for the 1825 bytes. The image's
    `/opt/nautobot/uwsgi.ini` sets `buffer-size = 4096`, its comment saying it can be as high as 65535.
  - Counted in ids, with `limit=100&offset=0` beside them: 40 UUIDs of `?id=` were answered and 45 dropped (1640 and
    1840 bytes on interfaces); 35 of `?device_id=` answered and 40 dropped (1685 and 1920). Of 50, 100 and 200 ids
    none was answered. *(2026-11-19)*
- **A device's `name` may be null, or empty.** A device made with no name was taken, `name null`, and a second beside
  it; one made with `name ""` was taken, `name ""`. *(2026-11-19)*
- **A related object is `{id, object_type, url}` at the default depth**: a device's `platform` and each of its `tags`,
  a platform's `manufacturer`, an interface's `device` and `cable`. A platform has no member of a version.
  `type.value` read `virtual`, `bridge`, `lag`, `1000base-t` and `25gbase-x-sfp28`. *(2026-11-19)*
- **A cable's `terminations` is one member a connector of a side**, `a1`, `b1`, `b2`, each the object cabled there
  as `{id, object_type, url}`, with no `display`, or null.
  - A seeded cable has `label ""`, `cable_type null`, `termination_a_type` and `termination_b_type`
    `dcim.interface`, `termination_a` and `termination_b` each `{id, object_type, url}`, `terminations {a1, b1}`,
    `total_lanes 1` and `connected_lanes 1`.
  - One to a front port answered `terminations.b1.object_type` `dcim.frontport`.
  - One of the installed cable type `1x2 Breakout` (`a_connectors 1`, `b_connectors 2`, `total_lanes 2`) answered
    `{a1, b1, b2}`, and the interface on `b2` named the cable. After `PATCH {"terminations": {"b2": null}}`, `b2` was
    null and `connected_lanes` 1.
  - One of a cable type of one connector a side and `total_lanes 4` answered `{a1, b1}`, `total_lanes 4`. A label
    given was answered as written. *(2026-11-19)*
- **A device's delete leaves its cables standing, with no ends.** After the scratch devices were deleted, 114 cables
  stood with `termination_a_id` and `termination_b_id` null, `terminations {a1: null, b1: null}` and `connected_lanes
  0`, listed by no device; a cable type such a cable used was refused deleting, 409. Each was deleted by its id.
  Bulk writes were slow: a `POST` of 50 cables was not answered in 30 s, 60 made ten a request took 58.4 s, and an
  interface's delete about 0.7 s. *(2026-11-19)*

Read on 2026-11-19 on the development instance, as `make nautobot-seed` left it, while phase 11's plan 2, Task 5 built
the Nautobot reader's bracket: throwaway scripts over httpx 0.28.1, outside the tree, reading by the reader's token,
`fylgja-reader` under its thirteen grants, and writing by the superuser's; and the installed source, read inside the
`nautobot` container. Scratch objects were named `fylgja-contract-<8 hex>`; the instance was left with no such object
and the seed's 3 devices, 15 interfaces and 3 cables. Each timing is one run. *(2026-11-19)*

**The settings and the repositories**

- **Golden Config's settings are listed at `/api/plugins/golden-config/golden-config-settings/`**, the path
  `/api/plugins/golden-config/` names as `golden-config-settings`; `…/golden-config-setting/` and `…/settings/`
  answered 404. The reader's token listed the one setting, `count 1`.
  - At the default depth the setting held `name` `Default Settings`, `slug` `default`, `weight` 1000 as a number, and
    `jinja_repository`, `sot_agg_query` and `dynamic_group` each `{id, object_type, url}`, of `extras.gitrepository`,
    `extras.graphqlquery` and `extras.dynamicgroup`; `backup_repository` and `intended_repository` were null.
  - Its `object_type` was `nautobot_golden_config.goldenconfigsetting`. *(2026-11-19)*
- **`/api/extras/git-repositories/?id=` answers no row, and no error, for an id no repository has.** The seeded
  repository's id answered it, `count 1`; an id no repository has, `count 0`; the two together, `count 1`; a value
  that is no UUID, 400 `{"id": ["Enter a valid UUID."]}`. A repository's row carries `name`, `branch` and
  `current_head`, 40 hex characters. *(2026-11-19)*
  - `?name=fylgja-templates` answered 200, `count 1`, and the row's members included `remote_url`, the Compose alias's
    URL, `http://templates.fylgja.example:8000/templates.git`, beside `branch`, `current_head`, `name`, `slug`,
    `secrets_group` and `provided_contents`. *(2026-11-20)*
- **The newest row `?limit=1` answers carries `time` with a `Z` suffix**, `2026-11-19T23:12:28.833242Z`, and
  `object_data`, `object_data_v2` and `user`, a related object, beside the members read before; the answer's `next`
  held `offset=1`. *(2026-11-19)*

**The bracket**

- **A row written inside a longer transaction becomes visible at its commit, with the time it was written.** A
  scratch device was given 120 interfaces. One bulk `PATCH /api/dcim/interfaces/` of the 120, setting `description`,
  was sent by the superuser's token while a thread polled by the reader's token, each poll one
  `extras/object-changes/?limit=1` and one list of the device's interfaces holding that `description` (`?device_id=`,
  `?description=`, `limit=1`), the polls begun 0.26 to 1.34 s apart. Two runs:
  - The changelog polled first in each poll. The `PATCH` was answered 200 in 38.6 s. Its 120 rows, each `update` of
    `dcim.interface` and of one `request_id`, carried times over 35.0 s, from 23:33:54.894836 to 23:34:29.889471. The
    count read 3025, the open's, in every poll to the one begun at 23:34:29.95, which then read the 120 interfaces
    edited; from the poll begun at 23:34:30.61 it read 3145 and the newest row the edit's last. Of the polls begun
    while the `PATCH` ran, 79 were begun after a row's time and read the open's count and newest row.
  - The interfaces polled first in each poll. The `PATCH` was answered 200 in 36.0 s, its 120 rows' times over 33.5
    s. Every poll read the interfaces unedited and the count 3387, the open's, to the one begun at 23:36:32.64; the
    poll begun at 23:36:32.91 read the 120 edited and 3507. Of the polls begun while the `PATCH` ran, 78 were begun
    after a row's time and read the open's count.

  No poll of either run read a count between the open's and 120 more, nor a row of the edit before the edit. The
  edit's first row was 35.7 s and 33.7 s older than the first poll that saw it, and its last 0.72 s and 0.18 s.
  *(2026-11-19)*
- **Several web instances, read in the installed source alone and not run.** `GIT_ROOT` is `NAUTOBOT_GIT_ROOT`, or
  `<NAUTOBOT_ROOT>/git` where it is unset, `/opt/nautobot/git` in the image, and a repository is cloned to
  `GIT_ROOT/<slug>` (`GitRepository.filesystem_path`).
  - In the development stack it is no volume: `nautobot` held `fylgja_templates` there and `worker` an empty
    directory. uWSGI runs 3 processes in the one container.
  - Golden Config's render calls `ensure_git_repository(repository)` with no `head`. That fetches the repository's
    branch into the directory and checks out its latest commit, then saves `current_head` where the record, as read
    from the database for the request, holds another commit than the one checked out.
  - So an instance with a `GIT_ROOT` of its own fetches the branch at each render, and compares the commit it checked
    out with the one `current_head` the database holds (a derivation). *(2026-11-19)*

Read on 2026-11-20 on the development instance, as `make nautobot-seed` left it, while phase 11's plan 2, Task 6 built
the Nautobot reader's render and read: one throwaway script over httpx 0.28.1, outside the tree, marking, rendering and
closing by the reader's token, `fylgja-reader` under its thirteen grants, through the reader's own `bracket.mark` and
`bracket.close`, its render one `GET` of `generate-intended-config` by `device_id`; and writing by the superuser's
token through `nautobot/seed/box.py`'s `Box`. The run is one. *(2026-11-20)*

**A render while another request edits the device**

- **Two loops of one open that each closed unmoved rendered one text.** For 64.3 s a thread set `n1`'s
  `ethernet-1/1` `enabled` to the other value by `PATCH`, waiting 0.2 s between one answer and the next request;
  each `PATCH` was answered 200, in 1.19 to 2.49 s, 1.23 s the median, so the thread made 41 edits, not the five a
  second it waited for. Meanwhile a loop took the open, rendered `n1` and took the close, 49 times, each loop 1.02
  to 1.47 s.
  - Every render answered 200, and every `intended_config` was one of two texts, its line `set / interface
    ethernet-1/1 admin-state` ending `enable` or `disable`.
  - 33 closes filed `read.moved` of `extras.objectchange` alone, and no other finding; 16 filed none.
  - The 16 unmoved loops were of 15 opens, by the newest row and the count; 8 rendered `enable` and 8 `disable`.
    The one open of two unmoved loops rendered one text both times.

  The interface was set back to `enabled` true after, as the seed holds it. *(2026-11-20)*

Read on 2026-11-20 on the development instance, as `make nautobot-seed` left it, while phase 11's plan 2, Task 7 held a
group's stored members to its filter: two throwaway scripts over httpx 0.28.1, outside the tree, reading by the reader's
token, `fylgja-reader`, first under its thirteen grants and then under fourteen, and writing by the superuser's token
through `nautobot/seed/box.py`'s `Box`; and the installed source, read inside the `nautobot` container. Scratch objects
were named `fylgja-contract-<8 hex>`: one dynamic group of `dcim.device`, one tag and one device, each deleted, and the
default group saved again with its filter after. The instance was left with no such object, the seed's 3 devices and
the default group storing those 3. *(2026-11-20)*

**A group's stored members**

- **The setting's group, by `extras/dynamic-groups/?id=`**, answered `count 1` to the reader's token, and the same
  row as `extras/dynamic-groups/<id>/`: `name` `GoldenConfigSetting Default Settings scope`, `group_type`
  `dynamic-filter`, `filter` `{"tags": ["fylgja"]}`, `content_type` `dcim.device` and `tenant` null. Its id beside an
  id no group has answered `count 1`. *(2026-11-20)*
- **`extras/dynamic-groups/<id>/members/` lists the stored members as devices, whole and with a count, and takes no
  restriction.** It answered the reader's token `count 3`, `n1`, `n2` and `n3`, each a whole device row; paged by
  `limit=2`, three rows, each once. `?id=` of `n1` answered `count 3` all the same. *(2026-11-20)*
- **`extras/static-group-associations/?dynamic_group=<id>` lists a dynamic group's stored members, whole, with a
  count, and restricted by `?associated_object_id=`.**
  - The reader's token under its thirteen grants was refused 403, `You do not have permission to perform this
    action.`, with and without each parameter below.
  - The superuser's answered `count 3`, a row a member: `associated_object_type` `dcim.device`,
    `associated_object_id` the device's id, `associated_object` and `dynamic_group` each `{id, object_type, url}`.
  - `?associated_object_id=` of `n1` and `n3` beside it answered those two, `count 2`; of an id no device has, `count
    0`; of a value that is no UUID, 400 `{"associated_object_id": ["Enter a valid UUID."]}`. With no `dynamic_group`
    it answered `count 0`; with an id no group has beside the group's, 400 `Select a valid choice`.
  - With a permission `fylgja-reader-extras.staticgroupassociation`, `view` on `extras.staticgroupassociation`, made
    by `make nautobot-seed`, the reader's token answered `count 3`, paged by `limit=2` three rows each once, and the
    reader's own `stored` of `n1` and `n3`, `count 2`.
  - In the installed source the list is of `StaticGroupAssociation.all_objects` where the query holds
    `dynamic_group`, and of the static groups' associations alone where it does not; a dynamic group's members are
    the rows `update_cached_members()` writes, and `to_objectchange` writes a changelog row for a static group's
    association alone. *(2026-11-20)*
- **The device list asked with a `dynamic-filter` group's filter as its query answered what a save of the filter
  stored, for every filter read.** A scratch group of `dcim.device` was made with `{"tags": ["fylgja"]}` and its filter
  set by `PATCH` to each below; after each, the group's associations (the superuser's) and its `members/` named the same
  devices, and the reader's `dcim/devices/` asked with each key's value, a list sent once a member and a boolean as
  `true` or `false`, named them too:
  - `{"tags": ["fylgja"]}`: `n1`, `n2`, `n3`; `{"name": ["n1", "n2"]}`: `n1`, `n2`; `{"location": ["lab"]}` and
    `{"platform": ["SR Linux"]}`: the three; `{"tags": ["fylgja"], "name": ["n3"]}`: `n3`;
  - `{"has_interfaces": true}` and `{"has_primary_ip": false}`: the three; `{"vc_position": [1]}`: none;
  - `{"name": "n2"}`, text where a list was: `n2`; `{"name": []}`, sent as nothing, and `{}`: the three;
  - `{"name__ic": ["N1"]}`: `n1`; `{"name__n": ["n1"]}`: `n2`, `n3`.

  `has_interfaces=True` and `=1` answered the three as `true` did. The device list asked `tags=fylgja` beside `id` of
  `n1` and `n2` answered those two, and `name=n3` beside them none. *(2026-11-20)*
- **A filter of other values is saved, and stores what no query can be sent for.** `{"name": [["n1"]]}` and `{"name":
  {"x": "n1"}}` were each answered 200 and stored no member; `{"name": [null]}` was answered 200 and stored the three.
  `{"cf_x": ["y"]}` was refused 400, `{"cf_x": ["Unknown filter field"]}`. *(2026-11-20)*
- **A tag a group's filter names, deleted, leaves the filter and the stored members, and the device list refuses
  it.** A scratch tag on `n1` in a scratch group's filter stored `n1`. After the tag's delete the group's filter still
  named it and stored `n1`; `dcim/devices/?tags=<the tag>` answered 400, `Select a valid choice. <name> is not one of
  the available choices.`, and saving the group with that filter was refused 400 in the same words. *(2026-11-20)*
- **A device tagged after the default group's last save is in the device list and not in the stored members.** A
  scratch device of no platform, tagged `fylgja`, was made by `POST`. The default group's associations and `members/`
  named `n1`, `n2` and `n3`; the reader's `dcim/devices/?tags=fylgja` named the four; the reader's render of the device
  answered 400 `No Golden Config settings found for this device`. After its delete, and before a save, the group
  stored the three; saved again with its filter, it stored the three. *(2026-11-20)*

Read on 2026-11-20 on the development instance, as `make nautobot-seed` left it, while phase 11's plan 2, Task 10 built
the Nautobot reader's contract tier: one throwaway script over `nautobot/seed/box.py`, outside the tree, writing and
rendering by the superuser's token, then `make contract-nautobot` run whole twice and `make nautobot-seed` after it,
from `phase-11/2-reader` at 8a8185a with Task 10's tests and conftest beside it, against the main checkout's `local/`.
Scratch objects were named `fylgja-contract-<8 hex>`, a device named `""` carrying the name as its comments; each was
deleted, and the default group saved again with its filter after. Each timing is one run. *(2026-11-20)*

**Renders of what the reader refuses**

- **A device of no platform is refused at its template's path.** A scratch device tagged `fylgja` with no platform,
  stored by the default group once the group was saved, was rendered 400 `Error rendering Jinja template: Jinja
  template .j2 not found in git repository fylgja-templates`, in 0.33 s. *(2026-11-20)*
- **A platform of no manufacturer is taken, and its device rendered.** `POST dcim/platforms/` of a name and
  `network_driver` `nokia_srl` alone answered 201 with `manufacturer null`; a device of it, tagged and stored, rendered
  200 in 0.59 s. *(2026-11-20)*
- **A device named `""` is refused by Golden Config.** Tagged, of the seeded platform and stored, it was rendered 400
  `Error rendering Jinja template: ('You have to call this after setting host and nornir attributes. ', 'You probably
  called this from outside a nested task')`, in 0.56 s. *(2026-11-20)*
- **A device's name in lower case is taken beside the same name in capitals, on one location.** A scratch device named
  in capitals and a second of its name in lower case were each answered 201. *(2026-11-20)*

**The contract tier**

- **`make contract-nautobot` passed whole twice**, none skipped: `nautobot/`'s 15 tests in 119.41 s and 119.78 s,
  and the reader's 41 in 393.82 s and 389.86 s; each `make` in 515.8 s and 512.7 s.
  - The second run's sweep deleted nothing, and the script after the seed found no object of the tier's naming
    among cables, devices, contexts, platforms, manufacturers, tags, permissions, users, cable types, locations and
    dynamic groups.
  - The fixture read by the reader's token with the seed's reader document gave one id before the first run and
    after the seed, with no finding:
    `2ee2f75096410c2c09946ff452e2e90362601ec86297fe4de18534113e12a639`.
  - The changelog's count went from 4839 before the first run to 5567 after the seed. *(2026-11-20)*
- **`make nautobot-seed` after it exited 0 in 28.7 s and wrote nothing.** It said `found templates.git`, committing
  nothing, and `found` of each of the 53 objects it reads; the account line said nothing was written. The repository's
  `current_head` was then `main` of the bare repository, the tier's last push-back, whose tree is the tracked
  templates'. The seed's 3 devices, 15 interfaces and 3 cables stood, the default group's filter `{"tags": ["fylgja"]}`
  storing the three, the context `fylgja-probes` inactive, the users `admin` and `fylgja-reader` alone, and 17
  permissions, as before the first run. *(2026-11-20)*

Read on 2026-11-20 on the development host, for phase 11's plan 3's Task 2, the dry run of the acceptance: the runbook
`CONTRIBUTING.md`, "From the Nautobot reader", followed as written from Nautobot stopped, with Nautobot 3.2.8 and
Golden Config 3.0.8, containerlab 0.81.0 (`containerlab version`) and the twin's images
`ghcr.io/nokia/srlinux:24.7.1` and `alpine:3.24.2` (both read in `dry/after-readings.txt`, after the dry run), and the
main checkout detached at `aad7545` (`make venv` run there), against its `local/`; the output of each command saved
under `local/phase-11/acceptance/dry/` and shown whole before the next. The core was one background call, run from
the main checkout with the local driver and its store `local/store`. Each timing is one run. *(2026-11-20)*

- **The seed read by `fylgja-nautobot` into a blueprint, and a twin of it created, verified and destroyed on the local
  driver:** every command ended as the runbook says, and the criterion of its "When it does not pass" table was met.
  - **Bring it up.** `make nautobot-down` exited 0 in 6.7 s (its containers, network and volumes kept);
    `make nautobot-up` exited 0 in 129.0 s on kept volumes, `/health/` answering 200 125 s after the start, and printed
    `Nautobot 3.2.8 with nautobot_golden_config 3.0.8 answers at http://127.0.0.1:8810, 1 worker(s) running`;
    `make nautobot-seed` exited 0 in 52.1 s and wrote nothing: each line said `found`, and the account's line said
    its account, grants and token line were as they should be.
  - **The block's refusals, each as the runbook says it.** With no core, A0, A1 and A2 passed and A3 refused, `nothing
    of this user's listens on FYLGJA_LISTEN: start the core`, exit 1. The core was then started (pid 3955010,
    `/v1/version` answering 200) and `make netbox-up` run (747.7 s); with NetBox up the block refused at A1,
    `fylgja-core-netbox running: make infrahub-down or make netbox-down, volumes kept`, exit 1 (A0 passed). After
    `make netbox-down` (8.7 s, exit 0) the block passed whole, exit 0: A2 read Nautobot 3.2.8, Golden Config 3.0.8,
    `celery-workers-running` 1 and 3 devices tagged `fylgja`, `fylgja-templates` at `0a16ff29…`, main of the bare
    repository; A3 read the core by pid 3955010 and 10 CPU and 20242 MiB free less pending, `twins` 0.
  - **The provoked refusal.** An empty commit, `d5d48128…`, was pushed to `main` of the bare repository, and the block
    refused at A2: `fylgja-templates' current_head is 0a16ff29…, main of the bare repository is d5d48128…`, with the
    runbook's remedy, exit 1. The read the remedy names, into `warm.json`, exited 1 in 8.6 s with two findings,
    `read.moved` on `extras.objectchange` (the changelog's count 5931 at the read's open and 5932 at its close, the
    newest row's time 04:40:26) and `read.moved` on `fylgja-templates` (`current_head` `0a16ff29…` at the open and
    `d5d48128…` at the close); `warm.json` was not written. The block then passed, exit 0, A2 reading the head as
    `d5d48128…`, and 20222 MiB free less pending at A3.
  - **The read.** The changelog read 5932 before and 5932 after it, its newest row unmoved. It exited 0 in 19.9 s with
    the line `2ee2f75096410c2c09946ff452e2e90362601ec86297fe4de18534113e12a639 3 devices, 3 links, 1 probes` and nothing
    on stderr; the second, into another file, exited 0 in 8.8 s with the same id. The check ran, exit 0:
    `read ok: … twice; envelope source nautobot, scope tag:fylgja, templates at d5d48128…, three devices of
    nokia_srlinux with a configuration`. The blueprint and the second were of the same size, 8025 bytes; no more of
    either is recorded here, since each holds the devices' configurations.
  - **The twin.** `twin create nautobot-acceptance --blueprint …` exited 0 in 64.9 s, its progress lines `compiled`,
    `admitted`, `planned`, `applied`, `ready` and `pushed`, then `Ready: True (twin.ready)`, `phase: pushed`, bundle
    `3a6d8442e85cfeea0f5f84ea02c58a9ff0446479df9f7ccb833007683d209a5f`, five addresses in 172.20.0.0/16 (the three
    nodes and the two probe hosts) and `verdict: ok`. `twin verify` exited 0 in 3.4 s with `verdict: ok` and `held
    19, failed 0, skipped 5`, the five skips being `info verify.skipped` lines: three host names reported and not
    asserted, and two neighbours of `n1` not asserted since they are cabled to probe hosts. This is the first time the
    seed's templates, rendered by Golden Config, were pushed to SR Linux and verified: the twin passed.
  - **Mid-twin, between verify and destroy.** `capacity show --json`: driver `containerlab`, one host, CPU 8.3 free of
    10, memory 15385 MiB free of 31065, `pending` 0, `twins` 1. `free -m`: 15667 MiB used, 6661 free, 13725
    buff/cache, 15398 available, no swap in use. SR Linux, by cgroup `memory.current`: `n1` 1679245312, `n2` 1679405056
    and `n3` 1679339520 bytes, 5037989888 bytes together, 4804.6 MiB or 4.69 GiB (a derivation). The project's five
    services, by `docker stats --no-stream`: `worker` 1.795 GiB, `nautobot` 1.021 GiB, `db` 52.95 MiB, `redis` 7.16 MiB
    and `git` 15.15 MiB, 2.89 GiB together (a derivation).
  - **The destroy.** `twin destroy nautobot-acceptance` exited 0 in 3.1 s with `verdict: ok`, and `twin list` printed
    `no twins`.
  - **What was left: nothing.** No container labelled `containerlab` and no `clab-` directory under `local/store`
    (`dry/after-readings.txt`, read after the dry run). The core, pid 3955010, was stopped by that pid on SIGTERM and
    logged `stopped by SIGTERM`; its log at the stop was 62 lines (`dry/core-live.log`), all at `INFO`, and its copy
    `dry/core.log`, taken at the destroy and before the stop, 57. Nautobot was left up, and Infrahub and NetBox down.
    The token check found each of the 30 files of the run's directory printing 0, shown in the controller's session and
    not saved.
  - **Not read:** a run made from nothing on new volumes, which `make nautobot-up` takes about twelve minutes for; a
    run by the maintainer's eyes, which Task 3 makes; the verdicts of `twin show` and of `run get`, which the run did
    not read; the memory of the twin at any moment but between verify and destroy; the same run on a host with
    Infrahub or NetBox up, which A1 refuses; the same blueprint through another driver or another SR Linux release.

Read on 2026-11-20 on the development host, for phase 11's plan 3's Task 3, the acceptance run while the maintainer
watched: the runbook `CONTRIBUTING.md`, "From the Nautobot reader", as it stood at `25f8f1c` (the main checkout
detached there, `make venv` run), from Nautobot stopped, with Nautobot 3.2.8 and Golden Config 3.0.8, containerlab
0.81.0 and the twin's images `ghcr.io/nokia/srlinux:24.7.1` and `alpine:3.24.2` (the last two read in
`after-readings.txt`), against the main checkout's `local/`. The core answered `/v1/version` with build `1.0.1 (commit
25f8f1c4277d…)` and every format at version 1 (`version.txt`). The runbook's seven blocks were run from files the
controller had extracted verbatim from `CONTRIBUTING.md` at `25f8f1c` into `local/phase-11/runbook/`, the preamble's
`out=` set to `local/phase-11/acceptance/maintainer`. The maintainer ran every command themselves at the Claude Code
prompt with a leading `!`, each one's whole output shown in the session before the next, and started the core in a
terminal of their own (`fylgja-core-server 2>&1 | tee local/phase-11/maintainer-core.log`). Each timing is one run.

- **The seed read, and a twin of it made, verified and destroyed while the maintainer watched, and the verdict as they
  read it:** every command ended as the runbook says and the criterion of its "When it does not pass" table was met, with
  one command repeated by mistake (below). Each figure is from a file of `local/phase-11/acceptance/maintainer/`.
  - **Bring it up.** `make nautobot-down` exited 0 in 6.9 s (`nautobot-down.txt`), its containers, network and volumes
    kept; `make nautobot-up` exited 0 in 117.9 s on kept volumes, `/health/` answering 200 114 s after the start, and
    printed `Nautobot 3.2.8 with nautobot_golden_config 3.0.8 answers at http://127.0.0.1:8810, 1 worker(s) running`
    (`nautobot-up.txt`); `make nautobot-seed` exited 0 in 38.8 s and wrote nothing: 53 lines said `found` and the
    account's said its account, grants and token line were as they should be (`nautobot-seed.txt`). `docker compose ls`,
    run before the start, listed no project, not `fylgja-core-nautobot` either, whose five containers
    `make nautobot-down` had stopped and kept (`compose-ls.txt`, `nautobot-down.txt`).
  - **The block.** The core was listening on `127.0.0.1:7651`, pid 4078506 (`listen.txt`); the block's four lines
    A0 to A3 each printed `ok` (`ready.txt`, which `tee` saved, so it holds the lines and not the block's exit status;
    A3 was the block's last statement). A2 read Nautobot 3.2.8, Golden Config 3.0.8, `celery-workers-running` 1, three
    devices tagged `fylgja`, and `fylgja-templates` at `d5d48128…`, main of the bare repository; A3 read the core by pid
    4078506, 10 CPU and 20886 MiB free less pending, `twins` 0 and `twin list` empty.
  - **The read.** The changelog read 5932 rows before and 5932 after, its newest row (`04:40:26`) unmoved
    (`changelog-before.json`, `changelog-after.json`). `read` exited 0 in 19.6 s with
    `2ee2f75096410c2c09946ff452e2e90362601ec86297fe4de18534113e12a639 3 devices, 3 links, 1 probes` and nothing else;
    the second, into another file, exited 0 in 8.4 s with the same id, the same as the dry run's. The two blueprints
    were each 8025 bytes and differed from byte 7801 on, as the dry run's two did from byte 7799, in the envelope's
    `observed_at` alone, the read's own time, which the id does not address (`cmp`, and a comparison of the two as JSON,
    readings made after the run). `check.stderr` was empty.
    The read-check block was run by the maintainer during the run and its output shown at the prompt, not saved; the
    line shown was `read ok: 2ee2f750…a639 twice; envelope source nautobot, scope tag:fylgja, templates at d5d48128…,
    three devices of nokia_srlinux with a configuration`. `read-check.txt` is a re-run after the run, read-only, which
    reads only the saved files and the bare repository's `main`: the same line, exit 0.
  - **The twin.** `twin create nautobot-acceptance --blueprint …` exited 0 in 73.0 s, its progress lines `compiled`,
    `admitted`, `planned`, `applied`, `ready` and `pushed`, then `Ready: True (twin.ready)`, `phase: pushed`, bundle
    `3a6d8442e85cfeea0f5f84ea02c58a9ff0446479df9f7ccb833007683d209a5f`, five addresses in 172.20.0.0/16 (the three
    nodes and the two probe hosts) and `verdict: ok`, run
    `01M7WZ02WVF9AKZJRBT4QCHENY` (`create.txt`; its record as below). `twin verify` exited 0 in 3.5 s with `verdict: ok`
    and `held 19, failed 0, skipped 5`, the five being `info verify.skipped` lines as in the dry run (`verify.txt`).
  - **The departure: the create run a second time.** After the create the maintainer ran the same command again by
    mistake. The core refused it, `412 twin.exists: Twin nautobot-acceptance exists, and If-None-Match asks for a
    create.`, exit 2 in 1.1 s, and changed nothing; the controller moved that output to `create-repeated.txt`. `rec`
    writes `$out/<name>.txt` anew, so the second run had overwritten `create.txt`. **`create.txt` was restored from the
    maintainer's paste of the create's whole output from their screen**, and is not `rec`'s file; `create-run.txt`
    (`fylgja-core run get 01M7WZ02WVF9AKZJRBT4QCHENY --json`, exit 0) is the core's corroboration, not a copy: the run
    `ended`, `asked by developer` at 17:10:20Z and ended at 17:11:32Z, verdict `ok` with no finding, blueprint
    `2ee2f750…`, bundle `3a6d8442…`; and `twin-show.txt` (exit 0) read the twin at generation 1, observed 1, `Ready: True
    (twin.ready)`, `phase: pushed`, the same bundle and five addresses. The restored file and `create-run.txt` agree on
    the run's id, bundle and verdict. (Ruling P3-R12.)
  - **Mid-twin, between verify and destroy.** `capacity show --json`: driver `containerlab`, one host, CPU 8.3 free of
    10, memory 15920 MiB free of 31065, `pending` 0, `twins` 1 (`capacity-mid.txt`). `free -m`: 15126 MiB used, 6737
    free, 14190 buff/cache, 15939 available, no swap in use (`free-mid.txt`). SR Linux, by cgroup `memory.current`: `n1`
    1679749120, `n2` 1680850944 and `n3` 1679515648 bytes, 5040115712 together, 4806.6 MiB or 4.69 GiB (a derivation;
    `memory-mid.txt`). The project's five services, by `docker stats --no-stream` (`stats-mid.txt`): `worker` 1.782
    GiB, `nautobot` 779.2 MiB, `db` 42.78 MiB, `redis` 5.039 MiB and `git` 12.45 MiB, 2.60 GiB together (a derivation).
  - **The destroy.** `twin destroy nautobot-acceptance` exited 0 in 3.4 s with `verdict: ok` (run
    `01M7WZ6DRNZ7SN9CNRA41DYATJ`), and `twin list` printed `no twins` (`destroy.txt`, `list.txt`).
  - **The maintainer's verdict, in their words.** The verify verdict they read and the destroy's: "verify: verdict: ok,
    held 19, failed 0, skipped 5; destroy: verdict: ok; the run counts despite the repeated create" *(the maintainer,
    2026-11-20)*. The criterion's row of the table: Met. The counts they gave are the ones `verify.txt` holds.
  - **What was left.** Read after the destroy (`after-readings.txt`): no process of pid 4078506 and nothing listening on
    7651, no containerlab container, an empty store directory, and the project `fylgja-core-nautobot` running with five
    services; Nautobot was left up. `core.log` was copied after the destroy and before the core was stopped, 59 lines,
    all at `INFO`, the last the destroy's `torn down, and its record deleted`; `local/phase-11/maintainer-core.log`,
    outside the directory, held the same 59 lines, so no line of the stop is in either (the maintainer stopped the core
    with Ctrl-C after the token check; that the `tee` in the same pipeline took the signal too is an inference, not a
    reading). The log has no `412` line. The maintainer's token check was shown at the prompt, not saved: 26 lines,
    each 0, for the 26 files then in the directory; the implementer's, run over the 28 files now there
    (`read-check.txt` included, by the second check), printed 0 for each.
  - **Differences from the dry run.** `nautobot-up` took 117.9 s against 129.0 s, the seed 38.8 s against 52.1 s, the
    create 73.0 s against 64.9 s, the verify 3.5 s against 3.4 s and the destroy 3.4 s against 3.1 s; the read's id,
    counts and the changelog's count were the same; mid-twin free memory 15920 MiB against 15385. NetBox was not
    started and no refusal was provoked. The controller's two reads came between the create and the verify,
    `run get` and `twin show`, which "When it does not pass" names (`create-run.txt`, `twin-show.txt`); nothing else was
    run between two commands that the runbook does not name, but for the repeated create.
  - **Not read:** a run made from nothing on new volumes; the exit status of the readiness block, which `tee` hides;
    what the core logged when it was stopped; the verdict of `twin show`, which the run did not print (`twin-show.txt`
    shows the twin's state, not a verdict); the same run on a host with Infrahub or NetBox up, which A1 refuses; the
    same blueprint through another driver or another SR Linux release.

**Not read**

How the changelog behaves under two concurrent writers, the readings above being of one; a deployment of several
Nautobot web instances run, each with its own clone of the repository; the page-size limit, beyond 120 rows; changelog
retention; a template repository behind credentials; Golden Config's `branch` parameter run. *(2026-11-19)* A
`dynamic-set` group's stored members, and a static group's; a filter of a custom field, or of a related object by its
id; a group of more members than a page; how long a refresh of a large group takes. *(2026-11-20)* The render of a
device whose name is null. *(2026-11-20)*

## Nautobot 3.2.11 with Golden Config 3.1.0

Read on 2026-12-22 on the development Nautobot on the development host, Compose project
`fylgja-core-nautobot` on new volumes, under Docker 29.8.1 and Docker Compose 5.6.0, with Postgres
17.11 and Redis 7.4.12, seeded by `make nautobot-seed`, the contract tier having run against it:
each bullet of "Nautobot 3.2.8 with Golden Config 3.0.8", read again as closely as the bullet
allows. Every request was sent with httpx 0.28.1; "the reader's command" is
`core/.venv/bin/fylgja-nautobot` at 244f1f5, with the reader's token. Writes went to objects of the
reading's own, named `reading-13-*`: a tag, a platform, three devices with their ports, cable and
addresses, a query, a group, a setting of weight 2000 and a bare template repository; the seed's
objects were read and rendered, and none was edited but by the custom fields of two scripts, made
on `dcim.device`, which added to and took from every device's `custom_fields`. Everything made was
removed after but two empty directories of Golden Config's own under the container's `/tmp`, and a
second reading of the seed's objects then differed from the one taken first in the order of one
permission's `object_types` alone; the changelog, 438 rows before the first script, keeps the
reading's rows. The images' files were read with `docker exec` and, for 3.2.8's, a throwaway
container of its image. The scripts are in `local/maintenance/2026-12/nautobot-3.2.11-reading/`,
with their logs. Each timing is one request's, one run, unless a range or a count is given;
throwaway containers read 3.2.8's files beside the 120-row `PATCH`es, and nothing else of the
reading's ran beside a timed one; the load average was 0.3 to 2.2. *(2026-12-22)*

**The images**

- **Postgres and Redis, as Docker Hub's API and the images' own configuration answered on
  2026-12-22.** `postgres:17.11-alpine`, index `sha256:e5d2edd28b1f…`, its images built 2026-11-05,
  the `riscv64` one 2026-11-11, and the tag pushed 2026-11-11. `redis:7.4.12-alpine`, index
  `sha256:7f7d30b7fdd0…`, its images built 2026-11-09, the `riscv64` one 2026-11-11, and the tag
  pushed 2026-11-12. `nautobot/dev/compose.yml` names each digest whole.

**The status, the tokens and the account**

- **`/api/status/`** names `nautobot-version 3.2.11`, `django-version 5.2.20`, `python-version
  3.14.10`, `celery-workers-running 1`, and `nautobot-apps` and `plugins`, each
  `{nautobot_golden_config: 3.1.0, nautobot_plugin_nornir: 3.4.0}`. The four responses whose
  headers were read carried `API-Version: 3.2`. The same members as on 3.2.8. With no token it is
  403 `Authentication credentials were not provided.`, and with a key never made 403 `Invalid
  token`, neither of which 3.2.8's bullet names.
- **A token is the requesting account's, whoever it names.** The superuser's `POST users/tokens/`
  naming another account answered 201 with no `user` member; the superuser's own list held the
  token and did not hold the account's. As on 3.2.8.
- **Only the token's own account can tell its owner and `write_enabled`.** To the superuser the
  account's token by id was 404 and `?user=` 400, and GraphQL has no `users`. The account's key
  read `users/tokens/` with 403 until granted `view` under `{"user": "$user"}`, then its one token,
  with `write_enabled` and `key`. As on 3.2.8.
- **Nautobot's API shows no membership of a user.** A permission's row has no `users` or `groups`,
  and a user's no `groups`; permissions are filtered by `?users=` of an id or a name, and `?user=`
  and `?user_id=` are 400; a `PATCH` of a user's `groups` answered 200 and the group then read
  `user_count 1`; `users/groups/?user=` is 400. As on 3.2.8.
- **The least grants are `view` on the same twelve types.** Under them eleven of the twelve lists
  read the superuser's count (the changelog had grown between the two) and the three renders
  equalled the superuser's in `intended_config` and `graphql_data`; with no grant each list was
  403, each render 400 `Device with id '<id>' not found`, and `status/` 200. Taken away one at a
  time: the type's own lists 403, addresses not listed; without `dcim.device`, `members/` `count 0`
  and the renders `not found`; without `dcim.interface`, `dcim.platform`, `dcim.manufacturer` or
  `ipam.ipaddress`, the renders 200 and different; without any other, the same. As on 3.2.8.
- **The account's token writes nothing.** `POST`, `PATCH` and `DELETE` were each 403, the changelog
  477 rows before and after. As on 3.2.8.
- **The account's token under its own grants.** `fylgja-reader`'s, as the seed left it, listed all
  thirteen lists read, its own one token `write_enabled false`, and rendered the superuser's text
  and data for the three devices; its `POST` and `PATCH` were 403. As on 3.2.8. The seed was not
  run a second time.

**Lists, filters and rows**

- **A filter Nautobot does not know is refused.** `nosuch`, `ordering`, `tag` and `tags_id` on
  devices, and `ordering` on the changelog, each 400 `Unknown filter field`. A list answers
  `count`, `next`, `previous` and `results`; `limit=1` gave one row and a `next` of `offset=1`,
  `limit=0` and `limit=5000` the three devices. As on 3.2.8.
- **`?name=` of a tag or a configuration context is exact, letter case included**: 1, 0 and 0 for
  each in the three cases; two tags that differ by case alone each answered its own, and `?name=`
  twice both. As on 3.2.8.
- **Devices are listed by `?tags=` with a tag's name or its id**, 3 for each of `fylgja`'s;
  `FYLGJA`, a name and a UUID no tag has, 400 `Select a valid choice.`; a tag no device carries,
  `count 0`; two tags, the devices that carry both, 1 and 0. As on 3.2.8.
- **`?id=` answers no row, and no error, for an id no object has**, on platforms, manufacturers and
  cables: a known id 1, with an unknown one 1, an unknown one alone 0, no UUID 400 `Enter a valid
  UUID.`; two cables' ids, 2. As on 3.2.8.
- **`/api/extras/git-repositories/?id=`** answered the same four so. A repository's row carries
  `name`, `branch`, `current_head` of 40 characters, `remote_url`
  `http://templates.fylgja.example:8000/templates.git`, `slug`, `secrets_group` and
  `provided_contents`. As on 3.2.8.
- **Interfaces are listed by `?device_id=` or `?device=`, and an unknown device is 400.** Two
  devices, 10, by ids to each and by names to `?device=`; an unknown id 400 to each;
  `?device_id=n1` 400 `is not a valid UUID`; `?device=N1` 400. As on 3.2.8.
- **Cables by device.** The three devices' answered 3, three distinct, by id and by name; two
  devices joined by 60 cables, 60, each once; `?cable=` on cables 400, on interfaces 2. As on
  3.2.8.
- **A page of 100 is whole.** Of 120 interfaces, read twice: no `limit`, 50 and a `next`;
  `limit=100`, 100 and a `next`, in 3.38 and 3.44 s; `offset=100`, 20 and none, 120 distinct ids
  over the two; `limit=0`, `1000` and `2000`, the 120, in 3.99 to 4.04 s. `MAX_PAGE_SIZE`'s default
  is 1000 in the source. As on 3.2.8.
- **A request too long is dropped unanswered.** 1824 bytes of path and query were answered and 1825
  closed with no response, on `?id=` of interfaces and of cables and `?device_id=` of interfaces;
  3000 and 4097 too. With `limit=100&offset=0` beside them 40 ids of `?id=` were answered and 45
  dropped (1640 and 1840 bytes), 35 of `?device_id=` answered and 40 dropped (1685 and 1920), and
  50, 100 and 200 dropped. The log says `invalid request block size: 4098 (max 4096)...skip`. As on
  3.2.8.
- **A configuration context made with `is_active: false`** is listed by `?name=`, `is_active
  false`, with its `data`; `n1`'s `config_context` was `{}` over REST and GraphQL. As on 3.2.8.
- **A platform carries its `manufacturer`**, beside `network_driver`, `network_driver_mappings`,
  `napalm_driver` and `napalm_args`; **an interface `enabled` and `mgmt_only`** as booleans, `type`
  as `{value, label}`, and the seven other members 3.2.8's bullet names. As on 3.2.8.
- **An interface's row names its cable and the far port**, `cable` and `cable_peer` each `{id,
  object_type, url}`, `cable_peer_type` `dcim.interface`; a cable's row carries `termination_a_id`
  and `termination_b_id`. As on 3.2.8.
- **A related object is `{id, object_type, url}` at the default depth**: a device's `platform` and
  `tags`, a platform's `manufacturer`, an interface's `device` and `cable`. A platform has no
  version. The five `type.value`s read as written. As on 3.2.8.
- **A device's `name` may be null, or empty**: two of `null` and one of `""`, each taken and read
  back so. As on 3.2.8.
- **A cable's `terminations` is one member a connector of a side**, no `display`, or null. A seeded
  one: `label ""`, `cable_type null`, `{a1, b1}`. To a front port, `b1` `dcim.frontport`. The
  installed `1x2 Breakout`: `{a1, b1, b2}`, `total_lanes 2`, and after `b2` was made null
  `connected_lanes` 1 from 2 and the port's `cable` null. A type of one connector a side and four
  lanes: `{a1, b1}`, `total_lanes 4`. As on 3.2.8.
- **A device's delete leaves its cables standing, with no ends.** 60 stood, both ids null, both
  terminations null, `connected_lanes 0`; each was deleted by its id. A cable type was 409
  while a cable with both its ends used it; a cable left with none was not tried.
  A `POST` of 50 cables was answered in 48.0 s, of 10 in 9.6 s, an interface's delete in 0.53 s,
  the two devices' in 21.5 and 19.1 s. As on 3.2.8.

**Settings, groups and the changelog**

- **Golden Config's settings are listed at `/api/plugins/golden-config/golden-config-settings/`**,
  the other two paths 404, `count 1` to the reader's token: `Default Settings`, `slug default`,
  `weight` 1000 a number, its repository, query and group each `{id, object_type, url}`, the other
  two repositories null. As on 3.2.8; its new member is in the leads below.
- **The installed app holds one setting, `Default Settings`**, of weight 1000, with no
  `jinja_repository` and no `sot_agg_query`, and with a dynamic group of devices,
  `GoldenConfigSetting Default Settings scope`, whose filter `{}` had 0 members. Read on 2026-12-23
  on another start from new volumes, twice, before its seed. As on 3.2.8.
- **The setting's group, by `extras/dynamic-groups/?id=`**, is the row of its own path:
  `dynamic-filter`, `{"tags": ["fylgja"]}`, `dcim.device`, `tenant` null; beside an unknown id, 1.
  As on 3.2.8.
- **`extras/static-group-associations/?dynamic_group=` lists a dynamic group's stored members**, 3,
  with a count, paged by 2 as 2 and 1; `?associated_object_id=` of two answered the two, of an
  unknown one 0, of no UUID 400; no `dynamic_group`, 0; an unknown group's id, 400. It was 403 to
  an account of the twelve grants alone and 200 to `fylgja-reader`. As on 3.2.8.
- **The device list asked with a group's filter answered what a save of the filter stored, for
  every filter read**, the thirteen of 3.2.8's bullet, `members/` too; `has_interfaces=True` and
  `=1` three each; `tags=fylgja` beside two ids the two, and `name=n3` beside them none. As on
  3.2.8.
- **A filter of other values is saved, and stores what no query can be sent for.** `[["n1"]]` and
  `{"x": "n1"}` as a `name` stored none, `[null]` the three; `cf_x` was 400. As on 3.2.8.
- **A tag a group's filter names, deleted, leaves the filter and the stored members**, and the
  device list and a save of the group each refuse it, 400 `Select a valid choice.` As on 3.2.8.
- **A device tagged after its group's last save is in the device list and not in the stored
  members**: 4 and 3, `members/` 3, its render 400 `No Golden Config settings found for this
  device`. After its delete the group stored the three before any save. Read on the reading's own
  group, not the default one. As on 3.2.8.
- **A device is rendered only while it is a member of a setting's dynamic group, and the members
  are stored.** The group saved again with its filter stored that device, added one row, `update
  extras.dynamicgroup`, and the device rendered. As on 3.2.8.
- **Of two settings over one device, the heavier's template is rendered**: of weights 2000, 1000
  and 500, the 2000's for each of three devices; put at 100, or deleted, the 1000's. A group's
  delete before its setting's was 409. As on 3.2.8.
- **`/api/extras/object-changes/` lists the newest row first**, a row's `id` a UUID, its `time` to
  the microsecond, one `request_id` a request, `change_context` `web` for the API and `job` for a
  job; the order held over the newest 500. `time__gt` of the newest answered 0 and `time__gte` 1.
  `time` is `auto_now_add` in the source. As on 3.2.8.
- **The newest row `?limit=1` answers carries `time` with a `Z` suffix**, and `object_data`,
  `object_data_v2` and `user`; its `next` held `offset=1`. As on 3.2.8.
- **A row written inside a longer transaction becomes visible at its commit, with the time it was
  written.** One `PATCH` of 120 interfaces, twice, a poll of the changelog and of the interfaces
  beside it. The changelog polled first: 37.0 s, the rows' times over 34.5 s, 95 polls; interfaces
  first: 36.8 s, 33.4 s, 96 polls. Every poll read the open's count or 120 more, and none between;
  86 polls of each run began after a row's time and read the open's. The first row was 35.17 and
  33.42 s older than the first poll that saw it. No poll read a row before its edit; one, of the
  first run, whose interfaces were asked second, read the edit and not its rows. A quick write 4 s
  into a third such `PATCH` was seen at once, the count one more, and 15 of the 120 rows that came
  at the commit were older than it. As on 3.2.8, whose bullet has no third write.

**The render**

- **`GET …/generate-intended-config/?device_id=<id>`** answers 200 with the same five members,
  `diff` null. It took 0.37 to 0.57 s with nothing to fetch and 0.86 to 1.02 s after a push. The
  view's only permission class is `IsAuthenticated` in the source. As on 3.2.8.
- **What a render answers when it cannot render**: each of 3.2.8's words, letter for letter: a
  template that raises, for every device or for one, `Error rendering Jinja template: Subtask:
  GENERATE CONFIG (failed)\n`; an absent file; an id no device has, no changelog row written;
  whitespace alone 200. A syntax error in the template is answered as a raise.
  - **Otherwise:** a render of a template that raises took 0.57 to 1.08 s over six requests, and an
    absent file 0.59 s, where 3.2.8 took 10.1 to 11.5 s. Why was not read.
  - A `device_id` that is no UUID is 500, `ValidationError`, and none at all 400 `Parameter
    device_id is required`. Neither was read on 3.2.8.
- **A render writes nothing of Golden Config's and starts no job.** `GoldenConfig` rows and job
  results were 0 at the start and at the end of the script that made these renders, those that
  failed among them. As on 3.2.8.
- **A Git repository registered over the API** answered 201 with `current_head ""` and 0 job
  results. As on 3.2.8.
- **Every render fetches the repository's branch first, and records a new head in the changelog.**
  The first render cloned in 0.97 s, moved the head from `""` and added one row, `update
  extras.gitrepository`, under the rendering account; so did each first render after a push, by the
  reader's token, the superuser's, the superuser's with writing disabled, and an account with
  `view` on `dcim.device` alone. With nothing to fetch, no row. A render that fails moves the head
  and adds the row too. As on 3.2.8.
- **A render by the reader after a push moves the head and writes one changelog row**, and so does
  the superuser's after the push back. As on 3.2.8.
- **The query runs with the rendering account's grants, and a render of what the account cannot see
  is answered 200 without it**: with `view` on `dcim.device` alone 4 lines, where the superuser's
  has 16, the platform empty and no interface. As on 3.2.8.
- **The configuration context reaches the template as the query's `config_context`, the inactive
  one absent**: `{}` beside inactive contexts, `{"reading_13": "active"}` beside an active one,
  `{}` again with it deleted. As on 3.2.8.
- **Two loops of one open that each closed unmoved rendered one text.** Two runs of about a minute,
  an interface's `enabled` flipped while the reader's own `bracket.mark` and `bracket.close` stood
  about one render. Waiting 0.2 s between flips: 48 `PATCH`es, 1.09 to 2.11 s, 53 loops, 39 moved,
  14 unmoved, each of an open of its own. Waiting 3 s: 16 `PATCH`es, 53 loops, 13 moved, 40 unmoved
  of 16 opens, 15 opens shared by two or more, none rendering two texts. As on 3.2.8.
- **Several web instances, read in the installed source alone.** `GIT_ROOT` is `/opt/nautobot/git`,
  no volume, the worker's empty; uWSGI runs 3 processes; the view and `ensure_git_repository` are
  byte for byte those of 3.2.8's image. As on 3.2.8.
- **Golden Config's `branch` names a branch of the template repository.** Run this time: 400, `git
  clone --branch=side --depth=1` having failed, since the seed's server is Git's dumb HTTP, which
  has no shallow clone; it added no row and the plain render after it was `main`'s. A rendered
  branch was not read.

**The upgrade's leads**

- **Template restrictions: each refusal read came as a 400 the reader names, but for an underscore
  attribute under `default`, a 200 that gave the default.** The seed's template rendered as before;
  it uses none of them.
  - Refused to a Golden Config template, each 400 `Error rendering Jinja template: Subtask:
    GENERATE CONFIG (failed)\n`, the words of any raise, the reader's `render.failed`, and no row:
    `meta` of `db_table`, with a `default` and in an `if` as well, of `fields` and of `ordering`;
    `hyperlinked_object('_state')` and `hyperlinked_object('password')` of a user; `obj.save()`,
    `interfaces.update()`, `assign_cluster` and `begin_approval_workflow`.
  - Answered: `meta` of `verbose_name` and `app_label`; `hyperlinked_object` plain, of `name` and
    of `username`; `serializable_value('name')`; `interfaces.filter().count()` and `values_list`.
  - That one 200 is `{{ obj._state | default('nothing') }}`. The source of Golden Config's
    environment, `get_django_env`, is byte for byte 3.0.8's.
  - Refused newly, by the two versions' sources and not by a run on 3.2.8: `meta` of `db_table` and
    of `ordering`, `hyperlinked_object` of a name beginning `_` or of a sensitive field, and
    `assign_cluster` and `begin_approval_workflow`, now marked as altering data.
  - A setting's path template that raises is refused in other words, `Error rendering Jinja
    template: Error rendering Jinja path template`, `render.failed` too.
- **The changelog: no write omits, adds or delays a row where 3.2.8's bullets name one.** Each
  write read alone, its rows counted when it answered and again after. A render with nothing to
  fetch 0, one that fetches 1; an interface's `PATCH`, of the same value too, create and delete 1
  each; an edit of a tag, a platform, a query, a group, a setting, a repository or a context 1.
  - In bulk, a row an object, of one `request_id`, their times within the request: 30 made, 30
    edited, 15 deleted over the API; 14 edited and 14 deleted by the jobs Bulk Edit Objects and
    Bulk Delete Objects. A bulk `PATCH` refused at its last row kept nothing and added none.
  - A cable made or deleted 3, its own and its two interfaces'; a device's delete one and one a
    port, over the API, for two in one request and by the job. A tag's delete added its own row and
    none of the device that carried it.
  - Late rows: a custom field with a default, made or deleted on `dcim.device`, adds its row at the
    answer, then one a device, 6, by a background job after it. The count and the newest row move
    each time.
  - No row: a relationship's association made or deleted; a user or a token made; a user group
    made, joined, left or deleted. `RefreshDynamicGroupCaches` ran `SUCCESS`, stored 4 members for
    3, turned a device's render from 400 to 200 and added none.
  - In the source the changelog's code differs from 3.2.8's in how a delete is recorded under
    deferred logging, and `RelationshipAssociation` is a model without change logging in both.
- **Persistent caches: no answer older than a write that had answered.** Three rounds with nothing
  beside and two with six threads reading beside, each asking at once by the reader's token after a
  custom field was made, renamed and deleted, a relationship made and deleted, and a tag and a
  platform renamed: the device's row, its list, the tags' and platforms' lists and the render each
  gave the new state.
- **Golden Config 3.1.0.** A setting's row has `tags`; tags were set by `PATCH`, one row, `?tags=`
  found the setting, and the reader's list and render took it. `jinja_path_template`,
  `backup_path_template` and `intended_path_template` beginning `/`, after a space for the first,
  are 400 `The path must be relative to the repository root, remove the leading `/`.`;
  `./reading.j2` renders; `{{ '/' }}reading.j2` is saved and its render is 400 `Jinja template
  /reading.j2 not found in git repository …`. `nautobot_plugin_nornir` is 3.4.0, as before. A
  render started no job and wrote the repository's row alone.
- **A write between the bracket's open and its close**, each made once through a proxy as a chosen
  request of the reader's command passed, on a tag of three or four devices.
  - Refused with `read.moved`, exit 1 and no blueprint: an interface edited at the first list, at
    the first render, and after the last; one edited and set back; the tag edited; the tag taken
    off a device; the query, the setting and the probes' context edited; five interfaces edited and
    three deleted in one request each; a cable deleted; a device deleted before the interfaces'
    list, and before its render; the 120 rows of a transaction open at the open; a group's
    permission disabled. With the repository named as well: a push before the first render and
    between two, and the setting and repository deleted. Of the transaction both the count and the
    newest row had moved, so the count alone was not seen to refuse.
  - A push after the last render is not refused, and the blueprint was the one before it; the next
    read fetched it and was refused, the one after not read.
  - The refresh job is not refused, as `bracket.py` says. With nothing stale the blueprint was the
    same; after a device was tagged, and before the stored members were listed, it was the next
    read's.
  - **Not refused, exit 0 and no finding, and the blueprint held two states**, neither named by
    `bracket.py`:
    - two relationship associations made between the first render and the second, under a template
      that counts a device's associations: the first device's text was of before, the second's of
      after;
    - an account taken out of the user group that granted it `view` on `ipam.ipaddress`, between
      the same two: the first device's text held what the second's lacked. The seed's account is in
      no group.
  - Both add no changelog row, so neither moves the bracket. Neither was read on 3.2.8.

**Not read:** a second run of `make nautobot-seed` and any `make` target's timing; several web
instances; a changelog row pruned while another becomes visible late, and a late row that moves the
count and not the newest row; a `?branch=` render over a server that serves shallow clones; the
superuser's and token's making at the first start; 3.2.8 beside this one, so "not read on 3.2.8" is
not "changed"; the worker stopped.

## fylgja-core, phase 12: the readers' contract tiers on the trimmed seeds

Read on 2026-11-21 on the development host at the commit `152d0dd`, the tip of the trim (the
example's checks, `FylgjaStage`, the marks, the example's accounts and the example's NetBox
overrides removed). Each source's volumes were purged once, before the first of its attempts
(`make infrahub-down PURGE=1`, `make netbox-down PURGE=1`; `1-infrahub-purge.log`,
`2-netbox-purge.log`). The runs recorded below did not each begin on a purged instance: the
Infrahub runs began on the volumes the first attempt's `make infrahub-up` made, which its
`make infrahub-down` kept and whose registration failed at once, so that nothing was loaded;
the NetBox runs began on the volumes the first attempt's `make netbox-up` made, which the
second attempt's up, seed and failed contract run used and its `make netbox-down` kept. Each
recorded tier run was made once; the NetBox seed was read twice, as below. The logs are
`task-6/` of the plan's workspace
(`.superpowers/sdd/2026-11-20-phase12-2-trim/`), numbered in run order; the seconds below are
the tier's own, `pytest`'s, and the wall seconds are the ones a wrapper measured around each
make target (`task-6/timings.txt`). *(2026-11-21)*

- **Infrahub 1.11.11**, `make infrahub-up` (`3-infrahub-up.log`): answered 53 s after Compose's
  start returned, 82 s wall. `make infrahub-register` (`4-infrahub-register.log`): main held none
  of the schema library's 27 kinds, which `infrahubctl` loaded; the repository `fylgja` was
  registered from `/srv/fylgja` at `phase-12/2-trim`, in sync and online at `152d0dd`, each of the
  2 task workers holding its tree; 198 s wall. `make infrahub-seed` (`5-infrahub-seed.log`) on
  those volumes, which nothing but this registration had loaded: the probe kind and the seven
  object files loaded on `main`, the configurations of `n1`, `n2` and `n3` `Ready` on `main`,
  then the branch `third-link` made with its two stages, each regenerated, and `seed.json`
  written; 269 s wall. The seed loaded no `FylgjaStage` and no mark, and `seed.json` was
  written whole by it.
- **Infrahub's contract tier** (`6-contract.log`, `make contract`, 701 s wall):
  `infrahub/tests/contract/` 6 passed in 236.47 s, then `readers/infrahub/tests/contract/`
  30 passed in 461.28 s; no test skipped or failed in either. The first tier's second
  registration and its second seed, on the instance this run's own register and seed had just
  filled, are among its 6, and passed. The reader's tier read `seed.json`'s branch, scope and stages
  as the trimmed seed wrote them.
  `make infrahub-down` followed (`7-infrahub-down.log`, 20 s wall).
- **NetBox 4.7.5 with netbox_branching 1.2.3**, `make netbox-up` (`8-netbox-up.log`): the image
  `fylgja-core-netbox:4.7.5-1.2.3` built and started with the override of the tree, which at
  `152d0dd`, saved as `override-at-152d0dd.yml`, holds no `extra_hosts` and no
  `host.docker.internal` (`override-grep-at-152d0dd.txt`, a `git grep -n -e extra_hosts
  -e host.docker.internal -e environment` of `netbox/dev/` at that commit, finds `environment`
  alone: a comment and the two services' blocks, which name `SKIP_SUPERUSER`, `SUPERUSER_*`,
  `SECRET_KEY` and `API_TOKEN_PEPPER_1`); NetBox healthy 60 s
  after its start, 78 s wall. The seed was read twice. `second-attempt/9-netbox-seed.log`, on
  the volumes the first attempt's up had made and kept, wrote 38 lines saying `made` in
  29 s wall; that attempt's contract
  run then failed for a cause of the run's own sequencing (a `local/.env` not reloaded), and
  its volumes were kept. `make netbox-seed` (`9-netbox-seed.log`), the run recorded, on those
  seeded volumes, took 19 s wall.
- **NetBox's contract tier** (`10-contract-netbox.log`, `make contract-netbox`, 719 s wall):
  `netbox/tests/contract/` 13 passed in 125.23 s, then `readers/netbox/tests/contract/` 45
  passed in 591.11 s; nothing skipped or failed. `make netbox-down` followed
  (`11-netbox-down.log`, 15 s wall).
- **`make imagecheck`** (`12-imagecheck.log`, 47 s wall) passed on `fylgja-core:152d0ddb9457`:
  uid 10001, the 10 formats byte for byte, no copy of `psp/` or `probes/`, and
  `--version` naming the tree's version and `152d0dd`. **`make wheelcheck`**
  (`13-wheelcheck.log`, 27 s wall) passed for the core's wheel and those of the three readers,
  each at 1.0.1. **`make linkcheck`** (`14-linkcheck.log`, 1 s wall) read 41 files, 2780
  relative links, 51 external skipped, 0 broken.
- **Two attempts failed before these** for the controller's own sequencing, not for the trim:
  a detached head given no `REF` to `make infrahub-register` (`first-attempt/`), and
  `local/.env` not loaded again after `make netbox-up` and after `make netbox-seed`
  (`first-attempt/` and `second-attempt/`). Their logs are kept and are no reading of the trim.

The open points of the trim these runs settle, as far as the logs show: Infrahub's contract
tier passes with no `FylgjaStage` and no mark; a second registration and a second seed, on the
instance the recorded register and seed had filled, pass in it; NetBox's development
instance starts with an override that has no `extra_hosts` and no `host.docker.internal`;
`netbox/tests/contract/` holds 13 tests, all passing; and `make imagecheck` passes. A
derivation: the Infrahub tier's two parts sum to 697.75 s of `pytest`'s time within the 701 s
wall of the target; the NetBox tier's two sum to 716.34 s within 719 s.

## fylgja-core, phase 12: the candidate `1.1.0rc1`

Read on 2026-11-21 on the development host. The commit is `8477c73`, the tip of
`phase-12-integration`, which the tag `v1.1.0rc1` names; the runs below name it themselves where
they say so, and where they do not, it is the controller's account that the main checkout was
detached at it (the ledger records that for the live, cluster and Nautobot and NetBox contract
runs). The figures are read from each run's own file. The records are
`local/phase-12/acceptance/` of the main checkout, in the subdirectories named below; none is
committed. The wall seconds below are the ones a wrapper measured around
each make target, read from its saved output (`wrapper.out` in `live/`, `cluster/` and
`contracts/`).
The seconds of a tier are `pytest`'s own, read from the tier's log. The candidate's runs in
`fylgja-examples`, its lock over TestPyPI, both demonstrations and that repository's own contract
tiers, are recorded in its `design/verified-facts.md` on its branch `phase-12/3-candidate`, and
the run of `nornir-ospf` on its branch `nornir-ospf` ([D-132](decisions.md#d-132)). *(2026-11-21)*

- **The tag's runs** (`publish/run-ci-44919378030.json`, `publish/run-publish-44919602635.json`,
  `publish/run-publish-attempt-1-jobs.json`, `publish/run-publish-attempt-2-jobs.json`, saved
  `gh` output). The CI run 44919378030 (event `pull_request`, head `8477c73`) concluded
  success, its two jobs `image` and `lint-and-test` both success. The publish run 44919602635
  (event `push`, ref `v1.1.0rc1`, head `8477c73`) concluded success: `build` and the four
  `testpypi-*` jobs succeeded; `pypi-fylgja-core`, `pypi-fylgja-infrahub`,
  `pypi-fylgja-netbox`, `pypi-fylgja-nautobot` and `release` were skipped. The run's first
  attempt (`run-publish-attempt-1-jobs.json`) lists `testpypi-fylgja-nautobot` as completed
  with conclusion failure at 15:34:11 UTC, and `publish/attempt-1-nautobot-job.json` shows it
  with no steps; `publish/attempt-1-nautobot-annotations.json`, at head `8477c73`, carries the
  messages `Tag "v1.1.0rc1" is not allowed to deploy to testpypi-fylgja-nautobot due to
  environment protection rules.` and `The deployment was rejected or didn't satisfy other
  protection rules.` The second attempt (`run-publish-attempt-2-jobs.json`) lists the job
  succeeded at 16:25:04 UTC, and its `build` job's completion time, 15:34:08 UTC, equals
  the first attempt's. From that equality it follows, as an inference and not a reading, that
  the `build` job was not re-run and that the run's artifact is the first attempt's. That the
  environment held a branch rule where a tag rule was needed, that the rule was corrected, that
  the failed job alone was re-run, and that the refusal came before approval are the
  controller's account; no saved file shows them.
- **The four files on TestPyPI against the run's artifact** (`publish/hashes.txt`,
  `publish/simple-*.json`, `publish/artifact/`). Each simple page lists `1.1.0rc1` and serves
  its file from `test-files.pythonhosted.org`; the page's `sha256` equals the `sha256sum` of
  the wheel in the run's artifact, read again here:
  `fylgja_core-1.1.0rc1-py3-none-any.whl`
  `96efd86ddac1fb8c42b8d1df6b9622e21b1f1e45429a74a5b6927ec1284c28c0`;
  `fylgja_infrahub-1.1.0rc1-py3-none-any.whl`
  `08bc134b05719de06368360cf70723a224a0897c70b000a6e23ea1ee4218e37e`;
  `fylgja_netbox-1.1.0rc1-py3-none-any.whl`
  `ae4b7fcaecd0fb2f2441c27916fb12dfb01430a4c35306c81dcc6ef9e1bf29d6`;
  `fylgja_nautobot-1.1.0rc1-py3-none-any.whl`
  `78970a576dfc8f0cc7e8afc7b07787a519f869bf134a9463b0235d62364b1b08`. The pages list
  `1.0.0rc1`, `1.0.0rc2` and `1.1.0rc1` for `fylgja-core`, `fylgja-infrahub` and
  `fylgja-netbox`, and `1.1.0rc1` alone for `fylgja-nautobot`.
- **The install** (`install/`). An empty `python3.14` venv (CPython 3.14.4), pip
  (`--isolated`, by the controller's account of the command; `pip.log` shows only a `Looking in
  indexes` line naming TestPyPI's simple index and PyPI's) with TestPyPI as `--index-url` and
  PyPI as `--extra-index-url`, installing `fylgja-core[server]==1.1.0rc1` with
  `fylgja-infrahub`, `fylgja-netbox` and `fylgja-nautobot` at `==1.1.0rc1`: it succeeded. pip's
  report (`report.json`, counted in `hosts.txt`) took the four fylgja wheels from
  `test-files.pythonhosted.org` and 33 other packages from `files.pythonhosted.org`. `fylgja-core`,
  `fylgja-core-server`, `fylgja-infrahub`, `fylgja-netbox` and `fylgja-nautobot` each answered
  `--version` with `<name> 1.1.0rc1 (commit 8477c736da3a11a4e692dc7588a62cba143afd85)`
  (`version-<name>.txt`): the tag's commit.
- **The server from that install** (`install/server-2/`). Started with only `FYLGJA_STORE`,
  `FYLGJA_TOKENS` and `FYLGJA_LISTEN` set (`FYLGJA_PACKAGES` unset): `GET /v1/version` answered
  200 after 1.61 s with `"api": "1"` and `"build": "1.1.0rc1 (commit
  8477c736da3a11a4e692dc7588a62cba143afd85)"`, the eight formats each at `"1"`. SIGTERM ended
  it with exit 143, and its log's last line is `stopped by SIGTERM` (`result.json`,
  `server.log`). A first start (`install/server/`) answered 200 (`version-code.txt`,
  `version.json`) and its log ends `stopped by SIGTERM`, but no exit status is saved for it
  (`install/server/` holds no `result.json`; that the wrapper that ran it lost the status is the
  controller's account), so the exit is read from the second start alone.
- **`make live`** (`live/make-live.log`, the driver `containerlab`; the log names no commit): 167
  passed, 1 skipped in 3723.33 s of `pytest`'s time (1:02:03); the skip is
  `tests/conformance/test_isolation.py:73`, whose reason the log gives as "the driver keeps
  twins apart by names, not by the network".
  The wrapper printed `make live ok 3726s` (`live/wrapper.out`).
- **`make cluster`** (`cluster/make-cluster.log`; the log names no commit): 44 passed in
  2156.16 s of `pytest`'s time (35:56); the wrapper printed `make cluster ok 2158s`
  (`cluster/wrapper.out`). The deployed core (`fylgja/fylgja-core`) was scaled to 0 for the run
  and back to 1, ready, after it. Its record is `cluster/scale-session.txt`, the controller's
  transcription on 2026-11-22 of the session's own `kubectl` output of 2026-11-21 (the
  cluster's events had expired): `kubectl scale --replicas=0` printed `scaled`, `rollout status`
  `successfully rolled out`, and the pod of the core was `Terminating` and then gone, the
  namespace's other pod `Running`; after the run `--replicas=1` printed `scaled`, `rollout
  status` `successfully rolled out`, and a new pod of the core was `1/1 Running`. A read on
  2026-11-22 (`cluster/scale.txt`) is a later reading and is not cited.
- **The Nautobot read** (`nautobot/`). The development Nautobot answered
  `http://127.0.0.1:8810/health/` 200 120 s after its start, Nautobot 3.2.8 with
  `nautobot_golden_config` 3.0.8, 1 worker (`nautobot-up.log`); the seed's account step said
  "as they should be; nothing written" (`nautobot-seed.log`). The check printed
  `ok: Nautobot 3.2.8, Golden Config 3.0.8`, exit 0 (`read/check.out`). The read, made
  twice (`read/read-1.out`, `read/read-2.out`), printed the same blueprint id both times,
  `2ee2f75096410c2c09946ff452e2e90362601ec86297fe4de18534113e12a639`, "3 devices, 3 links,
  1 probes", exit 0. The two blueprint files (`read/blueprint.json`, `read/blueprint-again.json`,
  first differing at byte 7801) differ in one line, `observed_at`
  (`2026-11-21T18:10:28.236274Z` against `2026-11-21T18:10:40.627857Z`), read with `cmp` and a
  `diff` of the two files with sorted keys. A server of the install (loopback port 7652) took
  the push: `blueprint 2ee2f750…a639`, exit 0 (`read/push.out`), and its store holds that
  blueprint under that id. The bundle build printed
  `bundle 3a6d8442e85cfeea0f5f84ea02c58a9ff0446479df9f7ccb833007683d209a5f`: nodes `n1`, `n2`
  and `n3` (`nokia_srlinux`), 3 links, 1 probe, "fidelity: 7 approximations, 0 omitted,
  2 synthesized", exit 0 (`read/build.out`). The server ended on SIGTERM with exit 143
  after 17.66 s (`server/result.json`).
- **The three contract tiers** (`contracts/`), each target's two parts run
  once (only the Infrahub tier's `contract.log` and `infrahub-register.log` name the commit,
  `8477c73`; the other two tiers' commit is the controller's account), nothing skipped or
  failed in any (no `skipped` or `failed` in a log); each source brought up for its tier and
  down after. Infrahub 1.11.11 was registered with the repository `fylgja` moved to
  `phase-12-integration`, in sync and online at `8477c73` after 167 s, each of the 2 task
  workers holding its tree after 8 s (`infrahub-register.log`).

  | Target | Part | Passed | `pytest` s | Target's wall s |
  |---|---|---|---|---|
  | `make contract-nautobot` | `nautobot/tests/contract/` | 15 | 122.58 | 503 |
  | | `readers/nautobot/tests/contract/` | 41 | 377.24 | |
  | `make contract` (Infrahub) | `infrahub/tests/contract/` | 6 | 308.08 | 995 |
  | | `readers/infrahub/tests/contract/` | 30 | 684.72 | |
  | `make contract-netbox` | `netbox/tests/contract/` | 13 | 132.49 | 728 |
  | | `readers/netbox/tests/contract/` | 45 | 593.59 | |

  The wall column is read from `contracts/wrapper.out`, which printed `contract-nautobot ok
  503s`, `contract ok 995s` and `contract-netbox ok 728s` and the same counts and `pytest`
  seconds as the logs. The logs are
  `contract-nautobot.log`, `contract.log` and `contract-netbox.log`.

The Infrahub reader tier's 684.72 s beside plan 2's reading of the same part in the section
above, 461.28 s at `152d0dd`: a derivation, 684.72 / 461.28 is 1.48, an excess of 223.44 s.
The same file's other Infrahub part read 236.47 s there and 308.08 s here (1.30). The counts
are the same in both readings: 6 and 30 for Infrahub, 13 and 45 for NetBox. This section
names the difference and no cause.

## The base install at its floors

Read on 2026-11-09 on the development host, with Python 3.14.4 and the pip 25.1.1 its `venv`
brings: a venv outside the tree holding the base's four libraries at the releases tried as
floors, beside the `server` extra's other nine at their pins, pytest 9.2.0 and rfc8785 0.1.4,
and the test files of the base's sixteen modules (`core/tests/test_<module>.py`) run over the
tree's source (`PYTHONPATH=src`) at the commit `cd18c1e9a4dc`. The venv was removed afterwards.
The timing is one run. *(2026-11-09)*

- **The floors passed.** httpx 0.27.0, jsonschema 4.18.0, referencing 0.28.4 and PyYAML
  6.0.3, each installed from a wheel in pip's cache (PyYAML's `cp314-cp314-manylinux`, the
  other three's `py3-none-any`): the sixteen files' 400 tests passed in 12.87 s, with no
  warning. No candidate failed, so none was raised.
- **What `pip freeze --all` showed beside them:** anyio 4.16.0, attrs 26.1.0, certifi
  2026.10.23, cffi 2.1.1, click 8.5.1, cryptography 50.0.2, dictdiffer 0.10.0, grpcio 1.84.0,
  h11 0.16.0, h2 4.4.1, hpack 4.2.0, httpcore 1.0.9, httpcore2 2.16.0, httpx2 2.16.0,
  hyperframe 6.1.0, idna 3.20, iniconfig 2.3.1, jsonschema-specifications 2023.7.1, lightkube
  1.0.1, lightkube-models 1.37.0.8, msgspec 0.22.0, packaging 26.3, pip 25.1.1, pluggy 1.7.0,
  protobuf 7.36.2, pycparser 3.12, Pygments 2.21.0, pygnmi 0.8.15, pytest 9.2.0, rfc8785
  0.1.4, rpds-py 2026.9.1, sniffio 1.3.1, starlette 1.9.0, truststore 0.10.5,
  typing_extensions 4.16.0, uvicorn 0.54.0, wsproto 1.3.2. Where the core's venv, read the
  same day, holds jsonschema-specifications 2025.9.1, this one held 2023.7.1, and it held
  sniffio, which the core's venv does not.
- **Not read:** a release below any of the four; the sixteen files with the extra's nine
  libraries not installed.
- **Under uv 0.12.23's resolver** *(2026-11-15)*, with Python 3.14.4 on the development host:
  `make wheelcheck` (the wheels built by `uv build --wheel`, each environment made by
  `uv venv --no-project`, each install by `uv pip install`) passed in 26.7 s, one run. The
  base alone at the four floors, `uv pip install --constraints` of the file `name==floor` a
  library, installed httpx 0.27.0, jsonschema 4.18.0, PyYAML 6.0.3 and referencing 0.28.4 and
  no library of the `server` extra. In a scratch environment outside the tree, the four
  installed by `uv pip install` under the same constraints, `uv pip freeze` showed beside them
  anyio 4.16.0, attrs 26.1.0, certifi 2026.10.23, h11 0.16.0, httpcore 1.0.9, idna 3.20,
  jsonschema-specifications 2023.7.1, rpds-py 2026.9.1, sniffio 1.3.1 and typing-extensions
  4.16.0: the 2026-11-09 list's transitive set for the base (jsonschema-specifications
  2023.7.1 and sniffio as there), and no other version differed. No floor moved.
- **A `pattern`'s `$` under jsonschema** *(2026-11-15)*, with Python 3.14.4 on the development
  host, each reading run once: in the core's environment (jsonschema 4.26.0, referencing 0.37.0)
  and in a scratch environment outside the tree made by `uv venv`, holding jsonschema 4.18.0 and
  referencing 0.28.4 installed by `uv pip install` (with jsonschema-specifications 2023.7.1).
  At both, `Draft202012Validator({"pattern": "^a$"}).is_valid("a\n")` was `True`;
  `jsonschema.validators.extend` was there, and the class it made from `Draft202012Validator`
  with a `pattern` that reads `$` as `\Z` answered `False` for `"a\n"` and `True` for `"a"`;
  `validator_for` of each of the thirteen `formats/*.schema.json` answered
  `Draft202012Validator`. At both, the extended class given `{"$ref": …}` to a resource
  holding `"$schema"` (draft 2020-12) and `"pattern": "^a$"` answered `True` for `"a\n"`, and
  `False` where the same resource was made by `DRAFT202012.create_resource` without
  `$schema`: the source of each shows `evolve`, which `descend` calls on every subschema,
  making its validator by `validator_for(schema, default=cls)`. In the core's environment,
  before the registry's resources were made without `$schema`,
  `api_body_validator("/v1/blueprints", "post")` took a device name ending in a newline. With
  the mend, `core/tests/test_schemas.py`,
  `test_bundle.py`, `test_findings.py` and `test_twin_record.py` (48 tests) passed at the
  floor over the tree's source (`PYTHONPATH=src:tests`), beside pytest 9.2.0 and rfc8785
  0.1.4. In `formats/` no file holds `patternProperties`, `propertyNames` or
  `unevaluatedProperties`, and no `pattern` holds `\d`, `\w`, `\s` or `\b` (the one `\w` is
  in a description's text); 31 patterns end in `$`, in eleven formats, and `api-1.openapi.yaml`
  holds no `pattern`.

## uv 0.12.23

Read on 2026-11-13 on the development host, with Python 3.14.4, uv 0.12.23 and
`UV_PYTHON_DOWNLOADS=never`, a cache of uv's own, in a scratch copy of `phase-9-integration`
(a `git archive`) outside every checkout. Nothing tracked was changed. Each reading was run
once. *(2026-11-13)*

- **One workspace resolves all four distributions at their pins.** A root `pyproject.toml`
  holding only `[tool.uv.workspace] members = ["core", "readers/infrahub", "readers/netbox",
  "orchestrator"]` and `[tool.uv.sources]` naming `fylgja-core`, `fylgja-infrahub` and
  `fylgja-netbox` as `{ workspace = true }`; `uv lock --python 3.14` resolved 130 packages in
  1.9 s. The lock holds the exact pins of the extras: prefect 3.9.2, uvicorn 0.54.0,
  starlette 1.9.0, httpx 0.28.1, mypy 2.4.0, ruff 0.17.3, pytest 9.2.0.
- **`uv sync --locked --all-packages --all-extras`** with
  `UV_PROJECT_ENVIRONMENT=<tree>/core/.venv` made the environment in 3.2 s; a second sync,
  nothing to do, 0.1 s. All four packages are editable from their `src/`; the console
  scripts are there (`fylgja-core`, `fylgja-core-server`, `fylgja-infrahub`,
  `fylgja-netbox`, `fylgja-orchestrator`, `prefect`, `pytest`, `ruff`, `mypy`).
- **It is the environment pip makes today.** 123 packages beside the four, the same
  versions as `make venv`'s on `phase-10-design` the same day: after normalising names the
  two freezes differ in no version (one line differs in spelling, `ruamel.yaml`).
- **It holds no pip.** `python -m pip` answers "No module named pip". Nothing but the
  Makefile's `venv` target calls `core/.venv/bin/pip`.
- **`uv build --wheel` runs each `setup.py`'s `BuildPy`.** `--package <name>` from the root,
  and `uv build --wheel core` by path, each wrote the wheel with its formats inside: the
  core's ten, the Infrahub reader's ten format and query files, the NetBox reader's one, the
  orchestrator's eight.
- **`make lint` passes on that environment, and the pure tier but for one test.** Core 2,341
  passed; `netbox/` 202; `readers/infrahub` 319; `readers/netbox` 340; `orchestrator` 449.
  `infrahub/tests/test_tree.py::test_the_tree_names_no_address` fails: `uv.lock`, once
  tracked, holds 1,282 URLs on `pypi.org` and `files.pythonhosted.org`, hosts the test does
  not list as public references.
- **uv 0.12.23's files were uploaded to PyPI on 2026-10-03.** `GET /pypi/uv/0.12.23/json` on
  `pypi.org`, asked with no account on 2026-11-15: the first three of `urls[]` carried
  `upload_time_iso_8601` of 2026-10-03T17:31:15Z, 17:31:18Z and 17:31:21Z. That is 42 days
  before 2026-11-14, so the version is past the two weeks every pin keeps. *(2026-11-15)*
- **The lock's form.** `uv lock` at the worktree's root with the root file written resolved 130
  packages in 1.36 s (`version = 1`, `revision = 5`). Each of the four is a `[[package]]` with
  `source = { editable = "<member>" }` and `version = "0.0.0"`; every other package is
  `source = { registry = ... }`, the registry PyPI's `simple` index. With the lock tracked
  (`git add -N uv.lock`) and before the tree test knew it, `test_the_tree_names_no_address` failed
  on 1,282 URLs, 1,156 on `files.pythonhosted.org` and 126 on `pypi.org`, and on nothing else: no
  github.com path and no dotted quad beyond what `NOT_A_SITES` already lists. *(2026-11-15)*
- **A pin moved, read in a scratch copy.** `ruff==0.17.3` to `0.17.2` in `core/pyproject.toml`
  alone: `uv sync --locked` and `uv lock` each exited 1 with "No solution found", the cause
  "`fylgja-core[dev]` depends on `ruff==0.17.2` and `fylgja-infrahub[dev]` depends on
  `ruff==0.17.3`". In all four, `uv lock` printed "Updated ruff v0.17.3 -> v0.17.2" and the lock
  differed in the four `specifier = "==0.17.3"` lines and in ruff's `[[package]]` entry (its
  version, sdist and 17 wheels) and nowhere else. `uvicorn==0.53.0` in `core/pyproject.toml`
  alone, no other pin touched: `uv sync --locked` exited 1 with "The lockfile at `uv.lock` needs
  to be updated, but `--locked` was provided." *(2026-11-15)*
- **Another uv.** `required-version = "==0.0.1"` in the root: `uv sync`, `uv lock` and `uv venv`
  each exited 2 with "Required uv version `==0.0.1` does not match the running version `0.12.23`."
  *(2026-11-15)*
- **`make venv` over the baseline's pip-made `core/.venv`**, in the worktree beside the main
  checkout, the cache `~/.cache/uv` and the worktree on one filesystem (`/dev/sda2`). It exited 0
  in 3 s: "Resolved 130 packages", the four packages built and reinstalled, 127 packages checked.
  The venv was not remade: `core/.venv/bin/pip` and `pyvenv.cfg` (`command = ... python3 -m venv
  ...`, no `uv =` line) stayed, `python -m pip --version` still answered pip 25.1.1, and
  `fylgja_core` was imported from `core/src`. A second run, nothing to do, took 0 s
  ("Checked 127 packages"). Neither run printed a warning. In a scratch copy with no venv on
  `/tmp`, a tmpfs, a different filesystem from the cache, `make venv` took 6 s, printed "Failed to
  hardlink files; falling back to full copy", installed 127 packages, made no `bin/pip`, and wrote
  `uv = 0.12.23` into `pyvenv.cfg`. *(2026-11-15)*
- **`astral-sh/setup-uv`, read and not run.** Read on 2026-11-15 from GitHub by anonymous
  requests. Its tags carry a floating major tag up to `v7` and, from `v8.0.0`, a tag for each
  release alone (`git/ref/tags/v10` answered 404). Release `v10.3.3`, published
  2026-10-28T14:35:19Z (18 days before 2026-11-14), is the commit
  `68559e99cc807c1eb7e9238fd43a15bba460eec2`. Its `action.yml` has the input `version` ("The
  version of uv to install, e.g., `0.5.0`, `latest`, or `latest-known`. Defaults to the version in
  pyproject.toml or `latest`"), as `v7`'s did, and runs on `node24`. Against `v7`'s: `enable-cache`
  (`"auto"`) and `activate-environment` (`"false"`) have the same defaults; `save-cache` went from
  `"true"` to `"auto"` and `prune-cache` from `"true"` to `"false"`; `python-arch`, `no-project`,
  `download-from-astral-mirror` (default `"true"`), `quiet` and the output `python-runtime-id`
  are new. Not run in this task; plan 5's run is its first with this step.
- **`infrahubctl`'s environment by uv.** With `LOCAL` an empty scratch directory,
  `uv venv --no-project --clear --python python3 <LOCAL>/infrahub/.venv`, the `.gitignore` of `*`
  and `uv pip install -q --python <venv>/bin/python 'infrahub-sdk[ctl]==1.23.2'` ran in 4.8 s
  and exited 0; `infrahubctl version` printed "Python: 3.14.4" and "Python SDK: v1.23.2", as
  the pip-made environment did on 2026-11-09. `python -m pip` in it answered "No module named
  pip"; its `pyvenv.cfg` holds `uv = 0.12.23`. The recipe run again over that environment
  (`--clear`) made it anew and installed the same, exit 0. *(2026-11-15)*
- **A fresh clone under uv alone.** A clone of branch `phase-10/uv` at bf698a8, made from the
  local repository, with nothing but Python 3.14.4 and uv 0.12.23 (no `UV_*` variable set, no
  index in the user's `uv.toml`), ran `make venv` (2.7 s, the second run 0.2 s), `make lint`,
  `make test`, `make linkcheck`, `make wheelcheck` and `make imagecheck`; each exited 0.
  `make test` passed in every root (core 2424, infrahub 132, netbox 202, readers/infrahub 319,
  orchestrator 832, readers/netbox 340). `git status --porcelain` then printed nothing and
  `uv.lock` was byte-identical. The first `make venv` ran with uv's wheel cache warm, so a
  download from PyPI was not timed. *(2026-11-15)*
- **`python-preference`** *(2026-11-15, uv 0.12.23)*. With `python-preference = "only-system"`
  added to the root's `[tool.uv]`, `make venv` over the worktree's `core/.venv` exited 0
  ("Resolved 130 packages", "Checked 127 packages"), `uv.lock` unchanged; `uv python list
  --only-installed` showed `/usr/bin/python3.14` and `/usr/bin/python3` (cpython 3.14.4) and no
  uv-managed Python.
- **A version read from a file** *(2026-11-15, uv 0.12.23, setuptools 84.2.1)*. Read in a scratch
  copy of `phase-10-integration` at 4a8b1ba (a `git archive`), with `VERSION` at its root holding
  `1.0.0rc1`, each member's `pyproject.toml` listing `dynamic = ["version"]` in place of `version`,
  and each `setup.py` passing the file's line to `setup(version=...)`; the second `make venv`
  below again in the worktree of `phase-10/3-release`. Each reading was run once.
  - **The build takes it.** `uv build --wheel` of `core` wrote `fylgja_core-1.0.0rc1-py3-none-any.whl`;
    its `METADATA` says `Version: 1.0.0rc1`, its `WHEEL` `Generator: setuptools (84.2.1)`, the
    setuptools the build's `setuptools>=80` resolved that day.
  - **The lock records no version for a dynamic one.** `uv sync --locked` over the old lock exited 1
    ("The lockfile at `uv.lock` needs to be updated"); `uv lock` printed "Updated fylgja-core v0.0.0
    -> (dynamic)" and the same for the other three, and the lock differed in the four members'
    `version = "0.0.0"` lines, removed, and nowhere else.
  - **A workspace member's range is not recorded.** With each reader's dependency
    `fylgja-core>=1.0.0rc1,<2`, `uv lock` changed nothing: the readers' `requires-dist` holds
    `{ name = "fylgja-core", editable = "core" }` with no specifier. With `fylgja-core>=9,<10` in
    the Infrahub reader, which the core at `1.0.0rc1` does not meet, `uv lock --locked` and
    `uv lock` each exited 0 and the lock was byte-identical.
  - **A changed `VERSION` does not reach `core/.venv` by itself.** After a sync at `1.0.0rc1`,
    `VERSION` set to `1.0.0rc2` and `uv sync --locked --all-packages --all-extras` run again: exit 0,
    "Checked 127 packages", nothing built, and `importlib.metadata.version` still answered `1.0.0rc1`
    for all four. In the worktree, `make venv` the same: exit 0, "Checked 127 packages", the core
    still `1.0.0rc1`.
  - **With `tool.uv.cache-keys` naming it, it does.** Each member given `[tool.uv] cache-keys =
    [{ file = "pyproject.toml" }, { file = "setup.py" }, { file = "<up>/VERSION" }]`, `<up>` the
    relative path to the root: the next sync rebuilt the four ("Building fylgja-core ...") and,
    with `VERSION` at `1.0.0rc2`, installed all four at `1.0.0rc2`; `uv sync --locked` exited 0
    both times and the lock was unchanged.
    The tree now declares these keys in each member, with uv's default `setup.cfg` beside them.
  - **A build's copy needs the file beside it.** A copy of `core/` and `formats/` alone, built by
    `uv build --wheel`, exited 2, the backend's `get_requires_for_build_wheel` failing on
    "`<copy>/VERSION` cannot be read"; with `VERSION` copied to the copy's root, beside `formats/`,
    it built `fylgja_core-1.0.0rc1-py3-none-any.whl`.
- **A build reads the commit it is made at** *(2026-11-15, uv 0.12.23, setuptools 84.2.1)*. Each
  `setup.py`'s `BuildPy` writes `<package>/COMMIT`, from `FYLGJA_BUILD_COMMIT` where it is given and
  from `git -C <root> rev-parse HEAD` otherwise. Read in the worktree of `phase-10/3-release`
  (`5949003`, the change uncommitted), by `uv build --wheel` of `core` from a directory outside the
  tree, the variable unset and then `0000000000000000000000000000000000000007`:
  - **the build runs in place.** With the variable unset `fylgja_core/COMMIT` in the wheel read
    `5949003a641aba277c092e2a0c23549b31f52254-dirty`: `setup.py` ran in `core/`, inside the checkout,
    so git answered, and the tree was dirty. Given the variable, the file read the variable's value.
    A build of a copy outside any checkout (the wheel check's, the image's) has no git, so it says
    `unknown` unless it is given the commit: `make wheelcheck` and `make image` pass it, and a build in
    place needs none.
  - **`make wheelcheck` held it** in all four wheels (`<package>/COMMIT` the tree's commit, `-dirty`
    included) and in each installed command's `--version`: `fylgja-core` and `fylgja-core-server` with
    the extra, `fylgja-core` at the base's floors, `fylgja-infrahub`, `fylgja-netbox` and
    `fylgja-orchestrator`, each `<program> 1.0.0rc1 (commit <40 hex>-dirty)`.
- **A wheel's metadata and licence text** *(2026-11-15, uv 0.12.23, setuptools 84.2.1)*. Read by
  `uv build --wheel` of each of the four distributions from a copy of the tree holding `formats/`,
  `psp/`, `probes/`, `VERSION`, `LICENSE` and `README.md` at its root (no warning in the build's
  log), then each wheel's `METADATA` and file list:
  - **`license = "Apache-2.0"` is written as `License-Expression: Apache-2.0`** (Metadata-Version 2.4),
    with no `License` and no `License-File` field: the project holds no licence file for setuptools
    to find, so the `LICENSE` is carried as package data, `<package>/LICENSE`, by each published
    `setup.py`'s `BuildPy` (the root's bytes), since setuptools takes no `license-files` pattern
    from outside the project.
  - **`[project.urls]` becomes three `Project-URL: <label>, <url>` lines and every classifier a
    `Classifier:` line**, in the order written; a reader's `readme = "README.md"` gives
    `Description-Content-Type: text/markdown` and its own README as the body.
  - **The core's `readme`, listed in `dynamic`, takes `long_description` and
    `long_description_content_type` from `setup()`**: the wheel's `METADATA` says
    `Description-Content-Type: text/markdown`, `Dynamic: description` and
    `Dynamic: description-content-type`, and its body is the root `README.md`, read by `core/setup.py`
    as `../README.md` (a copy of the tree must hold it beside `core/`, as it does `VERSION`).
  - **The example's wheel** holds `Classifier: Private :: Do Not Upload` alone, no `Project-URL` and no
    `<package>/LICENSE`. That PyPI refuses an upload carrying it is its documented rule, not exercised.
  - `make wheelcheck` holds all of it: each published wheel's expression, three URLs, exact classifiers,
    no author and `<package>/LICENSE` equal to the root's, the core's content type and description,
    and the example's classifier.
- **Two readings of the version's task, as they were kept** *(2026-11-15, uv 0.12.23)*.
  - **`make venv` over the tree's own cache-keys**, which name `setup.cfg` beside `pyproject.toml`,
    `setup.py` and the root `VERSION`: its output was not saved. The task's report says it rebuilt
    the four members and left the lock unchanged; the saved readings above are of the scratch copy's
    keys, without `setup.cfg`. In the fix wave, with the core's keys only rewrapped, `make venv`
    exited 0 and reinstalled the four at `1.0.0rc1`, `uv.lock` unchanged.
  - **The by-name install takes a candidate without a pre-release flag.** The wheel check's line,
    saved in the run's `wheelcheck.log`: `fylgja-netbox==1.0.0rc1` "installs by name from a
    directory of the two wheels and no index, with no pre-release flag", the core's wheel at
    `1.0.0rc1` taken for the reader's `fylgja-core>=1.0.0rc1,<2`. The install names the reader's
    version exactly, and the core's range names a candidate as its floor; an install by a bare
    name, or under a range with no candidate in it, was not read.
- **A build's backend constrained** *(2026-11-15, uv 0.12.23)*. `uv build --help` lists
  `-b, --build-constraints <BUILD_CONSTRAINTS>`, "Constrain build dependencies using the given
  requirements files when building distributions" (env `UV_BUILD_CONSTRAINT`). The uv lock holds
  no build dependency: no `setuptools` entry is in `uv.lock`, nor in `core/.venv`. `make wheels`
  with `build-constraints.txt` holding `setuptools==84.2.1` wrote the three wheels, each `WHEEL`
  saying `Generator: setuptools (84.2.1)`; `uv build --wheel core` with a constraints file of
  `setuptools==79.0.1` exited 2, "Because you require setuptools>=80 and setuptools==79.0.1, we can
  conclude that your requirements are unsatisfiable", so the file is read. Each run once. Only
  `make wheels` is constrained: the wheel check's, the image's and the editable builds take what
  `setuptools>=80` resolves.
- **Not read:**
  - `uv sync` against a venv of another Python minor.
  - ~~the uv'd CI: it has not run, and plan 5's run is its first.~~ (Run on 2026-11-17, "GitHub Actions,
    `ubuntu-26.04`", below.)
  - `make venv` on a host with no uv on the PATH (the shell's `uv: not found` is what is expected,
    not read).
  - a host with a uv-managed Python installed: none is on the development host, and installing one
    is a download the root forbids; so `python-preference = "only-system"` was not read to refuse one.
  - `uv lock` and `make venv` with an index configured (`UV_INDEX*`, a `uv.toml` index): none was
    set in any reading above.
  - whether `uv venv --no-project` and `uv pip install` refuse under a `required-version`
    mismatch (`uv sync`, `uv lock` and `uv venv` were read to; the wheel check therefore compares
    the version itself).
  - a hand-installed library removed at the next `make venv`: D-108's consequence, taken from uv's
    help, not run.
  - a cold download from PyPI: every sync above ran with uv's wheel cache warm.
  - the image on linux/arm64.

## uv 0.13.13

Read on 2026-12-23 on the development host, with Python 3.14.4, beside uv 0.12.23, in a worktree of
the tree at `1.1.1` with every place that names uv moved. *(2026-12-23)*

- **What 0.13 changed, from its release notes, 0.13.0 to 0.13.13.** Where no Python is requested or
  found, it downloads 3.15 in place of 3.14: each environment the make targets, the wheel check and
  the core's image make names its Python, and the root sets `python-downloads = "never"`. Source distributions are written by
  another tar library, with other bytes possible: the project publishes wheels alone. No breaking
  change named there touches a command the tree runs.
- **The lock stands as it was.** `uv lock` under 0.13.13 resolved the workspace and left `uv.lock`
  byte-identical. A pin moved in a scratch copy (`ruff` in the four `pyproject.toml`) was refused by
  `uv sync --locked`, which now names the requirement that changed; `uv lock` then changed ruff's
  lines and no other, and the lock kept `version = 1`, `revision = 5`.
- **The environment is the same.** `make venv` with no venv and an empty cache, every package fetched
  from PyPI, installed the same distributions at the same versions as 0.12.23's venv.
- **The wheels are the same.** `make wheels` at one commit under 0.12.23, and twice under 0.13.13:
  each of the four wheels held the same files, byte for byte, all three times. The wheel files
  themselves differed in their hash each time, between two builds of 0.13.13 too.
- **The images.** `make imagecheck` passed on the core's image built with 0.13.13 in its build stage,
  and the development Nautobot's image built with it and held Golden Config 3.1.0.
- **`infrahubctl`'s environment** by `uv venv` and `uv pip install` of `infrahub-sdk[ctl]==1.24.0`:
  `infrahubctl version` answered Python 3.14.4 and SDK 1.24.0.
- **Not read:** CI's `setup-uv` step with this version, before its first run.

## Docker Compose v5.6.0

Read by the controller on 2026-11-10 with `docker compose config` over a scratch env file
holding `A=first`, `A=last`, `B= # note` and `C=val # note`, and a service whose environment
interpolates `${A:-unset}`, `${B:-unset}` and `${C:-unset}`; no container started.
*(2026-11-10)*

- **The last of two lines of one name is taken.** `A=first`, then `A=last`, rendered `A: last`.
- **`NAME= # note` is the text `# note`.** `B` rendered `B: '# note'`, not empty and not
  `unset`.
- **A `#` after a value and a space ends the value.** `C=val # note` rendered `C: val`.

Read on 2026-11-12 with `docker compose config` over Infrahub 1.11.11's published file and a
second file, in a scratch project directory; no container started. *(2026-11-12)*

- **The published file publishes four ports with no address**, so each on every interface:
  `infrahub-server` 8000, `message-queue` 15692, and `database` 2004 and 6362. Rendered alone,
  none of the four had a `host_ip`.
- **A `ports` list in a second file is added to the first's.** With `127.0.0.1:8000:8000`
  under `infrahub-server` in the second file, the service rendered two bindings of 8000: the
  published one, with no `host_ip`, and the second, with `host_ip: 127.0.0.1`.
- **`!override` on the list replaces it.** With `ports: !override` and the same entry, the
  service rendered the one binding, `host_ip: 127.0.0.1`; and so for the other two services.
  `ports: !reset []` rendered the service with no `ports` at all.
- **The tree's override renders all four on loopback.** The published file with
  `infrahub/dev/compose.override.yml` rendered `host_ip: 127.0.0.1` on each of the four and
  no other published port. Rendered only: ~~no Infrahub was started under it, and the host's
  listeners were not read~~ (read on 2026-11-17 under "Infrahub 1.11.11", "From new volumes, in a
  fresh clone at the candidates": the running instance listened on `127.0.0.1` alone for the
  four).

**Docker Compose v5.8.1** renders each of these the same: the env file's four lines, and Infrahub
1.12.5's published file, which publishes the same four ports with no address, alone, with a list
added, with `!reset []` and with the tree's override, which leaves all four on `127.0.0.1` and no
other port. `docker compose config` alone; no container started. *(2026-12-23)*

---

## PyPI and TestPyPI

- ~~**The three names are held by no project, on either index.**~~ (On TestPyPI they are held since 2026-11-17, by
  the candidates' uploads below; on PyPI by none still.) For each of `fylgja-core`,
  `fylgja-infrahub` and `fylgja-netbox`, `GET /pypi/<name>/json` and `GET /simple/<name>/`
  answered 404 on `pypi.org` and on `test.pypi.org`, asked with no account, on the
  maintainer's word. That a name is free reserves nothing, and ~~whether either index would
  take it when a publisher is registered~~ (TestPyPI took all three on 2026-11-17, below; PyPI's
  not read before the release), its rule against names like another's among the
  reasons it may not, was not read. *(2026-11-13)*

Read on 2026-11-15, as documented and not exercised, by anonymous requests and no account: PyPI's
trusted-publisher pages ("Adding a Trusted Publisher to an Existing PyPI Project", "Creating a PyPI
Project with a Trusted Publisher", "Publishing with a Trusted Publisher", "Security model and
considerations", "Troubleshooting"), read as their source in `pypi/warehouse`'s
`docs/user/trusted-publishers/` on its `main`; and `pypa/gh-action-pypi-publish`'s `README.md` and
`action.yml` at the commit of `v1.14.3` (below). Nothing was registered, uploaded or run.
*(2026-11-15)*

- **A GitHub publisher's fields.** The repository's owner, the repository's name and the file
  name of the workflow allowed to upload are required; a GitHub environment's name is optional
  and "strongly recommended", for its "manual approval on each run". A **pending** publisher, made
  from the account's "Publishing" page since the project does not exist, takes the same fields
  and the PyPI project's name; it creates the project on its first use and becomes an ordinary
  publisher. It reserves no name until used, and is invalidated if another user registers the
  name first. TestPyPI is named as an index the action publishes to by trusted publishing once a
  publisher is configured there (`repository-url: https://test.pypi.org/legacy/`, an OIDC
  audience `testpypi` where PyPI's is `pypi`); TestPyPI's own form was not read apart.
- **What it asks of the workflow.** `id-token: write` on the uploading job, "mandatory for
  Trusted Publishing", at the job level "strongly recommended" over the workflow's; no username,
  password or token. A reusable workflow cannot be the trusted workflow, so the job that uploads
  is in the workflow the publisher names. The triggers `pull_request_target` and `issue_comment`
  are refused. A token whose environment, owner, repository or workflow file differs from the
  publisher's is refused (`invalid-publisher`); an upload whose metadata names another project
  than a pending publisher's is refused with "Non-user identities cannot create new projects".
- **Attestations** are made and uploaded by default when the action publishes by trusted
  publishing (`attestations: true`), signed by Sigstore with the same OIDC identity; the pages
  ask nothing more of the workflow for them.
- **The action at `v1.14.3`** is a composite action over a Docker image, usable "only from
  within GNU/Linux based jobs". Its inputs: `repository-url` (PyPI's `upload.pypi.org/legacy/` over
  HTTPS, the default its older alias gives), `packages-dir` (`dist`), `verify-metadata` (`true`, a
  `twine check` before upload), `skip-existing` (`false`), `attestations` (`true`), `user`,
  `password`, `verbose` and `print-hash`. Its README advises the build in a separate job with
  restricted privileges and `id-token: write` on the publishing job alone; it builds nothing.
- **A pending publisher is unique without its project.** Read in `pypi/warehouse`'s source at
  `main` `748d628` (`warehouse/oidc/models/github.py`, `warehouse/oidc/views.py`,
  `warehouse/accounts/views.py`), by the plan's whole-branch review on 2026-11-15 and again from
  its saved copies the same day; not exercised. `PendingGitHubPublisher`'s one unique constraint,
  `_pending_github_oidc_publisher_uc`, is on `repository_name`, `repository_owner`,
  `workflow_filename` and `environment`, not the project's name; the account's form refuses a
  second with the same four ("This trusted publisher has already been registered"), and a
  comment beside it says the constraint fires "when another pending publisher already targets
  the same external identity under a different project name". A token's first upload finds one
  pending publisher by its claims, creates that publisher's project and reifies it. So three new
  projects from one workflow need three environments, one a project's, on each index.
  *(2026-11-15)*
- **The action uploads a directory, never one named file.** Read in `twine-upload.sh` and
  `action.yml` at the commit of `v1.14.3`, anonymously, 2026-11-15: no input names a file;
  `packages-dir` (default `dist`) is checked by `twine check <dir>/*` and uploaded by
  `twine upload <dir>/*`, so a job uploads one wheel by downloading it alone into that
  directory. `actions/download-artifact`'s `README.md` at `v8.0.2`: `pattern` matches artifacts'
  names ("Ignored if name is specified"), and `merge-multiple: true` extracts every matched
  artifact into `path` itself. *(2026-11-15)*

- **1.0.0rc1 and 1.0.0rc2 on TestPyPI, by the publish workflow.** Each tag's run built the three wheels and, on the
  maintainer's approval of each upload job, uploaded them; the `pypi` jobs and the release were skipped. TestPyPI's
  JSON API lists one wheel for each name and version, its `sha256` equal to the run's artifact's. `pypi.org` answered
  404 for the three names after each. *(2026-11-17)*
- **The simple index lagged the JSON API.** A minute or so after rc2's uploads, `GET /pypi/fylgja-netbox/1.0.0rc2/json`
  listed the wheel while `pip` read only `1.0.0rc1` in `/simple/fylgja-netbox/` and refused the pin; a minute later
  the simple index listed it. *(2026-11-17)*
- **Installed into an empty environment.** `python3.14 -m venv`, then `pip install 'fylgja-core[server]==<v>'
  fylgja-infrahub==<v> fylgja-netbox==<v>` with TestPyPI's simple index as `--index-url` and PyPI's as
  `--extra-index-url`: the three wheels came from `test-files.pythonhosted.org` and the 33
  dependencies from `files.pythonhosted.org`, none from TestPyPI. Each of the four commands' `--version` printed
  `<v> (commit <the tag's commit>)`; `fylgja-core-server` with no `FYLGJA_PACKAGES` answered `/v1/version` 200 with
  that build, filed `three-node.json` (`98f106a1…`) and built its bundle (`6a6f441c…`), and SIGTERM ended it 143.
  The same for both candidates. *(2026-11-17)*
- ~~**`fylgja-nautobot` is held by no project on either index.**~~ (On TestPyPI it is held
  since 2026-11-21, by the candidate's upload, "fylgja-core, phase 12: the candidate
  `1.1.0rc1`"; PyPI was not read again.) `GET /simple/fylgja-nautobot/` answered 404 on
  `pypi.org` and on `test.pypi.org` at phase 11's closing gates
  (`local/phase-11/acceptance/gates/wheels-check.txt`). Nothing was uploaded or registered. *(2026-11-20)*

---

## GitHub Actions, `ubuntu-26.04`

- **The hosted runner for a public repository** has 4 vCPUs, 15,983 MiB and 3 GiB of
  swap, Ubuntu 26.04.1 and kernel `7.0.0-1012-azure` (image `20260927.149.1`). Its log
  shows no peak memory. *(2026-10-07)*
- On the Free plan, rulesets and branch protection need the repository public: on a
  private one the API answers `Upgrade to GitHub Pro or make this repository public`. No
  setting disables pull requests; interaction limits last at most six months and cover
  issues too. *(2026-10-07)*

Read on 2026-11-15, as documented and not exercised, by anonymous requests: GitHub's pages
"Managing environments for deployment", "Deployments and environments", "Workflow syntax for
GitHub Actions" and "Using GitHub CLI in workflows" on docs.github.com; each action's `action.yml`
and `README.md` at the commit named below; its releases from the API's `releases` list, and the
commit each tag names by `git ls-remote`; and `gh release create --help` of the development host's
gh 2.46.0, the runner's gh not read. No environment, setting or run was made. *(2026-11-15)*

- **Environments and the plan.** On GitHub Free an environment can be configured for a public
  repository alone; Pro and Team configure them for private ones. On Free, Pro and Team, required
  reviewers and wait timers are for public repositories alone; deployment branches and tags are
  for every public repository, and for private ones on Pro or Team. Up to six people or teams may
  be required reviewers, and one approval lets the job proceed. "Prevent self-review" stops the
  user who started a run approving it; ~~off, the pages do not say outright that that user may~~
  (off, that user did, on 2026-11-17: `v1.0.0rc2`'s run, below).
  Deployment rules are name patterns for branches or for tags, matched against the run's
  `GITHUB_REF`, `*` not matching `/`. Every protection rule passes before a job naming the
  environment is sent to a runner. Running a workflow that names an environment that does not
  exist makes one by that name, with no protection rule and no secret. Secrets are optional.
- **Workflow syntax.** Where `permissions` names any scope, every scope it does not name is
  `none`; `id-token` takes `write` or `none` and lets an action fetch an OIDC token; `contents:
  write` lets one make a release. A `push` filter that names tags alone runs on no branch's push.
  A job's `outputs` map its steps' outputs for jobs that `needs` it. The GitHub CLI is
  preinstalled on GitHub-hosted runners and reads its token from `GH_TOKEN` (the page's example
  gives it `secrets.GITHUB_TOKEN`); `gh release create --verify-tag` aborts where the tag is not
  already in the remote repository, `--notes-file` reads the notes from a file.
- **Artifacts.** `actions/upload-artifact` at `v7.0.2` (`node24`) takes `name` (`artifact`),
  `path` (required) and `if-no-files-found` (`warn`), among others; past a path's first wildcard
  the hierarchy is kept, so `dist/*.whl` holds the wheels at the artifact's root.
  `actions/download-artifact` at `v8.0.2` (`node24`), given `name`, extracts that artifact into
  `path` with no subdirectory.
- **The commits the publish workflow pins**, each its release's tag at least two weeks before
  2026-11-14, the date the plan's two weeks are counted from; the lightweight tags name the
  commit, and `v1.14.3`, annotated, names `aef6c9b6…` and the commit by `^{}`:

  | Action | Release | Published | Commit |
  | --- | --- | --- | --- |
  | `actions/checkout` | `v5.1.0` | 2026-07-20 | `fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09` |
  | `actions/setup-python` | `v6.3.0` | 2026-06-24 | `ece7cb06caefa5fff74198d8649806c4678c61a1` |
  | `astral-sh/setup-uv` | `v10.3.3` | 2026-10-28 | `68559e99cc807c1eb7e9238fd43a15bba460eec2` |
  | `actions/upload-artifact` | `v7.0.2` | 2026-10-07 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` |
  | `actions/download-artifact` | `v8.0.2` | 2026-10-07 | `9000827ccba6bdab643e8b6fd33ac0654aef8333` |
  | `pypa/gh-action-pypi-publish` | `v1.14.3` | 2026-10-20 | `7245906fb61fa33a13554f9d5fb856fe61758086` |

  `checkout` and `setup-python` are the latest releases of the majors `ci.yml` names (`v5`, `v6`);
  later majors were released (`checkout` `v7.0.1` and `setup-python` `v7.1.0`, both more than two
  weeks old) and not read.

Read on 2026-11-16 and 2026-11-17 in the runs of this repository's two workflows, as the release
candidate's plan recorded them from GitHub. *(2026-11-17)*

- **`ci.yml` under uv** ran on the draft pull request of `phase-10-integration` into `main`, at
  `dd4cb3b` and again at `0410959`: `lint-and-test` and `image` each succeeded. *(2026-11-17)*
- **`publish.yml` for `v1.0.0rc1`** started on the tag's push on 2026-11-16, before the
  environments existed, and was cancelled during `build`: every job cancelled, nothing uploaded,
  no environment made, no GitHub release. Re-run on 2026-11-17 at the same commit, once the six
  environments and the tag ruleset stood, `build` succeeded and each `testpypi-*` job waited for
  approval; the maintainer approved the three, each uploaded its one wheel, and the `pypi-*` jobs
  and `release` were skipped. *(2026-11-17)*
- **`publish.yml` for `v1.0.0rc2`** ran the same way at `0410959`. The maintainer, who pushed the
  tag, approved the three upload jobs, each environment's "Prevent self-review" off. *(2026-11-17)*

---

## Ubuntu hosts

Verified on Ubuntu 26.04.1 LTS, kernel 7.0, Docker 29.8.1 (Compose 5.6.0, cgroup v2).
Facts dated up to 2026-10-08 were first verified on Ubuntu 24.04.1, kernel 6.8, Docker 27.5.1,
and each says whether it was re-verified on 26.04.

- **The development host** has 10 CPUs and 31 GiB (`MemTotal` 31811440 kB), of which the
  kernel reports 25.3 GiB `MemAvailable` idle, with no container running. *(2026-11-08)*
  Three three-node SR Linux labs deployed one after the other through the driver took its
  1-minute load average to 11.47 and held its host-wide established TCP connections between
  25 and 36, with no push or readiness run: unrelated host traffic, no reading of the node
  HTTP client. *(0.81.0, 2026-11-08)*
- **SR Linux's `rsyslogd` needs an AppArmor widening on Ubuntu hosts.** *(2026-09-30; 26.04,
  2026-10-08)*
  - Ubuntu's `/etc/apparmor.d/usr.sbin.rsyslogd` attaches to the `rsyslogd` inside every
    privileged SR Linux container. Unwidened, it fails `log_mgr`, and every
    `nokia_srlinux` deploy fails at containerlab's post-deploy commit (`Applications have
    failed: log_mgr`).
  - Add `/opt/srlinux/** mr,` and `/run/srlinux/** rw,` to
    `/etc/apparmor.d/local/usr.sbin.rsyslogd` and reload it with `apparmor_parser -r`.
  - On 26.04 the profile ships and still attaches: inside a running twin SR Linux's
    `rsyslogd` runs `(enforce)`, as the host's own does. With those two lines and
    `/run/syslogd.pid* rw,`, every SR Linux deploy passed. Whether the two alone suffice
    there was not tried.
- With those lines the profile still denies SR Linux's `rsyslogd` the `net_admin`
  capability (`capable`: 10 denials over a full live run), denies no file, and every
  deploy passes. *(26.04, 2026-10-08)*
- **Ubuntu 26.04's `sudo` is sudo-rs, which ignores `-E`.** `sudo -n -E true` under sudo-rs
  0.2.13 printed `sudo: preserving the entire environment is not supported, '-E' is ignored`
  and went on. So `make demo-dependencies` hands containerlab's setup script its variables
  through `env` on sudo's command line. *(26.04, sudo-rs 0.2.13, 2026-11-18)*
- **Where AppArmor's kernel interface is missing, `apparmor_parser -r` fails.** On a clean
  26.04 install of the maintainer's that lacked `/sys/kernel/security/apparmor`, `make
  demo-dependencies` added the two lines and the reload failed with `Cache read/write
  disabled: interface file missing. (Kernel needs AppArmor 2.4 compatibility patch.)` and
  `unable to find a suitable fs in /proc/mounts`. The script now adds the lines and asks for no
  reload where that directory is absent. Whether SR Linux's `rsyslogd` is confined on such a
  host was not read. *(26.04, 2026-11-18)*
- A guest that does not nest has no `/dev/kvm`, which only a `vrnetlab_vm` platform
  package would need. *(2026-09-30; 26.04, 2026-10-08)*
- **A Compose project's default network can take the local driver's whole pool.** On the
  development host Docker 29.8.1 gave each Compose project's default network the next /16
  after its bridge's, and the third made, the development NetBox's, 172.20.0.0/16. That
  is the local driver's default pool of lab subnets, and while a network holds
  it, a stopped project's kept one too, a create is refused before anything is deployed:
  `admission.capacity`, "The pool 172.20.0.0/16 has no /24 that neither a Docker network nor
  another twin holds." The server then had no setting for the pool. *(26.04, 2026-11-12)* The
  development NetBox's network was pinned off the pool the day after ("NetBox 4.7.5 with
  netbox-branching 1.2.3", "The project's network and the local driver's lab pool").
  Since 2026-11-13 the pool is the server's setting `FYLGJA_LAB_POOL`, and the refusal says what
  holds it ([D-103](decisions.md#d-103)). In the live tier, a driver made on a pool of one /24,
  192.0.2.0/24, with a Docker network `fylgja-live-pool` made over that subnet, refused a
  three-node twin at `admit`, nothing deployed: `admission.capacity`, "The pool 192.0.2.0/24
  has no /24 that neither a Docker network nor another twin holds. Docker networks holding
  part of it: fylgja-live-pool (192.0.2.0/24). Set FYLGJA_LAB_POOL to an IPv4 network with a
  free /24, and start the core again." The network, removed by the test, was gone after it.
  *(Docker 29.8.1, 2026-11-13: one run of `core/tests/live/test_containerlab_driver_live.py`
  alone, 9 passed in 260.71 s, ending 20:56 UTC; containerlab 0.81.0 and Ubuntu 26.04.1 were read
  on the host after the run, at 21:15 UTC, by `containerlab version` and `/etc/os-release`)*
- **Booting a twin beside another heavy workload starves a host with little memory to
  spare**: deploys are cut short, and the other workload's requests time out. Read
  `free -m` before booting a twin. *(2026-09-15)*
- **A group added to the user reaches no process that began before it.** A shell or the
  user's `systemd --user` started before the group was added lacks `docker` and
  `clab_admins` while `getent` lists the user in both, until the next login. Under `sg`,
  nesting `sg docker` and `sg clab_admins` keeps only the inner group. *(26.04, 2026-10-08)*
- Ubuntu 26.04's `python3` is 3.14.4, which meets the core's `requires-python >=3.14`.
  *(26.04, 2026-10-07)*

Read on 2026-11-14 on the development host, for phase 10's plan 2: Ubuntu 26.04.1, kernel 7.0.0-38, Docker 29.8.1,
Docker Compose 5.6.0 and containerlab 0.81.0, as the user the core runs as, a member of `docker` and `clab_admins`,
every command run as that user, by a script of the reading's own over Python's standard library, run once with no
container running, both sources' Compose projects stopped and their volumes kept. Its output was saved. *(2026-11-14)*

- **What a user reads of the AppArmor widening: the file, and not the loaded profile.**
  `/etc/apparmor.d/usr.sbin.rsyslogd` and `/etc/apparmor.d/local/usr.sbin.rsyslogd` were each mode `0644`, owner and
  group `root`, in directories of mode `0755`, and the user read both. The local file, 62 bytes, held three lines,
  `/opt/srlinux/** mr,`, `/run/srlinux/** rw,` and `/run/syslogd.pid* rw,`. Whether the loaded profile holds them the
  user could not read: `/sys/kernel/security/apparmor/profiles`, mode `0444` and `root`'s, refused its `open`,
  `PermissionError`; `aa-status` printed `apparmor module is loaded.` and exited 4 with `You do not have enough
  privilege to read the profile set.`, and `aa-status --json` exited 4 the same way with no output. What the user did
  read: `aa-enabled` printed `Yes`, exit 0; `/sys/kernel/security/apparmor/policy/profiles` listed 170 entries, one of
  them `rsyslogd.178`, whose name the script listed and none of whose files it opened; and `/proc/<pid>/attr/current`
  of the host's own `rsyslogd` read `rsyslogd (enforce)`. *(26.04, AppArmor parser 5.0.2, 2026-11-14)*
- **The groups a process holds, read without a child.** `os.getgroups()` held the gid `getent group docker
  clab_admins` gave for each of the two, and each of the two lines listed the user. *(26.04, 2026-11-14)*
- **Memory with both sources stopped.** `MemAvailable` read 25975804 kB of `MemTotal` 31811440 kB with no container
  running, and 26294320 kB at 04:11:54Z, an hour and a half on, both sources stopped again and the reading's clean-up
  done. *(26.04, 2026-11-14)*
- **The host's listeners and Docker networks.** `ss -Hltn` listed 20 listeners, none on port 4200, 8000, 8800 or 7651,
  and one on `127.0.0.1:7650`, the core's default listen address, whose holder `ss -Hltn` does not name: by the
  controller's reading that day, `ss -Hltnp`, a process named `fylgja`, run from another checkout *(the controller,
  2026-11-14)*. The reading's core was started on port 7651, as `local/.env` names it. `docker network ls` listed six
  networks: `bridge`, `host`, `none` and the default network of each of three Compose projects, every one of them
  stopped, the two development sources' among them. One `docker network inspect` of the six ids with the format
  `{{json .Name}} {{json .IPAM.Config}}` printed a line a network: `host` and `none` with `null`, the development
  NetBox's with 198.51.100.0/24, and the other three each with one /16, none of them inside or over 172.20.0.0/16.
  `docker compose ls -a` listed the two sources' projects stopped as `fylgja-core-netbox` `exited(5)` and
  `fylgja-core-infrahub` `exited(8)`. *(Docker 29.8.1, Docker Compose 5.6.0, 2026-11-14)*
- **Not read:** the files under `/sys/kernel/security/apparmor/policy/profiles/rsyslogd.178/`, and whether this
  user may read any of them; the AppArmor files on a host where the widening was never made, or where the local
  file is not the user's to read; whether the two lines alone suffice on 26.04, as above; a user outside either group.
