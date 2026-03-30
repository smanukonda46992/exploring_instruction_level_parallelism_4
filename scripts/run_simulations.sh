#!/bin/bash

# ==============================================================================
# Run All gem5 Simulations Script
# ==============================================================================
# This script runs all ILP exploration simulations for the assignment.
#
# Name: Sai Mohan Manukonda
# UC Student ID: 005046992
# Course: Computer Architecture - University of the Cumberlands
# Date: March 2026
# ==============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
GEM5_DIR="${GEM5_DIR:-./gem5}"
GEM5_BIN="$GEM5_DIR/build/X86/gem5.opt"
CONFIG_DIR="./gem5_configs"
WORKLOAD_DIR="./workloads"
RESULTS_DIR="./results"
SCREENSHOTS_DIR="./screenshots"

# Print banner
echo "============================================================"
echo "    ILP Exploration - gem5 Simulation Suite"
echo "    University of the Cumberlands"
echo "============================================================"
echo ""

# Check if gem5 exists
check_gem5() {
    if [ ! -f "$GEM5_BIN" ]; then
        echo -e "${RED}ERROR: gem5 binary not found at $GEM5_BIN${NC}"
        echo ""
        echo "Please install gem5 first:"
        echo "  1. git clone https://github.com/gem5/gem5.git"
        echo "  2. cd gem5"
        echo "  3. scons build/X86/gem5.opt -j\$(nproc)"
        echo ""
        echo "Or set GEM5_DIR environment variable to point to gem5 installation."
        exit 1
    fi
    echo -e "${GREEN}✓ gem5 found at $GEM5_BIN${NC}"
}

# Compile workloads
compile_workloads() {
    echo ""
    echo -e "${BLUE}Compiling workloads...${NC}"
    
    cd "$WORKLOAD_DIR"
    
    # Compile hello world
    if [ ! -f "hello_world" ] || [ "hello_world.c" -nt "hello_world" ]; then
        echo "  Compiling hello_world.c..."
        gcc -static -o hello_world hello_world.c
        echo -e "${GREEN}  ✓ hello_world compiled${NC}"
    else
        echo -e "${YELLOW}  ⟳ hello_world already compiled${NC}"
    fi
    
    # Compile benchmark tests
    if [ ! -f "benchmark_tests" ] || [ "benchmark_tests.c" -nt "benchmark_tests" ]; then
        echo "  Compiling benchmark_tests.c..."
        gcc -static -o benchmark_tests benchmark_tests.c -lm
        echo -e "${GREEN}  ✓ benchmark_tests compiled${NC}"
    else
        echo -e "${YELLOW}  ⟳ benchmark_tests already compiled${NC}"
    fi
    
    cd ..
}

# Create results directory
setup_directories() {
    mkdir -p "$RESULTS_DIR"
    mkdir -p "$SCREENSHOTS_DIR"
    mkdir -p "m5out"
}

# Run basic pipeline simulation
run_basic_pipeline() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Running Basic Pipeline Simulation${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    $GEM5_BIN --outdir=m5out/basic_pipeline \
        $CONFIG_DIR/basic_pipeline.py \
        --binary=$WORKLOAD_DIR/hello_world
    
    echo ""
    echo -e "${GREEN}✓ Basic Pipeline simulation complete${NC}"
    echo "  Results: m5out/basic_pipeline/stats.txt"
}

# Run branch prediction simulations
run_branch_prediction() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Running Branch Prediction Simulations${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    for bp_type in "local" "tournament" "tage"; do
        echo ""
        echo "  Running with $bp_type predictor..."
        
        $GEM5_BIN --outdir=m5out/branch_$bp_type \
            $CONFIG_DIR/branch_prediction.py \
            --binary=$WORKLOAD_DIR/benchmark_tests \
            --bp-type=$bp_type
        
        echo -e "${GREEN}  ✓ $bp_type predictor complete${NC}"
    done
    
    echo ""
    echo -e "${GREEN}✓ All Branch Prediction simulations complete${NC}"
}

# Run superscalar simulations
run_superscalar() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Running Superscalar Simulations${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    for issue_width in 1 2 4 8; do
        echo ""
        echo "  Running ${issue_width}-wide superscalar..."
        
        $GEM5_BIN --outdir=m5out/superscalar_${issue_width}wide \
            $CONFIG_DIR/superscalar.py \
            --binary=$WORKLOAD_DIR/benchmark_tests \
            --issue-width=$issue_width
        
        echo -e "${GREEN}  ✓ ${issue_width}-wide complete${NC}"
    done
    
    echo ""
    echo -e "${GREEN}✓ All Superscalar simulations complete${NC}"
}

# Run SMT simulations
run_smt() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Running SMT Simulations${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    for num_threads in 1 2 4; do
        echo ""
        echo "  Running with $num_threads thread(s)..."
        
        $GEM5_BIN --outdir=m5out/smt_${num_threads}threads \
            $CONFIG_DIR/smt_config.py \
            --binary=$WORKLOAD_DIR/hello_world \
            --num-threads=$num_threads
        
        echo -e "${GREEN}  ✓ ${num_threads} thread(s) complete${NC}"
    done
    
    echo ""
    echo -e "${GREEN}✓ All SMT simulations complete${NC}"
}

# Analyze results
analyze_results() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}Analyzing Results${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    python3 scripts/analyze_results.py
    
    echo ""
    echo -e "${GREEN}✓ Analysis complete${NC}"
    echo "  Results saved to: $RESULTS_DIR/"
}

# Print summary
print_summary() {
    echo ""
    echo "============================================================"
    echo -e "${GREEN}All Simulations Complete!${NC}"
    echo "============================================================"
    echo ""
    echo "Output directories:"
    echo "  - m5out/basic_pipeline/    : Basic pipeline results"
    echo "  - m5out/branch_*/          : Branch prediction results"
    echo "  - m5out/superscalar_*/     : Superscalar results"
    echo "  - m5out/smt_*/             : SMT results"
    echo ""
    echo "Key files to examine:"
    echo "  - stats.txt                : Detailed simulation statistics"
    echo "  - config.ini               : Configuration parameters"
    echo ""
    echo "Documentation:"
    echo "  - results/RESULTS.md       : Formatted results and analysis"
    echo "  - docs/Part1_*.md          : Literature review"
    echo ""
}

# Main execution
main() {
    # Check for gem5
    check_gem5
    
    # Setup
    setup_directories
    compile_workloads
    
    # Run simulations
    run_basic_pipeline
    run_branch_prediction
    run_superscalar
    run_smt
    
    # Analyze
    analyze_results
    
    # Summary
    print_summary
}

# Parse arguments
case "$1" in
    --basic)
        check_gem5
        compile_workloads
        run_basic_pipeline
        ;;
    --branch)
        check_gem5
        compile_workloads
        run_branch_prediction
        ;;
    --superscalar)
        check_gem5
        compile_workloads
        run_superscalar
        ;;
    --smt)
        check_gem5
        compile_workloads
        run_smt
        ;;
    --analyze)
        analyze_results
        ;;
    --help)
        echo "Usage: $0 [option]"
        echo ""
        echo "Options:"
        echo "  --basic       Run only basic pipeline simulation"
        echo "  --branch      Run only branch prediction simulations"
        echo "  --superscalar Run only superscalar simulations"
        echo "  --smt         Run only SMT simulations"
        echo "  --analyze     Run only result analysis"
        echo "  --help        Show this help message"
        echo ""
        echo "Without options, runs all simulations."
        ;;
    *)
        main
        ;;
esac
