# Implementation Plan

- [x] 1. Write bug condition exploration test
  - **Property 1: Bug Condition** - TTS Completion Before Command Listening
  - **CRITICAL**: This test MUST FAIL on unfixed code - failure confirms the bug exists
  - **DO NOT attempt to fix the test or the code when it fails**
  - **NOTE**: This test encodes the expected behavior - it will validate the fix when it passes after implementation
  - **GOAL**: Surface counterexamples that demonstrate the bug exists
  - **Scoped PBT Approach**: Scope the property to the concrete failing case - wake word detected, TTS speaks, command listening starts immediately (within 0.1s of TTS completion)
  - Test that when wake word is detected and TTS speaks "Yes, I'm listening", the system waits for TTS completion AND waits an additional buffer period (0.5-1.0 seconds) before calling `stt.listen()`
  - The test assertions should verify: `commandListeningStartTime > ttsCompletionTime + 0.5`
  - Use mocking to control timing and audio capture
  - Run test on UNFIXED code
  - **EXPECTED OUTCOME**: Test FAILS (this is correct - it proves the bug exists)
  - Document counterexamples found: immediate command listening after TTS, zero buffer time, audio echo capture
  - Mark task complete when test is written, run, and failure is documented
  - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [x] 2. Write preservation property tests (BEFORE implementing fix)
  - **Property 2: Preservation** - Non-Wake-Word Interaction Behavior
  - **IMPORTANT**: Follow observation-first methodology
  - Observe behavior on UNFIXED code for non-buggy inputs:
    - Wake word "Jarvis" detection works correctly
    - Exit commands ("exit", "quit", "goodbye", "bye") trigger graceful shutdown
    - Command processing through agent works as expected
    - Timeout behavior when no speech detected provides appropriate feedback
    - Ambient noise calibration adjusts recognizer settings
  - Write property-based tests capturing observed behavior patterns:
    - For all wake word detection attempts (not followed by TTS), detection accuracy is preserved
    - For all exit commands, shutdown behavior is preserved
    - For all timeout scenarios, feedback behavior is preserved
    - For all command processing flows (not involving wake word → TTS sequence), behavior is preserved
  - Property-based testing generates many test cases for stronger guarantees
  - Run tests on UNFIXED code
  - **EXPECTED OUTCOME**: Tests PASS (this confirms baseline behavior to preserve)
  - Mark task complete when tests are written, run, and passing on unfixed code
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [x] 3. Fix for voice recognition after wake word timing bug

  - [x] 3.1 Implement the fix in main.py
    - Add `import time` at the top of `main.py` if not already present
    - In `run_voice_mode` method (line 247), after `self.speak("Yes, I'm listening")` completes, add `time.sleep(0.75)` to provide buffer time for audio system to settle
    - Verify that `self.tts.speak()` properly blocks until completion (uses `engine.runAndWait()`)
    - Optional: Add debug logging before and after the buffer to help verify timing
    - The buffer ensures audio system clears buffers and prevents echo before microphone starts capturing
    - _Bug_Condition: isBugCondition(input) where input.wakeWordDetected == True AND input.ttsStarted == True AND input.commandListeningStartTime <= input.ttsCompletionTime + 0.0_
    - _Expected_Behavior: result.commandListeningStartTime > result.ttsCompletionTime + 0.5 AND result.commandRecognitionSuccess == True_
    - _Preservation: Wake word detection, exit commands, command processing, timeout behavior, and ambient noise calibration must remain unchanged_
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

  - [x] 3.2 Verify bug condition exploration test now passes
    - **Property 1: Expected Behavior** - TTS Completion Before Command Listening
    - **IMPORTANT**: Re-run the SAME test from task 1 - do NOT write a new test
    - The test from task 1 encodes the expected behavior
    - When this test passes, it confirms the expected behavior is satisfied
    - Run bug condition exploration test from step 1
    - **EXPECTED OUTCOME**: Test PASSES (confirms bug is fixed)
    - Verify that command listening now starts after TTS completion + buffer period
    - Verify that command recognition succeeds where it previously failed
    - _Requirements: 2.1, 2.2, 2.3, 2.4_

  - [x] 3.3 Verify preservation tests still pass
    - **Property 2: Preservation** - Non-Wake-Word Interaction Behavior
    - **IMPORTANT**: Re-run the SAME tests from task 2 - do NOT write new tests
    - Run preservation property tests from step 2
    - **EXPECTED OUTCOME**: Tests PASS (confirms no regressions)
    - Confirm wake word detection still works correctly
    - Confirm exit commands still trigger shutdown
    - Confirm timeout behavior still works
    - Confirm command processing still works for non-wake-word flows
    - Confirm all tests still pass after fix (no regressions)

- [x] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.
