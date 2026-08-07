"""
Langfuse integration for tracking LLM token usage and costs.
Best practices implementation following Langfuse documentation.
"""
import os
from typing import Optional, Dict, Any
from langfuse import Langfuse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class LangfuseTracker:
    """Singleton class for Langfuse token and cost tracking."""
    
    _instance: Optional['LangfuseTracker'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize Langfuse tracker with API credentials."""
        if self._initialized:
            return
        
        self.public_key = os.getenv('LANGFUSE_PUBLIC_KEY')
        self.secret_key = os.getenv('LANGFUSE_SECRET_KEY')
        self.base_url = os.getenv('LANGFUSE_BASE_URL', 'https://us.cloud.langfuse.com')
        
        if not self.public_key or not self.secret_key:
            raise ValueError(
                "LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY must be set in environment variables"
            )
        
        self.client = Langfuse(
            public_key=self.public_key,
            secret_key=self.secret_key,
            host=self.base_url,
            threads=2,
            flush_interval=1.0,
            flush_at=1,
            max_retries=3
        )
        
        # Verify connection
        try:
            self.client.auth_check()
            print("✓ Langfuse connection verified")
        except Exception as e:
            print(f"⚠ Langfuse connection warning: {e}")
        
        self._initialized = True
    
    def track_llm_call(
        self,
        name: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cost: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None
    ):
        """
        Track an LLM API call with token usage and cost information.
        
        Args:
            name: Name/identifier for this LLM call
            model: Model name (e.g., 'gpt-4', 'claude-3-opus')
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens generated
            cost: Optional cost in USD
            metadata: Optional metadata dictionary
            error: Optional error message if the call failed
            input_data: Optional input data for the call
            output_data: Optional output data from the call
        """
        try:
            self.client.generation(
                name=name,
                model=model,
                input=input_data or {"tokens": input_tokens},
                output=output_data or {"tokens": output_tokens},
                usage={
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": input_tokens + output_tokens
                },
                metadata=metadata or {},
                status_message=error,
                level="WARNING" if error else "DEFAULT"
            )
        except Exception as e:
            print(f"⚠ Failed to track LLM call: {e}")
    
    def track_span(
        self,
        name: str,
        metadata: Optional[Dict[str, Any]] = None,
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None
    ):
        """
        Track a general span (function execution, operation, etc).
        
        Args:
            name: Name of the span
            metadata: Optional metadata dictionary
            input_data: Optional input data
            output_data: Optional output data
            error: Optional error message
        """
        try:
            self.client.span(
                name=name,
                input=input_data,
                output=output_data,
                metadata=metadata or {},
                status_message=error,
                level="WARNING" if error else "DEFAULT"
            )
        except Exception as e:
            print(f"⚠ Failed to track span: {e}")
    
    def track_function(self, name: Optional[str] = None):
        """
        Decorator to track function calls with error handling.

        Usage:
            @tracker.track_function("my_function")
            def my_function():
                pass
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                trace = self.client.trace(name=name or func.__name__)
                try:
                    span = trace.span(name=f"{func.__name__}_execution")
                    result = func(*args, **kwargs)
                    span.end()
                    return result
                except Exception as e:
                    self.track_span(
                        name=func.__name__,
                        error=str(e),
                        metadata={"status": "error"}
                    )
                    raise
                finally:
                    self.flush()
            return wrapper
        return decorator
    
    def create_trace(self, name: str) -> Any:
        """
        Create a trace for grouping related operations.

        Usage:
            trace = tracker.create_trace("my_operation")
            span = trace.span(name="sub_operation")
        """
        return self.client.trace(name=name)

    def flush(self):
        """Flush any pending data to Langfuse."""
        try:
            self.client.flush()
        except Exception as e:
            print(f"⚠ Failed to flush Langfuse data: {e}")


def get_tracker() -> LangfuseTracker:
    """Get or create the global Langfuse tracker instance."""
    return LangfuseTracker()
