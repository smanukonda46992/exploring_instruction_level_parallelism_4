#!/usr/bin/env python3
"""
Basic Pipeline Configuration for gem5
======================================
This configuration creates a simple 5-stage pipeline processor
(Fetch, Decode, Execute, Memory, Writeback) for ILP exploration.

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

# Add gem5 config path
addToPath('../configs/')

def create_system():
    """
    Create a basic system with a simple 5-stage pipeline processor.
    Uses TimingSimpleCPU which models a basic in-order pipeline.
    """
    
    # Create the system
    system = System()
    
    # Set up clock domain (1 GHz)
    system.clk_domain = SrcClockDomain()
    system.clk_domain.clock = '1GHz'
    system.clk_domain.voltage_domain = VoltageDomain()
    
    # Set up memory mode and ranges
    system.mem_mode = 'timing'  # Use timing mode for accurate simulation
    system.mem_ranges = [AddrRange('512MB')]
    
    # Create a simple in-order CPU (models basic 5-stage pipeline)
    # TimingSimpleCPU provides cycle-accurate timing
    system.cpu = TimingSimpleCPU()
    
    # Create memory bus
    system.membus = SystemXBar()
    
    # Connect CPU ports to memory bus
    system.cpu.icache_port = system.membus.cpu_side_ports
    system.cpu.dcache_port = system.membus.cpu_side_ports
    
    # Create interrupt controller for x86
    system.cpu.createInterruptController()
    system.cpu.interrupts[0].pio = system.membus.mem_side_ports
    system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
    system.cpu.interrupts[0].int_responder = system.membus.mem_side_ports
    
    # Create memory controller
    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR3_1600_8x8()
    system.mem_ctrl.dram.range = system.mem_ranges[0]
    system.mem_ctrl.port = system.membus.mem_side_ports
    
    # Connect system port
    system.system_port = system.membus.cpu_side_ports
    
    return system

def run_simulation(binary_path):
    """
    Run the simulation with the specified binary.
    """
    
    # Create the system
    system = create_system()
    
    # Set up the workload
    system.workload = SEWorkload.init_compatible(binary_path)
    
    # Create the process
    process = Process()
    process.cmd = [binary_path]
    system.cpu.workload = process
    system.cpu.createThreads()
    
    # Instantiate the system
    root = Root(full_system=False, system=system)
    m5.instantiate()
    
    print("=" * 60)
    print("Basic Pipeline Simulation")
    print("=" * 60)
    print(f"Running: {binary_path}")
    print(f"CPU Type: TimingSimpleCPU (In-order, 5-stage pipeline model)")
    print(f"Clock: 1 GHz")
    print(f"Memory: DDR3-1600")
    print("=" * 60)
    
    # Run simulation
    print("\nStarting simulation...")
    exit_event = m5.simulate()
    
    print("\n" + "=" * 60)
    print("Simulation Complete!")
    print("=" * 60)
    print(f"Exit cause: {exit_event.getCause()}")
    print(f"Simulated ticks: {m5.curTick()}")
    
    # Calculate and display key metrics
    stats = system.cpu
    print("\n--- Performance Metrics ---")
    print(f"Simulated instructions: Check m5out/stats.txt")
    print(f"Simulated cycles: Check m5out/stats.txt")
    print("IPC (Instructions Per Cycle): Check m5out/stats.txt")
    print("\nDetailed statistics saved to: m5out/stats.txt")
    
    return exit_event

def main():
    parser = argparse.ArgumentParser(description='Basic Pipeline gem5 Configuration')
    parser.add_argument('--binary', type=str, 
                        default='workloads/hello_world',
                        help='Path to the binary to simulate')
    args = parser.parse_args()
    
    # Verify binary exists
    if not os.path.exists(args.binary):
        print(f"Error: Binary not found at {args.binary}")
        print("Please compile the workload first:")
        print("  gcc -static -o workloads/hello_world workloads/hello_world.c")
        return
    
    run_simulation(args.binary)

if __name__ == '__main__':
    main()
