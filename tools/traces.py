"""Trace generators for performance analysis.
Provides common access patterns: random, sequential, locality, belady reference.
Each generator returns a list of (op, address) tuples.
"""
import random

def random_trace(length=1000, address_space=4096):
    trace = []
    for _ in range(length):
        op = random.choice(['R', 'W'])
        addr = random.randint(0, address_space - 1)
        trace.append((op, addr))
    return trace

def sequential_trace(length=1000, page_size=256, max_pages=16):
    trace = []
    addr_space = page_size * max_pages
    curr = 0
    for _ in range(length):
        op = 'R'
        addr = (curr % addr_space)
        trace.append((op, addr))
        curr += page_size  # move by page to exercise page changes
    return trace

def locality_trace(length=1000, hot_pages=4, cold_pages=12, page_size=256):
    trace = []
    hot = list(range(hot_pages))
    cold = list(range(hot_pages, hot_pages + cold_pages))
    for _ in range(length):
        op = 'R' if random.random() < 0.9 else 'W'
        if random.random() < 0.8:
            p = random.choice(hot)
        else:
            p = random.choice(cold)
        addr = p * page_size + random.randint(0, page_size - 1)
        trace.append((op, addr))
    return trace

def belady_trace(page_size=256):
    # Classic reference string demonstrating Belady's anomaly
    pattern = [1,2,3,4,1,2,5,1,2,3,4,5]
    trace = []
    for p in pattern:
        addr = p * page_size + 0
        trace.append(('R', addr))
    return trace
