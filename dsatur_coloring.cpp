#include <iostream>
#include <fstream>
#include <vector>
#include <set>
#include <sstream>
#include <string>
#include <climits>
#include <algorithm>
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

    int getSaturationDegree(int vertex) {
        // Count distinct colors used by neighbors
        set<int> neighborColors;
        for (int neighbor : adj[vertex]) {
            if (colors[neighbor] != -1) {
                neighborColors.insert(colors[neighbor]);
            }
        }
        return neighborColors.size();
    }

    int getUncoloredDegree(int vertex) {
        // Count uncolored neighbors
        int count = 0;
        for (int neighbor : adj[vertex]) {
            if (colors[neighbor] == -1) {
                count++;
            }
        }
        return count;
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

    void dsaturColoring() {
        if (numVertices == 0) return;

        // Color the vertex with maximum degree first
        int maxDegree = -1;
        int firstVertex = 0;
        for (int i = 0; i < numVertices; i++) {
            if ((int)adj[i].size() > maxDegree) {
                maxDegree = adj[i].size();
                firstVertex = i;
            }
        }
        colors[firstVertex] = 0;

        // Color remaining vertices
        for (int colored = 1; colored < numVertices; colored++) {
            // Find uncolored vertex with maximum saturation degree
            int maxSaturation = -1;
            int maxUncoloredDegree = -1;
            int nextVertex = -1;

            for (int v = 0; v < numVertices; v++) {
                if (colors[v] == -1) {
                    int saturation = getSaturationDegree(v);
                    int uncoloredDegree = getUncoloredDegree(v);

                    if (saturation > maxSaturation || 
                        (saturation == maxSaturation && uncoloredDegree > maxUncoloredDegree)) {
                        maxSaturation = saturation;
                        maxUncoloredDegree = uncoloredDegree;
                        nextVertex = v;
                    }
                }
            }

            // Color the selected vertex with smallest available color
            set<int> usedColors;
            for (int neighbor : adj[nextVertex]) {
                if (colors[neighbor] != -1) {
                    usedColors.insert(colors[neighbor]);
                }
            }

            int color = 0;
            while (usedColors.count(color)) {
                color++;
            }
            colors[nextVertex] = color;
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
        return edgeCount / 2;
    }
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 outputs/dsatur_coloring/raw_outputs_1_9" << endl;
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

        // Solve using DSATUR algorithm
        timing::CpuTimer cpu;
        cpu.start();
        g.dsaturColoring();
        double cpu_ms = cpu.stop() * 1000.0;

        // Write result
        g.writeResult(outfile);

    timefile << graphType << ",DSATUR," << cpu_ms << "," << g.getNumVertices() << "," << g.getEdgeCountUndirected() << "," << g.getChromaticNumber() << '\n';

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