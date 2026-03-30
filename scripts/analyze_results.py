#!/usr/bin/env python3
"""
Results Analysis Script for gem5 Simulations
=============================================
This script parses gem5 statistics files and generates
performance analysis reports for ILP exploration.

Name: Sai Mohan Manukonda
UC Student ID: 005046992
Course: Computer Architecture - University of the Cumberlands
Date: March 2026
"""

import os
import re
import sys
from pathlib import Path
from collections import defaultdict

# Output directories to analyze
SIMULATION_DIRS = {
    'basic_pipeline': 'm5out/basic_pipeline',
    'branch_local': 'm5out/branch_local',
    'branch_tournament': 'm5out/branch_tournament',
    'branch_tage': 'm5out/branch_tage',
    'superscalar_1wide': 'm5out/superscalar_1wide',
    'superscalar_2wide': 'm5out/superscalar_2wide',
    'superscalar_4wide': 'm5out/superscalar_4wide',
    'superscalar_8wide': 'm5out/superscalar_8wide',
    'smt_1threads': 'm5out/smt_1threads',
    'smt_2threads': 'm5out/smt_2threads',
    'smt_4threads': 'm5out/smt_4threads',
}

# Key statistics to extract
KEY_STATS = [
    'sim_seconds',
    'sim_ticks',
    'sim_insts',
    'sim_ops',
    'system.cpu.numCycles',
    'system.cpu.cpi',
    'system.cpu.ipc',
    'system.cpu.committedInsts',
    'system.cpu.branchPred.condPredicted',
    'system.cpu.branchPred.condIncorrect',
    'system.cpu.branchPred.BTBHits',
    'system.cpu.iq.iqInstsIssued',
    'system.cpu.rob.rob_reads',
]


def parse_stats_file(filepath):
    """
    Parse a gem5 stats.txt file and extract key statistics.
    
    Parameters:
    -----------
    filepath : str
        Path to the stats.txt file
    
    Returns:
    --------
    dict : Dictionary of statistic name -> value pairs
    """
    stats = {}
    
    if not os.path.exists(filepath):
        return stats
    
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith('#') or line.startswith('-'):
                continue
            
            # Parse stat lines (format: "stat_name    value    # description")
            parts = line.split()
            if len(parts) >= 2:
                stat_name = parts[0]
                try:
                    # Try to parse as number
                    value = float(parts[1])
                    stats[stat_name] = value
                except ValueError:
                    # Keep as string if not a number
                    stats[stat_name] = parts[1]
    
    return stats


def calculate_derived_metrics(stats):
    """
    Calculate derived metrics from raw statistics.
    """
    derived = {}
    
    # Calculate IPC if not present
    if 'system.cpu.numCycles' in stats and 'system.cpu.committedInsts' in stats:
        cycles = stats['system.cpu.numCycles']
        insts = stats['system.cpu.committedInsts']
        if cycles > 0:
            derived['calculated_ipc'] = insts / cycles
            derived['calculated_cpi'] = cycles / insts
    
    # Calculate branch prediction accuracy
    if 'system.cpu.branchPred.condPredicted' in stats and 'system.cpu.branchPred.condIncorrect' in stats:
        predicted = stats['system.cpu.branchPred.condPredicted']
        incorrect = stats['system.cpu.branchPred.condIncorrect']
        if predicted > 0:
            derived['branch_accuracy'] = ((predicted - incorrect) / predicted) * 100
            derived['branch_mispred_rate'] = (incorrect / predicted) * 100
    
    return derived


def print_separator(char='=', length=70):
    """Print a separator line."""
    print(char * length)


def print_header(title):
    """Print a formatted header."""
    print()
    print_separator()
    print(f"  {title}")
    print_separator()


def analyze_basic_pipeline():
    """Analyze basic pipeline simulation results."""
    print_header("BASIC PIPELINE ANALYSIS")
    
    stats_file = os.path.join(SIMULATION_DIRS['basic_pipeline'], 'stats.txt')
    stats = parse_stats_file(stats_file)
    
    if not stats:
        print("  [No data available - run simulation first]")
        print(f"  Expected file: {stats_file}")
        return None
    
    derived = calculate_derived_metrics(stats)
    
    print(f"\n  Simulation Time: {stats.get('sim_seconds', 'N/A')} seconds")
    print(f"  Total Cycles: {stats.get('system.cpu.numCycles', 'N/A'):,.0f}")
    print(f"  Committed Instructions: {stats.get('system.cpu.committedInsts', 'N/A'):,.0f}")
    print(f"  IPC: {stats.get('system.cpu.ipc', derived.get('calculated_ipc', 'N/A')):.4f}")
    print(f"  CPI: {stats.get('system.cpu.cpi', derived.get('calculated_cpi', 'N/A')):.4f}")
    
    return stats


def analyze_branch_prediction():
    """Analyze branch prediction simulation results."""
    print_header("BRANCH PREDICTION COMPARISON")
    
    predictors = ['local', 'tournament', 'tage']
    results = {}
    
    for bp_type in predictors:
        key = f'branch_{bp_type}'
        stats_file = os.path.join(SIMULATION_DIRS.get(key, ''), 'stats.txt')
        stats = parse_stats_file(stats_file)
        
        if stats:
            derived = calculate_derived_metrics(stats)
            results[bp_type] = {
                'stats': stats,
                'derived': derived
            }
    
    if not results:
        print("  [No data available - run branch prediction simulations first]")
        return None
    
    # Print comparison table
    print(f"\n  {'Predictor':<15} {'Cycles':>12} {'IPC':>10} {'Accuracy':>12}")
    print("  " + "-" * 52)
    
    for bp_type, data in results.items():
        stats = data['stats']
        derived = data['derived']
        
        cycles = stats.get('system.cpu.numCycles', 0)
        ipc = stats.get('system.cpu.ipc', derived.get('calculated_ipc', 0))
        accuracy = derived.get('branch_accuracy', 'N/A')
        
        if isinstance(accuracy, float):
            accuracy_str = f"{accuracy:.2f}%"
        else:
            accuracy_str = str(accuracy)
        
        print(f"  {bp_type.upper():<15} {cycles:>12,.0f} {ipc:>10.4f} {accuracy_str:>12}")
    
    return results


def analyze_superscalar():
    """Analyze superscalar simulation results."""
    print_header("SUPERSCALAR PERFORMANCE SCALING")
    
    widths = [1, 2, 4, 8]
    results = {}
    
    for width in widths:
        key = f'superscalar_{width}wide'
        stats_file = os.path.join(SIMULATION_DIRS.get(key, ''), 'stats.txt')
        stats = parse_stats_file(stats_file)
        
        if stats:
            derived = calculate_derived_metrics(stats)
            results[width] = {
                'stats': stats,
                'derived': derived
            }
    
    if not results:
        print("  [No data available - run superscalar simulations first]")
        return None
    
    # Get baseline for speedup calculation
    baseline_cycles = None
    if 1 in results:
        baseline_cycles = results[1]['stats'].get('system.cpu.numCycles', 1)
    
    # Print comparison table
    print(f"\n  {'Width':<10} {'Cycles':>12} {'IPC':>10} {'Speedup':>10}")
    print("  " + "-" * 45)
    
    for width in widths:
        if width not in results:
            continue
            
        data = results[width]
        stats = data['stats']
        derived = data['derived']
        
        cycles = stats.get('system.cpu.numCycles', 0)
        ipc = stats.get('system.cpu.ipc', derived.get('calculated_ipc', 0))
        
        if baseline_cycles and cycles > 0:
            speedup = baseline_cycles / cycles
        else:
            speedup = 1.0
        
        print(f"  {width}-wide{'':<5} {cycles:>12,.0f} {ipc:>10.4f} {speedup:>10.2f}x")
    
    # Print IPC scaling visualization
    if results:
        print("\n  IPC Scaling Visualization:")
        for width in widths:
            if width not in results:
                continue
            data = results[width]
            ipc = data['stats'].get('system.cpu.ipc', data['derived'].get('calculated_ipc', 0))
            bar_length = int(ipc * 20)  # Scale for display
            bar = '█' * bar_length
            print(f"  {width}-wide: {bar} {ipc:.2f}")
    
    return results


def analyze_smt():
    """Analyze SMT simulation results."""
    print_header("SMT THROUGHPUT ANALYSIS")
    
    thread_counts = [1, 2, 4]
    results = {}
    
    for threads in thread_counts:
        key = f'smt_{threads}threads'
        stats_file = os.path.join(SIMULATION_DIRS.get(key, ''), 'stats.txt')
        stats = parse_stats_file(stats_file)
        
        if stats:
            derived = calculate_derived_metrics(stats)
            results[threads] = {
                'stats': stats,
                'derived': derived
            }
    
    if not results:
        print("  [No data available - run SMT simulations first]")
        return None
    
    # Get baseline for throughput calculation
    baseline_ipc = None
    if 1 in results:
        stats = results[1]['stats']
        derived = results[1]['derived']
        baseline_ipc = stats.get('system.cpu.ipc', derived.get('calculated_ipc', 1))
    
    # Print comparison table
    print(f"\n  {'Threads':<10} {'Cycles':>12} {'Total IPC':>12} {'Throughput':>12}")
    print("  " + "-" * 50)
    
    for threads in thread_counts:
        if threads not in results:
            continue
            
        data = results[threads]
        stats = data['stats']
        derived = data['derived']
        
        cycles = stats.get('system.cpu.numCycles', 0)
        ipc = stats.get('system.cpu.ipc', derived.get('calculated_ipc', 0))
        
        if baseline_ipc and baseline_ipc > 0:
            throughput = ipc / baseline_ipc
        else:
            throughput = 1.0
        
        print(f"  {threads}{'':<9} {cycles:>12,.0f} {ipc:>12.4f} {throughput:>12.2f}x")
    
    return results


def generate_summary_report(results_dir='results'):
    """Generate a summary report of all analyses."""
    print_header("GENERATING SUMMARY REPORT")
    
    report_path = os.path.join(results_dir, 'analysis_summary.txt')
    
    # Capture all analysis output
    import io
    from contextlib import redirect_stdout
    
    output = io.StringIO()
    
    with redirect_stdout(output):
        print("=" * 70)
        print("  ILP EXPLORATION - SIMULATION ANALYSIS SUMMARY")
        print("  University of the Cumberlands")
        print("=" * 70)
        
        analyze_basic_pipeline()
        analyze_branch_prediction()
        analyze_superscalar()
        analyze_smt()
        
        print_header("ANALYSIS COMPLETE")
    
    # Write to file
    os.makedirs(results_dir, exist_ok=True)
    with open(report_path, 'w') as f:
        f.write(output.getvalue())
    
    # Also print to console
    print(output.getvalue())
    
    print(f"\n  Summary saved to: {report_path}")


def check_simulation_outputs():
    """Check which simulation outputs are available."""
    print_header("CHECKING AVAILABLE SIMULATION DATA")
    
    available = []
    missing = []
    
    for name, path in SIMULATION_DIRS.items():
        stats_file = os.path.join(path, 'stats.txt')
        if os.path.exists(stats_file):
            available.append(name)
            print(f"  ✓ {name}")
        else:
            missing.append(name)
            print(f"  ✗ {name} (not found)")
    
    print(f"\n  Available: {len(available)}/{len(SIMULATION_DIRS)}")
    
    if missing:
        print("\n  To generate missing data, run:")
        print("    ./scripts/run_simulations.sh")
    
    return available, missing


def main():
    """Main entry point."""
    print("\n" + "=" * 70)
    print("  gem5 Simulation Results Analyzer")
    print("  ILP Exploration Assignment")
    print("=" * 70)
    
    # Check what data is available
    available, missing = check_simulation_outputs()
    
    if not available:
        print("\n  No simulation data found!")
        print("  Please run the simulations first using:")
        print("    ./scripts/run_simulations.sh")
        print("\n  Or run individual simulations manually.")
        return
    
    # Run analyses
    analyze_basic_pipeline()
    analyze_branch_prediction()
    analyze_superscalar()
    analyze_smt()
    
    # Generate summary
    generate_summary_report()
    
    print("\n" + "=" * 70)
    print("  Analysis Complete!")
    print("=" * 70)
    print("\n  Results have been analyzed and saved.")
    print("  See results/analysis_summary.txt for the full report.")
    print("  See results/RESULTS.md for formatted documentation.\n")


if __name__ == '__main__':
    main()
