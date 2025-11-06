"""
Salesforce LLM Gateway - A reusable Python package for Salesforce Einstein LLM integration.
"""

__version__ = "0.1.0"

from .salesforce_llm_service import SalesforceLLMService, get_llm_service

__all__ = ["SalesforceLLMService", "get_llm_service"]
