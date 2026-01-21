#pragma once

#include <string>

namespace graphmeta {

inline std::string basename_no_dir(const std::string& path) {
    const std::string::size_type pos = path.find_last_of("/\\");
    return (pos == std::string::npos) ? path : path.substr(pos + 1);
}

inline bool starts_with(const std::string& s, const std::string& prefix) {
    return s.size() >= prefix.size() && s.compare(0, prefix.size(), prefix) == 0;
}

// Derive a graph "type" from the input filename.
// Examples:
//   tests/sparse_tests_10_199.in  -> sparse
//   tests/complete_tests_1_9.in   -> complete
//   tests/kneser_tests.in         -> kneser
//   tests/hard_tests.in           -> hard
//   tests/raw_tests_500_999.in    -> raw
inline std::string graph_type_from_input_path(const std::string& input_path) {
    const std::string base = basename_no_dir(input_path);

    if (starts_with(base, "bipartite")) return "bipartite";
    if (starts_with(base, "chord")) return "chordal"; // chord_tests_* in repo
    if (starts_with(base, "complete")) return "complete";
    if (starts_with(base, "planar")) return "planar";
    if (starts_with(base, "sparse")) return "sparse";
    if (starts_with(base, "raw")) return "random"; // raw_tests_* are random graphs
    if (starts_with(base, "mycielski")) return "mycielski";
    if (starts_with(base, "kneser")) return "kneser";
    if (starts_with(base, "hard")) return "hard";

    // fallback: take prefix up to first underscore/dot
    const auto cut = base.find_first_of("_.");
    return (cut == std::string::npos) ? base : base.substr(0, cut);
}

} // namespace graphmeta
