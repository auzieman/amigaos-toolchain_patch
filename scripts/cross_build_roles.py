"""Detect mixed interpreter/development dependencies before cross-build dispatch."""
import json
import re
import subprocess

PYTHON_DEV = re.compile(r'(?:^|[,|])\s*(python3(?:\.\d+)?(?:-all)?-dev)(?::([a-z0-9-]+))?\b')
REDUCE = '''use Dpkg::Deps qw(deps_parse); use JSON::PP; local $/; my $r=decode_json(<STDIN>); my $d=deps_parse($r->{deps},build_dep=>1,reduce_arch=>1,host_arch=>$r->{host},build_arch=>$r->{build},reduce_profiles=>1,build_profiles=>$r->{profiles}); die "dependency parse failed" unless defined $d; print $d->output;'''
QUALIFIERS = '''use Dpkg::Deps qw(deps_parse); use Dpkg::Deps::KnownFacts; use JSON::PP; local $/; my $r=decode_json(<STDIN>); my $f=Dpkg::Deps::KnownFacts->new(); my %known; for my $p (@{$r->{records}}) {$f->add_installed_package($p->{package},$p->{version},$p->{arch},$p->{multiarch}); $known{$p->{package}}=1} my $d=deps_parse($r->{deps},build_dep=>1,build_arch=>$r->{build}); die "dependency parse failed" unless defined $d; my %bad; for my $c ($d->get_deps) {my @alts=$c->isa("Dpkg::Deps::OR")?$c->get_deps:($c); my @q=grep {my $q=$_->{archqual}//""; ($q eq "native" or $q eq "any") and $known{$_->{package}} and !deps_parse($_->{package}.":".$q,build_dep=>1,build_arch=>$r->{build})->get_evaluation($f)} @alts; next unless @q; next if grep {$_->get_evaluation($f)} @alts; $bad{$_->{package}.":".$_->{archqual}}=1 for @q} print encode_json([sort keys %bad]);'''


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


def invalid_qualifiers(reduced, native_records, build='amd64'):
    """Architecture-qualified build dependencies that dpkg-checkbuilddeps rejects.

    apt and dose accept tcl:native although tcl is Multi-Arch: foreign; dpkg does not
    (git, workstation-mass-20261120-006). Dpkg::Deps::KnownFacts makes the decision, as
    in dpkg-checkbuilddeps, against the native index. An alternative group passes when
    any alternative is satisfiable as written (samba: libparse-yapp-perl:native |
    libparse-yapp-perl). Qualified names absent from the index are left to the
    dependency audit.
    """
    if not re.search(r':(?:native|any)\b', reduced):
        return []
    named = set(re.findall(r'(?:^|[,|])\s*([a-z0-9][a-z0-9+.-]*)', reduced))
    records = [{'package': r['Package'], 'version': r['Version'], 'arch': r['Architecture'],
                'multiarch': r.get('Multi-Arch', 'no')}
               for r in native_records if r['Package'] in named and r.get('Architecture') in (build, 'all')]
    rejected = json.loads(subprocess.check_output(['perl', '-e', QUALIFIERS], text=True,
        input=json.dumps({'deps': reduced, 'build': build, 'records': records})))
    multi_arch = {r['package']: r['multiarch'] for r in records}
    return [{'dependency': dep, 'multi_arch': multi_arch.get(dep.partition(':')[0]),
             'reason': 'dpkg-checkbuilddeps cannot satisfy this architecture qualifier from the native index',
             'action': 'Multi-Arch: foreign tools resolve for the build architecture unqualified; :any needs Multi-Arch: allowed'}
            for dep in rejected]


def reduce_dependencies(deps, profiles, host='powerpcspe', build='amd64'):
    """Debian's own reduction of architecture and build-profile restrictions."""
    return subprocess.check_output(['perl', '-e', REDUCE], text=True,
        input=json.dumps({'deps': deps, 'profiles': [x for x in profiles.split(',') if x], 'host': host, 'build': build}))


def indep_cross_installable(reduced, native_records, build='amd64'):
    """Whether reduced Build-Depends-Indep can be installed in a cross build root.

    A build tool qualifies when it is Multi-Arch: foreign, explicitly native, or an
    Architecture: all package whose own dependencies all qualify one level down
    (python3-sphinx fails: its python3 would resolve for the target). Returns the
    clauses that do not qualify; empty means one cross build can produce both halves.
    """
    native = {}
    for record in native_records:
        if record.get('Architecture') in (build, 'all'):
            native.setdefault(record['Package'], record)

    def names(field):
        for clause in filter(None, (c.strip() for c in field.split(','))):
            yield clause, [re.match(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?', alt.strip()).group(0)
                           for alt in clause.split('|')]

    def foreign(name):
        package, _, qualifier = name.partition(':')
        record = native.get(package)
        if qualifier in ('native', build):
            return True
        multi_arch = (record or {}).get('Multi-Arch')
        return multi_arch == 'foreign' or (qualifier == 'any' and multi_arch == 'allowed')

    def qualifies(name):
        record = native.get(name.partition(':')[0])
        if foreign(name):
            return True
        if record is None or record.get('Architecture') != 'all':
            return False
        return all(any(foreign(alt) or native.get(alt.partition(':')[0], {}).get('Architecture') == 'all'
                       for alt in alts) for _, alts in names(record.get('Depends', '')))

    return [clause for clause, alts in names(reduced) if not any(qualifies(alt) for alt in alts)]
