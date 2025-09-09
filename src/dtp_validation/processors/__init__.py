"""
Processing modules for Deep Thinking Protocol execution and testing.

This package contains processors for:
- SCXML state machine execution with real-time telemetry
- Comprehensive test suite execution
- Protocol workflow processing
"""

from .scxml_processor import SCXMLProcessor

__all__ = ["SCXMLProcessor"]
