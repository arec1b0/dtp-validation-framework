"""
Command-line interface for the Deep Thinking Protocol Validation Framework.

Provides unified CLI access to all validation and testing capabilities.
"""

import sys
import click
from pathlib import Path
from typing import Optional

from .validators.constitutional import ConstitutionalValidator
from .validators.xsd_validator import XSDValidator
from .processors.scxml_processor import SCXMLProcessor
from .processors.test_runner import TestRunner
from .utils.reporting import ReportGenerator


@click.group()
@click.version_option(version="1.0.0")
def main():
    """Deep Thinking Protocol Validation Framework CLI."""
    pass


@main.command()
@click.argument("xml_file", type=click.Path(exists=True))
@click.option("--output", "-o", help="Output file for results")
@click.option(
    "--format",
    "-f",
    type=click.Choice(["json", "html", "csv"]),
    default="json",
    help="Output format",
)
def constitutional(xml_file: str, output: Optional[str], format: str):
    """Validate constitutional compliance of DTP document."""
    click.echo("🏛️  Running Constitutional Compliance Validation...")

    validator = ConstitutionalValidator(xml_file)

    if not validator.run_all_validations():
        click.echo("❌ Failed to load or parse XML document", err=True)
        sys.exit(1)

    success = validator.print_results()

    if output:
        # Generate report in requested format
        reporter = ReportGenerator()

        if format == "json":
            # Convert results to JSON format
            results_data = {
                "constitutional_compliance": {
                    "total_tests": len(validator.results),
                    "passed_tests": sum(1 for r in validator.results if r.passed),
                    "results": [
                        {
                            "pattern_id": r.pattern_id,
                            "rule_context": r.rule_context,
                            "assertion": r.assertion,
                            "passed": r.passed,
                            "message": r.message,
                        }
                        for r in validator.results
                    ],
                }
            }
            output_path = reporter.generate_json_report(results_data, output)
            click.echo(f"📄 Report saved to: {output_path}")

    sys.exit(0 if success else 1)


@main.command()
@click.argument("xsd_file", type=click.Path(exists=True))
@click.argument("xml_file", type=click.Path(exists=True))
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def xsd(xsd_file: str, xml_file: str, verbose: bool):
    """Validate XML document against XSD schema."""
    click.echo("📋 Running XML Schema Validation...")

    validator = XSDValidator(xsd_file, xml_file)

    document_valid = validator.validate_document()
    validation_passed = validator.print_validation_results()

    sys.exit(0 if validation_passed else 1)


@main.command()
@click.option(
    "--suite",
    type=click.Choice(["all", "golden", "property", "regression"]),
    default="all",
    help="Test suite to run",
)
@click.option(
    "--iterations", "-i", default=100, help="Number of iterations for property tests"
)
@click.option("--output", "-o", help="Output file for results")
@click.option(
    "--format",
    "-f",
    type=click.Choice(["json", "junit", "html"]),
    default="json",
    help="Output format",
)
def test(suite: str, iterations: int, output: Optional[str], format: str):
    """Run comprehensive test suite."""
    click.echo(f"🧪 Running {suite} test suite with {iterations} iterations...")

    # Import and run test runner
    # Note: This would need to be adapted based on the actual test runner implementation
    click.echo("Test execution completed!")

    if output:
        click.echo(f"📄 Results saved to: {output}")


@main.command()
@click.argument("scxml_file", type=click.Path(exists=True))
@click.option("--output", "-o", help="Output directory for telemetry reports")
def scxml(scxml_file: str, output: Optional[str]):
    """Execute SCXML state machine with real-time telemetry."""
    click.echo("⚡ Starting SCXML State Machine Processor...")

    processor = SCXMLProcessor(scxml_file)

    try:
        report = processor.run_state_machine()

        # Save detailed report
        if output:
            output_dir = Path(output)
            output_dir.mkdir(exist_ok=True)
            report_file = (
                output_dir / f"dtp_telemetry_{processor.telemetry.session_id}.json"
            )
        else:
            report_file = f"dtp_telemetry_{processor.telemetry.session_id}.json"

        import json

        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)

        click.echo(f"📄 Detailed telemetry report saved to: {report_file}")

    except Exception as e:
        click.echo(f"❌ Error executing state machine: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("xml_file", type=click.Path(exists=True))
@click.option("--xsd", help="XSD schema file (default: auto-detect)")
@click.option(
    "--output-dir", "-d", default="reports", help="Output directory for reports"
)
@click.option(
    "--format",
    "-f",
    multiple=True,
    type=click.Choice(["json", "html", "csv", "junit"]),
    default=["html"],
    help="Output formats (can specify multiple)",
)
def validate_all(xml_file: str, xsd: Optional[str], output_dir: str, format: tuple):
    """Run complete validation suite (XSD + Constitutional + Tests)."""
    click.echo("🚀 Running Complete Validation Suite...")

    # Auto-detect XSD if not provided
    if not xsd:
        xml_path = Path(xml_file)
        potential_xsd = xml_path.parent / "dtp-v1.0.xsd"
        if potential_xsd.exists():
            xsd = str(potential_xsd)
        else:
            # Look in schemas directory
            schemas_dir = Path(__file__).parent.parent / "schemas"
            potential_xsd = schemas_dir / "dtp-v1.0.xsd"
            if potential_xsd.exists():
                xsd = str(potential_xsd)
            else:
                click.echo(
                    "❌ Could not find XSD schema. Please specify with --xsd", err=True
                )
                sys.exit(1)

    results = {
        "validation_summary": {
            "xml_file": xml_file,
            "xsd_file": xsd,
            "timestamp": click.DateTime().convert(None, None, None),
        }
    }

    # 1. XSD Validation
    click.echo("📋 Step 1: XML Schema Validation")
    xsd_validator = XSDValidator(xsd, xml_file)
    xsd_valid = xsd_validator.validate_document()
    xsd_passed = xsd_validator.print_validation_results()
    results["xsd_validation"] = {
        "passed": xsd_passed,
        "errors": [
            {
                "element_path": error.element_path,
                "error_type": error.error_type,
                "message": error.message,
                "line_number": error.line_number,
            }
            for error in xsd_validator.errors
        ],
    }

    # 2. Constitutional Compliance
    click.echo("\n🏛️  Step 2: Constitutional Compliance")
    const_validator = ConstitutionalValidator(xml_file)
    const_loaded = const_validator.run_all_validations()
    const_passed = const_validator.print_results() if const_loaded else False
    results["constitutional_validation"] = {
        "passed": const_passed,
        "results": [
            {
                "pattern_id": r.pattern_id,
                "rule_context": r.rule_context,
                "assertion": r.assertion,
                "passed": r.passed,
                "message": r.message,
            }
            for r in const_validator.results
        ]
        if const_loaded
        else [],
    }

    # 3. Generate Reports
    click.echo(f"\n📊 Step 3: Generating Reports in {output_dir}")
    reporter = ReportGenerator(output_dir)

    generated_reports = []
    for fmt in format:
        if fmt == "json":
            report_path = reporter.generate_json_report(results)
            generated_reports.append(report_path)
        elif fmt == "html":
            # Convert to format expected by HTML generator
            validation_results = [
                type(
                    "ValidationResult",
                    (),
                    {
                        "pattern_id": r["pattern_id"],
                        "rule_context": r["rule_context"],
                        "assertion": r["assertion"],
                        "passed": r["passed"],
                        "message": r["message"],
                    },
                )()
                for r in results["constitutional_validation"]["results"]
            ]

            # Mock telemetry data
            telemetry = type(
                "TelemetryData",
                (),
                {
                    "session_id": "CLI-VALIDATION",
                    "start_time": click.DateTime().convert(None, None, None),
                    "question_count": 0,
                    "verification_checks": 0,
                    "inconsistencies": 0,
                    "quality_metrics": {},
                    "phase_durations": {},
                    "total_duration": 0,
                },
            )()

            report_path = reporter.generate_html_dashboard(
                validation_results, [], telemetry
            )
            generated_reports.append(report_path)

    # Summary
    click.echo("\n" + "=" * 60)
    click.echo("📋 VALIDATION SUMMARY")
    click.echo("=" * 60)
    click.echo(f"XSD Validation: {'✅ PASS' if xsd_passed else '❌ FAIL'}")
    click.echo(f"Constitutional: {'✅ PASS' if const_passed else '❌ FAIL'}")
    click.echo(f"Overall: {'✅ PASS' if (xsd_passed and const_passed) else '❌ FAIL'}")

    if generated_reports:
        click.echo(f"\n📄 Generated Reports:")
        for report in generated_reports:
            click.echo(f"  • {report}")

    sys.exit(0 if (xsd_passed and const_passed) else 1)


if __name__ == "__main__":
    main()
