#pragma once

#include <cmath>
#include <cstdint>

namespace ghwor::hit_engine {

inline constexpr uint32_t kFretMask = 0x11111;  // green 0x10000 through orange 0x1

// Only the current frame owns a match. The game advances the chart cursor on
// a strum and records HOPOs in its hit list while they remain in the window.
struct HoldStrum {
  uint32_t frets = 0;
  bool fret_strum = false;
  uint32_t selected = UINT32_MAX;
  double note_ms = 0;

  void BeginFrame(bool enabled, uint32_t held, bool strum, bool controller) {
    *this = {};
    if (!enabled || !held || (held & ~kFretMask) != 0) return;
    // GH3 generates a strum on each fret press. The native scan gets first
    // choice, but this press can be ignored if its window is empty.
    fret_strum = strum && controller;
    if (!strum) frets = held;
  }

  bool Match(uint32_t index, uint32_t pattern, uint32_t skipped, bool scored,
             bool strum_pending, double beat, double now, double late_ms) {
    if (!frets || pattern != frets || skipped || scored || strum_pending ||
        selected != UINT32_MAX || index == UINT32_MAX) return false;
    if (!std::isfinite(now) || !std::isfinite(beat) || !std::isfinite(late_ms) ||
        now < beat || now > beat + late_ms) return false;
    selected = index;
    note_ms = beat;
    return true;
  }
};

}  // namespace ghwor::hit_engine
