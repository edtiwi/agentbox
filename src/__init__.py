"""
AgentBox - Client Research Agent Package

A natural language interface for intelligent recruitment client research
powered by OpenAI and multi-agent orchestration.
"""

__version__ = "0.1.0"
__author__ = "AgentBox Team"
__email__ = "support@agentbox.com"

# Import main modules for convenient access
from . import agents
from . import database

__all__ = ["agents", "database"]