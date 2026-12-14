"""Account for every Debian binary declared for the selected host architecture."""
from collections.abc import Mapping

def package_set(package_list, produced, host, matches, scope='full', active_profiles=None):
    """scope: 'full' (one build of everything), 'arch' (arch-dependent half of a split
    build) or 'indep' (Architecture: all half). A split source is complete only when
    both halves are admitted together."""
    assert scope in ('full', 'arch', 'indep')
    profiles = set(active_profiles.replace(',', ' ').split()) if isinstance(active_profiles, str) else set(active_profiles or [])
    excluded = []
    expected = []
    arch_all = []
    unknown = []
    installer = []
    entries = package_list.splitlines() if isinstance(package_list, str) else package_list
    for line in entries:
        if isinstance(line, Mapping):
            fields = [line[key] for key in ('package', 'package-type', 'section', 'priority')]
            fields.extend(line.get('_other', '').split())
        else:
            fields = line.split()
        if not fields:
            continue
        if len(fields) < 4:
            raise ValueError('Malformed DSC Package-List entry: ' + line)
        name = fields[0]
        restriction = next((x[8:] for x in fields[4:] if x.startswith('profile=')), None)
        if restriction and active_profiles is not None:
            # Handle single restrictions explicitly; fail closed on formulas until
            # evaluated by Debian tooling rather than guessing their encoding.
            if any(c in restriction for c in ',+<>'):
                raise ValueError('Compound Package-List profile requires Debian evaluation: ' + restriction)
            enabled = restriction[1:] not in profiles if restriction.startswith('!') else restriction in profiles
            if not enabled:
                excluded.append(name)
                continue
        # debian-installer udebs are tracked as separate installer debt, not apt outputs.
        if fields[1] == 'udeb':
            installer.append(name)
            continue
        architectures = next((x[5:].split(',') for x in fields[4:] if x.startswith('arch=')), None)
        if architectures is None:
            unknown.append(name)
        elif architectures == ['all']:
            arch_all.append(name)
            if scope != 'arch':
                expected.append(name)
        elif scope != 'indep' and any(x == 'all' or matches(host, x) for x in architectures):
            expected.append(name)
    missing = sorted(set(expected) - set(produced))
    return {'expected': sorted(set(expected)), 'produced': sorted(set(produced)),
            'missing': missing, 'unknown_architecture': unknown,
            'scope': scope, 'active_profiles': sorted(profiles), 'profile_excluded': sorted(excluded), 'arch_all_declared': sorted(set(arch_all)),
            'installer_udebs_declared': sorted(set(installer)),
            'installer_udebs_missing': sorted(set(installer) - set(produced)),
            'complete': (bool(expected) or scope == 'arch' and bool(arch_all)) and not missing and not unknown,
            'policy': 'All applicable declared host and Architecture:all deb outputs; explicit profile exclusions recorded; '
                      'udebs tracked separately as installer debt'}
