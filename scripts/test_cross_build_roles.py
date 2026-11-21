import unittest
from cross_build_roles import indep_cross_installable

NATIVE = [
    {'Package': 'doxygen', 'Architecture': 'amd64', 'Multi-Arch': 'foreign', 'Depends': 'libc6'},
    {'Package': 'ncurses-term', 'Architecture': 'all', 'Multi-Arch': 'foreign', 'Depends': 'ncurses-base'},
    {'Package': 'mingw-w64', 'Architecture': 'all', 'Depends': 'gcc-mingw-w64, g++-mingw-w64'},
    {'Package': 'ncurses-base', 'Architecture': 'all'},
    {'Package': 'python3', 'Architecture': 'amd64', 'Multi-Arch': 'allowed'},
    {'Package': 'python3-sphinx', 'Architecture': 'all', 'Depends': 'python3:any, python3 (>= 3.11), docutils-common'},
    {'Package': 'docutils-common', 'Architecture': 'all'},
]


class IndepCrossInstallable(unittest.TestCase):
    def test_foreign_and_pure_data_tools_qualify(self):
        self.assertEqual(indep_cross_installable('doxygen, ncurses-term', NATIVE), [])

    def test_arch_all_without_foreign_needs_the_split(self):
        self.assertEqual(indep_cross_installable('ncurses-term, mingw-w64', NATIVE), ['mingw-w64'])

    def test_python_tooling_needs_the_split(self):
        self.assertEqual(indep_cross_installable('doxygen, python3-sphinx (>= 1.0)', NATIVE), ['python3-sphinx (>= 1.0)'])
        self.assertEqual(indep_cross_installable('python3', NATIVE), ['python3'])

    def test_native_qualifier_and_alternatives(self):
        self.assertEqual(indep_cross_installable('python3:native, python3:any, unknown-tool | doxygen', NATIVE), [])
        self.assertEqual(indep_cross_installable('unknown-tool', NATIVE), ['unknown-tool'])


if __name__ == '__main__':
    unittest.main()
