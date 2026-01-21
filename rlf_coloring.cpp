#include <iostream>
#include <fstream>
#include <vector>
#include <sstream>
#include <string>
#include <climits>
#include <algorithm>
#include <random>
#include <ctime>
#include <chrono>

#include "timing.h"
#include "graph_type.h"

using namespace std;

class Graph {
private:
    int numVertices;
    vector<vector<int>> adj;
    vector<int> colors;

    long long edgeCount = 0;
    
    // Genetic Algorithm parameters
    const int POPULATION_SIZE = 100;
    const int MAX_GENERATIONS = 500;
    const double MUTATION_RATE = 0.1;
    const double CROSSOVER_RATE = 0.8;
    
    mt19937 rng;

    bool isColoringCorrect() {
        // Check if the coloring is valid (no adjacent vertices have same color)
        for (int u = 0; u < numVertices; u++) {
            for (int v : adj[u]) {
                if (colors[u] == colors[v]) {
                    return false;
                }
            }
        }
        return true;
    }

    int countConflicts(const vector<int>& coloring) {
        // Count number of edges with both endpoints same color
        int conflicts = 0;
        for (int u = 0; u < numVertices; u++) {
            for (int v : adj[u]) {
                if (u < v && coloring[u] == coloring[v]) {
                    conflicts++;
                }
            }
        }
        return conflicts;
    }

    int getNumColors(const vector<int>& coloring) {
        int maxColor = -1;
        for (int color : coloring) {
            maxColor = max(maxColor, color);
        }
        return maxColor + 1;
    }

    double fitness(const vector<int>& coloring) {
        // Fitness = prioritize fewer conflicts, then fewer colors
        int conflicts = countConflicts(coloring);
        int numColors = getNumColors(coloring);
        
        // If no conflicts, fitness is based on number of colors (lower is better)
        // If conflicts exist, heavily penalize
        if (conflicts == 0) {
            return 1000.0 / numColors;
        } else {
            return 1.0 / (conflicts + 1);
        }
    }

    vector<int> randomColoring(int maxColors) {
        vector<int> coloring(numVertices);
        uniform_int_distribution<int> dist(0, maxColors - 1);
        for (int i = 0; i < numVertices; i++) {
            coloring[i] = dist(rng);
        }
        return coloring;
    }

    vector<int> greedyColoring() {
        // Start with a greedy solution
        vector<int> coloring(numVertices, -1);
        for (int v = 0; v < numVertices; v++) {
            vector<bool> usedColors(numVertices, false);
            for (int neighbor : adj[v]) {
                if (coloring[neighbor] != -1) {
                    usedColors[coloring[neighbor]] = true;
                }
            }
            for (int c = 0; c < numVertices; c++) {
                if (!usedColors[c]) {
                    coloring[v] = c;
                    break;
                }
            }
        }
        return coloring;
    }

    vector<int> crossover(const vector<int>& parent1, const vector<int>& parent2) {
        vector<int> child(numVertices);
        uniform_int_distribution<int> dist(0, 1);
        
        // Uniform crossover - each gene randomly from one parent
        for (int i = 0; i < numVertices; i++) {
            child[i] = (dist(rng) == 0) ? parent1[i] : parent2[i];
        }
        
        return child;
    }

    void mutate(vector<int>& coloring, int maxColors) {
        uniform_real_distribution<double> prob(0.0, 1.0);
        uniform_int_distribution<int> colorDist(0, maxColors - 1);
        
        for (int i = 0; i < numVertices; i++) {
            if (prob(rng) < MUTATION_RATE) {
                coloring[i] = colorDist(rng);
            }
        }
    }

    int selectParent(const vector<vector<int>>& population, const vector<double>& fitnesses) {
        // Tournament selection
        uniform_int_distribution<int> dist(0, population.size() - 1);
        
        int tournamentSize = 3;
        int best = dist(rng);
        double bestFitness = fitnesses[best];
        
        for (int i = 1; i < tournamentSize; i++) {
            int candidate = dist(rng);
            if (fitnesses[candidate] > bestFitness) {
                best = candidate;
                bestFitness = fitnesses[candidate];
            }
        }
        
        return best;
    }

public:
    Graph() : numVertices(0), rng(time(0)) {}

    void readGraph(ifstream& infile) {
        // Read number of vertices
        if (!(infile >> numVertices)) {
            numVertices = -1; // Signal end of file
            return;
        }
        infile.ignore(); // Ignore newline after number

        adj.clear();
        adj.resize(numVertices);
        colors.clear();
        colors.resize(numVertices, -1);

    edgeCount = 0;

        // Read adjacency lists
        for (int i = 0; i < numVertices; i++) {
            string line;
            getline(infile, line);
            
            if (line.empty()) continue;

            stringstream ss(line);
            int neighbor;
            while (ss >> neighbor) {
                adj[i].push_back(neighbor);
                edgeCount++;
            }
        }
    }

    void geneticAlgorithmColoring() {
        if (numVertices == 0) return;

        // Start with upper bound on colors (greedy solution)
        vector<int> greedySolution = greedyColoring();
        int maxColors = getNumColors(greedySolution);
        
        // Try to reduce number of colors
        int bestNumColors = maxColors;
        vector<int> bestSolution = greedySolution;
        
        // Try reducing colors iteratively
        for (int targetColors = maxColors; targetColors >= 2; targetColors--) {
            // Initialize population
            vector<vector<int>> population;
            
            // Add greedy solution (adjusted to target colors)
            population.push_back(bestSolution);
            
            // Add random solutions
            for (int i = 1; i < POPULATION_SIZE; i++) {
                population.push_back(randomColoring(targetColors));
            }
            
            bool foundValid = false;
            
            // Evolve population
            for (int gen = 0; gen < MAX_GENERATIONS; gen++) {
                // Calculate fitness for all individuals
                vector<double> fitnesses;
                for (const auto& individual : population) {
                    fitnesses.push_back(fitness(individual));
                }
                
                // Check if we found a valid coloring
                for (int i = 0; i < POPULATION_SIZE; i++) {
                    if (countConflicts(population[i]) == 0) {
                        bestSolution = population[i];
                        bestNumColors = targetColors;
                        foundValid = true;
                        break;
                    }
                }
                
                if (foundValid) break;
                
                // Create new population
                vector<vector<int>> newPopulation;
                
                // Elitism - keep best individual
                int bestIdx = max_element(fitnesses.begin(), fitnesses.end()) - fitnesses.begin();
                newPopulation.push_back(population[bestIdx]);
                
                // Generate rest of population
                uniform_real_distribution<double> prob(0.0, 1.0);
                
                while (newPopulation.size() < POPULATION_SIZE) {
                    int parent1 = selectParent(population, fitnesses);
                    int parent2 = selectParent(population, fitnesses);
                    
                    vector<int> child;
                    if (prob(rng) < CROSSOVER_RATE) {
                        child = crossover(population[parent1], population[parent2]);
                    } else {
                        child = population[parent1];
                    }
                    
                    mutate(child, targetColors);
                    newPopulation.push_back(child);
                }
                
                population = newPopulation;
            }
            
            // If we couldn't find valid coloring with targetColors, stop trying fewer
            if (!foundValid) {
                break;
            }
        }
        
        colors = bestSolution;
    }

    int getChromaticNumber() const {
        if (numVertices == 0) return 0;
        
        int maxColor = -1;
        for (int color : colors) {
            maxColor = max(maxColor, color);
        }
        return maxColor + 1; // Colors are 0-indexed
    }

    void writeResult(ofstream& outfile) {
        // Check if coloring is correct
        int correct = isColoringCorrect();
        
        if (correct) {
            // Output chromatic number
            outfile << getChromaticNumber() << endl;
        } else {
            // Output INT_MAX for invalid coloring
            outfile << INT_MAX << endl;
        }
    }

    int getNumVertices() const {
        return numVertices;
    }

    long long getEdgeCountUndirected() const {
        return edgeCount / 2;
    }
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 outputs/genetic_coloring/raw_outputs_1_9" << endl;
        return 1;
    }

    string inputFile = argv[1];
    string outputFile = argv[2];
    const string graphType = graphmeta::graph_type_from_input_path(inputFile);

    ifstream infile(inputFile);
    if (!infile) {
        cerr << "Error: Could not open input file " << inputFile << endl;
        return 1;
    }

    ofstream outfile(outputFile);
    if (!outfile) {
        cerr << "Error: Could not create output file " << outputFile << endl;
        return 1;
    }

    ofstream timefile("time.csv", ios::app);
    if (!timefile) {
        cerr << "Error: Could not open time.csv file" << endl;
        return 1;
    }
    timefile.seekp(0, ios::end);
    if (timefile.tellp() == 0) {
        timefile << "graph_type,method,time_ms,nodes,edges,chromatic" << '\n';
    }

    cout << "Processing file: " << inputFile << endl;
    cout << "Output file: " << outputFile << endl;
    cout << "=" << string(60, '=') << endl;

    int graphCount = 0;
    
    while (true) {
        Graph g;
        g.readGraph(infile);
        
        // Check if we reached end of file
        if (g.getNumVertices() == -1) {
            break;
        }

        graphCount++;
        cout << "Graph " << graphCount << ": " << g.getNumVertices() << " vertices... ";
        cout.flush();

        // Solve using Genetic Algorithm
        timing::CpuTimer cpu;
        cpu.start();
        g.geneticAlgorithmColoring();
        double cpu_ms = cpu.stop() * 1000.0;

        // Write result
        g.writeResult(outfile);

    timefile << graphType << ",RLF," << cpu_ms << "," << g.getNumVertices() << "," << g.getEdgeCountUndirected() << "," << g.getChromaticNumber() << '\n';

        cout << "χ = " << g.getChromaticNumber() << endl;
    }

    infile.close();
    
    // Write total count at the end
    outfile << graphCount << endl;
    outfile.close();
    timefile.close();

    cout << "=" << string(60, '=') << endl;
    cout << "Processed " << graphCount << " graphs" << endl;
    cout << "Results saved to: " << outputFile << endl;

    return 0;
}