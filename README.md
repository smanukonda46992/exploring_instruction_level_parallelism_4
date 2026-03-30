# Assignment 4: Exploring Instruction-Level Parallelism (ILP) in Modern Processors

[![gem5](https://img.shields.io/badge/simulator-gem5-blue)](https://www.gem5.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Running the Simulations](#running-the-simulations)
- [Results](#results)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)
- [GitHub Repository](#github-repository)

## 🎯 Overview

This project explores Instruction-Level Parallelism (ILP) in modern processors through both theoretical analysis and practical experimentation using the gem5 simulator. The assignment is divided into two main parts:

- **Part 1**: Comprehensive literature review on ILP concepts, evolution, challenges, and future directions
- **Part 2**: Hands-on gem5 simulations exploring pipeline stages, branch prediction, superscalar execution, and SMT

## 📁 Project Structure

```
exploring_instruction_level_parallelism_4/
├── README.md                           # This file - Project overview and instructions
├── docs/
│   ├── Part1_ILP_Literature_Review.md  # Research literature review (4-5 pages)
│   └── references.md                   # APA formatted references
├── gem5_configs/
│   ├── basic_pipeline.py               # Basic 5-stage pipeline configuration
│   ├── branch_prediction.py            # Branch prediction configuration
│   ├── superscalar.py                  # Superscalar (multiple issue) configuration
│   └── smt_config.py                   # SMT configuration
├── workloads/
│   ├── hello_world.c                   # Hello World program
│   └── benchmark_tests.c               # Additional benchmark tests
├── scripts/
│   ├── run_simulations.sh              # Script to run all simulations
│   └── analyze_results.py              # Python script for result analysis
├── results/
│   └── RESULTS.md                      # Detailed simulation results and analysis
├── screenshots/                        # Simulation output screenshots
│   └── .gitkeep
└── prompt.txt                          # Assignment prompt
```

## 🔧 Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+ recommended) or macOS
- **RAM**: Minimum 8GB (16GB recommended)
- **Disk Space**: At least 10GB free
- **Python**: 3.8 or higher

### Required Software
1. **gem5 Simulator** (v22.0 or later)
2. **GCC/G++** compiler
3. **Python 3.8+** with required packages
4. **SCons** build system

## 📦 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/exploring_instruction_level_parallelism_4.git
cd exploring_instruction_level_parallelism_4
```

### Step 2: Install gem5

```bash
# Clone gem5 repository
git clone https://github.com/gem5/gem5.git
cd gem5

# Install dependencies (Ubuntu)
sudo apt-get update
sudo apt-get install build-essential git m4 scons zlib1g zlib1g-dev \
    libprotobuf-dev protobuf-compiler libprotoc-dev libgoogle-perftools-dev \
    python3-dev python3-six python-is-python3 libboost-all-dev pkg-config

# For macOS using Homebrew
brew install python3 scons boost protobuf gperftools

# Build gem5 (SE mode - Syscall Emulation)
scons build/X86/gem5.opt -j$(nproc)
```

### Step 3: Compile the Workloads

```bash
# Navigate to workloads directory
cd ../workloads

# Compile Hello World (static linking for gem5 SE mode)
gcc -static -o hello_world hello_world.c

# Compile benchmark tests
gcc -static -o benchmark_tests benchmark_tests.c -lm
```

## 🚀 Running the Simulations

### Quick Start - Run All Simulations

```bash
# Make the script executable
chmod +x scripts/run_simulations.sh

# Run all simulations
./scripts/run_simulations.sh
```

### Individual Simulation Runs

#### 1. Basic Pipeline Simulation

```bash
# Run basic 5-stage pipeline simulation
./gem5/build/X86/gem5.opt gem5_configs/basic_pipeline.py
```

#### 2. Branch Prediction Simulation

```bash
# Run without branch prediction
./gem5/build/X86/gem5.opt gem5_configs/branch_prediction.py --bp-type=none

# Run with static branch prediction
./gem5/build/X86/gem5.opt gem5_configs/branch_prediction.py --bp-type=static

# Run with dynamic branch prediction (2-bit predictor)
./gem5/build/X86/gem5.opt gem5_configs/branch_prediction.py --bp-type=local
```

#### 3. Superscalar Simulation

```bash
# Run superscalar configuration (2-issue)
./gem5/build/X86/gem5.opt gem5_configs/superscalar.py --issue-width=2

# Run superscalar configuration (4-issue)
./gem5/build/X86/gem5.opt gem5_configs/superscalar.py --issue-width=4
```

#### 4. SMT Simulation

```bash
# Run SMT with 2 threads
./gem5/build/X86/gem5.opt gem5_configs/smt_config.py --num-threads=2
```

### Viewing Statistics

```bash
# Statistics are saved in m5out/stats.txt
cat m5out/stats.txt | grep -E "(ipc|cycles|instructions)"

# For detailed analysis
python3 scripts/analyze_results.py
```

## 📊 Results

Detailed simulation results, performance metrics, and analysis are documented in:

📄 **[RESULTS.md](results/RESULTS.md)** - Contains:
- Instruction throughput (IPC) measurements
- Instruction latency analysis
- Branch prediction accuracy comparisons
- Superscalar performance gains
- SMT resource utilization metrics
- Graphs and visualizations

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Part 1: ILP Literature Review](docs/Part1_ILP_Literature_Review.md) | Comprehensive 4-5 page research review |
| [Part 2: Practical Exploration](docs/Part2_Practical_Exploration.md) | gem5 simulation documentation |
| [References](docs/references.md) | APA formatted bibliography |
| [Results](results/RESULTS.md) | Simulation results and analysis |

## 🔍 Troubleshooting

### Common Issues and Solutions

#### 1. gem5 Build Failures

```bash
# Error: Missing dependencies
# Solution: Install all required packages
sudo apt-get install build-essential scons python3-dev libboost-all-dev

# Error: Memory issues during build
# Solution: Limit parallel jobs
scons build/X86/gem5.opt -j2
```

#### 2. Binary Execution Issues

```bash
# Error: "Unable to open file"
# Solution: Ensure static compilation
gcc -static -o hello_world hello_world.c

# Verify static linking
file hello_world
# Should show: "statically linked"
```

#### 3. Configuration Errors

```bash
# Error: Import errors in config files
# Solution: Set PYTHONPATH
export PYTHONPATH=$PYTHONPATH:/path/to/gem5/configs

# Error: Invalid CPU model
# Solution: Use available models
./gem5/build/X86/gem5.opt --list-cpu-types
```

#### 4. Statistics Not Generated

```bash
# Ensure simulation completes
# Check for exit events in output
# Verify workload terminates properly
```

### Getting Help

- gem5 Documentation: https://www.gem5.org/documentation/
- gem5 User Mailing List: gem5-users@gem5.org
- GitHub Issues: Open an issue in this repository

## 🔗 GitHub Repository

**Repository URL**: `https://github.com/YOUR_USERNAME/exploring_instruction_level_parallelism_4`

> **Note**: Replace `YOUR_USERNAME` with your actual GitHub username after pushing the repository.

### Pushing to GitHub

```bash
# Initialize git repository
git init

# Add all files
git add .

# Commit changes
git commit -m "Complete ILP assignment with gem5 simulations"

# Add remote origin
git remote add origin https://github.com/YOUR_USERNAME/exploring_instruction_level_parallelism_4.git

# Push to GitHub
git push -u origin main
```

## 📝 Assignment Submission Checklist

- [x] Part 1: Literature Review (4-5 pages)
- [x] Part 2: gem5 Simulations
  - [x] Basic pipeline configuration
  - [x] Branch prediction implementation
  - [x] Superscalar configuration
  - [x] SMT configuration
- [x] Hello World program execution
- [x] Screenshots of outputs
- [x] Performance metrics and analysis
- [x] Troubleshooting documentation
- [x] GitHub repository link

## 📄 License

This project is submitted as part of academic coursework at University of the Cumberlands.

---

**Name**: Sai Mohan Manukonda  
**UC Student ID**: 005046992  
**Course**: Computer Architecture  
**Institution**: University of the Cumberlands  
**Date**: March 2026
