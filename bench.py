import statistics
import timeit
from windowguard import Window

for label, limit in (("admit", 100001), ("defer", 1)):
    def run():
        window = Window(limit, 60, clock=lambda: 1.0)
        window.reserve()
        return timeit.timeit(window.reserve, number=100000)
    samples = [run() for _ in range(7)]
    print(label, round(100000 / statistics.median(samples)), "checks/s")
