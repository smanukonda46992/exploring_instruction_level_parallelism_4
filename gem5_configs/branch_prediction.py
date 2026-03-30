#!/usr/bin/env python3
"""
Branch Prediction Configuration for gem5
=========================================
This configuration compares processor performance with different
branch prediction strategies: none, static, and dynamic (local/tournament).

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

class BranchPredictorConfig:
    """
    Configuration class for different branch predictor types.
    """
    
    @staticmethod
    def get_predictor(bp_type):
        """
        Returns the appropriate branch predictor based on type.
        
        Parameters:
        -----------
        bp_type : str
            Type of branch predictor ('none', 'static', 'local', 'tournament', 'tage')
        
        Returns:
        --------
        BranchPredictor object or None
        """
        
        if bp_type == 'none':
            # No branch prediction - always predict not taken
            return None
            
        elif bp_type == 'static':
            # Static predictor - backward taken, forward not taken
            predictor = StaticBP()
            return predictor
            
        elif bp_type == 'local':
            # Local history predictor (2-bit saturating counter)
            predictor = LocalBP()
            predictor.localPredictorSize = 2048
            predictor.localCtrBits = 2
            return predictor
            
        elif bp_type == 'tournament':
            # Tournament predictor (combines local and global)
            predictor = TournamentBP()
            predictor.localPredictorSize = 2048
            predictor.localCtrBits = 2
            predictor.globalPredictorSize = 8192
            predictor.globalCtrBits = 2
            predictor.choicePredictorSize = 8192
            predictor.choiceCtrBits = 2
            return predictor
            
        elif bp_type == 'tage':
            # TAGE predictor (state-of-the-art)
            predictor = TAGE()
            return predictor
            
        else:
            raise ValueError(f"Unknown branch predictor type: {bp_type}")


def create_system(bp_type='local'):
    """
    Create a system with configurable branch prediction.
    """
    
    system = System()
    
    # Clock domain
    system.clk_domain = SrcClockDomain()
    system.clk_domain.clock = '2GHz'
    system.clk_domain.voltage_domain = VoltageDomain()
    
    # Memory configuration
    system.mem_mode = 'timing'
    system.mem_ranges = [AddrRange('512MB')]
    
    # Create an out-of-order CPU for branch prediction testing
    # MinorCPU is an in-order CPU with detailed pipeline modeling
    # For more accurate branch prediction impact, we use DerivO3CPU
    system.cpu = DerivO3CPU()
    
    # Configure branch predictor
    predictor = BranchPredictorConfig.get_predictor(bp_type)
    if predictor:
        system.cpu.branchPred = predictor
        print(f"Branch Predictor: {bp_type.upper()}")
    else:
        print("Branch Predictor: NONE (always predict not taken)")
    
    # CPU parameters for ILP exploration
    system.cpu.fetchWidth = 4
    system.cpu.decodeWidth = 4
    system.cpu.renameWidth = 4
    system.cpu.dispatchWidth = 4
    system.cpu.issueWidth = 4
    system.cpu.wbWidth = 4
    system.cpu.commitWidth = 4
    
    # ROB and IQ sizes
    system.cpu.numROBEntries = 128
    system.cpu.numIQEntries = 64
    
    # Create L1 caches
    system.cpu.icache = L1ICache(size='32kB', assoc=4)
    system.cpu.dcache = L1DCache(size='32kB', assoc=4)
    
    # Memory bus
    system.membus = SystemXBar()
    
    # Connect caches
    system.cpu.icache.cpu_side = system.cpu.icache_port
    system.cpu.dcache.cpu_side = system.cpu.dcache_port
    system.cpu.icache.mem_side = system.membus.cpu_side_ports
    system.cpu.dcache.mem_side = system.membus.cpu_side_ports
    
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


# Simple cache classes
class L1ICache(Cache):
    """L1 Instruction Cache"""
    assoc = 4
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20

class L1DCache(Cache):
    """L1 Data Cache"""
    assoc = 4
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20


def run_simulation(binary_path, bp_type):
    """
    Run simulation with specified branch predictor.
    """
    
    system = create_system(bp_type)
    
    # Set up workload
    system.workload = SEWorkload.init_compatible(binary_path)
    
    process = Process()
    process.cmd = [binary_path]
    system.cpu.workload = process
    system.cpu.createThreads()
    
    root = Root(full_system=False, system=system)
    m5.instantiate()
    
    print("\n" + "=" * 60)
    print("Branch Prediction Simulation")
    print("=" * 60)
    print(f"Binary: {binary_path}")
    print(f"CPU: DerivO3CPU (Out-of-Order)")
    print(f"Branch Predictor: {bp_type.upper()}")
    print(f"Clock: 2 GHz")
    print("=" * 60)
    
    print("\nStarting simulation...")
    exit_event = m5.simulate()
    
    print("\n" + "=" * 60)
    print("Simulation Complete!")
    print("=" * 60)
    print(f"Exit cause: {exit_event.getCause()}")
    print(f"Simulated ticks: {m5.curTick()}")
    
    print("\n--- Branch Prediction Metrics ---")
    print("Check m5out/stats.txt for detailed statistics including:")
    print("  - branchPred.condPredicted: Conditional branches predicted")
    print("  - branchPred.condIncorrect: Mispredicted branches")
    print("  - branchPred.BTBHits: Branch Target Buffer hits")
    print("  - system.cpu.ipc: Instructions Per Cycle")
    print("\nStatistics saved to: m5out/stats.txt")
    
    return exit_event


def main():
    parser = argparse.ArgumentParser(description='Branch Prediction gem5 Configuration')
    parser.add_argument('--binary', type=str, 
                        default='workloads/hello_world',
                        help='Path to the binary to simulate')
    parser.add_argument('--bp-type', type=str, 
                        choices=['none', 'static', 'local', 'tournament', 'tage'],
                        default='local',
                        help='Type of branch predictor')
    args = parser.parse_args()
    
    if not os.path.exists(args.binary):
        print(f"Error: Binary not found at {args.binary}")
        return
    
    run_simulation(args.binary, args.bp_type)


if __name__ == '__main__':
    main()
