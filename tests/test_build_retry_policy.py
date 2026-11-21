import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('retry',Path(__file__).parents[1]/'scripts/build_retry_policy.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class RetryPolicyTests(unittest.TestCase):
 def failure(self,fp,kind='source-build'):
  return {'package':'cairo','exit':1,'input_fingerprint':fp,'failure_category':kind}
 def test_no_unchanged_retry(self):
  self.assertEqual(m.retry_decision('cairo','a',[self.failure('a')]),'unchanged-inputs')
 def test_changed_inputs_allow_one_retry(self):
  self.assertIsNone(m.retry_decision('cairo','b',[self.failure('a')]))
 def test_second_failure_goes_to_evaluation(self):
  self.assertEqual(m.retry_decision('cairo','c',[self.failure('a'),self.failure('b')]),'failure-limit')
 def test_dependency_failure_does_not_exhaust_compile_budget(self):
  self.assertIsNone(m.retry_decision('cairo','a',[self.failure('a','dependency-installation')]))
 def test_infrastructure_failure_does_not_freeze_inputs(self):
  self.assertIsNone(m.retry_decision('cairo','a',[self.failure('a','infrastructure')]))
 def test_waiting_preserves_dependency_alternatives(self):
  refs='foo:powerpcspe (>= 2) | bar:powerpcspe'
  views=m.queue_views({'blocked':[{'package':'cairo','reasons':[{'missing':{'pkg':{'unsat-dependency':refs}}}]}]})
  self.assertEqual(views['waiting-for-producers'][0]['requirements'],[refs])
  self.assertEqual(views['evaluation'],[])


class DependencyProgressTests(unittest.TestCase):
    def test_related_new_output_reopens_only_dependency_failure(self):
        dependency_progress_retries=m.dependency_progress_retries
        items=[{'package':'app','exit':1,'failure_category':'dependency-installation','dependency_packages':['libexample-dev']}]
        self.assertEqual(dependency_progress_retries(items, {'libexample-dev'}), {'app':['libexample-dev']})
        self.assertEqual(dependency_progress_retries(items, {'unrelated-dev'}), {})
        self.assertEqual(dependency_progress_retries(items, set()), {})
    def test_source_failure_needs_fix_and_success_supersedes_old_failure(self):
        dependency_progress_retries=m.dependency_progress_retries
        failure={'package':'app','exit':1,'failure_category':'source-build','dependency_packages':['libexample-dev']}
        self.assertEqual(dependency_progress_retries([failure], {'libexample-dev'}), {})
        failure['failure_category']='dependency-installation'
        self.assertEqual(dependency_progress_retries([failure,{'package':'app','exit':0}], {'libexample-dev'}), {})

    def test_latest_success_removes_historical_failure_from_evaluation(self):
        failure={'package':'app','exit':1,'failure_category':'dependency-installation'}
        self.assertEqual(m.queue_views({'items':[failure], 'latest_items':[{'package':'app','exit':0,'status':'debian-packages-built-not-target-installed'}]})['evaluation'], [])

if __name__=='__main__':unittest.main()
