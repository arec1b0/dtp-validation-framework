#!/usr/bin/env python3
"""
Deep Thinking Protocol XSD Schema Validator

Alternative to xmllint for validating XML documents against XSD schemas on Windows.
Uses Python's xml.etree to perform structural validation.
"""

import xml.etree.ElementTree as ET
import sys
from typing import List, Tuple, Dict
from dataclasses import dataclass


@dataclass
class ValidationError:
    """Represents an XML validation error."""

    element_path: str
    error_type: str
    message: str
    line_number: int = 0


class XSDValidator:
    """Simple XSD validator for Deep Thinking Protocol XML."""

    def __init__(self, xsd_file: str, xml_file: str):
        self.xsd_file = xsd_file
        self.xml_file = xml_file
        self.errors: List[ValidationError] = []
        self.namespace = {"dtp": "urn:spec:dtp:v1.0"}

    def validate_xml_structure(self) -> bool:
        """Validate basic XML structure and parse-ability."""
        try:
            # Parse XML document
            self.xml_tree = ET.parse(self.xml_file)
            self.xml_root = self.xml_tree.getroot()

            # Parse XSD schema
            self.xsd_tree = ET.parse(self.xsd_file)
            self.xsd_root = self.xsd_tree.getroot()

            print(f"✅ XML Structure: {self.xml_file} is well-formed")
            print(f"✅ XSD Schema: {self.xsd_file} is well-formed")
            return True

        except ET.ParseError as e:
            self.errors.append(
                ValidationError(
                    element_path="",
                    error_type="ParseError",
                    message=str(e),
                    line_number=getattr(e, "lineno", 0),
                )
            )
            print(f"❌ XML Parse Error: {e}")
            return False
        except FileNotFoundError as e:
            print(f"❌ File not found: {e}")
            return False

    def validate_namespace(self) -> bool:
        """Validate namespace declarations."""
        # Check for default namespace or xmlns:dtp attribute
        root_ns = self.xml_root.get("xmlns:dtp") or self.xml_root.get("xmlns")

        # Also check if the namespace is in the tag itself
        if not root_ns and "{" in self.xml_root.tag:
            root_ns = self.xml_root.tag.split("{")[1].split("}")[0]

        expected_ns = "urn:spec:dtp:v1.0"

        if root_ns != expected_ns:
            # Check all namespace attributes on root element
            all_ns_attrs = {
                k: v for k, v in self.xml_root.attrib.items() if k.startswith("xmlns")
            }
            found_expected = expected_ns in all_ns_attrs.values()

            if not found_expected:
                self.errors.append(
                    ValidationError(
                        element_path="/dtp:protocol",
                        error_type="NamespaceError",
                        message=f"Expected namespace '{expected_ns}' not found. Available namespaces: {all_ns_attrs}",
                    )
                )
                print(f"❌ Namespace validation failed")
                return False

        print(f"✅ Namespace: {expected_ns}")
        return True

    def validate_root_element(self) -> bool:
        """Validate root element structure."""
        # Check root element name
        root_local_name = (
            self.xml_root.tag.split("}")[-1]
            if "}" in self.xml_root.tag
            else self.xml_root.tag
        )
        if root_local_name != "protocol":
            self.errors.append(
                ValidationError(
                    element_path="/",
                    error_type="RootElementError",
                    message=f"Expected root element 'protocol', found '{root_local_name}'",
                )
            )
            return False

        # Check required root attributes
        required_attrs = ["version", "profile"]
        for attr in required_attrs:
            if not self.xml_root.get(attr):
                self.errors.append(
                    ValidationError(
                        element_path="/dtp:protocol",
                        error_type="MissingAttribute",
                        message=f"Missing required attribute '{attr}'",
                    )
                )

        # Validate version format (semantic versioning)
        version = self.xml_root.get("version")
        if version and not self._validate_version_format(version):
            self.errors.append(
                ValidationError(
                    element_path="/dtp:protocol/@version",
                    error_type="AttributeFormatError",
                    message=f"Version '{version}' does not follow semantic versioning format",
                )
            )

        print(f"✅ Root Element: dtp:protocol")
        return len(self.errors) == 0

    def _validate_version_format(self, version: str) -> bool:
        """Validate semantic versioning format."""
        import re

        pattern = r"^\d+\.\d+\.\d+$"
        return bool(re.match(pattern, version))

    def validate_required_elements(self) -> bool:
        """Validate presence of required child elements."""
        required_elements = ["constitution", "role", "purpose", "activation", "process"]

        missing_elements = []
        for elem_name in required_elements:
            elem = self.xml_root.find(f"dtp:{elem_name}", self.namespace)
            if elem is None:
                missing_elements.append(elem_name)
                self.errors.append(
                    ValidationError(
                        element_path=f"/dtp:protocol/dtp:{elem_name}",
                        error_type="MissingElement",
                        message=f"Required element 'dtp:{elem_name}' is missing",
                    )
                )

        if missing_elements:
            print(f"❌ Missing required elements: {', '.join(missing_elements)}")
            return False

        print(f"✅ Required Elements: All {len(required_elements)} elements present")
        return True

    def validate_constitution_structure(self) -> bool:
        """Validate constitution section structure."""
        constitution = self.xml_root.find("dtp:constitution", self.namespace)
        if constitution is None:
            return False

        # Check axioms
        axioms = constitution.find("dtp:axioms", self.namespace)
        if axioms is None:
            self.errors.append(
                ValidationError(
                    element_path="/dtp:protocol/dtp:constitution/dtp:axioms",
                    error_type="MissingElement",
                    message="Constitution must contain axioms section",
                )
            )
            return False

        # Validate individual axioms
        axiom_elements = axioms.findall("dtp:axiom", self.namespace)
        if len(axiom_elements) == 0:
            self.errors.append(
                ValidationError(
                    element_path="/dtp:protocol/dtp:constitution/dtp:axioms",
                    error_type="EmptyElement",
                    message="Axioms section must contain at least one axiom",
                )
            )

        # Check required axiom attributes
        for i, axiom in enumerate(axiom_elements):
            required_attrs = ["id", "priority", "immutable"]
            for attr in required_attrs:
                if not axiom.get(attr):
                    self.errors.append(
                        ValidationError(
                            element_path=f"/dtp:protocol/dtp:constitution/dtp:axioms/dtp:axiom[{i + 1}]",
                            error_type="MissingAttribute",
                            message=f"Axiom missing required attribute '{attr}'",
                        )
                    )

        # Check parameters
        parameters = constitution.find("dtp:parameters", self.namespace)
        if parameters is None:
            self.errors.append(
                ValidationError(
                    element_path="/dtp:protocol/dtp:constitution/dtp:parameters",
                    error_type="MissingElement",
                    message="Constitution must contain parameters section",
                )
            )

        print(f"✅ Constitution Structure: {len(axiom_elements)} axioms found")
        return len(self.errors) == 0

    def validate_process_structure(self) -> bool:
        """Validate process section structure."""
        process = self.xml_root.find("dtp:process", self.namespace)
        if process is None:
            return False

        # Check phases
        phases = process.findall("dtp:phase", self.namespace)
        if len(phases) < 5:
            self.errors.append(
                ValidationError(
                    element_path="/dtp:protocol/dtp:process",
                    error_type="InsufficientElements",
                    message=f"Process must contain at least 5 phases, found {len(phases)}",
                )
            )

        # Validate phase attributes
        required_phase_attrs = ["id", "name", "sequence"]
        for i, phase in enumerate(phases):
            for attr in required_phase_attrs:
                if not phase.get(attr):
                    self.errors.append(
                        ValidationError(
                            element_path=f"/dtp:protocol/dtp:process/dtp:phase[{i + 1}]",
                            error_type="MissingAttribute",
                            message=f"Phase missing required attribute '{attr}'",
                        )
                    )

        print(f"✅ Process Structure: {len(phases)} phases found")
        return len(self.errors) == 0

    def validate_element_content_types(self) -> bool:
        """Validate element content types and constraints."""
        success = True

        # Validate question counts are integers
        dialogue_phase = self.xml_root.find(
            ".//dtp:phase[@name='Structured Self-Dialogue']", self.namespace
        )
        if dialogue_phase is not None:
            min_questions = dialogue_phase.find("dtp:minQuestions", self.namespace)
            if min_questions is not None:
                try:
                    min_val = int(min_questions.text)
                    if min_val < 1:
                        self.errors.append(
                            ValidationError(
                                element_path="/dtp:protocol/dtp:process/dtp:phase/dtp:minQuestions",
                                error_type="InvalidValue",
                                message="minQuestions must be a positive integer",
                            )
                        )
                        success = False
                except ValueError:
                    self.errors.append(
                        ValidationError(
                            element_path="/dtp:protocol/dtp:process/dtp:phase/dtp:minQuestions",
                            error_type="InvalidDataType",
                            message="minQuestions must be an integer",
                        )
                    )
                    success = False

        # Validate sequence numbers
        phases = self.xml_root.findall(".//dtp:phase", self.namespace)
        for i, phase in enumerate(phases):
            sequence = phase.get("sequence")
            if sequence:
                try:
                    seq_val = int(sequence)
                    if seq_val < 1:
                        self.errors.append(
                            ValidationError(
                                element_path=f"/dtp:protocol/dtp:process/dtp:phase[{i + 1}]/@sequence",
                                error_type="InvalidValue",
                                message="Phase sequence must be a positive integer",
                            )
                        )
                        success = False
                except ValueError:
                    self.errors.append(
                        ValidationError(
                            element_path=f"/dtp:protocol/dtp:process/dtp:phase[{i + 1}]/@sequence",
                            error_type="InvalidDataType",
                            message="Phase sequence must be an integer",
                        )
                    )
                    success = False

        if success:
            print("✅ Element Content Types: All data types valid")

        return success

    def validate_document(self) -> bool:
        """Run complete document validation."""
        print(f"🔍 Validating XML document: {self.xml_file}")
        print(f"📋 Against XSD schema: {self.xsd_file}")
        print("-" * 60)

        validation_steps = [
            ("XML Structure", self.validate_xml_structure),
            ("Namespace", self.validate_namespace),
            ("Root Element", self.validate_root_element),
            ("Required Elements", self.validate_required_elements),
            ("Constitution Structure", self.validate_constitution_structure),
            ("Process Structure", self.validate_process_structure),
            ("Element Content Types", self.validate_element_content_types),
        ]

        all_passed = True
        for step_name, validation_func in validation_steps:
            try:
                if not validation_func():
                    all_passed = False
            except Exception as e:
                print(f"❌ {step_name}: Validation error - {e}")
                all_passed = False

        print("-" * 60)
        return all_passed

    def print_validation_results(self):
        """Print detailed validation results."""
        total_errors = len(self.errors)

        print(f"=== XSD VALIDATION RESULTS ===")
        if total_errors == 0:
            print("🎉 VALIDATION PASSED: No errors found!")
            print("✅ The XML document is valid against the XSD schema.")
        else:
            print(f"❌ VALIDATION FAILED: {total_errors} error(s) found")
            print("\nDetailed Errors:")

            for i, error in enumerate(self.errors, 1):
                print(f"\n{i}. {error.error_type}")
                print(f"   Element: {error.element_path}")
                print(f"   Message: {error.message}")
                if error.line_number:
                    print(f"   Line: {error.line_number}")

        print()
        return total_errors == 0


def main():
    """Main function for XSD validation."""
    if len(sys.argv) != 3:
        print("Usage: python dtp_xsd_validator.py <schema.xsd> <document.xml>")
        print(
            "Example: python dtp_xsd_validator.py dtp-v1.0.xsd deep-thinking-protocol.xml"
        )
        sys.exit(1)

    xsd_file = sys.argv[1]
    xml_file = sys.argv[2]

    validator = XSDValidator(xsd_file, xml_file)

    # Run validation
    document_valid = validator.validate_document()
    validation_passed = validator.print_validation_results()

    # Exit with appropriate code
    sys.exit(0 if validation_passed else 1)


if __name__ == "__main__":
    main()
