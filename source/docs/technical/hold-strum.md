# Hold to strum

## Prior attempts (2026-12-11)

- Simulated rasgueo during a held fret triggered overstrums in gaps. A time-based repeat timer cannot follow chart spacing.
- Reusing the HOPO candidate changed the input semantics and did not reliably score identical notes.
- A direct jump from the note scan to the fretted-hit path detected repeats, but no real score event was verified. The scan originally skipped frames without new input. Moving its gate and changing the reference time enlarged coverage, yet the player still reported missing repeats.
- The final Windows/Wine build had standalone hook tests and a successful boot only. Its gameplay result remained unverified.

## First native version (2026-12-19)

The previous version required a confirmed hit with identical frets at the previous index. The recorded chart starts with blue-orange at 3461 ms, then blue at 3673 and 3886 ms. Releasing orange disarmed the repeat. Holding blue supplied no new press to start the run. Missing the first note of any run also prevented recovery. The trace confirmed two chord hits and no automatic repeats. It did not record the held pattern on the intervening notes.

## Native implementation (2026-12-20)

F4 → Juego → AutoStrum (`ghwor.hold_strum`) reads the current frets each frame. A held pattern can start a run, continue across a gap, or resume after a miss. Open notes are excluded. A manual strum or one still waiting for frets takes precedence.

- At 0x82181834 a held pattern lets the game scan when the head note is due, even without a new press.
- At 0x82181938 the scanner has the actual note, its time, its hit status and the count of earlier unhit notes. Only the first unscored note with exactly the held pattern can match, from the calibrated beat through the late edge. The common matched-strum handler at 0x82181AB0 receives both singles and chords.
- On the GH3 layout, a fret press generates a strum even in a gap. With AutoStrum enabled, the two empty-window branches (0x82181FF4 and 0x82181D98) discard that strum and clear its pending timer. Holding the fret through the beat still counts once. Releasing it during the gap leaves nothing queued. Guitar strums and open notes retain the usual penalties.
- At 0x82181B08 a selected match can pass an already-scored HOPO still at the head. The game advances its own cursor. The hook at 0x821903DC records confirmation after the hit event. The next frame starts fresh.

The log reports `native hit confirmed` for the first 64 automatic hits and warns when a selection misses the score event. With `GHWOR_HOLD_STRUM_TRACE=1` the first due observation of a held pattern for each pending note includes the required and held frets, timing and pending-strum status.

## Verification

```sh
clang++ -std=c++23 -Wall -Wextra -Werror tests/hold_strum_test.cpp -o /tmp/ghwor-hold-strum-test
/tmp/ghwor-hold-strum-test
cmake --build --preset linux-amd64-release --target ghwor --parallel 5
```

The unit tests cover the blue-orange transition, repeats, held chords, gaps, incorrect frets, prior hits, earlier pending notes, timing bounds and manual input. A local simulation also exercised the recompiled input loop through the score event with simulated chart, input and runtime services. It counted 1000 consecutive red notes 50 ms apart at 17 ms per frame with zero extra strums. A played song remains the final check.
