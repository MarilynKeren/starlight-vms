"""Generate a FIFO-only CSV for the classic Belady reference string.

Writes `results/perf_belady_fifo.csv` with the same CSV schema used by
`tools/perf_analysis.py` so `tools/plot_results.py` can plot it.
"""
import csv
from pathlib import Path


def generate_belady_trace(page_size=256):
    pattern = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    trace = [p for p in pattern]
    return trace


def simulate_fifo_belady_pages(page_sequence, num_frames):
    frames = []
    page_faults = 0
    for page_num in page_sequence:
        if page_num not in frames:
            page_faults += 1
            if len(frames) >= num_frames:
                frames.pop(0)
            frames.append(page_num)
    return page_faults


def main():
    frame_counts = [2, 3, 4, 5, 6]
    page_seq = generate_belady_trace()

    OUTPUT_DIR = Path('results')
    OUTPUT_DIR.mkdir(exist_ok=True)
    out_file = OUTPUT_DIR / 'perf_belady_fifo.csv'

    keys = ['trace','algorithm','frames','page_faults','tlb_hits','tlb_hit_rate','swap_ins','swap_outs','total_accesses']

    rows = []
    for f in frame_counts:
        faults = simulate_fifo_belady_pages(page_seq, f)
        row = {
            'trace': 'belady',
            'algorithm': 'FIFO',
            'frames': f,
            'page_faults': faults,
            'tlb_hits': 0,
            'tlb_hit_rate': 0,
            'swap_ins': 0,
            'swap_outs': 0,
            'total_accesses': len(page_seq)
        }
        rows.append(row)

    with open(out_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote FIFO-only Belady CSV: {out_file}")


if __name__ == '__main__':
    main()
