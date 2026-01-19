# Makefile for Graph Coloring Algorithm Testing Framework

CXX = g++
CC = gcc
CXXFLAGS = -std=c++11 -O2 -Wall -Wextra
CFLAGS = -O2 -Wall -Wextra

# Algorithm executables
ALGORITHMS = brute_force_coloring greedy_coloring dsatur_coloring \
             welshpowell_coloring rlf_coloring genetic_coloring

# Utility executables
UTILS = count_results

# Python test generators
TEST_GENERATORS = generate_random_tests.py generate_chordal_tests.py \
                  generate_planar_tests.py generate_sparse_tests.py \
                  generate_bipartite_tests.py generate_complete_tests.py \
                  generate_mycielski_tests.py generate_kneser_tests.py

# Directories
TEST_DIR = tests
OUTPUT_DIR = outputs
SRC_DIR = .

# Default target
all: $(ALGORITHMS) $(UTILS)
	@echo "============================================================"
	@echo "All algorithms and utilities compiled successfully!"
	@echo "============================================================"
	@echo ""
	@echo "Executables created:"
	@echo "  - brute_force_coloring"
	@echo "  - greedy_coloring"
	@echo "  - dsatur_coloring"
	@echo "  - welshpowell_coloring"
	@echo "  - rlf_coloring"
	@echo "  - genetic_coloring"
	@echo "  - count_results"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Generate test graphs: make generate_tests"
	@echo "  2. Run all algorithms:   make run"
	@echo "  3. Count results:        make count"
	@echo ""

# Compile individual algorithms
brute_force_coloring: $(SRC_DIR)/brute_force_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

greedy_coloring: $(SRC_DIR)/greedy_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

dsatur_coloring: $(SRC_DIR)/dsatur_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

welshpowell_coloring: $(SRC_DIR)/welshpowell_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

rlf_coloring: $(SRC_DIR)/rlf_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

genetic_coloring: $(SRC_DIR)/genetic_coloring.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

# Compile utilities
count_results: $(SRC_DIR)/count_results.c
	$(CC) $(CFLAGS) -o $@ $<

# Generate test graphs
generate_tests:
	@echo "Generating test graphs..."
	@mkdir -p $(TEST_DIR)
	@echo "  - Random graphs..."
	@python3 generate_random_tests.py
	@echo "  - Chordal graphs..."
	@python3 generate_chordal_tests.py
	@echo "  - Planar graphs..."
	@python3 generate_planar_tests.py
	@echo "  - Sparse graphs..."
	@python3 generate_sparse_tests.py
	@echo "  - Bipartite graphs..."
	@python3 generate_bipartite_tests.py
	@echo "  - Complete graphs..."
	@python3 generate_complete_tests.py
	@echo "  - Mycielski graphs..."
	@python3 generate_mycielski_tests.py
	@echo "  - Kneser graphs..."
	@python3 generate_kneser_tests.py
	@echo "Test graph generation complete!"

# Run all algorithms
run: $(ALGORITHMS)
	@chmod +x run_tests.sh
	@./run_tests.sh

# Count results
count: count_results
	@./count_results

# Clean executables and output files
clean:
	rm -f $(ALGORITHMS) $(UTILS)
	@echo "Cleaned executables"

# Clean everything including test data and outputs
distclean: clean
	rm -rf $(TEST_DIR) $(OUTPUT_DIR)
	rm -f stats algorithm_results
	@echo "Cleaned all generated files"

# Clean only output files (keep tests)
clean_outputs:
	rm -rf $(OUTPUT_DIR)
	rm -f stats algorithm_results
	@echo "Cleaned output files"

.PHONY: all generate_tests run count clean distclean clean_outputs help