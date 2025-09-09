#!/usr/bin/env python3
"""
Deep Thinking Protocol Constitutional Compliance Validator

Alternative to Saxon XSLT processor for Schematron validation on Windows.
Validates the Deep Thinking Protocol XML against constitutional invariants.
"""

import xml.etree.ElementTree as ET
import re
import sys
from typing import List, Tuple, Dict
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Represents a validation result with pass/fail status and details."""

    pattern_id: str
    rule_context: str
    assertion: str
    passed: bool
    message: str


class ConstitutionalValidator:
    """Validates Deep Thinking Protocol constitutional compliance."""

    def __init__(self, xml_file: str):
        """Initialize with XML file path."""
        self.xml_file = xml_file
        self.tree = None
        self.root = None
        self.namespace = {"dtp": "urn:spec:dtp:v1.0"}
        self.results: List[ValidationResult] = []

    def load_xml(self) -> bool:
        """Load and parse the XML file."""
        try:
            self.tree = ET.parse(self.xml_file)
            self.root = self.tree.getroot()
            return True
        except ET.ParseError as e:
            print(f"Error parsing XML: {e}")
            return False
        except FileNotFoundError:
            print(f"File not found: {self.xml_file}")
            return False

    def validate_constitutional_axioms(self):
        """Validate Pattern: Constitutional Axioms Must Be Preserved."""
        pattern_id = "constitutional-axioms"

        # Check for required axioms A1, A2, A3
        required_axioms = ["A1", "A2", "A3"]
        for axiom_id in required_axioms:
            axiom = self.root.find(f".//dtp:axiom[@id='{axiom_id}']", self.namespace)
            passed = axiom is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:protocol",
                    assertion=f"Constitutional Axiom {axiom_id} must be present",
                    passed=passed,
                    message=f"Axiom {axiom_id} found"
                    if passed
                    else f"Missing constitutional axiom {axiom_id}",
                )
            )

        # Check that priority 1 axioms are immutable
        priority1_axioms = self.root.findall(
            ".//dtp:axiom[@priority='1']", self.namespace
        )
        for axiom in priority1_axioms:
            immutable = axiom.get("immutable") == "true"
            axiom_id = axiom.get("id", "unknown")
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:axiom[@priority='1']",
                    assertion="Priority 1 axioms must be immutable",
                    passed=immutable,
                    message=f"Axiom {axiom_id} immutability correct"
                    if immutable
                    else f"Axiom {axiom_id} must be immutable",
                )
            )

    def validate_analytical_triad(self):
        """Validate Pattern: Three-Level Analytical Framework Must Be Complete."""
        pattern_id = "analytical-triad"

        required_levels = [
            "Factual Analysis",
            "Methodological Analysis",
            "Contextual Analysis",
        ]

        for level_name in required_levels:
            level_found = self.root.find(
                f".//dtp:level[@name='{level_name}']", self.namespace
            )
            passed = level_found is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:process",
                    assertion=f"Process must include {level_name} level",
                    passed=passed,
                    message=f"{level_name} level found"
                    if passed
                    else f"Missing {level_name} level",
                )
            )

            # Check focus count for each level (minimum 5)
            if level_found is not None:
                focus_elements = level_found.findall("dtp:focus", self.namespace)
                focus_count = len(focus_elements)
                passed = focus_count >= 5
                self.results.append(
                    ValidationResult(
                        pattern_id=pattern_id,
                        rule_context=f"dtp:level[@name='{level_name}']",
                        assertion=f"{level_name} must have at least 5 focus areas",
                        passed=passed,
                        message=f"{level_name} has {focus_count} focus areas"
                        if passed
                        else f"{level_name} needs at least 5 focus areas, found {focus_count}",
                    )
                )

    def validate_question_minimums(self):
        """Validate Pattern: Question Minimums Must Be Enforced."""
        pattern_id = "question-minimums"

        # Check Structured Self-Dialogue questions
        dialogue_phase = self.root.find(
            ".//dtp:phase[@name='Structured Self-Dialogue']", self.namespace
        )
        if dialogue_phase is not None:
            min_questions_elem = dialogue_phase.find("dtp:minQuestions", self.namespace)
            max_questions_elem = dialogue_phase.find("dtp:maxQuestions", self.namespace)

            if min_questions_elem is not None:
                min_questions = int(min_questions_elem.text)
                passed = min_questions >= 30
                self.results.append(
                    ValidationResult(
                        pattern_id=pattern_id,
                        rule_context="dtp:phase[@name='Structured Self-Dialogue']",
                        assertion="Structured Self-Dialogue must allocate minimum 30 questions",
                        passed=passed,
                        message=f"Minimum questions: {min_questions}"
                        if passed
                        else f"Need minimum 30 questions, found {min_questions}",
                    )
                )

                if max_questions_elem is not None:
                    max_questions = int(max_questions_elem.text)
                    passed = max_questions >= min_questions
                    self.results.append(
                        ValidationResult(
                            pattern_id=pattern_id,
                            rule_context="dtp:phase[@name='Structured Self-Dialogue']",
                            assertion="Maximum questions must be >= minimum questions",
                            passed=passed,
                            message=f"Max ({max_questions}) >= Min ({min_questions})"
                            if passed
                            else f"Max ({max_questions}) < Min ({min_questions})",
                        )
                    )

        # Check Verification Phase questions
        verification_phase = self.root.find(
            ".//dtp:phase[@name='Verification Phase']", self.namespace
        )
        if verification_phase is not None:
            min_verification_elem = verification_phase.find(
                "dtp:minVerificationQuestions", self.namespace
            )
            max_verification_elem = verification_phase.find(
                "dtp:maxVerificationQuestions", self.namespace
            )

            if min_verification_elem is not None:
                min_verification = int(min_verification_elem.text)
                passed = min_verification >= 10
                self.results.append(
                    ValidationResult(
                        pattern_id=pattern_id,
                        rule_context="dtp:phase[@name='Verification Phase']",
                        assertion="Verification Phase must allocate minimum 10 verification questions",
                        passed=passed,
                        message=f"Minimum verification questions: {min_verification}"
                        if passed
                        else f"Need minimum 10 verification questions, found {min_verification}",
                    )
                )

    def validate_process_integrity(self):
        """Validate Pattern: Process Phase Integrity and Sequencing."""
        pattern_id = "process-integrity"

        # Check minimum phase count
        phases = self.root.findall(".//dtp:phase", self.namespace)
        phase_count = len(phases)
        passed = phase_count >= 5
        self.results.append(
            ValidationResult(
                pattern_id=pattern_id,
                rule_context="dtp:process",
                assertion="Process must contain at least 5 phases",
                passed=passed,
                message=f"Found {phase_count} phases"
                if passed
                else f"Need at least 5 phases, found {phase_count}",
            )
        )

        # Check required phases
        required_phases = [
            "Initial Assessment and Strategy Formation",
            "Structured Self-Dialogue",
            "Three-Level Analytical Framework",
            "Proactive Problem Identification",
            "Verification Phase",
        ]

        for phase_name in required_phases:
            phase_found = self.root.find(
                f".//dtp:phase[@name='{phase_name}']", self.namespace
            )
            passed = phase_found is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:process",
                    assertion=f"Process must include {phase_name} phase",
                    passed=passed,
                    message=f"{phase_name} phase found"
                    if passed
                    else f"Missing {phase_name} phase",
                )
            )

        # Check Structured Self-Dialogue question types
        dialogue_phase = self.root.find(
            ".//dtp:phase[@name='Structured Self-Dialogue']", self.namespace
        )
        if dialogue_phase is not None:
            question_types = dialogue_phase.findall(
                ".//dtp:questionType", self.namespace
            )
            question_type_count = len(question_types)
            passed = question_type_count >= 6
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:phase[@name='Structured Self-Dialogue']",
                    assertion="Structured Self-Dialogue must include all 6 question types",
                    passed=passed,
                    message=f"Found {question_type_count} question types"
                    if passed
                    else f"Need 6 question types, found {question_type_count}",
                )
            )

            # Check specific question types
            required_question_types = [
                "Definitional",
                "Analytical",
                "Exploratory",
                "Evaluative",
                "Implementational",
                "Verification",
            ]

            for qt_name in required_question_types:
                qt_found = dialogue_phase.find(
                    f".//dtp:questionType[@name='{qt_name}']", self.namespace
                )
                passed = qt_found is not None
                self.results.append(
                    ValidationResult(
                        pattern_id=pattern_id,
                        rule_context="dtp:phase[@name='Structured Self-Dialogue']",
                        assertion=f"Must include {qt_name} question type",
                        passed=passed,
                        message=f"{qt_name} question type found"
                        if passed
                        else f"Missing {qt_name} question type",
                    )
                )

    def validate_parameter_constraints(self):
        """Validate Pattern: Constitutional Parameter Constraints."""
        pattern_id = "parameter-constraints"

        # Check question_min parameter
        question_min_param = self.root.find(
            ".//dtp:param[@name='question_min']", self.namespace
        )
        if question_min_param is not None:
            default_val = int(question_min_param.get("default", 0))
            min_val = int(question_min_param.get("min", 0))

            passed = default_val >= 30
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:param[@name='question_min']",
                    assertion="Default minimum questions must be at least 30",
                    passed=passed,
                    message=f"Default minimum: {default_val}"
                    if passed
                    else f"Default minimum {default_val} < 30",
                )
            )

            passed = min_val >= 10
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:param[@name='question_min']",
                    assertion="Absolute minimum questions must be at least 10",
                    passed=passed,
                    message=f"Absolute minimum: {min_val}"
                    if passed
                    else f"Absolute minimum {min_val} < 10",
                )
            )

        # Check verification_min parameter
        verification_min_param = self.root.find(
            ".//dtp:param[@name='verification_min']", self.namespace
        )
        if verification_min_param is not None:
            default_val = int(verification_min_param.get("default", 0))
            min_val = int(verification_min_param.get("min", 0))

            passed = default_val >= 10
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:param[@name='verification_min']",
                    assertion="Default minimum verification questions must be at least 10",
                    passed=passed,
                    message=f"Default verification minimum: {default_val}"
                    if passed
                    else f"Default verification minimum {default_val} < 10",
                )
            )

            passed = min_val >= 5
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:param[@name='verification_min']",
                    assertion="Absolute minimum verification questions must be at least 5",
                    passed=passed,
                    message=f"Absolute verification minimum: {min_val}"
                    if passed
                    else f"Absolute verification minimum {min_val} < 5",
                )
            )

    def validate_version_compatibility(self):
        """Validate Pattern: Version and Compatibility Constraints."""
        pattern_id = "version-compatibility"

        # Check semantic versioning pattern
        version = self.root.get("version")
        if version:
            version_pattern = re.compile(r"^\d+\.\d+\.\d+$")
            passed = bool(version_pattern.match(version))
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:protocol",
                    assertion="Version must follow semantic versioning pattern (MAJOR.MINOR.PATCH)",
                    passed=passed,
                    message=f"Version format valid: {version}"
                    if passed
                    else f"Invalid version format: {version}",
                )
            )

        # Check unique identifier
        protocol_id = self.root.get("{http://www.w3.org/XML/1998/namespace}id")
        passed = protocol_id is not None
        self.results.append(
            ValidationResult(
                pattern_id=pattern_id,
                rule_context="dtp:protocol",
                assertion="Protocol must have a unique identifier",
                passed=passed,
                message=f"Protocol ID: {protocol_id}"
                if passed
                else "Missing protocol XML ID",
            )
        )

    def validate_observability_readiness(self):
        """Validate Pattern: Protocol Must Support Observability."""
        pattern_id = "observability-readiness"

        # Check phase IDs and sequence numbers
        phases = self.root.findall(".//dtp:phase", self.namespace)
        for phase in phases:
            phase_name = phase.get("name", "unnamed")

            # Check phase ID
            phase_id = phase.get("id")
            passed = phase_id is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:phase",
                    assertion="Each phase must have a unique identifier for telemetry tracking",
                    passed=passed,
                    message=f"Phase '{phase_name}' has ID: {phase_id}"
                    if passed
                    else f"Phase '{phase_name}' missing ID",
                )
            )

            # Check sequence number
            sequence = phase.get("sequence")
            passed = sequence is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:phase",
                    assertion="Each phase must have a sequence number for execution ordering",
                    passed=passed,
                    message=f"Phase '{phase_name}' has sequence: {sequence}"
                    if passed
                    else f"Phase '{phase_name}' missing sequence",
                )
            )

        # Check axiom IDs
        axioms = self.root.findall(".//dtp:axiom", self.namespace)
        for axiom in axioms:
            axiom_id = axiom.get("id")
            passed = axiom_id is not None
            self.results.append(
                ValidationResult(
                    pattern_id=pattern_id,
                    rule_context="dtp:axiom",
                    assertion="Each axiom must have a unique identifier for compliance tracking",
                    passed=passed,
                    message=f"Axiom has ID: {axiom_id}"
                    if passed
                    else "Axiom missing ID",
                )
            )

    def validate_critical_requirements(self):
        """Validate Pattern: Critical Requirements Must Be Present."""
        pattern_id = "critical-requirements"

        requirements = self.root.findall(
            ".//dtp:requirement[@priority='critical']", self.namespace
        )

        # Check for critical requirement about 30 questions
        thirty_questions_req = any(
            "30 questions" in req.text.lower() for req in requirements if req.text
        )
        self.results.append(
            ValidationResult(
                pattern_id=pattern_id,
                rule_context="dtp:requirements",
                assertion="Must include critical requirement about 30 questions minimum",
                passed=thirty_questions_req,
                message="30 questions requirement found"
                if thirty_questions_req
                else "Missing 30 questions critical requirement",
            )
        )

        # Check for critical requirement about three analysis levels
        three_levels_req = any(
            "three analysis levels" in req.text.lower()
            for req in requirements
            if req.text
        )
        self.results.append(
            ValidationResult(
                pattern_id=pattern_id,
                rule_context="dtp:requirements",
                assertion="Must include critical requirement about monitoring three analysis levels",
                passed=three_levels_req,
                message="Three analysis levels requirement found"
                if three_levels_req
                else "Missing three analysis levels critical requirement",
            )
        )

        # Check for critical requirement about verification phase
        verification_req = any(
            "verification phase is mandatory" in req.text.lower()
            for req in requirements
            if req.text
        )
        self.results.append(
            ValidationResult(
                pattern_id=pattern_id,
                rule_context="dtp:requirements",
                assertion="Must include critical requirement about mandatory verification phase",
                passed=verification_req,
                message="Verification phase requirement found"
                if verification_req
                else "Missing verification phase critical requirement",
            )
        )

    def run_all_validations(self) -> bool:
        """Run all constitutional compliance validations."""
        if not self.load_xml():
            return False

        print(
            "Running Deep Thinking Protocol Constitutional Compliance Validation...\n"
        )

        # Run all validation patterns
        self.validate_constitutional_axioms()
        self.validate_analytical_triad()
        self.validate_question_minimums()
        self.validate_process_integrity()
        self.validate_parameter_constraints()
        self.validate_version_compatibility()
        self.validate_observability_readiness()
        self.validate_critical_requirements()

        return True

    def print_results(self):
        """Print validation results in a formatted manner."""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        failed_tests = total_tests - passed_tests

        print(f"=== CONSTITUTIONAL COMPLIANCE VALIDATION RESULTS ===")
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(
            f"Compliance: {(passed_tests / total_tests * 100):.1f}%\n"
            if total_tests > 0
            else "No tests run\n"
        )

        # Group results by pattern
        patterns = {}
        for result in self.results:
            if result.pattern_id not in patterns:
                patterns[result.pattern_id] = []
            patterns[result.pattern_id].append(result)

        for pattern_id, pattern_results in patterns.items():
            pattern_passed = sum(1 for r in pattern_results if r.passed)
            pattern_total = len(pattern_results)
            status = "✓ PASS" if pattern_passed == pattern_total else "✗ FAIL"

            print(f"{status} Pattern: {pattern_id} ({pattern_passed}/{pattern_total})")

            for result in pattern_results:
                status_symbol = "  ✓" if result.passed else "  ✗"
                print(f"{status_symbol} {result.assertion}")
                if not result.passed:
                    print(f"    → {result.message}")
            print()

        return failed_tests == 0


def main():
    """Main function to run constitutional validation."""
    if len(sys.argv) != 2:
        print("Usage: python dtp_constitutional_validator.py <xml_file>")
        sys.exit(1)

    xml_file = sys.argv[1]
    validator = ConstitutionalValidator(xml_file)

    if validator.run_all_validations():
        all_passed = validator.print_results()
        sys.exit(0 if all_passed else 1)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
