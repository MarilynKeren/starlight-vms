"""Run performance analysis across algorithms and frame sizes.
Saves results to CSV for plotting.
"""
import csv
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path so `from simulator import ...` works
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
# Also ensure `src/` is on sys.path so `simulator.py` can be imported as a top-level module
SRC_DIR = ROOT / 'src'
if SRC_DIR.exists():
    sys.path.insert(0, str(SRC_DIR))

from simulator import StarlightVirtualMemorySimulator
from tools.traces import random_trace, sequential_trace, locality_trace, belady_trace

OUTPUT_DIR = Path('results')
OUTPUT_DIR.mkdir(exist_ok=True)

def run_on_trace(trace, name, algorithms, frame_counts, page_size=256, tlb_size=8, virtual_pages=16, verbose=False):
    results = []
    for algo in algorithms:
        for frames in frame_counts:
            sim = StarlightVirtualMemorySimulator(num_frames=frames, page_size=page_size, tlb_size=tlb_size, virtual_pages=virtual_pages, algorithm=algo, verbose=verbose)
            stats = sim.run_trace(trace)
            row = {
                'trace': name,
                'algorithm': algo,
                'frames': frames,
                'page_faults': stats.get('page_faults', 0),
                'tlb_hits': stats.get('tlb_hits', 0),
                'tlb_hit_rate': stats.get('tlb_hit_rate', 0),
                'swap_ins': stats.get('swap_ins', 0),
                'swap_outs': stats.get('swap_outs', 0),
                'total_accesses': stats.get('total_accesses', 0)
            }
            print(f"Trace={name} Algo={algo} Frames={frames} Faults={row['page_faults']}")
            results.append(row)

    # Write CSV
    out_file = OUTPUT_DIR / f"perf_{name}.csv"
    keys = ['trace','algorithm','frames','page_faults','tlb_hits','tlb_hit_rate','swap_ins','swap_outs','total_accesses']
    with open(out_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(results)

    return out_file

def main():
    algorithms = ['FIFO','LRU','OPT']
    frame_counts = [2,3,4,5,6]

    # Prepare traces
    traces = {
        'random': random_trace(2000, address_space=4096),
        'sequential': sequential_trace(2000, page_size=256, max_pages=16),
        'locality': locality_trace(2000, hot_pages=4, cold_pages=12, page_size=256),
        'belady': belady_trace(page_size=256)
    }

    outputs = []
    for name, trace in traces.items():
        out = run_on_trace(trace, name, algorithms, frame_counts)
        outputs.append(out)

    print("Results saved:")
    for p in outputs:
        print(p)

if __name__ == '__main__':
    main()
