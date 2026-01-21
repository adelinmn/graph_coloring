#pragma once

#include <chrono>
#include <ctime>
#include <ratio>

#if defined(__linux__)
  #include <time.h>
#endif

namespace timing {

// Returns process CPU time used by this process, in seconds.
// On Linux: uses CLOCK_PROCESS_CPUTIME_ID.
// Fallback: std::clock (lower precision, but portable).
inline double process_cpu_seconds() {
#if defined(__linux__)
    timespec ts;
    if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &ts) == 0) {
        return static_cast<double>(ts.tv_sec) + static_cast<double>(ts.tv_nsec) * 1e-9;
    }
#endif
    return static_cast<double>(::clock()) / static_cast<double>(CLOCKS_PER_SEC);
}

class CpuTimer {
public:
    void start() { start_ = process_cpu_seconds(); }
    double stop() {
        end_ = process_cpu_seconds();
        return seconds();
    }
    double seconds() const { return end_ - start_; }

private:
    double start_ = 0.0;
    double end_ = 0.0;
};

class WallTimer {
public:
    void start() { start_ = std::chrono::steady_clock::now(); }
    double stop() {
        end_ = std::chrono::steady_clock::now();
        return seconds();
    }
    double seconds() const {
        return std::chrono::duration<double>(end_ - start_).count();
    }

private:
    std::chrono::steady_clock::time_point start_{};
    std::chrono::steady_clock::time_point end_{};
};

} // namespace timing
