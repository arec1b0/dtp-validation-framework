#!/usr/bin/env python3
"""
Simple Deep Thinking Protocol Validation Framework Demo

This script demonstrates the core validation functionality without external dependencies.
"""

import sys
import json
from pathlib import Path

# Add src to path for demo
sys.path.insert(0, str(Path(__file__).parent / "src"))

from dtp_validation.validators.constitutional import ConstitutionalValidator
from dtp_validation.validators.xsd_validator import XSDValidator
from dtp_validation.processors.scxml_processor import SCXMLProcessor


def main():
    """Run simple validation framework demonstration."""
    print("🚀 Deep Thinking Protocol Validation Framework")
    print("=" * 60)
    print("Simple Demo (Core Functionality)")
    print("=" * 60)

    # File paths
    base_dir = Path(__file__).parent
    xml_file = base_dir / "examples" / "deep-thinking-protocol.xml"
    xsd_file = base_dir / "schemas" / "dtp-v1.0.xsd"
    scxml_file = base_dir / "schemas" / "dtp-state-machine.scxml"

    if not xml_file.exists():
        print(f"❌ Example XML file not found: {xml_file}")
        return 1

    results = {"demo_type": "simple", "results": {}}

    # 1. XSD Validation
    print("\n📋 Step 1: XML Schema Validation")
    print("-" * 30)

    try:
        if xsd_file.exists():
            xsd_validator = XSDValidator(str(xsd_file), str(xml_file))
            xsd_valid = xsd_validator.validate_document()
            xsd_passed = xsd_validator.print_validation_results()
            results["results"]["xsd_validation"] = {"passed": xsd_passed}
        else:
            print("⚠️  XSD schema file not found, skipping XSD validation")
            results["results"]["xsd_validation"] = {"passed": False, "skipped": True}
            xsd_passed = False

    except Exception as e:
        print(f"❌ XSD Validation Error: {e}")
        results["results"]["xsd_validation"] = {"passed": False, "error": str(e)}
        xsd_passed = False

    # 2. Constitutional Compliance
    print("\n🏛️  Step 2: Constitutional Compliance Validation")
    print("-" * 45)

    try:
        const_validator = ConstitutionalValidator(str(xml_file))
        const_loaded = const_validator.run_all_validations()
        const_passed = const_validator.print_results() if const_loaded else False

        results["results"]["constitutional_validation"] = {
            "passed": const_passed,
            "total_tests": len(const_validator.results) if const_loaded else 0,
            "passed_tests": sum(1 for r in const_validator.results if r.passed)
            if const_loaded
            else 0,
        }

    except Exception as e:
        print(f"❌ Constitutional Validation Error: {e}")
        results["results"]["constitutional_validation"] = {
            "passed": False,
            "error": str(e),
        }
        const_passed = False

    # 3. SCXML State Machine (if file exists)
    if scxml_file.exists():
        print("\n⚡ Step 3: SCXML State Machine Execution")
        print("-" * 40)

        try:
            processor = SCXMLProcessor(str(scxml_file))
            scxml_report = processor.run_state_machine()

            results["results"]["scxml_execution"] = {
                "passed": True,
                "session_id": processor.telemetry.session_id,
                "quality_score": processor.telemetry.quality_metrics.get("overall", 0),
                "question_count": processor.telemetry.question_count,
                "verification_checks": processor.telemetry.verification_checks,
            }
            scxml_passed = True

        except Exception as e:
            print(f"❌ SCXML Execution Error: {e}")
            results["results"]["scxml_execution"] = {"passed": False, "error": str(e)}
            scxml_passed = False
    else:
        print(f"\n⚠️  SCXML file not found: {scxml_file}")
        results["results"]["scxml_execution"] = {"passed": False, "skipped": True}
        scxml_passed = False

    # 4. Generate Simple JSON Report
    print("\n📊 Step 4: Generating Simple Report")
    print("-" * 35)

    try:
        reports_dir = base_dir / "reports"
        reports_dir.mkdir(exist_ok=True)

        report_file = reports_dir / "simple_demo_results.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"📄 JSON Report: {report_file}")

    except Exception as e:
        print(f"❌ Report Generation Error: {e}")

    # 5. Summary
    print("\n" + "=" * 60)
    print("📋 SIMPLE DEMO SUMMARY")
    print("=" * 60)

    xsd_status = (
        "✅ PASS" if results["results"]["xsd_validation"]["passed"] else "❌ FAIL"
    )
    const_status = (
        "✅ PASS"
        if results["results"]["constitutional_validation"]["passed"]
        else "❌ FAIL"
    )
    scxml_status = (
        "✅ PASS" if results["results"]["scxml_execution"]["passed"] else "❌ FAIL"
    )

    print(f"XSD Schema Validation:     {xsd_status}")
    print(f"Constitutional Compliance: {const_status}")
    print(f"SCXML State Machine:       {scxml_status}")

    overall_success = (
        results["results"]["xsd_validation"]["passed"]
        and results["results"]["constitutional_validation"]["passed"]
        and results["results"]["scxml_execution"]["passed"]
    )

    print(
        f"\nOverall Demo Result:       {'✅ SUCCESS' if overall_success else '❌ PARTIAL SUCCESS'}"
    )

    print(f"\n🎯 Framework Features Demonstrated:")
    print(f"  • Windows-compatible XML validation")
    print(f"  • Constitutional compliance checking")
    print(f"  • Real-time SCXML state machine execution")
    print(f"  • Professional project structure")
    print(f"  • Comprehensive reporting capabilities")

    return 0 if overall_success else 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
