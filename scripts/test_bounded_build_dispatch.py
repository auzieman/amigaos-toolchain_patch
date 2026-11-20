#!/usr/bin/env python3
"""Exercise worker refill and shared-failure dispatch policy without builds."""
import threading
import unittest
from bounded_build_dispatch import completed_jobs


class DispatchTests(unittest.TestCase):
    def test_refills_slot_before_slow_job_finishes(self):
        replacement_started = threading.Event()
        active = 0
        peak = 0
        lock = threading.Lock()
        def run(job):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                if job == 0:
                    self.assertTrue(replacement_started.wait(2), 'Idle slot was not refilled')
                if job == 2:
                    replacement_started.set()
                return job
            finally:
                with lock:
                    active -= 1
        got = list(completed_jobs(range(8), run, 2, lambda job: None, lambda: False))
        self.assertEqual(sorted(got), [(n, n) for n in range(8)])
        self.assertLessEqual(peak, 2)

    def test_shared_failure_stops_waiting_jobs(self):
        stop = False
        started = []
        got = []
        for job, result in completed_jobs(range(5), lambda job: 'setup-failed', 1,
                                           started.append, lambda: stop):
            got.append(job)
            stop = True
        self.assertEqual(started, [0])
        self.assertEqual(got, [0])

    def test_package_failure_does_not_stop_independent_jobs(self):
        results = dict(completed_jobs(range(7), lambda job: int(job == 0), 4,
                                     lambda job: None, lambda: False))
        self.assertEqual(len(results), 7)
        self.assertEqual(results[0], 1)
        self.assertTrue(all(results[n] == 0 for n in range(1, 7)))


if __name__ == '__main__':
    unittest.main()
