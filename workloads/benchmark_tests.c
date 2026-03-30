/**
 * Benchmark Tests for ILP Exploration
 * ====================================
 * Various test programs to exercise different instruction types
 * and demonstrate ILP techniques.
 * 
 * Name: Sai Mohan Manukonda
 * UC Student ID: 005046992
 * Course: Computer Architecture - University of the Cumberlands
 * Date: March 2026
 * 
 * Compile with: gcc -static -o benchmark_tests benchmark_tests.c -lm
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define ARRAY_SIZE 1000
#define ITERATIONS 100

/* ===========================================
 * Benchmark 1: Integer Operations
 * Tests ALU operations and data dependencies
 * =========================================== */
long integer_benchmark() {
    long a = 1, b = 2, c = 3, d = 4;
    long result = 0;
    
    for (int i = 0; i < ITERATIONS * 100; i++) {
        // Independent operations (high ILP potential)
        a = a + 1;
        b = b + 2;
        c = c + 3;
        d = d + 4;
        
        // Dependent operations (low ILP potential)
        result = a + b;
        result = result + c;
        result = result + d;
        result = result * 2;
    }
    
    return result;
}

/* ===========================================
 * Benchmark 2: Floating-Point Operations
 * Tests FP units and latency hiding
 * =========================================== */
double floating_point_benchmark() {
    double x = 1.5, y = 2.5, z = 3.5;
    double result = 0.0;
    
    for (int i = 0; i < ITERATIONS * 10; i++) {
        // FP multiply-add chain
        result = x * y + z;
        x = result * 0.99;
        y = result * 1.01;
        z = result * 0.5;
        
        // Square root (high latency)
        if (result > 0) {
            result = sqrt(result);
        }
    }
    
    return result;
}

/* ===========================================
 * Benchmark 3: Memory Operations
 * Tests load-store units and memory hierarchy
 * =========================================== */
int memory_benchmark() {
    int array[ARRAY_SIZE];
    int sum = 0;
    
    // Initialize array
    for (int i = 0; i < ARRAY_SIZE; i++) {
        array[i] = i;
    }
    
    // Sequential access pattern (good for prefetching)
    for (int iter = 0; iter < ITERATIONS; iter++) {
        for (int i = 0; i < ARRAY_SIZE; i++) {
            sum += array[i];
        }
    }
    
    // Strided access pattern
    for (int iter = 0; iter < ITERATIONS / 10; iter++) {
        for (int i = 0; i < ARRAY_SIZE; i += 8) {
            sum += array[i];
        }
    }
    
    return sum;
}

/* ===========================================
 * Benchmark 4: Branch-Heavy Code
 * Tests branch prediction effectiveness
 * =========================================== */
int branch_benchmark() {
    int count = 0;
    int array[ARRAY_SIZE];
    
    // Initialize with predictable pattern
    for (int i = 0; i < ARRAY_SIZE; i++) {
        array[i] = i % 4;
    }
    
    // Predictable branches
    for (int iter = 0; iter < ITERATIONS; iter++) {
        for (int i = 0; i < ARRAY_SIZE; i++) {
            if (array[i] == 0) {
                count++;
            } else if (array[i] == 1) {
                count += 2;
            } else if (array[i] == 2) {
                count += 3;
            } else {
                count += 4;
            }
        }
    }
    
    // Random pattern (harder to predict)
    srand(42);
    for (int i = 0; i < ARRAY_SIZE; i++) {
        array[i] = rand() % 4;
    }
    
    for (int iter = 0; iter < ITERATIONS / 2; iter++) {
        for (int i = 0; i < ARRAY_SIZE; i++) {
            if (array[i] == 0) {
                count++;
            } else if (array[i] == 1) {
                count += 2;
            } else if (array[i] == 2) {
                count += 3;
            } else {
                count += 4;
            }
        }
    }
    
    return count;
}

/* ===========================================
 * Benchmark 5: Mixed Workload
 * Combines different instruction types
 * =========================================== */
double mixed_benchmark() {
    int int_result = 0;
    double fp_result = 0.0;
    int array[ARRAY_SIZE];
    
    // Initialize
    for (int i = 0; i < ARRAY_SIZE; i++) {
        array[i] = i;
    }
    
    for (int iter = 0; iter < ITERATIONS; iter++) {
        // Integer operations
        for (int i = 0; i < ARRAY_SIZE; i++) {
            int_result += array[i] * 2;
        }
        
        // Floating-point operations
        fp_result += (double)int_result * 0.001;
        fp_result = fp_result * 1.001;
        
        // Branch
        if (int_result > 1000000) {
            int_result = int_result / 2;
        }
    }
    
    return fp_result + int_result;
}

/* ===========================================
 * Benchmark 6: Loop Unrolling Test
 * Demonstrates ILP benefits from unrolling
 * =========================================== */
int loop_unroll_benchmark() {
    int array[ARRAY_SIZE];
    int sum = 0;
    
    // Initialize
    for (int i = 0; i < ARRAY_SIZE; i++) {
        array[i] = i;
    }
    
    // Standard loop
    for (int i = 0; i < ARRAY_SIZE; i++) {
        sum += array[i];
    }
    
    // Manually unrolled loop (4x)
    int sum2 = 0;
    for (int i = 0; i < ARRAY_SIZE; i += 4) {
        sum2 += array[i];
        sum2 += array[i + 1];
        sum2 += array[i + 2];
        sum2 += array[i + 3];
    }
    
    return sum + sum2;
}

/* ===========================================
 * Main Function - Run All Benchmarks
 * =========================================== */
int main() {
    printf("========================================\n");
    printf("ILP Benchmark Suite\n");
    printf("University of the Cumberlands\n");
    printf("========================================\n\n");
    
    printf("Running benchmarks...\n\n");
    
    // Run each benchmark
    printf("1. Integer Benchmark: ");
    long int_result = integer_benchmark();
    printf("Result = %ld\n", int_result);
    
    printf("2. Floating-Point Benchmark: ");
    double fp_result = floating_point_benchmark();
    printf("Result = %.6f\n", fp_result);
    
    printf("3. Memory Benchmark: ");
    int mem_result = memory_benchmark();
    printf("Result = %d\n", mem_result);
    
    printf("4. Branch Benchmark: ");
    int branch_result = branch_benchmark();
    printf("Result = %d\n", branch_result);
    
    printf("5. Mixed Benchmark: ");
    double mixed_result = mixed_benchmark();
    printf("Result = %.2f\n", mixed_result);
    
    printf("6. Loop Unroll Benchmark: ");
    int unroll_result = loop_unroll_benchmark();
    printf("Result = %d\n", unroll_result);
    
    printf("\n========================================\n");
    printf("All benchmarks completed!\n");
    printf("========================================\n");
    
    return 0;
}
