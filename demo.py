#!/usr/bin/env python3
"""
Deep Thinking Protocol Validation Framework Demo

This script demonstrates the complete validation framework functionality
including all validators, processors, and reporting capabilities.
"""

import sys
import json
from pathlib import Path

# Add src to path for demo
sys.path.insert(0, str(Path(__file__).parent / "src"))

from dtp_validation.validators.constitutional import ConstitutionalValidator
from dtp_validation.validators.xsd_validator import XSDValidator
from dtp_validation.processors.scxml_processor import SCXMLProcessor
from dtp_validation.utils.reporting import ReportGenerator
from dtp_validation.utils.telemetry import TelemetryCollector


def main():
    """Run complete validation framework demonstration."""
    print("🚀 Deep Thinking Protocol Validation Framework Demo")
    print("=" * 60)

    # File paths
    base_dir = Path(__file__).parent
    xml_file = base_dir / "examples" / "deep-thinking-protocol.xml"
    xsd_file = base_dir / "schemas" / "dtp-v1.0.xsd"
    scxml_file = base_dir / "schemas" / "dtp-state-machine.scxml"

    if not xml_file.exists():
        print(f"❌ Example XML file not found: {xml_file}")
        return 1

    if not xsd_file.exists():
        print(f"❌ XSD schema file not found: {xsd_file}")
        return 1

    # Initialize telemetry collector
    telemetry = TelemetryCollector()
    telemetry.log_event("demo_started", {"framework_version": "1.0.0"})

    results = {
        "demo_info": {
            "framework_version": "1.0.0",
            "xml_document": str(xml_file),
            "xsd_schema": str(xsd_file),
        }
    }

    # 1. XSD Validation
    print("\n📋 Step 1: XML Schema Validation")
    print("-" * 30)

    try:
        xsd_validator = XSDValidator(str(xsd_file), str(xml_file))
        xsd_valid = xsd_validator.validate_document()
        xsd_passed = xsd_validator.print_validation_results()

        results["xsd_validation"] = {
            "passed": xsd_passed,
            "error_count": len(xsd_validator.errors),
            "errors": [
                {
                    "element_path": error.element_path,
                    "error_type": error.error_type,
                    "message": error.message,
                }
                for error in xsd_validator.errors
            ],
        }

        telemetry.update_metric("xsd_validation_passed", xsd_passed)

    except Exception as e:
        print(f"❌ XSD Validation Error: {e}")
        results["xsd_validation"] = {"passed": False, "error": str(e)}

    # 2. Constitutional Compliance
    print("\n🏛️  Step 2: Constitutional Compliance Validation")
    print("-" * 45)

    try:
        const_validator = ConstitutionalValidator(str(xml_file))
        const_loaded = const_validator.run_all_validations()
        const_passed = const_validator.print_results() if const_loaded else False

        results["constitutional_validation"] = {
            "passed": const_passed,
            "total_tests": len(const_validator.results) if const_loaded else 0,
            "passed_tests": sum(1 for r in const_validator.results if r.passed)
            if const_loaded
            else 0,
            "results": [
                {
                    "pattern_id": r.pattern_id,
                    "assertion": r.assertion,
                    "passed": r.passed,
                    "message": r.message,
                }
                for r in const_validator.results
            ]
            if const_loaded
            else [],
        }

        telemetry.update_metric("constitutional_validation_passed", const_passed)

    except Exception as e:
        print(f"❌ Constitutional Validation Error: {e}")
        results["constitutional_validation"] = {"passed": False, "error": str(e)}

    # 3. SCXML State Machine (if file exists)
    if scxml_file.exists():
        print("\n⚡ Step 3: SCXML State Machine Execution")
        print("-" * 40)

        try:
            processor = SCXMLProcessor(str(scxml_file))
            scxml_report = processor.run_state_machine()

            results["scxml_execution"] = {
                "passed": True,
                "session_id": processor.telemetry.session_id,
                "quality_score": processor.telemetry.quality_metrics.get("overall", 0),
                "question_count": processor.telemetry.question_count,
                "verification_checks": processor.telemetry.verification_checks,
                "total_duration_ms": getattr(processor.telemetry, "total_duration", 0),
            }

            telemetry.update_metric("scxml_execution_passed", True)

        except Exception as e:
            print(f"❌ SCXML Execution Error: {e}")
            results["scxml_execution"] = {"passed": False, "error": str(e)}
    else:
        print(f"\n⚠️  SCXML file not found: {scxml_file}")
        results["scxml_execution"] = {"passed": False, "error": "SCXML file not found"}

    # 4. Generate Reports
    print("\n📊 Step 4: Generating Demonstration Reports")
    print("-" * 42)

    try:
        reports_dir = base_dir / "reports"
        reports_dir.mkdir(exist_ok=True)

        reporter = ReportGenerator(str(reports_dir))

        # Generate JSON report
        json_report = reporter.generate_json_report(results, "demo_results.json")
        print(f"📄 JSON Report: {json_report}")

        # Generate simple HTML report (without full telemetry data)
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>DTP Validation Framework Demo Results</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .success {{ color: green; }}
                .failure {{ color: red; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; }}
            </style>
        </head>
        <body>
            <h1>Deep Thinking Protocol Validation Framework Demo</h1>
            <div class="section">
                <h2>XSD Validation</h2>
                <p class="{"success" if results["xsd_validation"]["passed"] else "failure"}">
                    Result: {"✅ PASSED" if results["xsd_validation"]["passed"] else "❌ FAILED"}
                </p>
            </div>
            <div class="section">
                <h2>Constitutional Compliance</h2>
                <p class="{"success" if results["constitutional_validation"]["passed"] else "failure"}">
                    Result: {"✅ PASSED" if results["constitutional_validation"]["passed"] else "❌ FAILED"}
                </p>
                <p>Tests: {results["constitutional_validation"].get("passed_tests", 0)}/{results["constitutional_validation"].get("total_tests", 0)}</p>
            </div>
            <div class="section">
                <h2>SCXML Execution</h2>
                <p class="{"success" if results["scxml_execution"]["passed"] else "failure"}">
                    Result: {"✅ PASSED" if results["scxml_execution"]["passed"] else "❌ FAILED"}
                </p>
            </div>
        </body>
        </html>
        """

        html_report = reports_dir / "demo_results.html"
        with open(html_report, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"📄 HTML Report: {html_report}")

        telemetry.update_metric("reports_generated", 2)

    except Exception as e:
        print(f"❌ Report Generation Error: {e}")

    # 5. Summary
    print("\n" + "=" * 60)
    print("📋 DEMO SUMMARY")
    print("=" * 60)

    xsd_status = "✅ PASS" if results["xsd_validation"]["passed"] else "❌ FAIL"
    const_status = (
        "✅ PASS" if results["constitutional_validation"]["passed"] else "❌ FAIL"
    )
    scxml_status = "✅ PASS" if results["scxml_execution"]["passed"] else "❌ FAIL"

    print(f"XSD Schema Validation:     {xsd_status}")
    print(f"Constitutional Compliance: {const_status}")
    print(f"SCXML State Machine:       {scxml_status}")

    overall_success = (
        results["xsd_validation"]["passed"]
        and results["constitutional_validation"]["passed"]
        and results["scxml_execution"]["passed"]
    )

    print(
        f"\nOverall Demo Result:       {'✅ SUCCESS' if overall_success else '❌ PARTIAL SUCCESS'}"
    )

    telemetry.log_event(
        "demo_completed",
        {"overall_success": overall_success, "summary": telemetry.get_summary()},
    )

    print(f"\n📊 Telemetry Summary:")
    summary = telemetry.get_summary()
    print(f"  Events Collected: {summary['event_count']}")
    print(f"  Metrics Tracked: {len(summary['metrics'])}")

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
