"""
Example usage of Salesforce LLM Service package
"""
from salesforce_llm_service import get_llm_service

# Initialize the service (uses .env file for credentials)
llm = get_llm_service()

print("=" * 60)
print("Salesforce LLM Service - Example Usage")
print("=" * 60)
print()

# Example 1: Basic text generation
print("1. Basic Generation")
print("-" * 60)
response = llm.generate("What is Salesforce Einstein?")
print(f"Response: {response['text'][:300]}...")
print()

# Example 2: Generation with context (RAG-style)
print("2. Context-based Generation (RAG)")
print("-" * 60)
context = """
Salesforce Einstein is an AI technology integrated into the Salesforce platform.
It provides features like predictive analytics, natural language processing,
and automated insights for CRM data.
"""
response = llm.generate_with_context(
    query="What capabilities does Einstein provide?",
    context=context
)
print(f"Response: {response['text'][:300]}...")
print()

# Example 3: Multi-turn chat
print("3. Multi-turn Chat")
print("-" * 60)
messages = [
    {"role": "user", "content": "Hello! I need help with Salesforce."},
    {"role": "assistant", "content": "Hi! I'd be happy to help. What do you need?"},
    {"role": "user", "content": "How do I create a custom object?"}
]
response = llm.chat(messages)
print(f"Response: {response['text'][:300]}...")
print()

# Example 4: Streaming responses
print("4. Streaming Generation")
print("-" * 60)
print("Response: ", end="", flush=True)
for chunk in llm.stream_generate("Explain Salesforce in one sentence."):
    print(chunk, end="", flush=True)
print("\n")

print("=" * 60)
print("All examples completed successfully!")
print("=" * 60)

