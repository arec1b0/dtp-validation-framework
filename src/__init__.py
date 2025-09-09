"""
Deep Thinking Protocol Validation Framework

A comprehensive validation and testing framework for the Deep Thinking Protocol (DTP)
specification, providing Windows-compatible alternatives to Unix-based validation tools.
"""

__version__ = "1.0.0"
__author__ = "Deep Thinking Protocol Validation Team"
__email__ = "validation@dtp-consortium.org"

from .validators import ConstitutionalValidator, XSDValidator
from .processors import SCXMLProcessor, TestRunner

__all__ = ["ConstitutionalValidator", "XSDValidator", "SCXMLProcessor", "TestRunner"]
