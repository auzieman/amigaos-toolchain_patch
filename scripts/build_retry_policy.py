"""Bound retries and retain explicit waiting/evaluation queues; never infer readiness."""

def retry_decision(package, fingerprint, history, max_failures=2):
    if max_failures < 1:
        raise ValueError('max_failures must be positive')
    failed = [x for x in history if x.get('package') == package
              and x.get('exit') and x.get('failure_category') not in ('dependency-installation', 'infrastructure')]
    if any(x.get('input_fingerprint') == fingerprint for x in failed):
        return 'unchanged-inputs'
    if len(failed) >= max_failures:
        return 'failure-limit'
    return None


def dependency_references(value):
    refs = []
    if isinstance(value, dict):
        if value.get('unsat-dependency'):
            refs.append(value['unsat-dependency'])
        for child in value.values():
            refs.extend(dependency_references(child))
    elif isinstance(value, list):
        for child in value:
            refs.extend(dependency_references(child))
    return sorted(set(refs))


def multiarch_conflicts(reasons):
    conflicts = []
    for reason in reasons:
        conflict = reason.get('conflict', {})
        first = conflict.get('pkg1', {})
        second = conflict.get('pkg2', {})
        name = first.get('package')
        if (name and name == second.get('package')
                and first.get('architecture') != second.get('architecture')):
            conflicts.append({
                'package': name,
                'architectures': [first.get('architecture'), second.get('architecture')],
                'versions': [first.get('version'), second.get('version')],
            })
    return conflicts


def queue_views(receipt):
    waiting = []
    evaluation = []
    for item in receipt.get('role_holds', []):
        waiting.append({'package':item['package'],'action':'Correct mixed native/target Python roles or record a justified exception','evidence':item['issues']})
    for item in receipt.get('blocked', []):
        reasons = item.get('reasons', [])
        conflicts = multiarch_conflicts(reasons)
        if conflicts:
            action = 'Review build-tool roles and exact native/target package coinstallation before retry'
        else:
            action = 'Build/reconcile referenced producers; retry only after Debian solver reports ready'
        waiting.append({'package': item['package'],
                        'requirements': dependency_references(reasons),
                        'action': action,
                        'evidence': reasons})
        if conflicts:
            evaluation.append({'package': item['package'],
                               'failure_category': 'package-coinstallation',
                               'conflicts': conflicts, 'evidence': reasons})
    for item in receipt.get('latest_items', receipt.get('items', [])):
        if item.get('status') == 'evaluation-required' or item.get('exit'):
            evaluation.append(dict(item))
    return {'waiting-for-producers': waiting, 'evaluation': evaluation}


def dependency_progress_retries(items, produced):
    """Reconsider only failed dependency installs affected by new binary outputs.

    Debian's next audit still decides readiness. No new outputs means no retry;
    source/compiler/packaging failures need a reviewed fix instead.
    """
    latest = {item['package']: item for item in items}
    return {name: sorted(set(item.get('dependency_packages', [])) & set(produced))
            for name, item in latest.items()
            if item.get('exit') and item.get('failure_category') in
            ('dependency-installation', 'package-coinstallation')
            and set(item.get('dependency_packages', [])) & set(produced)}
