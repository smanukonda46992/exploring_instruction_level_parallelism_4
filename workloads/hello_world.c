/**
 * Hello World Program for gem5 Simulation
 * ========================================
 * A simple program to verify gem5 setup and demonstrate
 * basic pipeline execution.
 * 
 * Name: Sai Mohan Manukonda
 * UC Student ID: 005046992
 * Course: Computer Architecture - University of the Cumberlands
 * Date: March 2026
 * 
 * Compile with: gcc -static -o hello_world hello_world.c
 */

#include <stdio.h>

int main() {
    printf("Hello, World from gem5!\n");
    printf("========================================\n");
    printf("ILP Exploration Assignment\n");
    printf("University of the Cumberlands\n");
    printf("========================================\n");
    
    // Simple loop to generate some instructions for analysis
    int sum = 0;
    for (int i = 0; i < 100; i++) {
        sum += i;
    }
    printf("Sum of 0-99: %d\n", sum);
    
    return 0;
}
