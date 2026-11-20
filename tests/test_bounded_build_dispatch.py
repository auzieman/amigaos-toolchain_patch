import sys, threading, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from bounded_build_dispatch import completed_jobs

class DispatchTests(unittest.TestCase):
 def test_eight_workers_reach_work_and_record_every_job(self):
  barrier=threading.Barrier(8,timeout=10)
  def run(job):
   if job<8:barrier.wait()
   return job
  starts=[]
  results=list(completed_jobs(list(range(16)),run,8,starts.append,lambda:False))
  self.assertEqual(sorted(results),[(i,i) for i in range(16)])
  self.assertEqual(sorted(starts),list(range(16)))
 def test_shared_failure_stops_refill(self):
  stop=[False]
  def run(job):stop[0]=True;return 1
  results=list(completed_jobs(list(range(20)),run,1,lambda _:None,lambda:stop[0]))
  self.assertEqual(results,[(0,1)])
 def test_invalid_limit_rejected(self):
  with self.assertRaises(ValueError):list(completed_jobs([],lambda _:0,13,lambda _:None,lambda:False))
