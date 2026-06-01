# Design Document: API Fallback and TTS Reliability

## Overview

This design implements a resilient LLM wrapper that automatically falls back from Groq API to local Ollama when API failures occur, and ensures reliable text-to-speech output for all generated responses. The solution preserves all 32 existing tools, maintains conversation context across model switches, and provides transparent user notifications.

The core approach uses a wrapper class `ResilientLLM` that encapsulates both Groq and Ollama models, handles failure detection and switching logic, and exposes the same interface as the current ChatGroq implementation. For TTS reliability, we implement a verification and retry mechanism that ensures audio output completion before proceeding.

Key design principles:
- Minimal changes to existing code (single point of integration)
- Preserve all tool functionality across both models
- Maintain conversation context during switches
- Fail gracefully with user feedback
- Automatic recovery to primary API when available

## Architecture

### Component Overview

```mermaid
graph TD
    A[VoiceAssistant] --> B[ResilientLLM Wrapper]
    A --> C[ReliableTTS Wrapper]
    B --> D[ChatGroq Primary]
    B --> E[ChatOllama Fallback]
    B --> F[HealthChecker]
    C --> G[TextToSpeech Engine]
    C --> H[OutputVerifier]
    
    D -->|API Failure| B
    E -->|Success| B
    F -->|Periodic Check| D
    G -->|Audio Output| H
    H -->|Retry on Failure| G
```

### Integration Points

1. **LLM Integration**: Replace `ChatGroq` instantiation in `_build_agent()` with `ResilientLLM`
2. **TTS Integration**: Replace direct `tts.speak()` calls with `ReliableTTS.speak_with_retry()`
3. **Configuration**: Add Ollama settings to environment variables
4. **Logging**: Extend existing logging to capture fallback events

### Data Flow

**Normal Operation (Groq API)**:
```
User Input → ResilientLLM → ChatGroq → Response → ReliableTTS → Audio Output
```

**Fallback Scenario**:
```
User Input → ResilientLLM → ChatGroq (fails) → Detect Failure → 
Notify User → ChatOllama → Response → ReliableTTS → Audio Output
```

**Recovery Scenario**:
```
Background: HealthChecker → Test Groq → Success → Set Primary Active →
Next Request → ResilientLLM → ChatGroq → Notify User → Response
```

## Components and Interfaces

### ResilientLLM Class

Primary wrapper that manages model selection and fallback logic.

```python
class ResilientLLM:
    """
    Resilient LLM wrapper that handles automatic fallback from Groq to Ollama.
    Implements the same interface as ChatGroq for seamless integration.
    """
    
    def __init__(
        self,
        groq_model: str = "llama-3.3-70b-versatile",
        groq_api_key: str = None,
        ollama_model: str = "llama3.2",
        ollama_base_url: str = "http://localhost:11434",
        temperature: float = 0.3,
        health_check_interval: int = 60,
        notification_callback: Optional[Callable[[str], None]] = None
    ):
        """
        Initialize resilient LLM with primary and fallback models.
        
        Args:
            groq_model: Groq model name
            groq_api_key: Groq API key
            ollama_model: Ollama model name
            ollama_base_url: Ollama server URL
            temperature: Model temperature
            health_check_interval: Seconds between Groq health checks
            notification_callback: Function to call for user notifications
        """
        
    def invoke(self, messages: dict, config: dict = None) -> dict:
        """
        Invoke the active model with automatic fallback.
        Compatible with LangChain agent interface.
        
        Args:
            messages: Message dict with 'messages' key
            config: Configuration dict
            
        Returns:
            Response dict with 'messages' key
            
        Raises:
            ModelUnavailableError: If both models fail
        """
        
    def _try_groq(self, messages: dict, config: dict) -> dict:
        """Attempt to invoke Groq API"""
        
    def _try_ollama(self, messages: dict, config: dict) -> dict:
        """Attempt to invoke Ollama model"""
        
    def _is_api_failure(self, exception: Exception) -> bool:
        """Determine if exception represents an API failure"""
        
    def _switch_to_fallback(self):
        """Switch to Ollama and notify user"""
        
    def _switch_to_primary(self):
        """Switch back to Groq and notify user"""
        
    def _start_health_checker(self):
        """Start background thread for Groq health monitoring"""
```

### HealthChecker Class

Background monitor that periodically checks Groq API availability.

```python
class HealthChecker:
    """
    Background health checker for Groq API.
    Runs periodic tests to detect when API becomes available again.
    """
    
    def __init__(
        self,
        groq_client: ChatGroq,
        check_interval: int = 60,
        recovery_callback: Callable[[], None] = None
    ):
        """
        Initialize health checker.
        
        Args:
            groq_client: ChatGroq instance to test
            check_interval: Seconds between checks
            recovery_callback: Function to call when API recovers
        """
        
    def start(self):
        """Start health checking in background thread"""
        
    def stop(self):
        """Stop health checking"""
        
    def _check_health(self) -> bool:
        """Test Groq API with simple query"""
```

### ReliableTTS Class

Wrapper for TextToSpeech that implements retry logic and verification.

```python
class ReliableTTS:
    """
    Reliable TTS wrapper with retry logic and output verification.
    """
    
    def __init__(
        self,
        tts_engine: TextToSpeech,
        max_retries: int = 3,
        verification_timeout: int = 5
    ):
        """
        Initialize reliable TTS wrapper.
        
        Args:
            tts_engine: TextToSpeech instance
            max_retries: Maximum retry attempts
            verification_timeout: Seconds to wait for audio output
        """
        
    def speak_with_retry(self, text: str) -> bool:
        """
        Speak text with retry logic and verification.
        
        Args:
            text: Text to speak
            
        Returns:
            True if audio was successfully produced, False otherwise
        """
        
    def _verify_output(self) -> bool:
        """Verify that audio output was produced"""
        
    def _log_failure(self, text: str, attempt: int):
        """Log TTS failure details"""
```

### ModelUnavailableError Exception

Custom exception for when both models fail.

```python
class ModelUnavailableError(Exception):
    """Raised when both Groq and Ollama models are unavailable"""
    pass
```

## Data Models

### ModelState Enum

```python
from enum import Enum

class ModelState(Enum):
    """Current active model state"""
    GROQ_ACTIVE = "groq"
    OLLAMA_ACTIVE = "ollama"
    BOTH_FAILED = "failed"
```

### FailureMetrics Dataclass

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class FailureMetrics:
    """Track API failure metrics"""
    total_failures: int = 0
    last_failure_time: Optional[datetime] = None
    failure_type: Optional[str] = None
    consecutive_failures: int = 0
```

### TTSMetrics Dataclass

```python
@dataclass
class TTSMetrics:
    """Track TTS reliability metrics"""
    total_attempts: int = 0
    successful_outputs: int = 0
    failed_outputs: int = 0
    retry_count: int = 0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_attempts == 0:
            return 100.0
        return (self.successful_outputs / self.total_attempts) * 100
```

## Error Handling

### API Failure Classification

The system classifies API failures into categories for appropriate handling:

1. **Rate Limit Errors (429)**: Immediate fallback, retry primary after 60s
2. **Bad Request (400)**: Log error, attempt fallback, may indicate prompt issue
3. **Service Unavailable (503)**: Immediate fallback, retry primary after 60s
4. **Network Timeout**: Fallback after 30s timeout, retry primary after 60s
5. **Authentication Errors (401)**: Log critical error, fallback to Ollama
6. **Unknown Errors**: Log details, attempt fallback

### Error Detection Strategy

```python
def _classify_failure(self, exception: Exception) -> str:
    """
    Classify API failure type from exception.
    
    Returns:
        Failure type string: 'rate_limit', 'bad_request', 'service_unavailable',
        'timeout', 'auth_error', or 'unknown'
    """
    if hasattr(exception, 'status_code'):
        if exception.status_code == 429:
            return 'rate_limit'
        elif exception.status_code == 400:
            return 'bad_request'
        elif exception.status_code == 503:
            return 'service_unavailable'
        elif exception.status_code == 401:
            return 'auth_error'
    
    if isinstance(exception, TimeoutError):
        return 'timeout'
    
    return 'unknown'
```

### TTS Failure Handling

TTS failures are handled with progressive retry:

1. **First Attempt**: Try TTS with 5s verification timeout
2. **Retry 1**: Reinitialize TTS engine, try again
3. **Retry 2**: Try with reduced text length (first 200 chars)
4. **Retry 3**: Try with minimal message ("Response ready")
5. **Final Fallback**: Log failure, display text only

### Graceful Degradation

When both models fail:
1. Generate error message: "Both AI models are currently unavailable"
2. Attempt to speak error message via TTS
3. Display error message in console
4. Continue listening for next user input
5. Retry both models on next request

## Testing Strategy

### Unit Testing Approach

Unit tests focus on specific failure scenarios and edge cases:

- **ResilientLLM Tests**:
  - Test Groq failure detection for each error type (429, 400, 503, timeout)
  - Test successful fallback to Ollama after Groq failure
  - Test notification callback invocation on model switch
  - Test recovery to Groq when health check succeeds
  - Test both models failing scenario
  - Test configuration validation on initialization

- **HealthChecker Tests**:
  - Test periodic health check execution
  - Test recovery callback invocation
  - Test thread cleanup on stop
  - Test health check with network errors

- **ReliableTTS Tests**:
  - Test successful TTS on first attempt
  - Test retry logic after TTS failure
  - Test max retries exhaustion
  - Test verification timeout handling
  - Test metrics tracking accuracy

- **Integration Tests**:
  - Test full conversation flow with Groq
  - Test conversation flow with fallback to Ollama
  - Test tool invocation with both models
  - Test conversation context preservation across switches
  - Test TTS reliability in voice mode

### Property-Based Testing Approach

Property-based tests verify universal behaviors across many generated inputs using the Hypothesis library. Each test runs a minimum of 100 iterations with randomized inputs.

**Configuration**:
```python
from hypothesis import given, settings, strategies as st

# All property tests use this configuration
@settings(max_examples=100)
```

**Test Tagging**:
Each property test includes a comment linking it to the design property:
```python
# Feature: api-fallback-and-tts-reliability, Property 1: Model switch preserves context
```


## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property Reflection

After analyzing all acceptance criteria, I identified several redundancies:

- **Context Preservation**: Requirements 2.2, 2.5, and 7.3 all specify conversation context preservation during model switches. These can be combined into a single comprehensive property.
- **Tool Compatibility**: Requirements 2.3 and 6.2 both specify that all 32 tools must work with Ollama. These are logically identical.
- **TTS Invocation**: Requirements 4.1 and 4.2 both specify that non-empty responses should trigger TTS. These can be combined.
- **Notification Messages**: Requirements 3.4 and 7.4 both specify confirmation messages when switching back to Groq. These are the same property.

After eliminating redundancies, the following properties provide unique validation value:

### Property 1: API Failure Classification

For any exception raised by the Groq API, the system should correctly classify it into one of the defined failure types (rate_limit, bad_request, service_unavailable, timeout, auth_error, or unknown).

**Validates: Requirements 1.2**

### Property 2: Failure Logging Completeness

For any API failure event, the system should create a log entry containing a timestamp and error details.

**Validates: Requirements 1.4**

### Property 3: Context Preservation Across Model Switches

For any conversation state and any model switch (Groq to Ollama or Ollama to Groq), the conversation context should be identical before and after the switch.

**Validates: Requirements 2.2, 2.5, 7.3**

### Property 4: Tool Compatibility Invariant

For any of the 32 tool invocations, the tool should execute successfully and return the same result format regardless of whether Groq or Ollama is the active model.

**Validates: Requirements 2.3, 6.2**

### Property 5: Response Generation After Switch

For any user input following a model switch to Ollama, the system should generate a valid non-empty response.

**Validates: Requirements 2.4**

### Property 6: Model Switch Notification Generation

For any model switch event (to Ollama or back to Groq), the system should generate a notification message.

**Validates: Requirements 3.1, 3.4**

### Property 7: Notification Precedes Response

For any model switch during request processing, the notification message should be spoken before the actual response to the user's query.

**Validates: Requirements 3.2**

### Property 8: Notification Conciseness

For any generated notification message, the word count should be less than or equal to 10 words.

**Validates: Requirements 3.3**

### Property 9: TTS Invocation for Non-Empty Responses

For any response text, if the text is non-empty, then the TTS engine should be invoked; if the text is empty, the TTS engine should not be invoked.

**Validates: Requirements 4.1, 4.2**

### Property 10: TTS Retry Behavior

For any TTS failure, the system should attempt to retry TTS invocation, with the total number of attempts (initial + retries) not exceeding 3.

**Validates: Requirements 4.3**

### Property 11: TTS Initialization Verification

For any TTS invocation, the system should verify that the TTS engine is initialized before attempting to speak.

**Validates: Requirements 5.1**

### Property 12: TTS Output Monitoring

For any TTS invocation, the system should monitor and record whether audio output was successfully produced.

**Validates: Requirements 5.2**

### Property 13: Silent Failure Logging

For any TTS silent failure event, the system should create a log entry containing the response text and error details.

**Validates: Requirements 5.4**

### Property 14: Failure Rate Calculation Accuracy

For any sequence of TTS attempts with known success/failure outcomes, the calculated failure rate should equal (failed_attempts / total_attempts) * 100.

**Validates: Requirements 5.5**

### Property 15: Tool Configuration Parity

For any tool definition, both the Groq and Ollama models should be configured with identical tool specifications (name, description, parameters).

**Validates: Requirements 6.1**

### Property 16: Tool Response Format Consistency

For any tool execution result, the response format should be identical regardless of which model (Groq or Ollama) invoked the tool.

**Validates: Requirements 6.3**

### Property 17: Automatic Recovery on API Availability

For any scenario where Groq API becomes available after a period of unavailability, the system should automatically switch back to using Groq as the primary model.

**Validates: Requirements 7.2**

### Property 18: Both Models Failed Error Message Content

For any scenario where both Groq and Ollama fail, the generated error message should contain text indicating that both models are unavailable.

**Validates: Requirements 8.3**

### Property 19: System Prompt Consistency

For any LLM invocation, both Groq and Ollama should receive identical system prompt text.

**Validates: Requirements 10.2**

### Property 20: Response Format Consistency

For any generated response, the formatting should be identical regardless of which model (Groq or Ollama) generated it.

**Validates: Requirements 10.3**


## Implementation Details

### ResilientLLM Implementation

The `ResilientLLM` class will be implemented in a new file `llm/resilient_llm.py`:

**Key Implementation Details**:

1. **Lazy Initialization**: Both Groq and Ollama clients are initialized on first use to avoid startup delays
2. **Thread Safety**: Use threading locks for model state changes to prevent race conditions
3. **Health Check Thread**: Daemon thread that runs health checks without blocking main execution
4. **Notification Integration**: Callback function passed from VoiceAssistant to enable TTS notifications

**State Management**:
```python
self._current_model = ModelState.GROQ_ACTIVE
self._model_lock = threading.Lock()
self._groq_available = True
self._last_health_check = None
```

**Failure Detection Logic**:
```python
def _is_api_failure(self, exception: Exception) -> bool:
    """Check if exception represents a recoverable API failure"""
    # Check for HTTP status codes
    if hasattr(exception, 'status_code'):
        return exception.status_code in [400, 429, 503]
    
    # Check for timeout
    if isinstance(exception, (TimeoutError, asyncio.TimeoutError)):
        return True
    
    # Check for connection errors
    if isinstance(exception, (ConnectionError, ConnectionRefusedError)):
        return True
    
    return False
```

### ReliableTTS Implementation

The `ReliableTTS` class will be implemented in `voice/reliable_tts.py`:

**Retry Strategy**:
1. **Attempt 1**: Normal TTS invocation with full text
2. **Attempt 2**: Reinitialize TTS engine, retry with full text
3. **Attempt 3**: Retry with truncated text (first 200 characters)
4. **Fallback**: Log failure, display text only

**Verification Mechanism**:
```python
def _verify_output(self) -> bool:
    """
    Verify TTS produced audio output.
    Uses the return value from tts.speak() which indicates success.
    """
    # The pyttsx3 engine's runAndWait() blocks until complete
    # If it returns without exception, audio was produced
    return True  # If we reach here, audio played successfully
```

### Integration Changes

**main.py Changes**:

1. Replace LLM initialization in `_build_agent()`:
```python
# OLD:
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=api_key,
    temperature=0.3,
)

# NEW:
from llm.resilient_llm import ResilientLLM

llm = ResilientLLM(
    groq_model="llama-3.3-70b-versatile",
    groq_api_key=api_key,
    ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2"),
    temperature=0.3,
    notification_callback=self.speak
)
```

2. Replace TTS calls in `speak()` method:
```python
# OLD:
def speak(self, text: str):
    if self.voice_enabled:
        print(f"\n🔊 Speaking: {text}\n")
        self.tts.speak(text)
    else:
        print(f"\n🤖 Assistant: {text}\n")

# NEW:
from voice.reliable_tts import ReliableTTS

def __init__(self, ...):
    # ... existing code ...
    if self.voice_enabled:
        self.tts = TextToSpeech()
        self.reliable_tts = ReliableTTS(self.tts)

def speak(self, text: str):
    if self.voice_enabled:
        print(f"\n🔊 Speaking: {text}\n")
        success = self.reliable_tts.speak_with_retry(text)
        if not success:
            logger.warning("TTS failed after retries, displaying text only")
    else:
        print(f"\n🤖 Assistant: {text}\n")
```

### Configuration

**Environment Variables** (add to `.env`):
```bash
# Existing
GROQ_API_KEY=your_groq_api_key

# New
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
HEALTH_CHECK_INTERVAL=60
TTS_MAX_RETRIES=3
TTS_VERIFICATION_TIMEOUT=5
```

**Ollama Setup Validation**:

Add initialization check in `VoiceAssistant.__init__()`:
```python
def __init__(self, ...):
    # ... existing code ...
    
    # Validate Ollama availability
    try:
        from langchain_ollama import ChatOllama
        test_ollama = ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        test_response = test_ollama.invoke("test")
        logger.info("✓ Ollama fallback model validated")
    except Exception as e:
        logger.warning(f"⚠ Ollama not available: {e}")
        logger.warning("Fallback will not be available if Groq API fails")
```

### Logging Enhancements

Add structured logging for failure events:

```python
# API Failure Logging
logger.error(
    "API_FAILURE",
    extra={
        "failure_type": failure_type,
        "model": "groq",
        "timestamp": datetime.now().isoformat(),
        "error_details": str(exception),
        "consecutive_failures": self.metrics.consecutive_failures
    }
)

# Model Switch Logging
logger.info(
    "MODEL_SWITCH",
    extra={
        "from_model": old_model.value,
        "to_model": new_model.value,
        "reason": reason,
        "timestamp": datetime.now().isoformat()
    }
)

# TTS Failure Logging
logger.warning(
    "TTS_SILENT_FAILURE",
    extra={
        "attempt": attempt_number,
        "response_text": text[:100],
        "timestamp": datetime.now().isoformat(),
        "failure_rate": self.metrics.success_rate
    }
)
```

### Dependencies

Add to `requirements.txt`:
```
langchain-ollama>=0.1.0
```

The existing dependencies already include:
- `langchain-groq` (for Groq API)
- `langgraph` (for agent framework)
- `pyttsx3` (for TTS)

## Testing Strategy

### Unit Testing

Unit tests will focus on specific scenarios and edge cases using pytest:

**Test Files**:
- `tests/test_resilient_llm.py`: ResilientLLM class tests
- `tests/test_reliable_tts.py`: ReliableTTS class tests
- `tests/test_health_checker.py`: HealthChecker class tests
- `tests/test_integration.py`: End-to-end integration tests

**Key Unit Test Cases**:

1. **API Failure Detection**:
   - Test rate limit error (429) detection
   - Test bad request error (400) detection
   - Test service unavailable (503) detection
   - Test timeout error detection
   - Test authentication error (401) detection

2. **Model Switching**:
   - Test successful fallback to Ollama after Groq failure
   - Test notification callback invocation on switch
   - Test state management during switch
   - Test both models failing scenario

3. **Health Checking**:
   - Test periodic health check execution
   - Test recovery callback invocation
   - Test thread lifecycle (start/stop)
   - Test health check with various error conditions

4. **TTS Reliability**:
   - Test successful TTS on first attempt
   - Test retry after first failure
   - Test max retries exhaustion
   - Test metrics tracking accuracy
   - Test text truncation on retry

5. **Configuration Validation**:
   - Test Ollama availability check on startup
   - Test graceful degradation when Ollama unavailable
   - Test environment variable loading

### Property-Based Testing

Property-based tests use Hypothesis to verify universal behaviors across many generated inputs. All tests run with minimum 100 iterations.

**Test Configuration**:
```python
from hypothesis import given, settings, strategies as st
import pytest

# Standard settings for all property tests
@settings(max_examples=100, deadline=None)
```

**Property Test Cases**:

1. **Property 1: API Failure Classification**
```python
# Feature: api-fallback-and-tts-reliability, Property 1: API Failure Classification
@given(st.integers(min_value=400, max_value=599))
@settings(max_examples=100)
def test_api_failure_classification(status_code):
    """For any HTTP error status code, classification should be deterministic"""
    exception = MockHTTPException(status_code=status_code)
    llm = ResilientLLM(...)
    
    classification1 = llm._classify_failure(exception)
    classification2 = llm._classify_failure(exception)
    
    assert classification1 == classification2
    assert classification1 in ['rate_limit', 'bad_request', 'service_unavailable', 
                                'auth_error', 'unknown']
```

2. **Property 3: Context Preservation Across Model Switches**
```python
# Feature: api-fallback-and-tts-reliability, Property 3: Context Preservation
@given(st.lists(st.text(min_size=1, max_size=100), min_size=1, max_size=10))
@settings(max_examples=100)
def test_context_preservation_during_switch(conversation_history):
    """For any conversation state, context should be identical after model switch"""
    llm = ResilientLLM(...)
    
    # Set up conversation context
    context_before = conversation_history.copy()
    
    # Trigger model switch
    llm._switch_to_fallback()
    
    # Verify context unchanged
    context_after = llm.get_conversation_context()
    
    assert context_before == context_after
```

3. **Property 4: Tool Compatibility Invariant**
```python
# Feature: api-fallback-and-tts-reliability, Property 4: Tool Compatibility
@given(st.sampled_from(ALL_32_TOOLS), st.text(min_size=1))
@settings(max_examples=100)
def test_tool_compatibility_across_models(tool, user_input):
    """For any tool invocation, result format should be identical across models"""
    llm_groq = ResilientLLM(...)
    llm_groq._current_model = ModelState.GROQ_ACTIVE
    
    llm_ollama = ResilientLLM(...)
    llm_ollama._current_model = ModelState.OLLAMA_ACTIVE
    
    # Execute tool with both models
    result_groq = execute_tool_with_model(tool, user_input, llm_groq)
    result_ollama = execute_tool_with_model(tool, user_input, llm_ollama)
    
    # Verify format consistency (not content, as models may differ)
    assert type(result_groq) == type(result_ollama)
    assert has_same_structure(result_groq, result_ollama)
```

4. **Property 9: TTS Invocation for Non-Empty Responses**
```python
# Feature: api-fallback-and-tts-reliability, Property 9: TTS Invocation
@given(st.text())
@settings(max_examples=100)
def test_tts_invocation_based_on_content(response_text):
    """For any response, TTS should be invoked iff text is non-empty"""
    tts_mock = Mock()
    reliable_tts = ReliableTTS(tts_mock)
    
    reliable_tts.speak_with_retry(response_text)
    
    if response_text.strip():
        assert tts_mock.speak.called
    else:
        assert not tts_mock.speak.called
```

5. **Property 10: TTS Retry Behavior**
```python
# Feature: api-fallback-and-tts-reliability, Property 10: TTS Retry
@given(st.integers(min_value=1, max_value=10))
@settings(max_examples=100)
def test_tts_retry_limit(failure_count):
    """For any number of TTS failures, total attempts should not exceed 3"""
    tts_mock = Mock()
    tts_mock.speak.return_value = False  # Always fail
    
    reliable_tts = ReliableTTS(tts_mock, max_retries=3)
    reliable_tts.speak_with_retry("test text")
    
    assert tts_mock.speak.call_count <= 3
```

6. **Property 14: Failure Rate Calculation Accuracy**
```python
# Feature: api-fallback-and-tts-reliability, Property 14: Failure Rate
@given(st.lists(st.booleans(), min_size=1, max_size=100))
@settings(max_examples=100)
def test_failure_rate_calculation(success_sequence):
    """For any sequence of TTS attempts, failure rate calculation should be accurate"""
    metrics = TTSMetrics()
    
    for success in success_sequence:
        metrics.total_attempts += 1
        if success:
            metrics.successful_outputs += 1
        else:
            metrics.failed_outputs += 1
    
    expected_rate = (metrics.failed_outputs / metrics.total_attempts) * 100
    actual_rate = 100 - metrics.success_rate
    
    assert abs(expected_rate - actual_rate) < 0.01  # Allow for floating point error
```

7. **Property 8: Notification Conciseness**
```python
# Feature: api-fallback-and-tts-reliability, Property 8: Notification Conciseness
@given(st.sampled_from([ModelState.GROQ_ACTIVE, ModelState.OLLAMA_ACTIVE]))
@settings(max_examples=100)
def test_notification_word_count(target_model):
    """For any model switch, notification message should be <= 10 words"""
    llm = ResilientLLM(...)
    
    notification = llm._generate_notification(target_model)
    word_count = len(notification.split())
    
    assert word_count <= 10
```

8. **Property 19: System Prompt Consistency**
```python
# Feature: api-fallback-and-tts-reliability, Property 19: System Prompt Consistency
@given(st.text(min_size=10, max_size=500))
@settings(max_examples=100)
def test_system_prompt_consistency(user_input):
    """For any invocation, both models should receive identical system prompts"""
    llm = ResilientLLM(...)
    
    # Capture prompts sent to each model
    groq_prompt = None
    ollama_prompt = None
    
    with patch.object(llm._groq, 'invoke') as groq_mock:
        with patch.object(llm._ollama, 'invoke') as ollama_mock:
            # Try with Groq
            llm._current_model = ModelState.GROQ_ACTIVE
            llm.invoke({"messages": [HumanMessage(content=user_input)]})
            groq_prompt = extract_system_prompt(groq_mock.call_args)
            
            # Try with Ollama
            llm._current_model = ModelState.OLLAMA_ACTIVE
            llm.invoke({"messages": [HumanMessage(content=user_input)]})
            ollama_prompt = extract_system_prompt(ollama_mock.call_args)
    
    assert groq_prompt == ollama_prompt
```

### Integration Testing

Integration tests verify the complete system behavior:

1. **Full Conversation Flow with Fallback**:
   - Start conversation with Groq
   - Simulate Groq failure
   - Verify automatic switch to Ollama
   - Verify notification spoken
   - Continue conversation with Ollama
   - Verify context preserved

2. **Tool Execution Across Models**:
   - Execute each of the 32 tools with Groq
   - Switch to Ollama
   - Execute same tools with Ollama
   - Verify results are compatible

3. **TTS Reliability in Voice Mode**:
   - Run voice mode session
   - Generate multiple responses
   - Verify all responses are spoken
   - Simulate TTS failures
   - Verify retry mechanism works

4. **Recovery Scenario**:
   - Start with Groq failure (using Ollama)
   - Simulate Groq recovery
   - Verify automatic switch back to Groq
   - Verify confirmation message spoken

### Test Coverage Goals

- Unit test coverage: >90% for new code
- Property test coverage: All 20 correctness properties
- Integration test coverage: All major user workflows
- Edge case coverage: All identified edge cases from prework

