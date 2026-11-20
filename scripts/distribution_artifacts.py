"""Final distribution admission checks; apt still resolves dependencies."""
from compiler_provenance import matches_qualified_compiler


def check_receipt(record, policy):
    if record.get('status') != 'debian-packages-built-not-target-installed':
        raise ValueError('Distribution input is not a successful Debian build')
    if any(record.get(key) for key in
           ('build_root_only', 'bootstrap', 'bootstrap_assembly', 'required_full_rebuild')):
        raise ValueError('Bootstrap/build-root outputs require a completed final rebuild')
    if {'stage1', 'stage2'} & set(record.get('build_profiles', '').split(',')):
        raise ValueError('Staged runtime outputs are not final distribution inputs')
    if record.get('package_set', {}).get('complete') is not True:
        raise ValueError('Distribution input lacks a complete declared binary set, including development and data packages')
    # The Architecture: all half of a split build is built natively and holds no target code.
    indep_half = record.get('binary_output_mode') == 'indep-only' and record.get('host_architecture') == 'amd64'
    if not indep_half and not matches_qualified_compiler(record, policy):
        raise ValueError('Distribution input lacks qualified GCC14 provenance')


def admit_binary(selection, package, architecture, version, digest, receipt):
    key = (package, architecture)
    previous = selection.get(key)
    if previous and (previous['version'], previous['sha256']) != (version, digest):
        raise ValueError('Conflicting distribution candidates for %s:%s: %s versus %s; '
                         'select an explicit artifact in the input manifest' %
                         (package, architecture, previous['version'], version))
    selection[key] = dict(package=package, architecture=architecture, version=version,
                          sha256=digest, receipt=receipt)
