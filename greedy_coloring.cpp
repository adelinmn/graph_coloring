#include <iostream>
#include <fstream>
#include <vector>
#include <set>
#include <sstream>
#include <string>
#include <climits>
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

public:
    Graph() : numVertices(0) {}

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

    void greedyColoring() {
        // Color vertices in sequential order 0, 1, 2, ..., n-1
        for (int vertex = 0; vertex < numVertices; vertex++) {
            // Find colors used by neighbors
            set<int> usedColors;
            for (int neighbor : adj[vertex]) {
                if (colors[neighbor] != -1) {
                    usedColors.insert(colors[neighbor]);
                }
            }

            // Find the smallest color not used by neighbors
            int color = 0;
            while (usedColors.count(color)) {
                color++;
            }

            colors[vertex] = color;
        }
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
        // Input adjacency lists appear to list both directions; convert to undirected edge count.
        return edgeCount / 2;
    }
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 outputs/greedy_coloring/raw_outputs_1_9" << endl;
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
    // Write header only if file is empty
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

        // Solve using greedy algorithm
        timing::CpuTimer cpu;
        cpu.start();
        g.greedyColoring();
        double cpu_ms = cpu.stop() * 1000.0;

        // Write result
        g.writeResult(outfile);

    timefile << graphType << ",Greedy," << cpu_ms << "," << g.getNumVertices() << "," << g.getEdgeCountUndirected() << "," << g.getChromaticNumber() << '\n';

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