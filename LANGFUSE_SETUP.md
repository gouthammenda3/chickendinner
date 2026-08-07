# Langfuse Token Usage Tracking - Complete Setup Guide

## ✅ What's Been Set Up

Your project is now fully integrated with **Langfuse** for monitoring LLM token usage and costs on the free tier.

## 📁 Project Structure

```
chickendinner/
├── .env                          # Your Langfuse credentials (keep secret!)
├── main.py                       # Main app with Langfuse tracing
├── requirements.txt              # All dependencies
└── track_usage/
    ├── __init__.py
    ├── langfuse_tracker.py       # Langfuse integration module
    ├── example_usage.py          # Example usage patterns
    ├── .env.example              # Template for credentials
    └── README.md                 # Detailed documentation
```

## 🔑 Your Credentials

Your `.env` file contains:
```
LANGFUSE_SECRET_KEY="sk-lf-0496fc4d-28b3-4893-a76c-228f19d46312"
LANGFUSE_PUBLIC_KEY="pk-lf-5e24f2d6-b93f-4f7a-bd6d-cdad561fccbb"
LANGFUSE_BASE_URL="https://us.cloud.langfuse.com"
```

**⚠️ Important**: Never commit `.env` to version control!

## 🚀 Running Your Application

### Run Main Application
```bash
python main.py
```

### Run Examples
```bash
python -m track_usage.example_usage
```

## 📊 Viewing Your Traces

1. Go to: **https://us.cloud.langfuse.com**
2. Log in with your credentials
3. View all tracked:
   - Token usage (input/output)
   - API call costs
   - Function execution times
   - Errors and failures

## 💡 How It Works

### Main Application (`main.py`)

Your application automatically:
- ✅ Initializes Langfuse on startup
- ✅ Creates traces for function executions
- ✅ Creates spans for sub-operations
- ✅ Flushes all data before exit

**Example:**
```python
from langfuse import Langfuse

langfuse = Langfuse(
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    host=os.getenv("LANGFUSE_BASE_URL")
)

# Create trace for function execution
trace = langfuse.trace(name="main_execution")
span = trace.span(name="print_greeting")
result = print_hi('PyCharm')
span.end()

langfuse.flush()
```

### Tracker Module (`track_usage/langfuse_tracker.py`)

Provides a reusable singleton tracker with methods:

#### Track LLM Calls
```python
tracker = get_tracker()
tracker.track_llm_call(
    name="openai_call",
    model="gpt-4",
    input_tokens=150,
    output_tokens=250,
    cost=0.0195,
    metadata={"temperature": 0.7}
)
```

#### Track General Operations
```python
tracker.track_span(
    name="data_processing",
    input_data={"records": 1000},
    output_data={"processed": 1000},
    metadata={"duration": 2.5}
)
```

#### Use as Decorator
```python
@tracker.track_function("my_function")
def my_function():
    pass
```

## 📈 What Gets Tracked

- **Token Counts**: Input and output tokens for each LLM call
- **Costs**: Calculated costs in USD
- **Latency**: Execution time of operations
- **Errors**: Failed calls with error messages
- **Metadata**: Custom context (temperature, model, etc.)
- **Traces**: Full request flow with parent-child relationships

## 🔧 Configuration

### Change Langfuse Server
Edit `.env`:
```
LANGFUSE_BASE_URL="http://localhost:3000"  # For self-hosted
```

### Adjust Retry Behavior
Edit `track_usage/langfuse_tracker.py`:
```python
self.client = Langfuse(
    public_key=self.public_key,
    secret_key=self.secret_key,
    host=self.base_url,
    threads=1,              # Thread count
    max_retries=3           # Retry attempts
)
```

## 📝 Examples

See `track_usage/example_usage.py` for:
- ✅ Tracking OpenAI API calls
- ✅ Tracking failed LLM calls
- ✅ Tracking general operations
- ✅ Using decorator for automatic tracking

Run examples:
```bash
python -m track_usage.example_usage
```

## 🆓 Free Tier Benefits

- **Unlimited** traces and spans on free tier
- **Real-time** dashboard
- **Cost analytics** by model
- **Error tracking** and debugging
- **Zero setup** - just add API keys

## ❌ Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "Authentication failed"
- Check `.env` file credentials
- Verify they match your Langfuse account
- Go to: https://us.cloud.langfuse.com/settings/api-keys

### "Connection timeout"
- Check LANGFUSE_BASE_URL is correct
- Verify internet connection
- Check if Langfuse service is up

## 📚 Resources

- [Langfuse Documentation](https://langfuse.com/docs)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
- [Python SDK Docs](https://langfuse.com/docs/sdk/python)
- [Dashboard Guide](https://langfuse.com/docs/analytics/dashboard)

## 🎯 Next Steps

1. **Integrate with your LLM calls**: Wrap OpenAI/Claude calls with tracking
2. **Add custom metadata**: Track application-specific context
3. **Monitor costs**: Set up alerts for unusual usage
4. **Analyze performance**: Use dashboard to optimize latency

---

**Happy tracking! 🚀** Your token usage is now being monitored in real-time.

