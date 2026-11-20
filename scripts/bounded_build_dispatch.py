"""Keep bounded worker slots occupied without making dependency decisions."""
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait


def completed_jobs(jobs, run, concurrency, on_start, should_stop):
    """Yield (job, result), refilling only after the caller records completions.

    Jobs must already be independently ready. The caller owns readiness,
    receipts and failure policy; a shared setup failure stops new dispatches
    while workers already running finish and retain their evidence.
    """
    if not 1 <= concurrency <= 12:
        raise ValueError('Expected one to twelve bounded build workers')
    pending = iter(jobs)
    with ThreadPoolExecutor(max_workers=concurrency) as workers:
        active = {}
        exhausted = False
        while active or not exhausted:
            while len(active) < concurrency and not exhausted and not should_stop():
                try:
                    job = next(pending)
                except StopIteration:
                    exhausted = True
                    break
                on_start(job)
                active[workers.submit(run, job)] = job
            if not active:
                break
            done, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in done:
                job = active.pop(future)
                yield job, future.result()
