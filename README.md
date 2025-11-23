# Starlight Virtual Memory Simulator

This repository contains a small virtual memory simulator and tools for evaluating page replacement algorithms (FIFO, LRU, OPT). The simulator is intended for educational use and performance analysis.

Key files/folders
- `src/` — simulator, algorithms, memory components, visualizer
- `tests/` — unit tests
- `tools/` — `perf_analysis.py`, `plot_results.py`, and `traces.py` for batch runs and plotting
- `results/` — CSV outputs after running `perf_analysis.py`
- `docs/` — documentation and generated figures

Quick start (PowerShell)
1. Create & activate a venv (recommended):
```powershell
python -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```
2. Install dependencies:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
3. Run unit tests:
```powershell
python -m unittest discover -v
```
4. Run performance analysis (produces `results/*.csv`):
```powershell
python tools\perf_analysis.py
```
5. Generate plots (PNG files under `docs/figures/`):
```powershell
python tools\plot_results.py
```

Publishing to GitHub
- See `scripts/publish_to_github.ps1` for a helper script that initializes git and (if you have `gh` CLI) creates and pushes a remote repository.

Report & docs
- `docs/performance_report.md` — performance summary and recommendations.
- `docs/belady.md` — explanation of Belady's Anomaly and reproduction steps.

If you want me to create a GitHub repository remotely for you, I can provide the exact `gh` commands or a push script; you will need to run them locally because authentication is required.
# Starlight Virtual Memory Simulator

A comprehensive virtual memory management simulator developed by **SystemX** group for the Starlight deep-space probe project.

## Features

- **Three Page Replacement Algorithms**: FIFO, LRU, and Optimal
- **Visual Interface**: Color-coded real-time display of memory state
- **Performance Metrics**: Detailed statistics and analysis
- **Belady's Anomaly**: Built-in demonstration of counter-intuitive paging behavior
- **Cross-platform**: Works on Windows, macOS, and Linux

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone https://github.com/systemx/starlight-virtmem.git
cd starlight-virtmem