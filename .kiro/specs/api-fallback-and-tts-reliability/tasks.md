# Implementation Plan: API Fallback and TTS Reliability

## Overview

This implementation adds resilient LLM wrapper with automatic Groq-to-Ollama fallback and reliable TTS output verification. The approach uses minimal integration points: replace ChatGroq with ResilientLLM in `_build_agent()` and wrap TTS calls with ReliableTTS. All 32 tools are preserved, conversation context is maintained across switches, and users receive voice notifications during model transitions.

## Tasks

- [x] 1. Create core data models and exceptions
  - Create `llm/resilient_llm.py` file
  - Define `ModelState` enum (GROQ_ACTIVE, OLLAMA_ACTIVE, BOTH_FAILED)
  - Define `FailureMetrics` dataclass for tracking API failures
  - Define `ModelUnavailableError` exception class
  - _Requirements: 1.2, 8.1_

- [x] 2. Implement ResilientLLM wrapper class
  - [x] 2.1 Create ResilientLLM class with initialization
    - Implement `__init__` method with Groq and Ollama configuration
    - Initialize both ChatGroq and ChatOllama clients
    - Set up threading lock for state management
    - Initialize failure metrics tracking
    - _Requirements: 2.1, 6.1, 9.1_
  
  - [x] 2.2 Implement failure detection and classification
    - Implement `_is_api_failure()` method to detect recoverable failures
    - Implement `_classify_failure()` method for error categorization
    - Handle rate limits (429), bad requests (400), service unavailable (503), timeouts
    - _Requirements: 1.1, 1.2, 1.3_
  
  - [ ]* 2.3 Write property test for failure classification
    - **Property 1: API Failure Classification**
    - **Validates: Requirements 1.2**
  
  - [x] 2.4 Implement primary invoke method with fallback logic
    - Implement `invoke()` method compatible with LangChain agent interface
    - Try Groq first, catch exceptions, classify failures
    - Automatically fallback to Ollama on API failures
    - Preserve message format and configuration
    - _Requirements: 2.1, 2.4, 6.4_
  
  - [ ]* 2.5 Write property test for context preservation
    - **Property 3: Context Preservation Across Model Switches**
    - **Validates: Requirements 2.2, 2.5, 7.3**
  
  - [x] 2.6 Implement model switching logic
    - Implement `_switch_to_fallback()` method
    - Implement `_switch_to_primary()` method
    - Update model state with thread safety
    - Invoke notification callback when switching
    - _Requirements: 2.1, 3.1, 3.2_
  
  - [ ]* 2.7 Write property test for notification generation
    - **Property 6: Model Switch Notification Generation**
    - **Property 8: Notification Conciseness**
    - **Validates: Requirements 3.1, 3.3, 3.4**

- [x] 3. Implement health checker for automatic recovery
  - [x] 3.1 Create HealthChecker class
    - Create `HealthChecker` class in `llm/resilient_llm.py`
    - Implement `__init__` with check interval and recovery callback
    - Implement `start()` method to launch background thread
    - Implement `stop()` method for cleanup
    - _Requirements: 7.1_
  
  - [x] 3.2 Implement health check logic
    - Implement `_check_health()` method to test Groq API
    - Send simple test query to verify API availability
    - Handle exceptions gracefully
    - Invoke recovery callback on successful check
    - _Requirements: 7.1, 7.2_
  
  - [ ]* 3.3 Write unit tests for health checker
    - Test periodic execution
    - Test recovery callback invocation
    - Test thread lifecycle
    - _Requirements: 7.1, 7.2_

- [x] 4. Implement reliable TTS wrapper
  - [x] 4.1 Create ReliableTTS class
    - Create `voice/reliable_tts.py` file
    - Define `TTSMetrics` dataclass for tracking success/failure rates
    - Implement `ReliableTTS.__init__` with TTS engine and retry configuration
    - _Requirements: 4.3, 5.5_
  
  - [x] 4.2 Implement TTS retry logic
    - Implement `speak_with_retry()` method
    - Verify TTS engine initialization before invocation
    - Implement retry loop with max 3 attempts
    - Log failures with response text
    - _Requirements: 4.2, 4.3, 5.1, 5.3_
  
  - [ ]* 4.3 Write property test for TTS invocation
    - **Property 9: TTS Invocation for Non-Empty Responses**
    - **Validates: Requirements 4.1, 4.2**
  
  - [ ]* 4.4 Write property test for retry behavior
    - **Property 10: TTS Retry Behavior**
    - **Validates: Requirements 4.3**
  
  - [x] 4.5 Implement output verification and metrics
    - Implement `_verify_output()` method
    - Track successful and failed attempts in TTSMetrics
    - Calculate failure rate percentage
    - Log silent failures with details
    - _Requirements: 5.2, 5.4, 5.5_
  
  - [ ]* 4.6 Write property test for failure rate calculation
    - **Property 14: Failure Rate Calculation Accuracy**
    - **Validates: Requirements 5.5**

- [x] 5. Checkpoint - Ensure core components work independently
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Integrate ResilientLLM into main.py
  - [x] 6.1 Update VoiceAssistant initialization
    - Import ResilientLLM in main.py
    - Add Ollama configuration to environment variables
    - Validate Ollama availability on startup
    - Log warning if Ollama not available
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  
  - [x] 6.2 Replace ChatGroq with ResilientLLM in _build_agent()
    - Replace ChatGroq instantiation with ResilientLLM
    - Pass notification callback (self.speak) to ResilientLLM
    - Configure both Groq and Ollama models with same temperature
    - Ensure all 32 tools are passed to both models
    - _Requirements: 2.1, 2.3, 6.1, 6.2, 10.2_
  
  - [ ]* 6.3 Write property test for tool compatibility
    - **Property 4: Tool Compatibility Invariant**
    - **Property 15: Tool Configuration Parity**
    - **Validates: Requirements 2.3, 6.1, 6.2_
  
  - [ ]* 6.4 Write property test for system prompt consistency
    - **Property 19: System Prompt Consistency**
    - **Validates: Requirements 10.2**

- [x] 7. Integrate ReliableTTS into main.py
  - [x] 7.1 Update VoiceAssistant speak() method
    - Import ReliableTTS in main.py
    - Initialize ReliableTTS wrapper in `__init__` when voice_enabled
    - Replace direct tts.speak() calls with reliable_tts.speak_with_retry()
    - Handle TTS failure by displaying text only
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 7.2 Write property test for notification ordering
    - **Property 7: Notification Precedes Response**
    - **Validates: Requirements 3.2**

- [x] 8. Add logging and error handling
  - [x] 8.1 Implement structured logging for API failures
    - Add API_FAILURE log entries with timestamp and error details
    - Log failure type, model, and consecutive failure count
    - _Requirements: 1.4_
  
  - [x] 8.2 Implement structured logging for model switches
    - Add MODEL_SWITCH log entries with from/to models
    - Log switch reason and timestamp
    - _Requirements: 3.1, 3.4, 7.2_
  
  - [x] 8.3 Implement structured logging for TTS failures
    - Add TTS_SILENT_FAILURE log entries
    - Log attempt number, response text preview, and failure rate
    - _Requirements: 5.3, 5.4_
  
  - [x] 8.4 Implement graceful degradation for both models failing
    - Handle ModelUnavailableError in process_command()
    - Generate error message informing user both models unavailable
    - Speak error message via TTS
    - Continue listening for next input
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  
  - [ ]* 8.5 Write property test for error message content
    - **Property 18: Both Models Failed Error Message Content**
    - **Validates: Requirements 8.3**

- [x] 9. Add configuration and environment setup
  - [x] 9.1 Update requirements.txt
    - Add langchain-ollama>=0.1.0 dependency
    - _Requirements: 9.1_
  
  - [x] 9.2 Create environment variable documentation
    - Document OLLAMA_MODEL (default: llama3.2)
    - Document OLLAMA_BASE_URL (default: http://localhost:11434)
    - Document HEALTH_CHECK_INTERVAL (default: 60)
    - Document TTS_MAX_RETRIES (default: 3)
    - Document TTS_VERIFICATION_TIMEOUT (default: 5)
    - _Requirements: 9.1, 9.2_
  
  - [x] 9.3 Add Ollama setup validation
    - Test Ollama connection during VoiceAssistant initialization
    - Send test query to verify model availability
    - Log success or warning message
    - _Requirements: 9.1, 9.3, 9.4_

- [x] 10. Checkpoint - Ensure integration works end-to-end
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 11. Create property-based tests
  - [ ]* 11.1 Create test file for property tests
    - Create `tests/test_api_fallback_properties.py`
    - Import Hypothesis and configure settings (max_examples=100)
    - Set up test fixtures for ResilientLLM and ReliableTTS
  
  - [ ]* 11.2 Implement remaining property tests
    - **Property 2: Failure Logging Completeness**
    - **Property 5: Response Generation After Switch**
    - **Property 11: TTS Initialization Verification**
    - **Property 12: TTS Output Monitoring**
    - **Property 13: Silent Failure Logging**
    - **Property 16: Tool Response Format Consistency**
    - **Property 17: Automatic Recovery on API Availability**
    - **Property 20: Response Format Consistency**
    - **Validates: Requirements 1.4, 2.4, 5.1, 5.2, 5.4, 6.3, 7.2, 10.3**

- [ ] 12. Create integration tests
  - [ ]* 12.1 Create integration test file
    - Create `tests/test_api_fallback_integration.py`
    - Set up test fixtures with mock Groq and Ollama clients
  
  - [ ]* 12.2 Test full conversation flow with fallback
    - Test conversation starting with Groq
    - Simulate Groq failure mid-conversation
    - Verify automatic switch to Ollama
    - Verify notification spoken
    - Verify conversation continues with context preserved
    - _Requirements: 2.1, 2.2, 2.4, 2.5, 3.1, 3.2_
  
  - [ ]* 12.3 Test tool execution across models
    - Execute sample tools with Groq
    - Switch to Ollama
    - Execute same tools with Ollama
    - Verify results are compatible
    - _Requirements: 2.3, 6.2, 6.3, 6.4_
  
  - [ ]* 12.4 Test automatic recovery scenario
    - Start with Groq failure (using Ollama)
    - Simulate Groq recovery
    - Verify automatic switch back to Groq
    - Verify confirmation message spoken
    - _Requirements: 7.1, 7.2, 7.3, 7.4_
  
  - [ ]* 12.5 Test TTS reliability in voice mode
    - Generate multiple responses
    - Verify all responses are spoken
    - Simulate TTS failures
    - Verify retry mechanism works
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.2_

- [x] 13. Final checkpoint - Verify all requirements met
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties from design
- Integration tests verify end-to-end workflows
- The implementation preserves all 32 existing tools without modification
- Minimal changes to main.py ensure low risk of breaking existing functionality
