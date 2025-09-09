"""
Unit tests for DTP validators.
"""

import pytest
import tempfile
import os
from pathlib import Path

from dtp_validation.validators.constitutional import ConstitutionalValidator
from dtp_validation.validators.xsd_validator import XSDValidator


class TestConstitutionalValidator:
    """Test cases for Constitutional Compliance Validator."""

    def test_validator_initialization(self):
        """Test validator can be initialized with XML file."""
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f:
            f.write(b"<root></root>")
            temp_file = f.name

        try:
            validator = ConstitutionalValidator(temp_file)
            assert validator.xml_file == temp_file
            assert validator.namespace == {"dtp": "urn:spec:dtp:v1.0"}
        finally:
            os.unlink(temp_file)

    def test_load_invalid_xml(self):
        """Test loading invalid XML returns False."""
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f:
            f.write(b"<invalid><xml>")
            temp_file = f.name

        try:
            validator = ConstitutionalValidator(temp_file)
            assert not validator.load_xml()
        finally:
            os.unlink(temp_file)


class TestXSDValidator:
    """Test cases for XSD Validator."""

    def test_validator_initialization(self):
        """Test XSD validator initialization."""
        with (
            tempfile.NamedTemporaryFile(suffix=".xsd") as xsd_file,
            tempfile.NamedTemporaryFile(suffix=".xml") as xml_file,
        ):
            validator = XSDValidator(xsd_file.name, xml_file.name)
            assert validator.xsd_file == xsd_file.name
            assert validator.xml_file == xml_file.name
            assert validator.namespace == {"dtp": "urn:spec:dtp:v1.0"}

    def test_version_format_validation(self):
        """Test semantic version format validation."""
        with (
            tempfile.NamedTemporaryFile(suffix=".xsd") as xsd_file,
            tempfile.NamedTemporaryFile(suffix=".xml") as xml_file,
        ):
            validator = XSDValidator(xsd_file.name, xml_file.name)

            # Valid versions
            assert validator._validate_version_format("1.0.0")
            assert validator._validate_version_format("2.1.3")
            assert validator._validate_version_format("10.20.30")

            # Invalid versions
            assert not validator._validate_version_format("1.0")
            assert not validator._validate_version_format("1.0.0.1")
            assert not validator._validate_version_format("v1.0.0")
            assert not validator._validate_version_format("1.0.0-beta")
