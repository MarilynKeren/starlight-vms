#!/usr/bin/env python3
"""
Starlight Virtual Memory Simulator - Main Entry Point
SystemX Group Project
"""

import argparse
import sys
import json
from pathlib import Path
from colorama import init, Fore, Style

# Add src directory to path
sys.path.append(str(Path(__file__).parent))

init(autoreset=True)

def parse_trace_file(file_path):
    """Parse memory trace file"""
    trace_data = []
    try:
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                parts = line.split()
                if len(parts) != 2:
                    print(f"{Fore.YELLOW}Warning: Invalid trace format at line {line_num}: {line}{Style.RESET_ALL}")
                    continue
                    
                operation = parts[0].upper()
                if operation not in ['R', 'W']:
                    print(f"{Fore.YELLOW}Warning: Invalid operation at line {line_num}: {operation}{Style.RESET_ALL}")
                    continue
                    
                try:
                    # Handle hex addresses (0x prefix) and decimal addresses
                    if parts[1].startswith('0x'):
                        address = int(parts[1], 16)
                    else:
                        address = int(parts[1])
                    trace_data.append((operation, address))
                except ValueError:
                    print(f"{Fore.RED}Error: Invalid address at line {line_num}: {parts[1]}{Style.RESET_ALL}")
                    continue
                    
    except FileNotFoundError:
        print(f"{Fore.RED}Error: Trace file not found: {file_path}{Style.RESET_ALL}")
        sys.exit(1)
        
    return trace_data

def generate_belady_trace():
    """Generate a trace that demonstrates Belady's Anomaly for FIFO"""
    # CORRECT Belady's Anomaly trace pattern
    # With 3 frames: 9 page faults
    # With 4 frames: 10 page faults
    trace = []
    
    # The classic Belady's Anomaly reference string
    pattern = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    
    for page in pattern:
        # Convert page number to address (page * page_size + some offset)
        address = page * 256 + 16  # Using 256 byte pages
        trace.append(('R', address))
        
    return trace

def generate_test_trace(length=100):
    """Generate a random test trace"""
    import random
    trace = []
    for _ in range(length):
        operation = random.choice(['R', 'W'])
        address = random.randint(0, 4095)  # 16 pages * 256 bytes = 4096 addresses
        trace.append((operation, address))
    return trace

def simulate_fifo_belady(trace, num_frames):
    """Simple FIFO simulation for Belady's demonstration"""
    frames = []
    page_faults = 0
    
    print(f"\n{Fore.CYAN}FIFO Simulation with {num_frames} frames:{Style.RESET_ALL}")
    print(f"Reference string: {[addr//256 for (op, addr) in trace]}")
    print("-" * 60)
    
    for i, (op, addr) in enumerate(trace):
        page_num = addr // 256
        print(f"Access {i+1:2d}: Page {page_num} -> Frames: {frames}", end="")
        
        if page_num not in frames:
            page_faults += 1
            print(f" {Fore.RED}MISS{Style.RESET_ALL}", end="")
            if len(frames) >= num_frames:
                evicted = frames.pop(0)
                print(f" (Evict: {evicted})", end="")
            frames.append(page_num)
            print(f" -> {frames}")
        else:
            print(f" {Fore.GREEN}HIT{Style.RESET_ALL} -> {frames}")
    
    return page_faults

def main():
    parser = argparse.ArgumentParser(
        description="Starlight Virtual Memory Simulator - SystemX Group",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  {sys.argv[0]} -f traces/test_trace.txt -a FIFO -n 4
  {sys.argv[0]} -f traces/test_trace.txt -a LRU -n 4 -v
  {sys.argv[0]} --belady -a FIFO --compare-frames 3 4
  {sys.argv[0]} --generate-trace 50 -o my_trace.txt

Performance Comparison:
  {sys.argv[0]} -f traces/test_trace.txt --compare-all -n 4
        """
    )
    
    parser.add_argument('-f', '--trace-file', help='Input trace file path')
    parser.add_argument('-a', '--algorithm', choices=['FIFO', 'LRU', 'OPT'], 
                       default='FIFO', help='Page replacement algorithm')
    parser.add_argument('-n', '--num-frames', type=int, default=4, 
                       help='Number of physical memory frames')
    parser.add_argument('--page-size', type=int, default=256, 
                       help='Page size in bytes')
    parser.add_argument('--tlb-size', type=int, default=8, 
                       help='TLB cache size')
    parser.add_argument('--virtual-pages', type=int, default=16, 
                       help='Number of virtual pages')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Enable verbose output with visual display')
    parser.add_argument('-o', '--output', help='Output file for results (JSON)')
    
    # Special modes
    parser.add_argument('--belady', action='store_true', 
                       help='Demonstrate Belady\'s Anomaly with predefined trace')
    parser.add_argument('--compare-frames', nargs='+', type=int,
                       help='Compare performance with different frame counts')
    parser.add_argument('--compare-all', action='store_true',
                       help='Compare all algorithms with current settings')
    parser.add_argument('--generate-trace', type=int,
                       help='Generate a random trace of specified length')
    
    args = parser.parse_args()
    
    # Handle trace generation
    if args.generate_trace:
        trace = generate_test_trace(args.generate_trace)
        output_file = args.output or f"trace_{args.generate_trace}.txt"
        with open(output_file, 'w') as f:
            for op, addr in trace:
                f.write(f"{op} 0x{addr:04X}\n")
        print(f"{Fore.GREEN}Generated trace with {args.generate_trace} accesses: {output_file}{Style.RESET_ALL}")
        return
    
    # Handle Belady's Anomaly demonstration
    if args.belady:
        print(f"\n{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗{Style.RESET_ALL}")
        print(f"{Fore.CYAN}║{Style.RESET_ALL} {Fore.YELLOW}         BELADY'S ANOMALY DEMONSTRATION{Style.RESET_ALL}                 {Fore.CYAN}║{Style.RESET_ALL}")
        print(f"{Fore.CYAN}║{Style.RESET_ALL} {Fore.WHITE}  More frames can cause MORE page faults in FIFO!{Style.RESET_ALL}       {Fore.CYAN}║{Style.RESET_ALL}")
        print(f"{Fore.CYAN}╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        
        trace = generate_belady_trace()
        frame_counts = args.compare_frames or [3, 4]
        
        results = {}
        for frames in frame_counts:
            faults = simulate_fifo_belady(trace, frames)
            results[frames] = faults
            print(f"{Fore.YELLOW}Total page faults: {faults}{Style.RESET_ALL}\n")
            
        print(f"\n{Fore.WHITE}📊 BELADY'S ANOMALY FINAL RESULTS:{Style.RESET_ALL}")
        print("-" * 40)
        
        for frames, faults in sorted(results.items()):
            color = Fore.RED if frames == 4 else Fore.GREEN
            print(f"Frames: {frames} -> Page Faults: {color}{faults}{Style.RESET_ALL}")
            
        if results[3] < results[4]:
            print(f"\n{Fore.MAGENTA}🎯 BELADY'S ANOMALY CONFIRMED!{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}✓ 3 frames had {results[3]} faults{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}✓ 4 frames had {results[4]} faults{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}✓ More frames caused MORE page faults!{Style.RESET_ALL}")
        elif results[3] == results[4]:
            print(f"\n{Fore.YELLOW}⚠ Same number of faults - anomaly not demonstrated{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.GREEN}✓ Normal behavior: More frames = Fewer faults{Style.RESET_ALL}")
        
        return
    
    # If a trace file or comparisons were requested, run the full simulator
    if args.trace_file or args.compare_frames or args.compare_all:
        # Import the simulator lazily so the script can still run without full backend
        try:
            from simulator import StarlightVirtualMemorySimulator
        except Exception as e:
            print(f"{Fore.RED}Error: could not import simulator components: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Full simulator functionality requires the complete source files.{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Use: py src/main.py --belady{Style.RESET_ALL}")
            return

        # Helper to run a single simulation
        def run_sim_with_settings(trace_data, algorithm, num_frames, verbose):
            sim = StarlightVirtualMemorySimulator(
                num_frames=num_frames,
                page_size=args.page_size,
                tlb_size=args.tlb_size,
                virtual_pages=args.virtual_pages,
                algorithm=algorithm,
                verbose=verbose
            )
            stats = sim.run_trace(trace_data)
            return stats

        # If compare_frames requested, build trace and compare
        if args.compare_frames:
            # need a trace: prefer provided trace_file, else generate test trace
            trace = parse_trace_file(args.trace_file) if args.trace_file else generate_test_trace()
            results = {}
            for frames in args.compare_frames:
                stats = run_sim_with_settings(trace, args.algorithm, frames, args.verbose)
                results[frames] = stats
                print(f"Frames: {frames} -> Page Faults: {stats['page_faults']}")

            # Optionally output JSON
            if args.output:
                with open(args.output, 'w') as out:
                    json.dump(results, out, indent=2)
            return

        # If compare_all requested, run all algorithms on given settings
        if args.compare_all:
            trace = parse_trace_file(args.trace_file) if args.trace_file else generate_test_trace()
            algos = ['FIFO', 'LRU', 'OPT']
            results = {}
            for algo in algos:
                stats = run_sim_with_settings(trace, algo, args.num_frames, args.verbose)
                results[algo] = stats
                print(f"Algorithm: {algo} -> Page Faults: {stats['page_faults']}")

            if args.output:
                with open(args.output, 'w') as out:
                    json.dump(results, out, indent=2)
            return

        # Otherwise run the provided trace with requested algorithm
        if args.trace_file:
            trace = parse_trace_file(args.trace_file)
            stats = run_sim_with_settings(trace, args.algorithm, args.num_frames, args.verbose)
            print(f"\nSimulation complete - Algorithm: {args.algorithm}, Frames: {args.num_frames}")
            print(f"Page Faults: {stats['page_faults']}")
            print(f"TLB Hits: {stats.get('tlb_hits', 0)}, TLB Hit Rate: {stats.get('tlb_hit_rate', 0):.2f}")
            if args.output:
                with open(args.output, 'w') as out:
                    json.dump(stats, out, indent=2)
            return
    
    # If no arguments provided, show help
    parser.print_help()

if __name__ == "__main__":
    main()