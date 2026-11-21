#!/usr/bin/env python3
"""Run reviewed source preparation, Debian audits, builds and fallout reporting.

Debian dose/sbuild/apt own dependency semantics. This script owns stage order,
resource bounds, accepted-build reuse and retained evidence only.
"""
import argparse
import hashlib
import json
import subprocess
import time
from debian.deb822 import Dsc, Packages
from cross_build_roles import indep_cross_installable, reduce_dependencies
from pathlib import Path
from patch_series_preflight import validate_patch_series
from compiler_input_preflight import validate_compiler_inputs
from build_failure_evidence import archive_failures, disk_full
from compiler_provenance import matches_qualified_compiler
from distribution_artifacts import check_receipt
from build_workspace import started
from shared_sdk_mount import ensure_read_only, require_read_only

p = argparse.ArgumentParser(description=__doc__)
for name in ['project', 'base', 'plan', 'output', 'native-audit']:
    p.add_argument('--' + name, type=Path, required=True)
p.add_argument('--after-receipt',type=Path,help='Wait for a previous scripted round, without overlapping package workers')
a = p.parse_args()
assert a.output.resolve().is_relative_to((a.base / 'work').resolve())
a.output.mkdir(exist_ok=False)
plan = json.loads(a.plan.read_text())
validate_patch_series(a.project, plan)
registry = json.loads((a.project / plan['registry']).read_text())['packages']
scope = json.loads((a.project / 'profiles/port-build-scope.json').read_text())
profile = json.loads((a.project / 'profiles/images/debian-package-builder.json').read_text())
for name, settings in profile.get('package_inputs', {}).items():
    if settings.get('binary_nmu'):
        assert registry.get(name, {}).get('binary_nmu') == settings['binary_nmu'], 'Unreconciled binary revision request in image profile versus standard registry: ' + name
defaults = json.loads((a.project / plan['defaults']).read_text())
validate_compiler_inputs(a.project, defaults, json.loads((a.project / 'profiles/compiler-policy.json').read_text()))

from prepared_source_reuse import verify_prepared

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

r = {'status': 'running', 'plan_sha256': sha(a.plan), 'stages': [],
     'source_preparation': {}, 'reused': [], 'fallout': [],
     'target_execution': False, 'target_image_accepted': False}
prefix = a.output.name

def save():
    (a.output / 'receipt.json').write_text(json.dumps(r, indent=2) + '\n')
    (a.output / 'fallout.json').write_text(json.dumps(r['fallout'], indent=2) + '\n')

def job(args, name, memory='3G'):
    with (a.output / (name + '.log')).open('w') as log:
        return subprocess.run(['systemd-run', '--quiet', '--wait', '--pipe', '--collect',
            '--unit=' + prefix + '-' + name, '--property=CPUQuota=100%',
            '--property=MemoryMax=' + memory, '--property=TasksMax=256',
            *map(str, args)], stdout=log, stderr=subprocess.STDOUT).returncode

native_receipt=json.loads((a.native_audit/'receipt.json').read_text())
assert sha(a.native_audit/'NativePackages')==native_receipt['native_packages_sha256']
# Binary revisions are explicit reviewed sbuild requests, never inferred policy.

receipt_index = None

def already_built(name, bootstrap, indep=False):
    global receipt_index
    if receipt_index is None:
        receipt_index = {}
        for path in sorted(a.base.glob("work/*/receipt.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                record = json.loads(path.read_text())
            except (OSError, ValueError):
                continue
            if record.get("status") == "debian-packages-built-not-target-installed":
                receipt_index.setdefault(record.get("package"), []).append((path, record))
    options = registry.get(name, {})
    if not bootstrap and name in plan.get('force_full_rebuild', []):
        return False
    settings = {**profile, **profile.get('package_inputs', {}).get(name, {})}
    component = json.loads((a.project / settings['source_lock']).read_text())['components'][name]
    profiles = 'nocheck' if indep else options.get('build_profiles', 'cross,nocheck')
    if bootstrap:
        profiles = options.get('bootstrap_profiles', profiles)
    patch = quilt = None
    version = component['version']
    if options.get('spec'):
        spec = json.loads((a.project / options['spec']).read_text())
        patch = spec.get('source_patch')
        quilt = spec.get('quilt_patch_series')
        if patch:
            version = patch['version']
    for path, record in receipt_index.get(name, []):
        if record.get('status') != 'debian-packages-built-not-target-installed' or record.get('package') != name:
            continue
        policy = json.loads((a.project / 'profiles/compiler-policy.json').read_text())
        if not indep and not matches_qualified_compiler(record, policy):
            continue
        # A binNMU (+bN) of the same source satisfies a plain or lower-revision request.
        if record.get('binary_nmu', 0) < options.get('binary_nmu', 0):
            continue
        if record.get('source_version') != version or record.get('host_architecture') != ('amd64' if indep else 'powerpcspe'):
            continue
        if set(record.get('build_profiles', 'cross,nocheck').split(',')) != set(profiles.split(',')):
            continue
        if patch and record.get('patched_source', {}).get('patch_sha256') != patch['sha256']:
            continue
        # Quilt series keep the Debian version, so only the recorded series tells patched from vanilla.
        if quilt and (record.get('patched_source') or {}).get('quilt_series', {}).get('sha256') != quilt['sha256']:
            continue
        inspection = path.parent / 'payload-inspection.json'
        if not inspection.exists() or record.get('payload_inspection_sha256') != sha(inspection):
            continue
        # Reuse only what the archive would admit; older build patterns are reconditioned.
        if not bootstrap:
            try:
                if indep:
                    if record.get('package_set', {}).get('complete') is not True:
                        raise ValueError('incomplete declared binary set')
                else:
                    check_receipt(record, policy)
            except ValueError as error:
                r.setdefault('reuse_rejections', []).append({'package': name, 'receipt': str(path), 'reason': str(error)})
                continue
        r['reused'].append({'package': name, 'receipt': str(path), 'bootstrap_phase': bootstrap})
        return True
    return False

try:
    if a.after_receipt:
        r['status']='waiting-for-prior-run';save()
        deadline=time.monotonic()+12*3600
        while True:
            previous=json.loads(a.after_receipt.read_text())
            if previous['status'] in ['selected-build-stages-completed','completed-with-fallout']:
                break
            assert previous['status'] in ['running','waiting-for-prior-run'], 'Prior pipeline needs infrastructure review'
            assert time.monotonic()<deadline, 'Prior pipeline wait timed out'
            time.sleep(10)
        if plan.get('require_clean_predecessor'):
            assert previous['status']=='selected-build-stages-completed' and not previous.get('fallout'), 'Foundation qualification did not pass cleanly; broad build stays held'
        r['status']='running'
    started(a.base, a.output)
    # Prepare shared infrastructure once, before any source/worker is dispatched.
    root_receipt=json.loads((a.base/defaults['native_root_receipt']).read_text())
    assert sha(a.base/defaults['native_root_receipt'])==defaults['native_root_receipt_sha256']
    shared=root_receipt.get('shared_sdk')
    if shared:
        assert sha(a.base/shared['manifest'])==shared['manifest_sha256']
        ensure_read_only(Path(shared['path']),json.loads((a.base/shared['manifest']).read_text()))
        require_read_only(Path(shared['path']))
    r['foundation_preflight']='passed';save()
    historical_failures = []
    r['prior_failure_receipts'] = []
    # Completed factory rounds have several prefixes. Restricting history to
    # port-* silently lost failures from app and desktop factory runs.
    for receipt in sorted((a.base / 'work').glob('*/receipt.json')):
        if receipt == a.output / 'receipt.json':
            continue
        try:
            record = json.loads(receipt.read_text())
        except (OSError, ValueError):
            continue
        if record.get('status') not in ['selected-build-stages-completed', 'completed-with-fallout']:
            continue
        failures = []
        for x in record.get('fallout', []):
            if not x.get('input_fingerprint') or x.get('failure_category')=='archive-acquisition':
                continue
            # Older summaries could hide apt fetch errors outside the700-line
            # tail. Preserve receipts but do not freeze a transport failure.
            if x.get('failure_stage') in ['install-deps','apt-get-update','apt-get-dist-upgrade'] and x.get('work') and archive_failures(Path(x['work'])/'sbuild.log'):
                continue
            # Disk exhaustion is the build server's failure, not the package's.
            if x.get('work') and disk_full(Path(x['work'])/'sbuild.log'):
                continue
            failures.append(x)
        if failures:
            historical_failures.extend(failures)
            r['prior_failure_receipts'].append({'receipt':str(receipt), 'sha256':sha(receipt)})
    save()
    prepared = {}
    excluded = set(scope['deferred_candidates'])
    for name in sorted(excluded & (set(plan['packages']) | set(plan.get('bootstrap_packages', [])))):
        r['fallout'].append({'package': name, 'stage': 'scope-review',
            'kind': 'scope-excluded', 'reason': scope['deferred_candidates'][name]})
    save()
    for name in plan.get('require_patched_sources', []):
        if name not in set(plan['packages']) | set(plan.get('bootstrap_packages', [])):
            continue
        if not registry.get(name, {}).get('spec'):
            excluded.add(name)
            r['fallout'].append({'package': name, 'stage': 'source-configuration',
                'kind': 'patched-source-spec-required',
                'reason': 'Preserve the accepted patched foundation; do not submit the vanilla source for a required SPE restoration.'})
    # Prepare reviewed changes before checking dependencies: the solver sees
    # the actual resulting DSC, including changed Debian Build-Depends.
    selected_sources=set(plan['packages']) | set(plan.get('bootstrap_packages', []))
    retained_preparations={}
    for prior_path in a.base.glob('work/*/receipt.json'):
        try:
            prior_record=json.loads(prior_path.read_text())
        except (ValueError,OSError):
            continue
        if prior_record.get('status')=='debian-source-prepared-not-built':
            retained_preparations.setdefault((prior_record.get('package'),prior_record.get('spec_sha256')),[]).append(prior_path)
    for name, options in registry.items():
        if name not in selected_sources or not options.get('spec') or name in excluded:
            continue
        # Source-specific recipes can be sparse overrides. Keep the same
        # foundation defaults used by normal workers during preparation.
        spec = {**defaults, **profile.get('package_inputs', {}).get(name, {}),
                **json.loads((a.project / options['spec']).read_text())}
        spec.update(prepare_only=True, extra_receipts=[], native_toolchain_inputs=[],
            native_root_receipt=defaults['native_root_receipt'],
            native_root_receipt_sha256=defaults['native_root_receipt_sha256'],
            base_lock=defaults['base_lock'])
        path = a.output / ('prepare-' + name + '.json')
        path.write_text(json.dumps(spec, indent=2) + '\n')
        spec_digest=sha(path)
        settings={**profile,**profile.get('package_inputs',{}).get(name,{})}
        component=json.loads((a.project/settings['source_lock']).read_text())['components'][name]
        reused_preparation=False
        for previous in retained_preparations.get((name,spec_digest),[]):
            entry={'receipt':str(previous.relative_to(a.base)),'receipt_sha256':sha(previous)}
            try:
                verify_prepared(a.base,entry,component,spec)
            except (ValueError, OSError, KeyError) as error:
                r.setdefault('source_reuse_rejections', []).append({'package': name, 'receipt': str(previous), 'reason': str(error)})
                save()
                continue
            prepared[name]=entry
            r['source_preparation'][name]={'work':str(previous.parent),'status':'reused-verified'}
            save();reused_preparation=True;break
        if reused_preparation:continue
        work = a.base / 'work' / (prefix + '-source-' + name)
        code = job(['python3', a.project / 'scripts/run-sbuild-package.py',
            '--project', a.project, '--base', a.base, '--spec', path, '--output', work], 'prepare-' + name)
        if code:
            excluded.add(name)
            r['fallout'].append({'package': name, 'stage': 'source-preparation', 'work': str(work)})
        else:
            receipt = work / 'receipt.json'
            assert json.loads(receipt.read_text())['status'] == 'debian-source-prepared-not-built'
            prepared[name] = {'receipt': str(receipt.relative_to(a.base)), 'receipt_sha256': sha(receipt)}
        r['source_preparation'][name]={'work': str(work), 'status': 'failed' if code else 'prepared'}
        save()
    prepared_path = a.output / 'prepared-sources.json'
    prepared_path.write_text(json.dumps(prepared, indent=2) + '\n')
    previous_audit = a.native_audit
    # Genuine binary-only rebuilds precede consumers that must coinstall with
    # native Multi-Arch:same libraries already present in the broad template.
    binary_rebuilds=[]
    for name in dict.fromkeys(plan.get('bootstrap_packages', []) + plan['packages']):
        if registry.get(name,{}).get('binary_nmu',0):
            binary_rebuilds.append(name)
    # Cross builds produce the arch-dependent half only; Build-Depends-Indep then never
    # has to resolve for the target. Unpatched sources take Debian's own Architecture: all
    # packages at admission; patched ones (version +speN) build that half natively here.
    def split_indep_source(name):
        if name not in prepared:
            return False
        if not (name in plan.get('patch_series', {}) or registry.get(name, {}).get('spec')):
            return False
        receipt = a.base / prepared[name]['receipt']
        record = json.loads(receipt.read_text())
        with (receipt.parent / record['prepared_source']['path']).open() as stream:
            source = Dsc(stream)
        if 'arch=all' not in str(source.get('Package-List', '')):
            return False
        # Split only when Build-Depends-Indep cannot be met by the cross build; otherwise
        # one cross build produces both halves and needs no native copy of its libraries.
        if not source.get('Build-Depends-Indep'):
            return 'full'
        reduced = reduce_dependencies(source['Build-Depends-Indep'], registry.get(name, {}).get('build_profiles', 'cross,nocheck'))
        blocking = indep_cross_installable(reduced, native_records)
        r.setdefault('split_reasons', {})[name] = blocking
        return 'split' if blocking else 'full'
    with (a.native_audit / 'NativePackages').open() as stream:
        native_records = [dict(x) for x in Packages.iter_paragraphs(stream)]
    patched_kind = {n: split_indep_source(n) for n in plan['packages'] if n not in plan.get('indep_packages', [])}
    split_indep = [n for n, kind in patched_kind.items() if kind == 'split']
    full_build = [n for n, kind in patched_kind.items() if kind == 'full']
    r['split_indep_sources'] = split_indep
    r['full_build_sources'] = full_build
    for stage, bootstrap in [('binary-rebuilds', False), ('base-libraries', True), ('data-packages', False), ('desktop-services', False)]:
        receipt_index = None  # Refresh once per stage, including newly completed builds.
        names = binary_rebuilds if stage=='binary-rebuilds' else (plan.get('bootstrap_packages', []) if bootstrap else plan['packages'])
        indep = stage == 'data-packages'
        if indep: names = list(dict.fromkeys(plan.get('indep_packages', []) + split_indep))
        elif stage == 'desktop-services': names = [n for n in names if n not in plan.get('indep_packages', [])]
        names = [n for n in names if n not in excluded and not already_built(n, bootstrap, indep)]
        if not names:
            r['stages'].append({'stage':stage,'status':'reused-no-pending-sources'})
            save()
            continue
        # Keep controller metadata outside the per-package output namespace: audit is a source name.
        audit = a.output / (stage + '-dependency-audit')
        cmd = ['python3', a.project / 'scripts/audit-sbuild-dependencies.py',
            '--project', a.project, '--base', a.base, '--output', audit,
            '--reuse-native-audit', previous_audit, '--registry', a.project / plan['registry'],
            '--prepared-sources', prepared_path, '--sources', *names]
        if bootstrap:
            cmd.append('--bootstrap')
        if indep:
            cmd.append('--indep-only')
        if stage in ('binary-rebuilds', 'desktop-services'):
            cmd.append('--arch-only')
        assert job(cmd, stage + '-audit') == 0, 'Debian dependency audit failed'
        batch = dict(plan, packages=names, initial_audit=str(audit.relative_to(a.base)),
            initial_audit_sha256=sha(audit / 'receipt.json'), bootstrap=bootstrap,
            prepared_sources=str(prepared_path.relative_to(a.base)),
            run_prefix=prefix + '-' + stage, unit_prefix=prefix + '-' + stage + '-build')
        batch['build_mode'] = 'indep' if indep else 'cross'
        batch['arch_only'] = stage in ('binary-rebuilds', 'desktop-services')
        batch['full_build_sources'] = full_build
        batch['prior_failures']=historical_failures + [x for x in r['fallout'] if x.get('input_fingerprint') and x.get('failure_category')!='archive-acquisition']
        batch_path = a.output / (stage + '-plan.json')
        batch_path.write_text(json.dumps(batch, indent=2) + '\n')
        work = a.base / 'work' / (prefix + '-' + stage)
        code = job(['python3', a.project / 'scripts/run-ready-sbuild-batch.py',
            '--project', a.project, '--base', a.base, '--plan', batch_path, '--output', work], stage + '-batch', '4G')
        assert code == 0, 'Batch controller infrastructure failed'
        result = json.loads((work / 'receipt.json').read_text())
        r['stages'].append({'stage': stage, 'work': str(work), 'status': result['status']})
        for item in result.get('latest_items', result['items']):
            if item['status'] != 'debian-packages-built-not-target-installed':
                r['fallout'].append({'stage': stage, **item})
        for item in result.get('role_holds', []):
            r['fallout'].append({'stage':stage,'package':item['package'],'kind':'cross-role-preflight','issues':item['issues']})
        for item in result.get('blocked', []):
            r['fallout'].append({'stage': stage, 'package': item['package'], 'kind': 'debian-dependency-blocked', 'reasons': item.get('reasons')})
        if result.get('audits'):
            previous_audit = Path(result['audits'][-1]['path'])
        else:
            previous_audit = audit
        save()
    r['status'] = 'completed-with-fallout' if r['fallout'] else 'selected-build-stages-completed'
except Exception as error:
    r.update(status='infrastructure-failed', error=str(error))
    raise
finally:
    save()
