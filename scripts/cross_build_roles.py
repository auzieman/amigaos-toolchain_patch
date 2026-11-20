"""Detect mixed interpreter/development dependencies before cross-build dispatch."""
import json
import re
import subprocess

PYTHON_DEV = re.compile(r'(?:^|[,|])\s*(python3(?:\.\d+)?(?:-all)?-dev)(?::([a-z0-9-]+))?\b')
REDUCE = '''use Dpkg::Deps qw(deps_parse); use JSON::PP; local $/; my $r=decode_json(<STDIN>); my $d=deps_parse($r->{deps},build_dep=>1,reduce_arch=>1,host_arch=>$r->{host},build_arch=>$r->{build},reduce_profiles=>1,build_profiles=>$r->{profiles}); die "dependency parse failed" unless defined $d; print $d->output;'''


def mixed_python_dependencies(reduced, build='amd64', exceptions=None):
    exceptions = exceptions or {}
    if any(not isinstance(reason, str) or not reason.strip() for reason in exceptions.values()):
        raise ValueError('Cross-role exceptions require a recorded reason')
    issues = []
    for match in PYTHON_DEV.finditer(reduced):
        package, qualifier = match.groups()
        if qualifier in ('native', build) or package in exceptions:
            continue
        issue = {'dependency': package, 'qualifier': qualifier,
                 'reason': 'Development wrapper pulls a target Python interpreter into native generator dependencies',
                 'native_tool': package + ':native', 'target_library': 'lib' + package,
                 'action': 'Review source configuration, split native tools from target headers/libraries, and preserve version constraints'}
        if issue not in issues:
            issues.append(issue)
    return issues


def source_role_issues(source, profiles, host='powerpcspe', build='amd64', exceptions=None):
    if host == build:
        return []
    deps = ', '.join(source[k] for k in ('Build-Depends', 'Build-Depends-Arch', 'Build-Depends-Indep') if source.get(k))
    if not PYTHON_DEV.search(deps):
        return []
    reduced = subprocess.check_output(['perl', '-e', REDUCE], text=True,
        input=json.dumps({'deps': deps, 'profiles': [x for x in profiles.split(',') if x], 'host': host, 'build': build}))
    return mixed_python_dependencies(reduced, build, exceptions)


def multiarch_version_risks(native_records, target_records, build='amd64', host='powerpcspe'):
    """Inventory possible version-pair conflicts; Debian still decides coinstallation."""
    native = {}
    for record in native_records:
        if record.get('Architecture') == build and record.get('Multi-Arch') == 'same':
            native.setdefault(record['Package'], set()).add(record['Version'])
    risks = {}
    for record in target_records:
        name, version = record['Package'], record['Version']
        if record.get('Architecture') != host or record.get('Multi-Arch') != 'same' or name not in native or version in native[name]:
            continue
        risks[name, version] = {'package': name, 'target_version': version,
            'native_available_versions': sorted(native[name]),
            'source': record.get('Source', name).split()[0],
            'action': 'Review matching native counterpart or source-version policy before coinstallation; do not relabel existing packages'}
    return [risks[key] for key in sorted(risks)]


def multiarch_index_risks(native_path, target_path):
    from debian.deb822 import Packages
    with open(native_path) as native, open(target_path) as target:
        return multiarch_version_risks(Packages.iter_paragraphs(native), Packages.iter_paragraphs(target))
