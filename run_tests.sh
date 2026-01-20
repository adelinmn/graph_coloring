#!/bin/bash

# Script to run graph coloring algorithms on test files
# - Brute force: only on feasible files (≤9 vertices)
# - Greedy, DSATUR, Welsh-Powell, RLF: on all test files
# - Genetic Algorithm: only on smaller files (to keep runtime reasonable)

echo "============================================================"
echo "GRAPH COLORING ALGORITHM EXECUTION"
echo "============================================================"
echo ""

# Check if binaries exist
missing_binaries=0

if [ ! -f "./brute_force_coloring" ]; then
    echo "⚠ Warning: brute_force_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o brute_force_coloring brute_force_coloring.cpp"
    missing_binaries=1
fi

if [ ! -f "./greedy_coloring" ]; then
    echo "⚠ Warning: greedy_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o greedy_coloring greedy_coloring.cpp"
    missing_binaries=1
fi

if [ ! -f "./dsatur_coloring" ]; then
    echo "⚠ Warning: dsatur_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o dsatur_coloring dsatur_coloring.cpp"
    missing_binaries=1
fi

if [ ! -f "./welshpowell_coloring" ]; then
    echo "⚠ Warning: welshpowell_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o welshpowell_coloring welshpowell_coloring.cpp"
    missing_binaries=1
fi

if [ ! -f "./rlf_coloring" ]; then
    echo "⚠ Warning: rlf_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o rlf_coloring rlf_coloring.cpp"
    missing_binaries=1
fi

if [ ! -f "./genetic_coloring" ]; then
    echo "⚠ Warning: genetic_coloring binary not found!"
    echo "  Please compile: g++ -std=c++11 -O2 -o genetic_coloring genetic_coloring.cpp"
    missing_binaries=1
fi

if [ $missing_binaries -eq 1 ]; then
    echo ""
    exit 1
fi

# Create output directories
mkdir -p outputs/brute_force_coloring
mkdir -p outputs/greedy_coloring
mkdir -p outputs/dsatur_coloring
mkdir -p outputs/welshpowell_coloring
mkdir -p outputs/rlf_coloring
mkdir -p outputs/genetic_coloring

echo "============================================================"
echo "PHASE 1: BRUTE FORCE (feasible files only, ≤9 vertices)"
echo "============================================================"
echo ""

# List of feasible test files for brute force (only graphs with ≤9 vertices)
FEASIBLE_FILES=(
    "tests/raw_tests_1_9.in"
    "tests/chord_tests_1_9.in"
    "tests/planar_tests_1_9.in"
    "tests/sparse_tests_1_9.in"
    "tests/bipartite_tests_1_9.in"
    "tests/complete_tests_1_9.in"
)

bf_total=0
bf_successful=0
bf_start_time=$(date +%s%3N)

for input_file in "${FEASIBLE_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    bf_total=$((bf_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/brute_force_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./brute_force_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        bf_successful=$((bf_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

bf_end_time=$(date +%s%3N)
bf_elapsed=$((bf_end_time - bf_start_time))

echo "============================================================"
echo "PHASE 2: GREEDY COLORING (all test files)"
echo "============================================================"
echo ""

# List of all test files for greedy
ALL_TEST_FILES=(
    "tests/raw_tests_1_9.in"
    "tests/raw_tests_10_199.in"
    "tests/raw_tests_200_499.in"
    "tests/raw_tests_500_999.in"
    "tests/chord_tests_1_9.in"
    "tests/chord_tests_10_199.in"
    "tests/chord_tests_200_499.in"
    "tests/chord_tests_500_999.in"
    "tests/planar_tests_1_9.in"
    "tests/planar_tests_10_199.in"
    "tests/planar_tests_200_499.in"
    "tests/planar_tests_500_999.in"
    "tests/sparse_tests_1_9.in"
    "tests/sparse_tests_10_199.in"
    "tests/sparse_tests_200_499.in"
    "tests/sparse_tests_500_999.in"
    "tests/bipartite_tests_1_9.in"
    "tests/bipartite_tests_10_199.in"
    "tests/bipartite_tests_200_499.in"
    "tests/bipartite_tests_500_999.in"
    "tests/complete_tests_1_9.in"
    "tests/complete_tests_10_99.in"
    "tests/complete_tests_100_199.in"
    "tests/complete_tests_200_499.in"
    "tests/mycielski_tests.in"
    "tests/kneser_tests.in"
    "tests/hard_tests.in"
)

greedy_total=0
greedy_successful=0
greedy_start_time=$(date +%s%3N)

for input_file in "${ALL_TEST_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    greedy_total=$((greedy_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/greedy_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./greedy_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        greedy_successful=$((greedy_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

greedy_end_time=$(date +%s%3N)
greedy_elapsed=$((greedy_end_time - greedy_start_time))

echo "============================================================"
echo "PHASE 3: DSATUR COLORING (all test files)"
echo "============================================================"
echo ""

dsatur_total=0
dsatur_successful=0
dsatur_start_time=$(date +%s%3N)

for input_file in "${ALL_TEST_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    dsatur_total=$((dsatur_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/dsatur_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./dsatur_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        dsatur_successful=$((dsatur_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

dsatur_end_time=$(date +%s%3N)
dsatur_elapsed=$((dsatur_end_time - dsatur_start_time))

echo "============================================================"
echo "PHASE 4: WELSH-POWELL COLORING (all test files)"
echo "============================================================"
echo ""

wp_total=0
wp_successful=0
wp_start_time=$(date +%s%3N)

for input_file in "${ALL_TEST_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    wp_total=$((wp_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/welshpowell_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./welshpowell_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        wp_successful=$((wp_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

wp_end_time=$(date +%s%3N)
wp_elapsed=$((wp_end_time - wp_start_time))

echo "============================================================"
echo "PHASE 5: RLF COLORING (all test files)"
echo "============================================================"
echo ""

rlf_total=0
rlf_successful=0
rlf_start_time=$(date +%s%3N)

for input_file in "${ALL_TEST_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    rlf_total=$((rlf_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/rlf_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./rlf_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        rlf_successful=$((rlf_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

rlf_end_time=$(date +%s%3N)
rlf_elapsed=$((rlf_end_time - rlf_start_time))

echo "============================================================"
echo "PHASE 6: GENETIC ALGORITHM (smaller test files only)"
echo "============================================================"
echo ""

# List of smaller test files for genetic algorithm (to keep runtime reasonable)
GENETIC_TEST_FILES=(
    "tests/raw_tests_1_9.in"
    "tests/chord_tests_1_9.in"
    "tests/planar_tests_1_9.in"
    "tests/sparse_tests_1_9.in"
    "tests/bipartite_tests_1_9.in"
    "tests/complete_tests_1_9.in"
    "tests/raw_tests_10_199.in"
    "tests/chord_tests_10_199.in"
    "tests/planar_tests_10_199.in"
    "tests/sparse_tests_10_199.in"
    "tests/bipartite_tests_10_199.in"
)

genetic_total=0
genetic_successful=0
genetic_start_time=$(date +%s%3N)

for input_file in "${GENETIC_TEST_FILES[@]}"; do
    if [ ! -f "$input_file" ]; then
        echo "⚠ Skipping $input_file (file not found)"
        continue
    fi
    
    genetic_total=$((genetic_total + 1))
    
    filename=$(basename "$input_file")
    output_filename="${filename/.in/.out}"
    output_file="outputs/genetic_coloring/${output_filename}"
    
    echo "Processing: $input_file"
    echo "  → Output: $output_file"
    
    ./genetic_coloring "$input_file" "$output_file"
    
    if [ $? -eq 0 ]; then
        genetic_successful=$((genetic_successful + 1))
        echo "  ✓ Success"
    else
        echo "  ✗ Failed"
    fi
    echo ""
done

genetic_end_time=$(date +%s%3N)
genetic_elapsed=$((genetic_end_time - genetic_start_time))

echo "============================================================"
echo "FINAL SUMMARY"
echo "============================================================"
echo ""
echo "BRUTE FORCE:"
echo "  Total files attempted: $bf_total"
echo "  Successful: $bf_successful"
echo "  Failed: $((bf_total - bf_successful))"
echo "  Total time: ${bf_elapsed}ms"
echo "  Output directory: outputs/brute_force_coloring/"
echo ""
echo "GREEDY:"
echo "  Total files attempted: $greedy_total"
echo "  Successful: $greedy_successful"
echo "  Failed: $((greedy_total - greedy_successful))"
echo "  Total time: ${greedy_elapsed}ms"
echo "  Output directory: outputs/greedy_coloring/"
echo ""
echo "DSATUR:"
echo "  Total files attempted: $dsatur_total"
echo "  Successful: $dsatur_successful"
echo "  Failed: $((dsatur_total - dsatur_successful))"
echo "  Total time: ${dsatur_elapsed}ms"
echo "  Output directory: outputs/dsatur_coloring/"
echo ""
echo "WELSH-POWELL:"
echo "  Total files attempted: $wp_total"
echo "  Successful: $wp_successful"
echo "  Failed: $((wp_total - wp_successful))"
echo "  Total time: ${wp_elapsed}ms"
echo "  Output directory: outputs/welshpowell_coloring/"
echo ""
echo "RLF:"
echo "  Total files attempted: $rlf_total"
echo "  Successful: $rlf_successful"
echo "  Failed: $((rlf_total - rlf_successful))"
echo "  Total time: ${rlf_elapsed}ms"
echo "  Output directory: outputs/rlf_coloring/"
echo ""
echo "GENETIC ALGORITHM:"
echo "  Total files attempted: $genetic_total"
echo "  Successful: $genetic_successful"
echo "  Failed: $((genetic_total - genetic_successful))"
echo "  Total time: ${genetic_elapsed}ms"
echo "  Output directory: outputs/genetic_coloring/"
echo ""
echo "============================================================"

# Write statistics to file
STATS_FILE="stats"
echo "GRAPH COLORING ALGORITHM STATISTICS" > $STATS_FILE
echo "Generated: $(date)" >> $STATS_FILE
echo "============================================================" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "ALGORITHM PERFORMANCE SUMMARY" >> $STATS_FILE
echo "============================================================" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "BRUTE FORCE:" >> $STATS_FILE
echo "  Files processed: $bf_total" >> $STATS_FILE
echo "  Successful: $bf_successful" >> $STATS_FILE
echo "  Failed: $((bf_total - bf_successful))" >> $STATS_FILE
echo "  Total execution time: ${bf_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "GREEDY:" >> $STATS_FILE
echo "  Files processed: $greedy_total" >> $STATS_FILE
echo "  Successful: $greedy_successful" >> $STATS_FILE
echo "  Failed: $((greedy_total - greedy_successful))" >> $STATS_FILE
echo "  Total execution time: ${greedy_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "DSATUR:" >> $STATS_FILE
echo "  Files processed: $dsatur_total" >> $STATS_FILE
echo "  Successful: $dsatur_successful" >> $STATS_FILE
echo "  Failed: $((dsatur_total - dsatur_successful))" >> $STATS_FILE
echo "  Total execution time: ${dsatur_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "WELSH-POWELL:" >> $STATS_FILE
echo "  Files processed: $wp_total" >> $STATS_FILE
echo "  Successful: $wp_successful" >> $STATS_FILE
echo "  Failed: $((wp_total - wp_successful))" >> $STATS_FILE
echo "  Total execution time: ${wp_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "RLF:" >> $STATS_FILE
echo "  Files processed: $rlf_total" >> $STATS_FILE
echo "  Successful: $rlf_successful" >> $STATS_FILE
echo "  Failed: $((rlf_total - rlf_successful))" >> $STATS_FILE
echo "  Total execution time: ${rlf_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "GENETIC ALGORITHM:" >> $STATS_FILE
echo "  Files processed: $genetic_total" >> $STATS_FILE
echo "  Successful: $genetic_successful" >> $STATS_FILE
echo "  Failed: $((genetic_total - genetic_successful))" >> $STATS_FILE
echo "  Total execution time: ${genetic_elapsed} milliseconds" >> $STATS_FILE
echo "" >> $STATS_FILE

echo "============================================================" >> $STATS_FILE
echo "TIMING COMPARISON" >> $STATS_FILE
echo "============================================================" >> $STATS_FILE
echo "" >> $STATS_FILE
echo "Algorithm           Time (ms)   Files    Avg Time/File (ms)" >> $STATS_FILE
echo "------------------------------------------------------------" >> $STATS_FILE

if [ $bf_total -gt 0 ]; then
    bf_avg=$((bf_elapsed * 100 / bf_total))
    printf "%-18s  %7d    %5d    %10.2f\n" "Brute Force" $bf_elapsed $bf_total $(echo "scale=2; $bf_elapsed / $bf_total" | bc) >> $STATS_FILE
fi

if [ $greedy_total -gt 0 ]; then
    printf "%-18s  %7d    %5d    %10.2f\n" "Greedy" $greedy_elapsed $greedy_total $(echo "scale=2; $greedy_elapsed / $greedy_total" | bc) >> $STATS_FILE
fi

if [ $dsatur_total -gt 0 ]; then
    printf "%-18s  %7d    %5d    %10.2f\n" "DSATUR" $dsatur_elapsed $dsatur_total $(echo "scale=2; $dsatur_elapsed / $dsatur_total" | bc) >> $STATS_FILE
fi

if [ $wp_total -gt 0 ]; then
    printf "%-18s  %7d    %5d    %10.2f\n" "Welsh-Powell" $wp_elapsed $wp_total $(echo "scale=2; $wp_elapsed / $wp_total" | bc) >> $STATS_FILE
fi

if [ $rlf_total -gt 0 ]; then
    printf "%-18s  %7d    %5d    %10.2f\n" "RLF" $rlf_elapsed $rlf_total $(echo "scale=2; $rlf_elapsed / $rlf_total" | bc) >> $STATS_FILE
fi

if [ $genetic_total -gt 0 ]; then
    printf "%-18s  %7d    %5d    %10.2f\n" "Genetic Algorithm" $genetic_elapsed $genetic_total $(echo "scale=2; $genetic_elapsed / $genetic_total" | bc) >> $STATS_FILE
fi

echo "" >> $STATS_FILE
echo "============================================================" >> $STATS_FILE

echo ""
echo "Statistics saved to: $STATS_FILE"