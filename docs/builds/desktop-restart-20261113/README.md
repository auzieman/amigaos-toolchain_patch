# Desktop failure restart — 2026-11-13

The broad batch stopped before OpenSSL sbuild because its immutable quilt-series hash was stale. Twelve maintained plans were refreshed to the reviewed current series bytes. `patch_series_preflight.py` validates the series and all nested patch hashes before submission or pipeline dispatch. It never regenerates or accepts hashes automatically. A regression changes the patch and then the series and confirms both are rejected.

The earlier queued retry refused the infrastructure-failed predecessor. Preserve that result; a new standalone two-source retry now runs against the qualified GCC14 SPE4 root. Its installed64-case permutation test passed. The earlier complete db5.3/systemd failures used older compiler inputs; no new consumer source patch is justified before the full retries.

Run `port-gcc14-failure-retry-20261113-002` starts with normal Debian dependency auditing, then bounded sbuild workers. Do not mark these builds passed on submission. Broader compilation remains held until the consumer gate passes. Python/GIR/ALSA producer closure follows from the retained broad fallout; no missing feature is disabled.


## Dependency producer follow-up

The complete Berkeley DB build passed in the SPE4 root (receipt SHA256 `880e0deab2ab4d48eca4ccda48e67725d6e2e758c573e7ea96f781b400b424bb`). Its packages have not been installed or runtime-tested on the target. Systemd currently waits for libcryptsetup-dev. Frozen source pins and copyright notices were checked for libedit(BSD-3-clause), cryptsetup(mixed GPL/LGPL and other preserved component notices), libssh(LGPL/OpenSSL exception and other preserved component notices), lvm2(GPL/LGPL/BSD), and libaio(LGPL-2.1+). They are intake-qualified sources, not accepted target packages.

Queue003 has started its util-linux/systemd bootstrap builds and uses Debian's source-supported util-linux/systemd bootstrap profiles and normal dose/sbuild readiness to build the selected producer chain. No features are disabled in the full builds. New source pins are in profiles/desktop-blocker-sources-20261113.lock.json. The workstation plan includes these producers; gobject-introspection is no longer accidentally globally excluded. Its target role was established in the prior GIR failure review.

Also fixed a misleading controller check: require_patched_sources applies only to the sources selected by a plan. A qualification-only database retry must not report an unrelated unselected glibc source as failed. Genuine glibc builds still require the reviewed patched spec.

Full consumer acceptance and broad queue restart remain pending. Do not mark all failures repaired because the jobs were submitted.


## Explicit base-image seeds

The Forge base-image profile selects ifupdown, iproute2, dhcpcd-base, less and
nano. Those five source producers were missing from the broad build selection.
The authenticated frozen binary index identifies dhcpcd as dhcpcd-base's producer.
`profiles/base-image-seeds-20261113.lock.json` now pins all five; verified source
archives are retained in the server cache, and the normal builder/broad plan
selects them. No target compilation has started for these seeds while the full
systemd compiler-consumer gate remains pending.

Intake evidence: `work/base-image-seed-intake-20261113-001/{metadata,archives}`.
Original copyright notices remain intact: dhcpcd BSD/ISC/Expat with GPL packaging;
ifupdown GPL; iproute2 GPL; less GPL-or-Less with component exceptions; nano GPL
with its documented dual-licensed documentation. No source modification or
relicensing is introduced. Debian control exposes additional iproute2 library
requirements (including libbpf/libatm) and dhcpcd's systemd-timesyncd requirement;
normal dependency auditing must establish their availability before submission.


## Factory throughput follow-up

The canonical AUZiX factory was reviewed read-only at
`AuziX/auzix_rethink`: its `factory-runner.py` delegates to
`build-repository.py`; `auzix/native_build.py` implements receipt/input-based
artifact reuse, while `package_graph.py` owns AUZiX-specific package contracts.
Retain that manifest -> source -> build -> inspected artifact -> repository ->
installed validation flow. Tabor keeps Debian dose/sbuild/apt/dpkg for readiness,
packaging and installation; AUZiX layout, APK rewriting and its private lab
configuration are not imported. The AUZiX README itself retains standalone and
integration limitations, so this review is not proof of a finished reusable engine.

Observed throughput issue: the Tabor dispatcher waited for every job in a
four-job wave before refilling idle slots. The replacement accepts only the
existing Debian-ready set and refills freed slots up to four workers, each still
bounded to four CPUs/6GiB. Tests cover refill while another job is blocked,
continued independent work after a package failure, and halting new dispatches
after a shared setup failure. Future audits still use Debian's solver after the
ready set finishes. Running immutable submissions are not modified.

Fresh producer003 audit identifies libssh's native/SPE libcom-err2 conflict:
`1.47.2-3+b12` versus `1.47.2-3`. The reviewed correction is a genuine e2fsprogs
binary rebuild +b12 against the same frozen source, using the existing registry
mechanism. It supplies real artifacts; no metadata version fabrication or
forced coinstallation. Follow-up004 will reuse successful exact-input outputs
and continue the minimum systemd qualification producer chain. Acceptance:
normal dose coinstallation, sbuild success and inspected package receipts.
Rollback: preserve current immutable producer003 and omit the new follow-up;
no source, cache or accepted package is removed.
