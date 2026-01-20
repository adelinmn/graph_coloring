#include <iostream>
#include <fstream>
#include <vector>
#include <set>
#include <sstream>
#include <string>
#include <climits>
#include <algorithm>
#include <chrono>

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

    void welshPowellColoring() {
        if (numVertices == 0) return;

        // Create a list of vertices with their degrees
        vector<pair<int, int>> degreeVertex; // (degree, vertex)
        for (int i = 0; i < numVertices; i++) {
            degreeVertex.push_back({adj[i].size(), i});
        }

        // Sort vertices by degree in descending order
        sort(degreeVertex.rbegin(), degreeVertex.rend());

        // Color vertices in order of decreasing degree
        for (const auto& dv : degreeVertex) {
            int vertex = dv.second;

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
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        cerr << "Usage: " << argv[0] << " <input_test_file> <output_file>" << endl;
        cerr << "Example: " << argv[0] << " tests/raw_tests_1_9 outputs/welshpowell_coloring/raw_outputs_1_9" << endl;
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

    ofstream timefile("time.csv", ios::app);
    if (!timefile) {
        cerr << "Error: Could not open time.csv file" << endl;
        return 1;
    }
    timefile << "method,time,nodes" << endl;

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

        // Solve using Welsh-Powell algorithm
        auto start = chrono::high_resolution_clock::now();
        g.welshPowellColoring();
        auto end = chrono::high_resolution_clock::now();
        chrono::duration<double, milli> elapsed = end - start;

        // Write result
        g.writeResult(outfile);

        timefile << "WelshPowell," << elapsed.count() << "," << g.getNumVertices() << endl;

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