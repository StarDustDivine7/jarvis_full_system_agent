# Bugfix Requirements Document

## Introduction

The Jarvis voice assistant successfully detects the wake word "Jarvis" and responds with "Yes, I'm listening", but then consistently fails to recognize subsequent voice commands. The speech recognition returns "Could not understand audio" immediately after the TTS response completes. This bug prevents users from issuing commands after wake word activation, making the voice assistant non-functional for its primary purpose.

The root cause is a timing issue: the microphone begins listening for commands immediately after TTS starts speaking, causing the speech recognizer to capture the TTS audio output, system audio echo, or ambient noise instead of waiting for the user to speak their command.

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN the wake word "Jarvis" is detected and TTS speaks "Yes, I'm listening" THEN the system immediately starts listening for commands without waiting for TTS to complete, causing the speech recognizer to capture TTS audio or echo

1.2 WHEN the microphone captures TTS audio or system echo during the command listening phase THEN the system returns "Could not understand audio" and fails to recognize the user's actual command

1.3 WHEN the user speaks a command immediately after hearing "Yes, I'm listening" THEN the system fails to recognize the command because the microphone was already listening during TTS playback

1.4 WHEN TTS completes speaking "Yes, I'm listening" THEN there is no buffer time for the audio system to settle before command recognition begins

### Expected Behavior (Correct)

2.1 WHEN the wake word "Jarvis" is detected and TTS speaks "Yes, I'm listening" THEN the system SHALL wait for TTS to complete speaking before starting to listen for commands

2.2 WHEN TTS completes speaking "Yes, I'm listening" THEN the system SHALL wait an additional buffer period (0.5-1.0 seconds) for audio system to settle before listening for commands

2.3 WHEN the user speaks a command after hearing "Yes, I'm listening" and the buffer period THEN the system SHALL successfully capture and recognize the voice command

2.4 WHEN the microphone begins listening for commands THEN it SHALL only capture audio spoken after the TTS completion and buffer period, not TTS output or echo

### Unchanged Behavior (Regression Prevention)

3.1 WHEN the wake word "Jarvis" is spoken THEN the system SHALL CONTINUE TO detect it correctly and respond with "Yes, I'm listening"

3.2 WHEN no speech is detected during wake word listening THEN the system SHALL CONTINUE TO timeout appropriately and return to listening for the wake word

3.3 WHEN a command is recognized successfully THEN the system SHALL CONTINUE TO process it through the agent and speak the response

3.4 WHEN exit commands ("exit", "quit", "goodbye", "bye") are spoken THEN the system SHALL CONTINUE TO shut down gracefully

3.5 WHEN ambient noise calibration occurs THEN the system SHALL CONTINUE TO adjust the recognizer for ambient noise levels

3.6 WHEN speech recognition times out waiting for a command THEN the system SHALL CONTINUE TO provide appropriate feedback and return to wake word listening
