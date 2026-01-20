#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <sys/stat.h>
#include <limits.h>

#define MAX_PATH 512
#define MAX_ALGORITHMS 20
#define MAX_GRAPHS 10000

typedef struct {
    char name[256];
    int total_graphs;
    int optimal_graphs;
    int suboptimal_graphs;
} AlgorithmStats;

int read_chromatic_numbers(const char* filepath, int* chromatic_array, int max_graphs) {
    FILE* fp = fopen(filepath, "r");
    if (!fp) {
        return 0;
    }

    int count = 0;
    char line[1024];
    
    while (fgets(line, sizeof(line), fp) && count < max_graphs) {
        long chromatic;
        if (sscanf(line, "%ld", &chromatic) == 1) {
            chromatic_array[count++] = (int)chromatic;
        }
    }

    fclose(fp);
    return count;
}

void compare_with_reference(const char* algo_file, const char* ref_file, AlgorithmStats* stats) {
    int algo_chromatic[MAX_GRAPHS];
    int ref_chromatic[MAX_GRAPHS];
    
    int algo_count = read_chromatic_numbers(algo_file, algo_chromatic, MAX_GRAPHS);
    int ref_count = read_chromatic_numbers(ref_file, ref_chromatic, MAX_GRAPHS);
    
    if (algo_count == 0 || ref_count == 0) {
        fprintf(stderr, "Warning: Could not read from %s or %s\n", algo_file, ref_file);
        return;
    }

    int min_count = algo_count < ref_count ? algo_count : ref_count;
    
    for (int i = 0; i < min_count; i++) {
        if (algo_chromatic[i] == INT_MAX || algo_chromatic[i] >= 2147483647) {
            continue; // Skip invalid results
        }

        if (algo_chromatic[i] == ref_chromatic[i]) {
            stats->optimal_graphs++;
        } else if (algo_chromatic[i] > ref_chromatic[i]) {
            stats->suboptimal_graphs++;
        }
    }

    // Update total_graphs to be the sum of valid results
    stats->total_graphs = stats->optimal_graphs + stats->suboptimal_graphs;
}

void process_algorithm_directory(const char* algo_dir, const char* refs_dir, AlgorithmStats* stats) {
    DIR* dir = opendir(algo_dir);
    if (!dir) {
        fprintf(stderr, "Warning: Could not open directory %s\n", algo_dir);
        return;
    }

    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        if (strcmp(entry->d_name, ".") == 0 || strcmp(entry->d_name, "..") == 0) {
            continue;
        }

        char algo_filepath[MAX_PATH];
        snprintf(algo_filepath, MAX_PATH, "%s/%s", algo_dir, entry->d_name);

        struct stat st;
        if (stat(algo_filepath, &st) == 0 && S_ISREG(st.st_mode)) {
            char ref_name[256];
            strncpy(ref_name, entry->d_name, sizeof(ref_name) - 1);
            ref_name[sizeof(ref_name) - 1] = '\0';
            
            char* out_pos = strstr(ref_name, ".out");
            if (out_pos) {
                strcpy(out_pos, ".ref");
            }
            
            char ref_filepath[MAX_PATH];
            snprintf(ref_filepath, MAX_PATH, "%s/%s", refs_dir, ref_name);
            
            if (stat(ref_filepath, &st) == 0) {
                compare_with_reference(algo_filepath, ref_filepath, stats);
            }
        }
    }

    closedir(dir);
}

int main() {
    const char* outputs_dir = "outputs";
    const char* refs_dir = "refs";
    AlgorithmStats algorithms[MAX_ALGORITHMS];
    int num_algorithms = 0;

    struct stat st;
    if (stat(refs_dir, &st) != 0 || !S_ISDIR(st.st_mode)) {
        fprintf(stderr, "Error: refs directory not found!\n");
        return 1;
    }

    DIR* dir = opendir(outputs_dir);
    if (!dir) {
        fprintf(stderr, "Error: Could not open outputs directory\n");
        return 1;
    }

    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        if (strcmp(entry->d_name, ".") == 0 || strcmp(entry->d_name, "..") == 0) {
            continue;
        }

        char algo_path[MAX_PATH];
        snprintf(algo_path, MAX_PATH, "%s/%s", outputs_dir, entry->d_name);

        if (stat(algo_path, &st) == 0 && S_ISDIR(st.st_mode)) {
            AlgorithmStats stats = {0};
            strncpy(stats.name, entry->d_name, sizeof(stats.name) - 1);
            stats.name[sizeof(stats.name) - 1] = '\0';

            process_algorithm_directory(algo_path, refs_dir, &stats);

            algorithms[num_algorithms++] = stats;

            if (num_algorithms >= MAX_ALGORITHMS) {
                fprintf(stderr, "Warning: Maximum number of algorithms reached\n");
                break;
            }
        }
    }

    closedir(dir);

    printf("%-25s %8s %10s %12s\n", "Algorithm", "Total", "Optimal", "Suboptimal");
    printf("------------------------------------------------------------\n");

    for (int i = 0; i < num_algorithms; i++) {
        printf("%-25s %8d %10d %12d\n", 
               algorithms[i].name, 
               algorithms[i].total_graphs, 
               algorithms[i].optimal_graphs,
               algorithms[i].suboptimal_graphs);
    }

    return 0;
}