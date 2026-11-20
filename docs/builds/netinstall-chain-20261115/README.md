## 2026-11-15 — Netinstall-first chained queue and whole-list review

User reiterated three gates: netinstall, X11, minimal workstation; requested
chained work and deeper dependency-first/unpack inspection rather than isolated
consumer retries. Current005 was active (subunit and check now built), not idle.
Remote snapshot submissions/netinstall-chain-20261115-006/project retains SPE6,
root009 and source fixes. Existing netinstall-base plan supplies51 sources;
no new final image package list is invented. Removed stale forced libc rebuild;
normal qualified receipt matching still checks source/profile/compiler/patch.

`tabor-port-chain` waits for005, runs the51-source netinstall plan, then the
existing reviewed prerequisite plan, then rechecks netinstall only if accepted
build receipts were added. Uses existing run-port-build/Debian dose/sbuild,
unchanged-failure holds,4 workers max at4CPU/6GiB; controller1CPU/1GiB. This is a
finite queue, not an indefinitely self-repairing service. Infrastructure errors
stop the chain with retained status. Package-stage completion is not image acceptance.

Independent review units (each1CPU/3GiB):
- tabor-netinstall-review: whole-source coinstallability for all51 base sources.
- tabor-netinstall-relations: after audit completes, check every declared
  Build-Depends/Build-Depends-Arch relation with original profile/conflict rules;
  expose multiple missing relations, not only the first. Whole-set solver
  remains authoritative for dispatch; individual probes cannot authorize builds.
- tabor-netinstall-source-review: hash-check cached original Debian packaging,
  retain control/rules without executing them and index cross/bootstrap lines;
  report absent/native archives separately. Applied patch checks remain separate.

Evidence: work/netinstall-chain-controller-20261115-006,
work/netinstall-whole-audit-20261115-006,
work/netinstall-relations-20261115-006,
work/netinstall-source-review-20261115-006 on R730.
Next: inspect full blocked relation report, map required producers, review supported
bootstrap/native-helper semantics, intake missing producers from frozen metadata,
and prepare source fixes before another consumer attempt. Desktop blockers count
against base only where real Debian dependencies show the relation. X11 and
minimal-workstation acceptance remain separate and are not claimed by this queue.

Review completed: all51 packaging sources inspected (44 Debian packaging archives,
7 native source archives). Whole-source audit found12 blocked sources; per-relation
Debian dose review checked792 relations, found36 blockers across the same12.
Retained blocking-relations JSON names every relation and Debian explanation.
Systemd needs PolicyKit/TPM2/QRencode; storage cluster chain needs kronosnet/libqb/
SNMP/Corosync/Pacemaker dependencies; BlueZ needs EBook and libical; Python full
needs Bluetooth. Original libc audit includes compiler-helper dependencies; actual
patched-source preparation must be used before treating these as build defects.
These are source build requirements, not proof all optional outputs belong in the
final netinstall image. Do not conflate full-source closure with install acceptance.
