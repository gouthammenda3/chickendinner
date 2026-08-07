# Token Usage Tracking with Langfuse

This module provides easy integration with Langfuse for monitoring and tracking LLM token usage and costs.

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Langfuse Credentials

Copy `.env.example` to `.env` and add your Langfuse API credentials:

```bash
cp .env.example .env
```

Then edit `.env` with your credentials from https://cloud.langfuse.com

```
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_SECRET_KEY=your_secret_key
```

### 3. Usage Examples

#### Basic Token Tracking
```python
from track_usage.langfuse_tracker import get_tracker

tracker = get_tracker()

tracker.track_llm_call(
    name="my_api_call",
    model="gpt-4",
    input_tokens=150,
    output_tokens=250,
    cost=0.0075,
    metadata={"temperature": 0.7}
)
```

#### Using Decorator
```python
@tracker.track_function("my_function")
def my_llm_function():
    # Your code here
    pass
```

#### Error Tracking
```python
tracker.track_llm_call(
    name="failed_call",
    model="gpt-4",
    input_tokens=100,
    output_tokens=0,
    error="Rate limit exceeded"
)
```

## Features

- **Token Counting**: Track input and output tokens
- **Cost Calculation**: Monitor spending across different models
- **Error Tracking**: Log failed API calls
- **Metadata**: Add custom metadata to track context
- **Automatic Flushing**: Ensure data is sent to Langfuse
- **Singleton Pattern**: Single tracker instance across your app

## Running Examples

```bash
python -m track_usage.example_usage
```

## Dashboard

View your token usage and costs at: https://cloud.langfuse.com

## Self-Hosted Option

If using self-hosted Langfuse, update the `.env` file:
```
LANGFUSE_HOST=http://your-server:3000
```

## Reference

- [Langfuse Documentation](https://langfuse.com/docs)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
- [Langfuse Python SDK](https://github.com/langfuse/langfuse-python)

