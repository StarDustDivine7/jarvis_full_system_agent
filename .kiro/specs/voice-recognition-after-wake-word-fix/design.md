# Voice Recognition After Wake Word Fix - Bugfix Design

## Overview

The Jarvis voice assistant has a critical timing bug where the microphone begins listening for commands immediately after TTS starts speaking "Yes, I'm listening", causing the speech recognizer to capture TTS audio output or system echo instead of the user's actual command. This results in consistent "Could not understand audio" errors.

The fix requires implementing proper synchronization between TTS completion and speech recognition initialization. We will ensure the system waits for TTS to complete speaking, adds a buffer period for audio system settling (0.5-1.0 seconds), and only then begins listening for user commands. This approach maintains the natural conversation flow while eliminating the audio capture timing issue.

## Glossary

- **Bug_Condition (C)**: The condition that triggers the bug - when command listening begins before TTS completes speaking "Yes, I'm listening"
- **Property (P)**: The desired behavior - system waits for TTS completion + buffer before listening for commands
- **Preservation**: Existing wake word detection, command processing, exit handling, and timeout behavior that must remain unchanged
- **run_voice_mode**: The method in `main.py` (line 247) that orchestrates the wake word detection and command listening loop
- **speak**: The method in `main.py` (line 185) that calls TTS to speak text - currently does not block until completion
- **listen**: The method in `voice/speech_to_text.py` (line 24) that captures audio from microphone and converts to text
- **TTS engine**: The pyttsx3 engine in `voice/text_to_speech.py` that uses `runAndWait()` which should block until speech completes
- **Audio settling period**: The buffer time (0.5-1.0 seconds) needed after TTS completion for audio system to stabilize before capturing new input

## Bug Details

### Bug Condition

The bug manifests when the wake word is detected and TTS speaks "Yes, I'm listening", but the system immediately calls `self.stt.listen()` without waiting for TTS to complete. The `speak()` method in VoiceAssistant class calls `self.tts.speak()` which uses `engine.runAndWait()`, but there may be timing issues with audio system cleanup, or the immediate transition to listening captures residual audio.

**Formal Specification:**
```
FUNCTION isBugCondition(input)
  INPUT: input of type VoiceInteraction
  OUTPUT: boolean
  
  RETURN input.wakeWordDetected == True
         AND input.ttsStarted == True
         AND input.commandListeningStartTime <= input.ttsCompletionTime + 0.0
         AND input.microphoneCapturesAudio == True
END FUNCTION
```

### Examples

- User says "Jarvis" → System detects wake word → TTS starts "Yes, I'm listening" → Microphone immediately starts listening → Captures TTS audio or echo → Returns "Could not understand audio"

- User says "Jarvis" → System responds → User speaks "What's the weather" immediately → System was already listening during TTS → Missed the actual command → Returns "Could not understand audio"

- User says "Jarvis" → System responds → No buffer time for audio system to settle → Ambient noise or echo captured → Command recognition fails

- Edge case: Very fast TTS completion → User not ready to speak → System times out appropriately (this should continue working)

## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**
- Wake word "Jarvis" detection must continue to work correctly with the same sensitivity and accuracy
- Exit commands ("exit", "quit", "goodbye", "bye") must continue to trigger graceful shutdown
- Command processing through the agent must continue to work exactly as before
- Ambient noise calibration must continue to adjust recognizer settings
- Timeout behavior when no speech is detected must continue to provide appropriate feedback
- All TTS responses for commands must continue to work normally

**Scope:**
All inputs that do NOT involve the wake word → TTS → command listening sequence should be completely unaffected by this fix. This includes:
- Initial wake word listening loop
- Command processing and agent responses
- Exit command handling
- Error handling and recovery
- Text mode operation (if applicable)

## Hypothesized Root Cause

Based on the bug description and code analysis, the most likely issues are:

1. **Insufficient Buffer Time**: The `pyttsx3.runAndWait()` method blocks until TTS completes, but there's no additional buffer time for the audio system (speakers, sound card, OS audio stack) to fully settle before the microphone starts capturing. Audio hardware may need 0.5-1.0 seconds to clear buffers and prevent echo.

2. **Audio System Echo/Feedback**: The microphone may be capturing audio output from the speakers through system audio routing (especially on laptops with close proximity between speakers and microphone). Without a buffer period, the tail end of TTS audio or system echo is captured.

3. **Immediate Transition Timing**: The code flow `self.speak("Yes, I'm listening")` followed immediately by `user_input = self.stt.listen()` creates a race condition where `listen()` starts too quickly after TTS completion, before the audio input system is ready to capture clean user speech.

4. **Ambient Noise Calibration Interference**: The `adjust_for_ambient_noise()` call at the start of `listen()` (duration=0.5s) may be capturing TTS tail or echo as "ambient noise", causing it to filter out the user's actual speech.

## Correctness Properties

Property 1: Bug Condition - TTS Completion Before Command Listening

_For any_ voice interaction where the wake word is detected and TTS speaks "Yes, I'm listening", the fixed system SHALL wait for TTS to complete speaking AND wait an additional buffer period (0.5-1.0 seconds) before calling `stt.listen()` to capture the user's command, ensuring the microphone only captures audio spoken after the buffer period.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4**

Property 2: Preservation - Non-Wake-Word Interaction Behavior

_For any_ voice interaction that does NOT involve the wake word detection → TTS response → command listening sequence (such as initial wake word listening, exit command handling, timeout behavior, or command processing), the fixed code SHALL produce exactly the same behavior as the original code, preserving all existing functionality.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.6**

## Fix Implementation

### Changes Required

Assuming our root cause analysis is correct:

**File**: `main.py`

**Function**: `run_voice_mode` (line 247)

**Specific Changes**:
1. **Add Buffer After TTS**: After `self.speak("Yes, I'm listening")` completes, add a `time.sleep(0.75)` call to provide buffer time for audio system to settle (0.75 seconds is middle of 0.5-1.0 range)

2. **Import time module**: Add `import time` at the top of `main.py` if not already present

3. **Verify TTS Blocking**: Confirm that `self.tts.speak()` properly blocks until completion (it uses `engine.runAndWait()` which should block)

4. **Optional: Add Debug Logging**: Add logging statements before and after the buffer to help verify timing in future debugging

5. **Consider Ambient Noise Timing**: The existing `adjust_for_ambient_noise(source, duration=0.5)` in `speech_to_text.py` should now capture actual ambient noise instead of TTS echo, since it runs after the buffer period

**Implementation Approach**:
The minimal fix is to add a single `time.sleep(0.75)` call after the TTS completion in `run_voice_mode`. This ensures:
- TTS completes speaking (already handled by `runAndWait()`)
- Audio system has time to clear buffers and settle
- Microphone captures clean user speech without TTS interference
- Natural conversation flow is maintained (0.75s is barely noticeable to users)

## Testing Strategy

### Validation Approach

The testing strategy follows a two-phase approach: first, surface counterexamples that demonstrate the bug on unfixed code, then verify the fix works correctly and preserves existing behavior.

### Exploratory Bug Condition Checking

**Goal**: Surface counterexamples that demonstrate the bug BEFORE implementing the fix. Confirm or refute the root cause analysis. If we refute, we will need to re-hypothesize.

**Test Plan**: Write tests that simulate the wake word detection → TTS response → command listening sequence and verify that command recognition fails on unfixed code. Use mocking to control timing and audio capture. Run these tests on the UNFIXED code to observe failures and understand the root cause.

**Test Cases**:
1. **Immediate Command After Wake Word**: Simulate wake word detection, TTS response, and immediate command - verify it fails to recognize command on unfixed code (will fail)
2. **Audio Echo Capture**: Mock audio system to return TTS echo during command listening - verify recognition fails on unfixed code (will fail)
3. **Zero Buffer Timing**: Measure time between TTS completion and listen() call - verify it's near zero on unfixed code (will fail)
4. **Ambient Noise Calibration During TTS**: Verify that ambient noise calibration captures TTS audio instead of actual ambient noise on unfixed code (may fail)

**Expected Counterexamples**:
- Command recognition returns "Could not understand audio" when called immediately after TTS
- Possible causes: no buffer time, audio echo capture, ambient noise calibration interference

### Fix Checking

**Goal**: Verify that for all inputs where the bug condition holds, the fixed function produces the expected behavior.

**Pseudocode:**
```
FOR ALL input WHERE isBugCondition(input) DO
  result := run_voice_mode_fixed(input)
  ASSERT result.commandListeningStartTime > result.ttsCompletionTime + 0.5
  ASSERT result.commandRecognitionSuccess == True
  ASSERT result.microphoneCapturesUserSpeech == True
END FOR
```

### Preservation Checking

**Goal**: Verify that for all inputs where the bug condition does NOT hold, the fixed function produces the same result as the original function.

**Pseudocode:**
```
FOR ALL input WHERE NOT isBugCondition(input) DO
  ASSERT run_voice_mode_original(input) = run_voice_mode_fixed(input)
END FOR
```

**Testing Approach**: Property-based testing is recommended for preservation checking because:
- It generates many test cases automatically across the input domain
- It catches edge cases that manual unit tests might miss
- It provides strong guarantees that behavior is unchanged for all non-buggy inputs

**Test Plan**: Observe behavior on UNFIXED code first for wake word detection, exit commands, and timeout handling, then write property-based tests capturing that behavior.

**Test Cases**:
1. **Wake Word Detection Preservation**: Observe that wake word detection works correctly on unfixed code, then write test to verify this continues after fix
2. **Exit Command Preservation**: Observe that exit commands trigger shutdown on unfixed code, then write test to verify this continues after fix
3. **Timeout Preservation**: Observe that timeout behavior works correctly on unfixed code, then write test to verify this continues after fix
4. **Command Processing Preservation**: Observe that successful command processing works on unfixed code, then write test to verify this continues after fix

### Unit Tests

- Test that buffer time is added after TTS completion (measure timing)
- Test that command listening starts after buffer period
- Test that wake word detection continues to work correctly
- Test that exit commands continue to trigger shutdown
- Test edge case where user doesn't speak after wake word (timeout should work)

### Property-Based Tests

- Generate random wake word interactions and verify buffer time is always present
- Generate random command sequences and verify recognition success rate improves
- Generate random non-wake-word interactions and verify behavior is unchanged
- Test across many scenarios with different timing variations

### Integration Tests

- Test full conversation flow: wake word → TTS → buffer → command → response
- Test multiple consecutive commands with wake word each time
- Test that visual feedback and logging work correctly with buffer
- Test exit command flow remains unchanged
- Test timeout behavior when no command is spoken after wake word
