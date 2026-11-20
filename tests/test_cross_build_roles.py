import subprocess
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cross_build_roles import mixed_python_dependencies, source_role_issues

HAS_DPKG=subprocess.run(['perl','-MDpkg::Deps','-e','1'],capture_output=True).returncode==0

class CrossRoles(unittest.TestCase):
    def test_wrapper_needs_split_but_native_tools_and_target_library_do_not(self):
        self.assertEqual(mixed_python_dependencies('python3-dev')[0]['target_library'], 'libpython3-dev')
        self.assertEqual(mixed_python_dependencies('python3-dev:native, libpython3-dev'), [])
    def test_versioned_and_all_development_wrappers(self):
        rows=mixed_python_dependencies('python3.13-dev (>= 3.13), python3-all-dev:powerpcspe')
        self.assertEqual([x['target_library'] for x in rows], ['libpython3.13-dev','libpython3-all-dev'])
    def test_reasoned_exception_and_native_only_mode(self):
        self.assertEqual(mixed_python_dependencies('python3-dev',exceptions={'python3-dev':'Target interpreter is deliberately executed under qualified emulation'}), [])
        self.assertEqual(source_role_issues({'Build-Depends':'python3-dev'},'nocheck',host='amd64'), [])
    @unittest.skipUnless(HAS_DPKG,'Requires Debian dpkg-dev')
    def test_inactive_profile_and_architecture_are_reduced_by_dpkg(self):
        source={'Build-Depends':'python3-dev <!nocheck>, python3-all-dev [amd64]'}
        self.assertEqual(source_role_issues(source,'cross,nocheck'), [])
    @unittest.skipUnless(HAS_DPKG,'Requires Debian dpkg-dev')
    def test_independent_dependencies_are_included(self):
        self.assertEqual(len(source_role_issues({'Build-Depends-Indep':'python3-dev'},'cross,nocheck')),1)

class MultiarchVersions(unittest.TestCase):
    def test_custom_target_version_requires_matching_native_candidate(self):
        from cross_build_roles import multiarch_version_risks
        native=[{'Package':'libexample','Version':'1','Architecture':'amd64','Multi-Arch':'same'}]
        target=[{'Package':'libexample','Version':'1+spe1','Architecture':'powerpcspe','Multi-Arch':'same','Source':'example (1+spe1)'}]
        self.assertEqual(multiarch_version_risks(native,target)[0]['source'],'example')
        native.append({**native[0],'Version':'1+spe1'})
        self.assertEqual(multiarch_version_risks(native,target), [])
    def test_non_same_package_is_not_a_version_pair_requirement(self):
        from cross_build_roles import multiarch_version_risks
        self.assertEqual(multiarch_version_risks([{'Package':'a','Version':'1','Architecture':'amd64'}],[{'Package':'a','Version':'2','Architecture':'powerpcspe'}]), [])

if __name__=='__main__':unittest.main()
