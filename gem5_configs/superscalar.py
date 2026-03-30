#!/usr/bin/env python3
"""
Superscalar (Multiple Issue) Configuration for gem5
====================================================
This configuration creates a superscalar processor that can issue
multiple instructions per cycle. Explores different issue widths
and their impact on performance.

Name: Sai Mohan Manukonda
UC Student ID: 005046992
Course: Computer Architecture - University of the Cumberlands
Date: March 2026
"""

import m5
from m5.objects import *
from m5.util import addToPath
import argparse
import os

addToPath('../configs/')


class SuperscalarCPU(DerivO3CPU):
    """
    Customized Out-of-Order CPU for superscalar experiments.
    """
    
    def __init__(self, issue_width=4, **kwargs):
        super().__init__(**kwargs)
        
        # Configure widths based on issue_width parameter
        self.fetchWidth = issue_width
        self.decodeWidth = issue_width
        self.renameWidth = issue_width
        self.dispatchWidth = issue_width
        self.issueWidth = issue_width
        self.wbWidth = issue_width
        self.commitWidth = issue_width
        
        # Scale ROB and other structures with issue width
        self.numROBEntries = 32 * issue_width  # Scale ROB
        self.numIQEntries = 16 * issue_width   # Scale Issue Queue
        self.numPhysIntRegs = 128 + (16 * issue_width)  # Physical registers
        self.numPhysFloatRegs = 128 + (16 * issue_width)
        
        # Load/Store Queue sizes
        self.LQEntries = 16 * issue_width
        self.SQEntries = 16 * issue_width
        
        # Branch predictor (Tournament for good accuracy)
        self.branchPred = TournamentBP()
        
        # Functional units - scale with issue width
        self.fuPool = DefaultFUPool()


class L1ICache(Cache):
    """L1 Instruction Cache"""
    size = '64kB'
    assoc = 8
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 8
    tgts_per_mshr = 20

class L1DCache(Cache):
    """L1 Data Cache"""
    size = '64kB'
    assoc = 8
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 8
    tgts_per_mshr = 20

class L2Cache(Cache):
    """L2 Unified Cache"""
    size = '512kB'
    assoc = 16
    tag_latency = 10
    data_latency = 10
    response_latency = 10
    mshrs = 16
    tgts_per_mshr = 12


def create_system(issue_width=4):
    """
    Create a superscalar system with configurable issue width.
    
    Parameters:
    -----------
    issue_width : int
        Number of instructions that can be issued per cycle (1, 2, 4, 6, 8)
    """
    
    system = System()
    
    # Clock domain
    system.clk_domain = SrcClockDomain()
    system.clk_domain.clock = '3GHz'
    system.clk_domain.voltage_domain = VoltageDomain()
    
    # Memory configuration
    system.mem_mode = 'timing'
    system.mem_ranges = [AddrRange('1GB')]
    
    # Create superscalar CPU
    system.cpu = SuperscalarCPU(issue_width=issue_width)
    
    print(f"\n--- Superscalar Configuration ---")
    print(f"Issue Width: {issue_width}")
    print(f"Fetch Width: {system.cpu.fetchWidth}")
    print(f"Decode Width: {system.cpu.decodeWidth}")
    print(f"ROB Entries: {system.cpu.numROBEntries}")
    print(f"IQ Entries: {system.cpu.numIQEntries}")
    
    # Create cache hierarchy
    system.cpu.icache = L1ICache()
    system.cpu.dcache = L1DCache()
    system.l2cache = L2Cache()
    
    # Create buses
    system.l2bus = L2XBar()
    system.membus = SystemXBar()
    
    # Connect L1 caches to CPU
    system.cpu.icache.cpu_side = system.cpu.icache_port
    system.cpu.dcache.cpu_side = system.cpu.dcache_port
    
    # Connect L1 to L2 bus
    system.cpu.icache.mem_side = system.l2bus.cpu_side_ports
    system.cpu.dcache.mem_side = system.l2bus.cpu_side_ports
    
    # Connect L2 cache
    system.l2cache.cpu_side = system.l2bus.mem_side_ports
    system.l2cache.mem_side = system.membus.cpu_side_ports
    
    # Interrupt controller
    system.cpu.createInterruptController()
    system.cpu.interrupts[0].pio = system.membus.mem_side_ports
    system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
    system.cpu.interrupts[0].int_responder = system.membus.mem_side_ports
    
    # Memory controller
    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR4_2400_16x4()
    system.mem_ctrl.dram.range = system.mem_ranges[0]
    system.mem_ctrl.port = system.membus.mem_side_ports
    
    system.system_port = system.membus.cpu_side_ports
    
    return system


def run_simulation(binary_path, issue_width):
    """
    Run superscalar simulation.
    """
    
    system = create_system(issue_width)
    
    # Set up workload
    system.workload = SEWorkload.init_compatible(binary_path)
    
    process = Process()
    process.cmd = [binary_path]
    system.cpu.workload = process
    system.cpu.createThreads()
    
    root = Root(full_system=False, system=system)
    m5.instantiate()
    
    print("\n" + "=" * 60)
    print("Superscalar (Multiple Issue) Simulation")
    print("=" * 60)
    print(f"Binary: {binary_path}")
    print(f"CPU: DerivO3CPU (Superscalar)")
    print(f"Issue Width: {issue_width}-wide")
    print(f"Clock: 3 GHz")
    print(f"L1I Cache: 64KB, 8-way")
    print(f"L1D Cache: 64KB, 8-way")
    print(f"L2 Cache: 512KB, 16-way")
    print("=" * 60)
    
    print("\nStarting simulation...")
    exit_event = m5.simulate()
    
    print("\n" + "=" * 60)
    print("Simulation Complete!")
    print("=" * 60)
    print(f"Exit cause: {exit_event.getCause()}")
    print(f"Simulated ticks: {m5.curTick()}")
    
    print("\n--- Superscalar Performance Metrics ---")
    print("Check m5out/stats.txt for:")
    print("  - system.cpu.ipc: Instructions Per Cycle")
    print("  - system.cpu.numCycles: Total cycles")
    print("  - system.cpu.committedInsts: Committed instructions")
    print("  - system.cpu.iqSquashedInstsIssued: Squashed instructions")
    print("  - system.cpu.rob*: ROB utilization stats")
    print("\nCompare IPC across different issue widths to see scaling.")
    
    return exit_event


def run_comparison(binary_path):
    """
    Run comparison across different issue widths.
    """
    
    issue_widths = [1, 2, 4, 6, 8]
    results = {}
    
    print("\n" + "=" * 60)
    print("SUPERSCALAR COMPARISON STUDY")
    print("=" * 60)
    
    for width in issue_widths:
        print(f"\n>>> Running {width}-wide superscalar configuration...")
        
        # Reset gem5 state
        m5.setOutputDir(f'm5out/superscalar_{width}wide')
        
        system = create_system(width)
        system.workload = SEWorkload.init_compatible(binary_path)
        
        process = Process()
        process.cmd = [binary_path]
        system.cpu.workload = process
        system.cpu.createThreads()
        
        root = Root(full_system=False, system=system)
        m5.instantiate()
        
        exit_event = m5.simulate()
        
        results[width] = {
            'ticks': m5.curTick(),
            'exit_cause': exit_event.getCause()
        }
        
        print(f"    Completed in {m5.curTick()} ticks")
    
    print("\n" + "=" * 60)
    print("COMPARISON RESULTS")
    print("=" * 60)
    print(f"{'Issue Width':<15} {'Ticks':<20} {'Speedup':<15}")
    print("-" * 50)
    
    baseline = results[1]['ticks']
    for width, data in results.items():
        speedup = baseline / data['ticks']
        print(f"{width}-wide{'':<10} {data['ticks']:<20} {speedup:.2f}x")
    
    print("\nDetailed statistics for each configuration saved in m5out/superscalar_*wide/")


def main():
    parser = argparse.ArgumentParser(description='Superscalar gem5 Configuration')
    parser.add_argument('--binary', type=str, 
                        default='workloads/hello_world',
                        help='Path to the binary to simulate')
    parser.add_argument('--issue-width', type=int, 
                        choices=[1, 2, 4, 6, 8],
                        default=4,
                        help='Number of instructions to issue per cycle')
    parser.add_argument('--compare', action='store_true',
                        help='Run comparison across all issue widths')
    args = parser.parse_args()
    
    if not os.path.exists(args.binary):
        print(f"Error: Binary not found at {args.binary}")
        return
    
    if args.compare:
        run_comparison(args.binary)
    else:
        run_simulation(args.binary, args.issue_width)


if __name__ == '__main__':
    main()
