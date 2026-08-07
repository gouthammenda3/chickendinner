# This is a sample Python script with Langfuse tracing integration.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from langfuse import Langfuse

# Load environment variables
load_dotenv()

# Initialize Langfuse with synchronous settings
langfuse = Langfuse(
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    host=os.getenv("LANGFUSE_BASE_URL", "https://us.cloud.langfuse.com"),
    threads=2,
    flush_interval=1.0,
    flush_at=1
)

# Verify Langfuse is properly initialized
try:
    langfuse.auth_check()
    print("✓ Langfuse initialized successfully")
except Exception as e:
    print(f"⚠ Warning: Langfuse initialization failed: {e}")
    print("  Token tracking may not work, but application will continue")


def print_hi(name):
    """Print greeting with Langfuse tracing."""
    # Use a breakpoint in the code line below to debug your script.
    message = f'Hi, {name}'
    print(message)  # Press Ctrl+F8 to toggle the breakpoint.
    return message


def main():
    """Main entry point with Langfuse tracing."""
    try:
        # Track the main function execution
        trace = langfuse.trace(name="main_execution")

        # Create a span for the print_hi call
        span = trace.span(name="print_greeting")
        result = print_hi('PyCharm')
        span.end()
        print(f"Result: {result}")

        print("✓ Execution completed successfully")

    except Exception as e:
        print(f"Error: {e}")
        raise
    finally:
        # Ensure all traces are flushed to Langfuse
        langfuse.flush()
        # Give background threads time to actually post data before exiting
        time.sleep(2)


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
