"""
Example usage of Langfuse tracker for monitoring LLM token usage.
Uses actual Langfuse cloud integration.
"""
import os
from dotenv import load_dotenv
from .langfuse_tracker import get_tracker

# Load environment variables
load_dotenv()

# Initialize tracker
tracker = get_tracker()


def example_track_openai_call():
    """Example of tracking an OpenAI API call."""

    # Simulate an LLM call response with token counts
    model = "gpt-4"
    input_tokens = 150
    output_tokens = 250

    # Calculate rough cost (GPT-4 pricing example)
    # Input: $0.03 per 1K tokens, Output: $0.06 per 1K tokens
    cost = (input_tokens * 0.03 + output_tokens * 0.06) / 1000

    # Track the call with real Langfuse
    tracker.track_llm_call(
        name="openai_chat_completion",
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost=cost,
        metadata={
            "temperature": 0.7,
            "max_tokens": 500,
            "endpoint": "/v1/chat/completions"
        },
        input_data={"prompt": "What is Python?"},
        output_data={"response": "Python is a programming language..."}
    )

    print(f"✓ Tracked OpenAI call: {input_tokens + output_tokens} total tokens, ${cost:.4f}")


def example_track_failed_call():
    """Example of tracking a failed LLM call."""

    tracker.track_llm_call(
        name="failed_llm_call",
        model="gpt-4",
        input_tokens=100,
        output_tokens=0,
        error="Rate limit exceeded",
        metadata={"retry_count": 2, "timestamp": "2026-08-07"}
    )

    print("✓ Tracked failed call with error")


def example_track_span():
    """Example of tracking a general operation span."""

    tracker.track_span(
        name="data_processing",
        input_data={"records": 1000},
        output_data={"processed": 1000, "errors": 0},
        metadata={"processing_time": 2.5, "status": "completed"}
    )

    print("✓ Tracked span operation")


@tracker.track_function("decorated_function")
def example_decorated_function():
    """Function with automatic error tracking via decorator."""
    print("This function is being tracked by Langfuse")
    return "Success"


if __name__ == "__main__":
    print("Langfuse Token Usage Tracking Examples\n")

    try:
        example_track_openai_call()
        example_track_failed_call()
        example_track_span()
        result = example_decorated_function()
        print(f"✓ {result}")

        # Flush any pending data
        tracker.flush()
        print("\n✓ All data flushed to Langfuse")
        print("📊 Check your dashboard at: https://us.cloud.langfuse.com")

    except ValueError as e:
        print(f"⚠ Setup required: {e}")
        print("\nTo use Langfuse, set these environment variables:")
        print("  LANGFUSE_PUBLIC_KEY=your_public_key")
        print("  LANGFUSE_SECRET_KEY=your_secret_key")
        print("  LANGFUSE_BASE_URL=https://us.cloud.langfuse.com")
