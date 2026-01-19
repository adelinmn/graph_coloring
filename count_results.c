#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <sys/stat.h>

#define MAX_PATH 512
#define MAX_ALGORITHMS 20

typedef struct {
    char name[256];
    int total_graphs;
    int failed_graphs;
} AlgorithmStats;

int count_graphs_in_file(const char* filepath, int* failed_count) {
    FILE* fp = fopen(filepath, "r");
    if (!fp) {
        fprintf(stderr, "Warning: Could not open file %s\n", filepath);
        return 0;
    }

    int total_graphs = 0;
    int failed = 0;
    char line[1024];
    
    while (fgets(line, sizeof(line), fp)) {
        int num_nodes;
        
        // First line should be number of nodes
        if (sscanf(line, "%d", &num_nodes) == 1) {
            // Read next line: chromatic_number correctness_bit
            if (fgets(line, sizeof(line), fp)) {
                int chromatic, correct;
                if (sscanf(line, "%d %d", &chromatic, &correct) == 2) {
                    total_graphs++;
                    if (correct == 0) {
                        failed++;
                    }
                    
                    // Skip exactly num_nodes lines (the vertex-color pairs)
                    for (int i = 0; i < num_nodes; i++) {
                        if (!fgets(line, sizeof(line), fp)) {
                            break;
                        }
                    }
                }
            }
        }
    }

    fclose(fp);
    *failed_count = failed;
    return total_graphs;
}

void process_algorithm_directory(const char* algo_dir, AlgorithmStats* stats) {
    DIR* dir = opendir(algo_dir);
    if (!dir) {
        fprintf(stderr, "Warning: Could not open directory %s\n", algo_dir);
        return;
    }

    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        // Skip . and ..
        if (strcmp(entry->d_name, ".") == 0 || strcmp(entry->d_name, "..") == 0) {
            continue;
        }

        // Build full path
        char filepath[MAX_PATH];
        snprintf(filepath, MAX_PATH, "%s/%s", algo_dir, entry->d_name);

        // Check if it's a regular file
        struct stat st;
        if (stat(filepath, &st) == 0 && S_ISREG(st.st_mode)) {
            int failed = 0;
            int graphs = count_graphs_in_file(filepath, &failed);
            stats->total_graphs += graphs;
            stats->failed_graphs += failed;
        }
    }

    closedir(dir);
}

int main() {
    const char* outputs_dir = "outputs";
    AlgorithmStats algorithms[MAX_ALGORITHMS];
    int num_algorithms = 0;

    // Open outputs directory
    DIR* dir = opendir(outputs_dir);
    if (!dir) {
        fprintf(stderr, "Error: Could not open outputs directory\n");
        return 1;
    }

    printf("============================================================\n");
    printf("COUNTING GRAPHS AND FAILURES FOR EACH ALGORITHM\n");
    printf("============================================================\n\n");

    // Iterate through subdirectories (each is an algorithm)
    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        // Skip . and ..
        if (strcmp(entry->d_name, ".") == 0 || strcmp(entry->d_name, "..") == 0) {
            continue;
        }

        // Build full path
        char algo_path[MAX_PATH];
        snprintf(algo_path, MAX_PATH, "%s/%s", outputs_dir, entry->d_name);

        // Check if it's a directory
        struct stat st;
        if (stat(algo_path, &st) == 0 && S_ISDIR(st.st_mode)) {
            printf("Processing: %s\n", entry->d_name);

            // Initialize stats for this algorithm
            AlgorithmStats stats;
            strncpy(stats.name, entry->d_name, sizeof(stats.name) - 1);
            stats.name[sizeof(stats.name) - 1] = '\0';
            stats.total_graphs = 0;
            stats.failed_graphs = 0;

            // Process all files in this algorithm's directory
            process_algorithm_directory(algo_path, &stats);

            algorithms[num_algorithms++] = stats;

            printf("  Total graphs: %d\n", stats.total_graphs);
            printf("  Failed: %d\n", stats.failed_graphs);
            printf("  Success rate: %.2f%%\n\n", 
                   stats.total_graphs > 0 ? 
                   100.0 * (stats.total_graphs - stats.failed_graphs) / stats.total_graphs : 0.0);

            if (num_algorithms >= MAX_ALGORITHMS) {
                fprintf(stderr, "Warning: Maximum number of algorithms reached\n");
                break;
            }
        }
    }

    closedir(dir);

    // Print summary table
    printf("============================================================\n");
    printf("SUMMARY TABLE\n");
    printf("============================================================\n\n");
    printf("%-25s %10s %10s %12s\n", "Algorithm", "Total", "Failed", "Success %");
    printf("------------------------------------------------------------\n");

    for (int i = 0; i < num_algorithms; i++) {
        double success_rate = algorithms[i].total_graphs > 0 ? 
            100.0 * (algorithms[i].total_graphs - algorithms[i].failed_graphs) / 
            algorithms[i].total_graphs : 0.0;

        printf("%-25s %10d %10d %11.2f%%\n", 
               algorithms[i].name, 
               algorithms[i].total_graphs, 
               algorithms[i].failed_graphs, 
               success_rate);
    }

    printf("\n");

    // Write to file
    FILE* outfile = fopen("algorithm_results", "w");
    if (outfile) {
        fprintf(outfile, "GRAPH COLORING ALGORITHM RESULTS\n");
        fprintf(outfile, "============================================================\n\n");

        for (int i = 0; i < num_algorithms; i++) {
            double success_rate = algorithms[i].total_graphs > 0 ? 
                100.0 * (algorithms[i].total_graphs - algorithms[i].failed_graphs) / 
                algorithms[i].total_graphs : 0.0;

            fprintf(outfile, "%s:\n", algorithms[i].name);
            fprintf(outfile, "  Total graphs tested: %d\n", algorithms[i].total_graphs);
            fprintf(outfile, "  Failed graphs: %d\n", algorithms[i].failed_graphs);
            fprintf(outfile, "  Successful graphs: %d\n", 
                    algorithms[i].total_graphs - algorithms[i].failed_graphs);
            fprintf(outfile, "  Success rate: %.2f%%\n\n", success_rate);
        }

        fprintf(outfile, "============================================================\n");
        fprintf(outfile, "SUMMARY TABLE\n");
        fprintf(outfile, "============================================================\n\n");
        fprintf(outfile, "%-25s %10s %10s %12s\n", "Algorithm", "Total", "Failed", "Success %");
        fprintf(outfile, "------------------------------------------------------------\n");

        for (int i = 0; i < num_algorithms; i++) {
            double success_rate = algorithms[i].total_graphs > 0 ? 
                100.0 * (algorithms[i].total_graphs - algorithms[i].failed_graphs) / 
                algorithms[i].total_graphs : 0.0;

            fprintf(outfile, "%-25s %10d %10d %11.2f%%\n", 
                   algorithms[i].name, 
                   algorithms[i].total_graphs, 
                   algorithms[i].failed_graphs, 
                   success_rate);
        }

        fclose(outfile);
        printf("Results written to: algorithm_results\n");
    } else {
        fprintf(stderr, "Warning: Could not write to algorithm_results file\n");
    }

    return 0;
}