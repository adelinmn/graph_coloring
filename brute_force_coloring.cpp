#include <iostream>
#include <fstream>
#include <vector>
#include <sstream>
#include <climits>
#include <string>
#include <chrono>

#include "timing.h"
#include "graph_type.h"

using namespace std;

class Graph {
private:
    int numVertices;
    vector<vector<int>> adj;
    vector<int> bestColoring;
    int minColors;

    long long edgeCount = 0;

    bool isValidColoring(const vector<int>& coloring) {
        for (int u = 0; u < numVertices; u++) {
            for (int v : adj[u]) {
                if (coloring[u] == coloring[v]) {
                    return false;
                }
            }
        }
        return true;
    }

    void bruteForceDFS(int vertex, vector<int>& coloring, int maxColorUsed) {
        if (vertex == numVertices) {
            if (isValidColoring(coloring)) {
                int usedColors = maxColorUsed + 1;
                if (usedColors < minColors) {
                    minColors = usedColors;
                    bestColoring = coloring;
                }
            }
            return;
        }

        // Pruning: if we already used more colors than best found, skip
        if (maxColorUsed + 1 >= minColors) {
            return;
        }

        // Try all colors from 0 to maxColorUsed + 1
        for (int color = 0; color <= maxColorUsed + 1; color++) {
            coloring[vertex] = color;
            
            // Check if this color is valid for current vertex
            bool valid = true;
            for (int neighbor : adj[vertex]) {
                if (neighbor < vertex && coloring[neighbor] == color) {
                    valid = false;
                    break;
                }
            }
            
            if (valid) {
                bruteForceDFS(vertex + 1, coloring, max(maxColorUsed, color));
            }
        }
    }

public:
    Graph() : numVertices(0), minColors(INT_MAX) {}

    void readGraph(ifstream& infile) {
        // Read number of vertices
        if (!(infile >> numVertices)) {
            numVertices = -1; // Signal end of file
            return;
        }
        infile.ignore(); // Ignore newline after number

        adj.clear();
        adj.resize(numVertices);
        bestColoring.clear();
        bestColoring.resize(numVertices, -1);
        minColors = INT_MAX;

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

    void solveBruteForce() {
        if (numVertices == 0) {
            minColors = 0;
            return;
        }

        vector<int> coloring(numVertices, -1);
        bruteForceDFS(0, coloring, -1);
    }

    bool isColoringCorrect() {
        // Check if the coloring is valid (no adjacent vertices have same color)
        for (int u = 0; u < numVertices; u++) {
            for (int v : adj[u]) {
                if (bestColoring[u] == bestColoring[v]) {
                    return false;
                }
            }
        }
        return true;
    }

    void writeResult(ofstream& outfile) {
        // Check if coloring is correct
        int correct = isColoringCorrect();
        
        if (correct) {
            // Output chromatic number
            outfile << minColors << endl;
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

    int getChromaticNumber() const {
        return minColors;
    }
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_ref_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 ref/raw_tests_1_9_ref" << endl;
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

        // Solve using brute force
        timing::CpuTimer cpu;
        cpu.start();
        g.solveBruteForce();
        double cpu_ms = cpu.stop() * 1000.0;

        // Write result
        g.writeResult(outfile);

    timefile << graphType << ",BruteForce," << cpu_ms << "," << g.getNumVertices() << "," << g.getEdgeCountUndirected() << "," << g.getChromaticNumber() << '\n';

        cout << "χ = " << g.getChromaticNumber() << endl;
    }

    infile.close();
    timefile.close();
    
    // Write total count at the end
    outfile << graphCount << endl;
    outfile.close();

    cout << "=" << string(60, '=') << endl;
    cout << "Processed " << graphCount << " graphs" << endl;
    cout << "Results saved to: " << outputFile << endl;

    return 0;
}