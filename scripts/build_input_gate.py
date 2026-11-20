"""Generate a standard sbuild starting-build hook checking installed inputs."""
import re
import shlex

def starting_build_hook(checks):
    commands=['set -eu']
    for check in checks:
        package=check['package'];version=check['version']
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?',package):
            raise ValueError('Invalid package identity')
        query=shlex.join(['dpkg-query','-W','-f=${Version}',package])
        commands.append('test "$('+query+')" = '+shlex.quote(version))
        for path,digest in check['files'].items():
            if not path.startswith('/usr/') or '\n' in path or not re.fullmatch(r'[0-9a-f]{64}',digest):
                raise ValueError('Invalid installed-file evidence')
            commands.append("printf '%s\\n' "+shlex.quote(digest+'  '+path)+' | sha256sum -c -')
        modes = check.get('rust_spe_modes', [])
        if modes:
            if not isinstance(modes, list) or any(x not in ('unwind', 'abort', 'test') for x in modes):
                raise ValueError('Invalid Rust SPE compile check')
            commands.append('tabor_probe_dir=$(mktemp -d)')
            commands.append("trap 'rm -rf \"$tabor_probe_dir\"' EXIT")
            source = '#[test] fn arithmetic() { assert_eq!(2 + 2, 4); } fn main() { println!("SPE compile probe"); }'
            commands.append("printf '%s\\n' " + shlex.quote(source) + ' > "$tabor_probe_dir/probe.rs"')
            for mode in modes:
                flags = {'unwind': [], 'abort': ['-C', 'panic=abort'], 'test': ['--test']}[mode]
                commands.append(shlex.join(['powerpc-linux-gnuspe-rustc', *flags]) + ' "$tabor_probe_dir/probe.rs" -o "$tabor_probe_dir/' + mode + '"')
            commands.append('rm -rf "$tabor_probe_dir"')
    commands.append('echo TABOR_BUILD_INPUTS_VERIFIED')
    # sbuild expands percent escapes before invoking the shell (including %s
    # as its interactive-shell command). Quote all literal percent characters,
    # including those in file names, for that outer expansion layer.
    return '; '.join(commands).replace('%', '%%')
