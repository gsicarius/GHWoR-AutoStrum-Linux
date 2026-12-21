#include "../src/hold_strum.h"

#include <cassert>
#include <initializer_list>
#include <limits>

using ghwor::hit_engine::HoldStrum;

int main() {
  constexpr uint32_t blue = 0x10;
  constexpr uint32_t chord = blue | 1;
  HoldStrum hold;

  // Only a GH3 fret-generated strum can be discarded in an empty window.
  hold.BeginFrame(true, blue, true, true);
  assert(hold.fret_strum && !hold.frets);
  hold.BeginFrame(true, blue, false, true);
  assert(!hold.fret_strum && hold.frets == blue);
  assert(!hold.Match(0, blue, 0, false, false, 1000, 999, 100));
  assert(hold.Match(0, blue, 0, false, false, 1000, 1001, 100));
  hold.BeginFrame(true, 0, false, true);
  assert(!hold.fret_strum && !hold.frets);
  hold.BeginFrame(true, blue, true, false);
  assert(!hold.fret_strum && !hold.frets);
  hold.BeginFrame(false, blue, true, true);
  assert(!hold.fret_strum && !hold.frets);
  hold.BeginFrame(true, 0x100000, true, true);
  assert(!hold.fret_strum && !hold.frets);

  // From the recorded chart: release orange after a blue-orange chord.
  // Blue is already held when each of the two singles arrives.
  hold.BeginFrame(true, chord, true, true);
  assert(!hold.Match(0, chord, 0, false, false, 3461, 3461, 100));
  hold.BeginFrame(true, blue, false, true);
  assert(!hold.Match(1, blue, 0, false, false, 3673, 3659, 100));
  assert(hold.Match(1, blue, 0, false, false, 3673, 3675, 100));
  assert(!hold.Match(1, blue, 0, false, false, 3673, 3675, 100));
  hold.BeginFrame(true, blue, false, true);
  assert(!hold.Match(1, blue, 0, true, false, 3673, 3690, 100));
  assert(hold.Match(2, blue, 0, false, false, 3886, 3886, 100));

  // Holding a chord through a gap never strums early.
  for (int now = 4100; now < 5000; ++now) {
    hold.BeginFrame(true, chord, false, true);
    assert(!hold.Match(4, chord, 0, false, false, 5000, now, 50));
  }
  assert(hold.Match(4, chord, 0, false, false, 5000, 5050, 50));
  hold.BeginFrame(true, chord, false, true);
  assert(!hold.Match(5, chord, 0, false, false, 5060, 5110.01, 50));
  assert(hold.Match(5, chord, 0, false, false, 5060, 5070, 50));

  // A miss need not permanently disable the next correctly held note.
  hold.BeginFrame(true, blue, false, true);
  assert(!hold.Match(6, chord, 0, false, false, 100, 100, 50));
  assert(!hold.Match(7, blue, 1, false, false, 125, 125, 50));
  assert(!hold.Match(7, blue, 0, false, true, 125, 125, 50));
  assert(hold.Match(7, blue, 0, false, false, 125, 135, 50));

  for (uint32_t mask : {0u, 0x100000u, 0x100010u}) {
    hold.BeginFrame(true, mask, false, true);
    assert(!hold.Match(0, mask, 0, false, false, 100, 100, 50));
    assert(!hold.Match(0, blue, 0, false, false, 100, 100, 50));
  }
  hold.BeginFrame(false, blue, false, true);
  assert(!hold.Match(0, blue, 0, false, false, 100, 100, 50));
  hold.BeginFrame(true, blue, false, true);
  const double invalid = std::numeric_limits<double>::quiet_NaN();
  assert(!hold.Match(0, blue, 0, false, false, 100, invalid, 50));
  assert(!hold.Match(0, blue, 0, false, false, invalid, 100, 50));
  assert(!hold.Match(0, blue, 0, false, false, 100, 100, invalid));
}
