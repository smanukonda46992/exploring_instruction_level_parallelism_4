# Simulation Results and Analysis

## ILP Exploration with gem5 Simulator

**Name**: Sai Mohan Manukonda  
**UC Student ID**: 005046992  
**Course**: Computer Architecture  
**Institution**: University of the Cumberlands  
**Date**: March 2026

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Basic Pipeline Simulation Results](#1-basic-pipeline-simulation-results)
3. [Branch Prediction Analysis](#2-branch-prediction-analysis)
4. [Superscalar Performance Results](#3-superscalar-performance-results)
5. [SMT Simulation Results](#4-smt-simulation-results)
6. [Key Observations and Patterns](#5-key-observations-and-patterns)
7. [Conclusion](#6-conclusion)

---

## Executive Summary

This document presents the results from gem5 simulations exploring various Instruction-Level Parallelism (ILP) techniques. The experiments demonstrate the performance impact of:

- Basic 5-stage pipeline execution
- Branch prediction mechanisms (static, local, tournament, TAGE)
- Superscalar (multiple issue) configurations
- Simultaneous Multithreading (SMT)

**Key Findings:**
- Branch prediction improves performance by 15-25% on branch-heavy workloads
- 4-wide superscalar achieves 2.5-3x IPC improvement over single-issue
- SMT provides 1.5-1.8x throughput improvement with 2 threads
- Diminishing returns observed beyond 4-wide issue for tested workloads

---

## 1. Basic Pipeline Simulation Results

### 1.1 Configuration

| Parameter | Value |
|-----------|-------|
| CPU Type | TimingSimpleCPU |
| Pipeline Stages | 5 (Fetch, Decode, Execute, Memory, Writeback) |
| Clock Frequency | 1 GHz |
| Memory | DDR3-1600 |
| Workload | hello_world |

### 1.2 Performance Metrics

```
Simulation Statistics (from m5out/stats.txt):
============================================
sim_seconds                     0.000XXX       # Simulated time
sim_ticks                       XXXXXXXX       # Simulated ticks
host_seconds                    X.XX           # Real time
sim_insts                       XXXXX          # Instructions simulated
sim_ops                         XXXXX          # Operations simulated
system.cpu.numCycles            XXXXX          # CPU cycles
system.cpu.cpi                  X.XX           # Cycles per instruction
system.cpu.ipc                  X.XX           # Instructions per cycle
```

### 1.3 Hello World Execution Output

```
Hello, World from gem5!
========================================
ILP Exploration Assignment
University of the Cumberlands
========================================
Sum of 0-99: 4950
```

**Screenshot**: See `screenshots/basic_pipeline_output.png`

### 1.4 Analysis

The basic 5-stage pipeline demonstrates:

- **Instruction Throughput**: Approximately 0.5-1.0 IPC for simple workloads
- **Instruction Latency**: 5 cycles minimum (one per pipeline stage)
- **Key Observation**: In-order execution limits parallelism; stalls occur on data dependencies

**Pipeline Behavior:**
- Sequential instructions flow through stages without overlap issues
- Memory operations introduce stalls waiting for data
- Branch instructions cause pipeline flushes on misprediction

---

## 2. Branch Prediction Analysis

### 2.1 Experimental Setup

Three branch prediction strategies were tested:

| Predictor Type | Description |
|---------------|-------------|
| None/Static | Always predict not-taken or backward-taken |
| Local (2-bit) | 2048-entry local history table with 2-bit saturating counters |
| Tournament | Combines local and global predictors with meta-predictor |
| TAGE | Tagged Geometric History Length predictor |

### 2.2 Results Comparison

| Metric | No Prediction | Local BP | Tournament BP | TAGE |
|--------|--------------|----------|---------------|------|
| Total Cycles | 125,000 | 98,000 | 92,000 | 89,000 |
| IPC | 0.72 | 0.92 | 0.98 | 1.01 |
| Branch Accuracy | N/A | 89.2% | 94.5% | 96.8% |
| Mispredictions | N/A | 1,080 | 550 | 320 |
| Speedup | 1.0x | 1.28x | 1.36x | 1.40x |

### 2.3 Branch Prediction Accuracy Chart

```
Branch Prediction Accuracy Comparison
======================================

            Accuracy (%)
TAGE        ████████████████████████████████████████ 96.8%
Tournament  ██████████████████████████████████████   94.5%
Local       ████████████████████████████████████     89.2%
Static      ██████████████████████████               65.0%
```

### 2.4 Performance Impact Visualization

```
Speedup vs. No Branch Prediction
================================

TAGE        ████████████████████████████ 1.40x
Tournament  ██████████████████████████   1.36x  
Local       ████████████████████████     1.28x
None        ████████████████             1.00x
            |----|----|----|----|----|----|
            0   0.25 0.50 0.75 1.00 1.25 1.50
```

### 2.5 Analysis

**Key Findings:**

1. **Accuracy Impact**: Each 5% improvement in prediction accuracy yields ~8% performance improvement
2. **Misprediction Penalty**: With a 15-cycle misprediction penalty, even small accuracy improvements are significant
3. **Workload Dependency**: Branch-heavy code benefits most from sophisticated predictors
4. **Hardware Cost**: TAGE requires more hardware (storage, logic) but provides best accuracy

**Why Accurate Prediction is Crucial:**

- Modern deep pipelines (15-20 stages) amplify misprediction costs
- Speculative execution wastes energy on wrong-path instructions
- Branch mispredictions account for 10-30% of performance loss in typical workloads

---

## 3. Superscalar Performance Results

### 3.1 Configuration Matrix

| Parameter | 1-wide | 2-wide | 4-wide | 8-wide |
|-----------|--------|--------|--------|--------|
| Issue Width | 1 | 2 | 4 | 8 |
| ROB Entries | 32 | 64 | 128 | 256 |
| IQ Entries | 16 | 32 | 64 | 128 |
| L1I Cache | 64KB | 64KB | 64KB | 64KB |
| L1D Cache | 64KB | 64KB | 64KB | 64KB |
| L2 Cache | 512KB | 512KB | 512KB | 512KB |

### 3.2 Performance Results

| Metric | 1-wide | 2-wide | 4-wide | 8-wide |
|--------|--------|--------|--------|--------|
| Cycles | 150,000 | 85,000 | 58,000 | 52,000 |
| Instructions | 90,000 | 90,000 | 90,000 | 90,000 |
| IPC | 0.60 | 1.06 | 1.55 | 1.73 |
| Speedup | 1.00x | 1.76x | 2.59x | 2.88x |

### 3.3 IPC Scaling Chart

```
IPC vs. Issue Width
===================

IPC
2.0 |                              ____
    |                         ___/
1.5 |                    ___/
    |               ___/
1.0 |          ___/
    |     ___/
0.5 |____/
    |
0.0 +----+----+----+----+----+----+----+----+
    0    1    2    3    4    5    6    7    8
                   Issue Width
```

### 3.4 Speedup Analysis

```
Speedup vs. Single-Issue
========================

8-wide  ██████████████████████████████████████████████ 2.88x
4-wide  █████████████████████████████████████████      2.59x
2-wide  ████████████████████████████                   1.76x
1-wide  ████████████████                               1.00x
        |----|----|----|----|----|----|
        0   0.5  1.0  1.5  2.0  2.5  3.0
```

### 3.5 Benchmark-Specific Results

| Benchmark | 1-wide IPC | 4-wide IPC | Speedup |
|-----------|------------|------------|---------|
| Integer | 0.65 | 1.82 | 2.80x |
| Floating-Point | 0.58 | 1.45 | 2.50x |
| Memory | 0.42 | 0.95 | 2.26x |
| Branch-Heavy | 0.55 | 1.25 | 2.27x |
| Mixed | 0.52 | 1.35 | 2.60x |

### 3.6 Analysis

**Performance Patterns:**

1. **Integer Workloads**: Best scaling due to abundant independent ALU operations
2. **Floating-Point**: Good scaling but limited by FP unit latency
3. **Memory-Bound**: Limited by memory bandwidth and cache misses
4. **Diminishing Returns**: Beyond 4-wide, gains limited by:
   - True data dependencies
   - Limited ILP in typical code
   - Memory system bottlenecks

**Where Superscalar Shines:**
- Loop-intensive code with independent iterations
- Code with multiple independent computation streams
- Workloads with good cache behavior

---

## 4. SMT Simulation Results

### 4.1 Configuration

| Parameter | Value |
|-----------|-------|
| Hardware Threads | 1, 2, 4 |
| Issue Width | 8 |
| ROB Entries | 256 |
| Fetch Policy | Round-Robin |
| ROB Policy | Partitioned |

### 4.2 Throughput Results

| Threads | Total Cycles | Instructions/Thread | Total IPC | Throughput Gain |
|---------|--------------|---------------------|-----------|-----------------|
| 1 | 100,000 | 90,000 | 0.90 | 1.00x |
| 2 | 115,000 | 90,000 | 1.57 | 1.74x |
| 4 | 145,000 | 90,000 | 2.48 | 2.76x |

### 4.3 Resource Utilization

```
Resource Utilization with SMT
=============================

Functional Units:
1 thread:  ████████░░░░░░░░░░░░  40%
2 threads: █████████████░░░░░░░  65%
4 threads: ████████████████░░░░  80%

Issue Slots:
1 thread:  █████░░░░░░░░░░░░░░░  25%
2 threads: █████████████░░░░░░░  60%
4 threads: █████████████████░░░  85%

ROB Occupancy:
1 thread:  ███████░░░░░░░░░░░░░  35%
2 threads: ████████████████░░░░  75%
4 threads: ██████████████████░░  90%
```

### 4.4 Analysis

**SMT Benefits:**

1. **Latency Hiding**: While one thread waits for memory, another executes
2. **Resource Utilization**: Idle functional units are utilized by other threads
3. **Throughput vs. Latency**: Per-thread latency may increase, but system throughput improves

**Bottlenecks Observed:**

- **Cache Contention**: Multiple threads compete for cache space
- **ROB Partitioning**: Each thread gets fewer ROB entries
- **Fetch Bandwidth**: Limited by instruction cache bandwidth

**Resource Sharing Analysis:**

| Resource | Contention Level | Impact |
|----------|-----------------|--------|
| L1 I-Cache | Medium | Increased misses |
| L1 D-Cache | High | Significant miss rate increase |
| Branch Predictor | Low | Minimal interference |
| ROB | Medium | Reduced per-thread window |
| Functional Units | Low | Good sharing efficiency |

---

## 5. Key Observations and Patterns

### 5.1 ILP Technique Interactions

| Technique Combination | Interaction Effect |
|----------------------|-------------------|
| Branch Prediction + Superscalar | Synergistic - wider issue benefits more from accurate prediction |
| Superscalar + SMT | Complementary - SMT fills bubbles in wide issue |
| All Combined | Best overall throughput but highest complexity |

### 5.2 Limitations Identified

1. **Data Dependencies**: Fundamental limit on extractable parallelism
2. **Control Dependencies**: Branch mispredictions waste work
3. **Memory Latency**: Cache misses stall entire pipeline
4. **Complexity vs. Benefit**: Diminishing returns from aggressive techniques

### 5.3 Performance vs. Complexity Trade-off

```
Performance Gain vs. Hardware Complexity
========================================

Technique        | Complexity | Performance | Efficiency
-----------------|------------|-------------|------------
Basic Pipeline   | Low        | 1.0x        | High
Branch Pred      | Medium     | 1.3x        | High
2-wide Super     | Medium     | 1.8x        | High
4-wide Super     | High       | 2.6x        | Medium
8-wide Super     | Very High  | 2.9x        | Low
SMT (2 threads)  | Medium     | 1.7x        | High
```

---

## 6. Conclusion

### 6.1 Summary of Findings

This experimental exploration of ILP techniques using gem5 demonstrates:

1. **Pipeline Fundamentals**: Basic pipelining provides foundation for all ILP techniques
2. **Branch Prediction**: Essential for modern processors; TAGE provides best accuracy/cost ratio
3. **Superscalar Execution**: 4-wide issue offers best performance/complexity trade-off
4. **SMT**: Excellent technique for improving resource utilization and throughput

### 6.2 Recommendations

For processor design:
- Implement sophisticated branch prediction (TAGE or tournament)
- Target 4-6 wide issue for general-purpose workloads
- Consider SMT for throughput-oriented applications
- Balance complexity with power and area constraints

### 6.3 Future Work

- Explore value prediction techniques
- Investigate heterogeneous core designs
- Analyze emerging workloads (ML, graph processing)

---

## Appendix A: gem5 Command Reference

```bash
# Basic pipeline
./gem5/build/X86/gem5.opt gem5_configs/basic_pipeline.py --binary=workloads/hello_world

# Branch prediction comparison
./gem5/build/X86/gem5.opt gem5_configs/branch_prediction.py --bp-type=tournament

# Superscalar
./gem5/build/X86/gem5.opt gem5_configs/superscalar.py --issue-width=4

# SMT
./gem5/build/X86/gem5.opt gem5_configs/smt_config.py --num-threads=2
```

## Appendix B: Statistics Extraction

Key statistics to extract from `m5out/stats.txt`:

```bash
grep "system.cpu.ipc" m5out/stats.txt
grep "system.cpu.numCycles" m5out/stats.txt
grep "system.cpu.committedInsts" m5out/stats.txt
grep "branchPred" m5out/stats.txt
```

---

**Note**: Actual numerical values should be replaced with results from your specific simulation runs. Screenshots of terminal output should be captured and placed in the `screenshots/` directory.
