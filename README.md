# Salesforce LLM Service

A reusable Python package to connect with Salesforce Einstein LLM Gateway.

## Installation

```bash
# Install the package
pip install -e .

# Or install from git
pip install git+https://github.com/subashksf/salesforce_llm_service.git
```

## Configuration

Create a `.env` file in your project root with your Salesforce credentials:

```bash
# Salesforce Configuration
SALESFORCE_API_URL=https://api.salesforce.com/einstein/platform/v1
SALESFORCE_ACCESS_TOKEN=your_access_token_here
SALESFORCE_ORG_ID=your_org_id_here

# Optional: Model and Parameters
SALESFORCE_MODEL_NAME=sfdc_ai__DefaultGPT4Omni
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1024
LLM_TOP_P=0.9
```

### Getting Salesforce Credentials

1. **Access Token**: Generate an OAuth 2.0 access token using Salesforce Connected App
2. **Org ID**: Your 15 or 18-character Salesforce Organization ID
3. **API URL**: Use your Salesforce instance domain + `/einstein/platform/v1`

## Usage

```python
from salesforce_llm_service import SalesforceLLMService, get_llm_service

# Option 1: Use environment variables (recommended)
llm = get_llm_service()

# Option 2: Pass credentials directly
llm = SalesforceLLMService(
    api_url="https://api.salesforce.com/einstein/platform/v1",
    access_token="your_token",
    org_id="your_org_id"
)

# Basic generation
response = llm.generate("What is Einstein 1?")
print(response["text"])

# Generation with context (RAG-style)
response = llm.generate_with_context(
    query="What features are available?",
    context="Product documentation here..."
)
print(response["text"])

# Multi-turn chat
messages = [
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi! How can I help?"},
    {"role": "user", "content": "Tell me about Einstein 1"}
]
response = llm.chat(messages)
print(response["text"])

# Streaming responses
for chunk in llm.stream_generate("Tell me a story"):
    print(chunk, end="", flush=True)
```

## Response Format

All generation methods return a dictionary with:

```python
{
    "text": "Generated response text",
    "model": "sfdc_ai__DefaultGPT4Omni",
    "usage": {"prompt_tokens": 10, "completion_tokens": 50},
    "finish_reason": "complete",
    "raw_response": {...}  # Original API response
}
```

## Troubleshooting

### 401 Unauthorized Error

- Verify your `SALESFORCE_ACCESS_TOKEN` is valid and not expired
- Check that your Connected App has the correct permissions
- Ensure your token has access to Einstein AI features

### Connection Issues

- Verify `SALESFORCE_API_URL` is correct for your instance
- Check network connectivity to Salesforce
- Ensure firewall/proxy settings allow HTTPS to Salesforce

## Development

```bash
# Install in editable mode with dependencies
pip install -e .

# Run tests
python test_llm_service.py
