#!/usr/bin/env python3
"""
SMT (Simultaneous Multithreading) Configuration for gem5
=========================================================
This configuration enables SMT where multiple threads share
processor resources. Explores resource utilization and throughput.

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


class SMTCPU(DerivO3CPU):
    """
    SMT-capable Out-of-Order CPU configuration.
    Supports multiple hardware threads sharing execution resources.
    """
    
    def __init__(self, num_threads=2, **kwargs):
        super().__init__(**kwargs)
        
        # Number of hardware threads
        self.numThreads = num_threads
        
        # Wide pipeline to support multiple threads
        self.fetchWidth = 8
        self.decodeWidth = 8
        self.renameWidth = 8
        self.dispatchWidth = 8
        self.issueWidth = 8
        self.wbWidth = 8
        self.commitWidth = 8
        
        # Larger structures for SMT
        self.numROBEntries = 256
        self.numIQEntries = 128
        self.numPhysIntRegs = 256
        self.numPhysFloatRegs = 256
        
        # Per-thread structures
        self.LQEntries = 64
        self.SQEntries = 64
        
        # SMT-specific settings
        self.smtNumFetchingThreads = num_threads
        self.smtFetchPolicy = 'RoundRobin'  # or 'Branch', 'IQ', 'SingleThread'
        self.smtCommitPolicy = 'RoundRobin'
        self.smtIQPolicy = 'Partitioned'
        self.smtROBPolicy = 'Partitioned'
        
        # Good branch predictor
        self.branchPred = TournamentBP()


class L1ICache(Cache):
    """L1 Instruction Cache - shared among threads"""
    size = '64kB'
    assoc = 8
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 16
    tgts_per_mshr = 20

class L1DCache(Cache):
    """L1 Data Cache - shared among threads"""
    size = '64kB'
    assoc = 8
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 16
    tgts_per_mshr = 20

class L2Cache(Cache):
    """L2 Unified Cache"""
    size = '1MB'
    assoc = 16
    tag_latency = 12
    data_latency = 12
    response_latency = 12
    mshrs = 32
    tgts_per_mshr = 16


def create_system(num_threads=2):
    """
    Create an SMT-enabled system.
    
    Parameters:
    -----------
    num_threads : int
        Number of hardware threads (1, 2, 4)
    """
    
    system = System()
    
    # Clock domain
    system.clk_domain = SrcClockDomain()
    system.clk_domain.clock = '3GHz'
    system.clk_domain.voltage_domain = VoltageDomain()
    
    # Memory configuration
    system.mem_mode = 'timing'
    system.mem_ranges = [AddrRange('2GB')]
    
    # Create SMT CPU
    system.cpu = SMTCPU(num_threads=num_threads)
    
    print(f"\n--- SMT Configuration ---")
    print(f"Hardware Threads: {num_threads}")
    print(f"Fetch Width: {system.cpu.fetchWidth}")
    print(f"Issue Width: {system.cpu.issueWidth}")
    print(f"ROB Entries: {system.cpu.numROBEntries}")
    print(f"SMT Fetch Policy: {system.cpu.smtFetchPolicy}")
    print(f"SMT ROB Policy: {system.cpu.smtROBPolicy}")
    
    # Create cache hierarchy
    system.cpu.icache = L1ICache()
    system.cpu.dcache = L1DCache()
    system.l2cache = L2Cache()
    
    # Create buses
    system.l2bus = L2XBar()
    system.membus = SystemXBar()
    
    # Connect L1 caches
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
    for i in range(num_threads):
        system.cpu.interrupts[i].pio = system.membus.mem_side_ports
        system.cpu.interrupts[i].int_requestor = system.membus.cpu_side_ports
        system.cpu.interrupts[i].int_responder = system.membus.mem_side_ports
    
    # Memory controller
    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR4_2400_16x4()
    system.mem_ctrl.dram.range = system.mem_ranges[0]
    system.mem_ctrl.port = system.membus.mem_side_ports
    
    system.system_port = system.membus.cpu_side_ports
    
    return system


def run_simulation(binary_paths, num_threads):
    """
    Run SMT simulation with multiple threads.
    
    Parameters:
    -----------
    binary_paths : list
        List of paths to binaries for each thread
    num_threads : int
        Number of hardware threads
    """
    
    system = create_system(num_threads)
    
    # Create workloads for each thread
    workloads = []
    for i, binary_path in enumerate(binary_paths[:num_threads]):
        process = Process(pid=100 + i)
        process.cmd = [binary_path]
        workloads.append(process)
    
    # If we have fewer binaries than threads, duplicate
    while len(workloads) < num_threads:
        process = Process(pid=100 + len(workloads))
        process.cmd = [binary_paths[0]]
        workloads.append(process)
    
    system.cpu.workload = workloads
    system.cpu.createThreads()
    
    # System workload
    system.workload = SEWorkload.init_compatible(binary_paths[0])
    
    root = Root(full_system=False, system=system)
    m5.instantiate()
    
    print("\n" + "=" * 60)
    print("SMT (Simultaneous Multithreading) Simulation")
    print("=" * 60)
    print(f"Number of Threads: {num_threads}")
    print(f"CPU: DerivO3CPU (SMT-enabled)")
    print(f"Clock: 3 GHz")
    print("Workloads:")
    for i, wl in enumerate(workloads):
        print(f"  Thread {i}: {wl.cmd[0]}")
    print("=" * 60)
    
    print("\nStarting simulation...")
    exit_event = m5.simulate()
    
    print("\n" + "=" * 60)
    print("Simulation Complete!")
    print("=" * 60)
    print(f"Exit cause: {exit_event.getCause()}")
    print(f"Simulated ticks: {m5.curTick()}")
    
    print("\n--- SMT Performance Metrics ---")
    print("Check m5out/stats.txt for:")
    print("  - system.cpu.ipc_total: Total IPC across all threads")
    print("  - system.cpu.committedInsts::*: Per-thread committed instructions")
    print("  - system.cpu.numCycles: Total cycles")
    print("  - system.cpu.rob_*: ROB utilization statistics")
    print("  - system.cpu.iq.*: Issue queue statistics")
    print("\nResource contention indicators:")
    print("  - system.cpu.iewBlockCycles: Cycles blocked due to contention")
    print("  - system.cpu.rename*: Rename stage statistics")
    
    return exit_event


def run_smt_comparison(binary_path):
    """
    Compare single-thread vs SMT performance.
    """
    
    print("\n" + "=" * 60)
    print("SMT COMPARISON STUDY")
    print("=" * 60)
    
    results = {}
    
    for num_threads in [1, 2, 4]:
        print(f"\n>>> Running with {num_threads} thread(s)...")
        
        m5.setOutputDir(f'm5out/smt_{num_threads}threads')
        
        system = create_system(num_threads)
        
        # Create workloads
        workloads = []
        for i in range(num_threads):
            process = Process(pid=100 + i)
            process.cmd = [binary_path]
            workloads.append(process)
        
        system.cpu.workload = workloads
        system.cpu.createThreads()
        system.workload = SEWorkload.init_compatible(binary_path)
        
        root = Root(full_system=False, system=system)
        m5.instantiate()
        
        exit_event = m5.simulate()
        
        results[num_threads] = {
            'ticks': m5.curTick(),
            'exit_cause': exit_event.getCause()
        }
        
        print(f"    Completed in {m5.curTick()} ticks")
    
    print("\n" + "=" * 60)
    print("SMT COMPARISON RESULTS")
    print("=" * 60)
    print(f"{'Threads':<15} {'Ticks':<20} {'Throughput Gain':<15}")
    print("-" * 50)
    
    baseline = results[1]['ticks']
    for threads, data in results.items():
        # For SMT, we measure throughput improvement
        # More threads completing in similar time = higher throughput
        throughput = threads / (data['ticks'] / baseline)
        print(f"{threads}{'':<13} {data['ticks']:<20} {throughput:.2f}x")
    
    print("\nNote: SMT improves throughput by utilizing idle resources.")
    print("Per-thread latency may increase, but overall system throughput improves.")
    print("\nDetailed statistics saved in m5out/smt_*threads/")


def main():
    parser = argparse.ArgumentParser(description='SMT gem5 Configuration')
    parser.add_argument('--binary', type=str, nargs='+',
                        default=['workloads/hello_world'],
                        help='Path(s) to binary/binaries to simulate')
    parser.add_argument('--num-threads', type=int, 
                        choices=[1, 2, 4],
                        default=2,
                        help='Number of hardware threads')
    parser.add_argument('--compare', action='store_true',
                        help='Run comparison study')
    args = parser.parse_args()
    
    for binary in args.binary:
        if not os.path.exists(binary):
            print(f"Error: Binary not found at {binary}")
            return
    
    if args.compare:
        run_smt_comparison(args.binary[0])
    else:
        run_simulation(args.binary, args.num_threads)


if __name__ == '__main__':
    main()
