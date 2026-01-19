#include <iostream>
#include <fstream>
#include <vector>
#include <set>
#include <sstream>
#include <string>
#include <algorithm>

using namespace std;

class Graph {
private:
    int numVertices;
    vector<vector<int>> adj;
    vector<int> colors;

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

    int countUncoloredNeighbors(int vertex, const vector<bool>& colored) {
        int count = 0;
        for (int neighbor : adj[vertex]) {
            if (!colored[neighbor]) {
                count++;
            }
        }
        return count;
    }

    int countNeighborsInSet(int vertex, const set<int>& vertexSet) {
        int count = 0;
        for (int neighbor : adj[vertex]) {
            if (vertexSet.count(neighbor)) {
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

        // Read adjacency lists
        for (int i = 0; i < numVertices; i++) {
            string line;
            getline(infile, line);
            
            if (line.empty()) continue;

            stringstream ss(line);
            int neighbor;
            while (ss >> neighbor) {
                adj[i].push_back(neighbor);
            }
        }
    }

    void rlfColoring() {
        if (numVertices == 0) return;

        vector<bool> colored(numVertices, false);
        int currentColor = 0;
        int coloredCount = 0;

        while (coloredCount < numVertices) {
            // Find an independent set to color with currentColor
            set<int> independentSet;
            set<int> candidates;
            
            // Initialize candidates with all uncolored vertices
            for (int i = 0; i < numVertices; i++) {
                if (!colored[i]) {
                    candidates.insert(i);
                }
            }

            // Build independent set greedily
            while (!candidates.empty()) {
                // Find vertex in candidates with maximum uncolored degree
                int maxDegree = -1;
                int selectedVertex = -1;

                for (int v : candidates) {
                    int degree = countUncoloredNeighbors(v, colored);
                    if (degree > maxDegree) {
                        maxDegree = degree;
                        selectedVertex = v;
                    }
                }

                if (selectedVertex == -1) break;

                // Add selected vertex to independent set
                independentSet.insert(selectedVertex);
                colors[selectedVertex] = currentColor;
                colored[selectedVertex] = true;
                coloredCount++;

                // Remove selected vertex and its neighbors from candidates
                candidates.erase(selectedVertex);
                for (int neighbor : adj[selectedVertex]) {
                    candidates.erase(neighbor);
                }

                // If no more candidates, done with this color
                if (candidates.empty()) break;

                // From remaining candidates, select vertex with most neighbors in independent set
                maxDegree = -1;
                selectedVertex = -1;

                for (int v : candidates) {
                    int neighborsInSet = countNeighborsInSet(v, independentSet);
                    
                    // We want vertices with few connections to independent set
                    // (can still be added to it)
                    if (neighborsInSet == 0) {
                        int degree = countUncoloredNeighbors(v, colored);
                        if (degree > maxDegree) {
                            maxDegree = degree;
                            selectedVertex = v;
                        }
                    }
                }

                // If we found a vertex with no neighbors in independent set, continue
                if (selectedVertex != -1) {
                    independentSet.insert(selectedVertex);
                    colors[selectedVertex] = currentColor;
                    colored[selectedVertex] = true;
                    coloredCount++;

                    candidates.erase(selectedVertex);
                    for (int neighbor : adj[selectedVertex]) {
                        candidates.erase(neighbor);
                    }
                } else {
                    // No more vertices can be added to this independent set
                    break;
                }
            }

            // Move to next color
            currentColor++;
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
        // Write number of nodes first
        outfile << numVertices << endl;
        
        // Write chromatic number followed by correctness bit
        int correct = isColoringCorrect() ? 1 : 0;
        outfile << getChromaticNumber() << " " << correct << endl;
        
        // Write coloring
        for (int i = 0; i < numVertices; i++) {
            outfile << i << " " << colors[i] << endl;
        }
    }

    int getNumVertices() const {
        return numVertices;
    }
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 outputs/rlf_coloring/raw_outputs_1_9" << endl;
        return 1;
    }

    string inputFile = argv[1];
    string outputFile = argv[2];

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

        // Solve using RLF algorithm
        g.rlfColoring();

        // Write result
        g.writeResult(outfile);

        cout << "χ = " << g.getChromaticNumber() << endl;
    }

    infile.close();
    
    // Write total count at the end
    outfile << graphCount << endl;
    outfile.close();

    cout << "=" << string(60, '=') << endl;
    cout << "Processed " << graphCount << " graphs" << endl;
    cout << "Results saved to: " << outputFile << endl;

    return 0;
}