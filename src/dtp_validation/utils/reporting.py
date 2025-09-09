"""
Report generation utilities for Deep Thinking Protocol validation results.

This module provides comprehensive reporting capabilities including
HTML dashboards, JSON exports, and CSV metrics.
"""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .telemetry import TelemetryData, ValidationResult, TestResult


class ReportGenerator:
    """Generates comprehensive validation and testing reports."""

    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Initialize Jinja2 environment for HTML templates
        template_dir = Path(__file__).parent.parent / "templates"
        if template_dir.exists():
            self.jinja_env = Environment(
                loader=FileSystemLoader(str(template_dir)),
                autoescape=select_autoescape(["html", "xml"]),
            )
        else:
            self.jinja_env = None

    def generate_json_report(
        self, data: Dict[str, Any], filename: Optional[str] = None
    ) -> Path:
        """Generate a JSON report from validation/test data."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dtp_report_{timestamp}.json"

        output_path = self.output_dir / filename

        # Add metadata
        report_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "framework_version": "1.0.0",
                "report_type": "comprehensive",
            },
            "data": data,
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        return output_path

    def generate_csv_metrics(
        self, telemetry: TelemetryData, filename: Optional[str] = None
    ) -> Path:
        """Generate CSV file with telemetry metrics."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dtp_metrics_{timestamp}.csv"

        output_path = self.output_dir / filename

        # Prepare metrics data
        metrics_data = [
            ["Metric", "Value", "Category"],
            ["Session ID", telemetry.session_id, "Session"],
            ["Start Time", telemetry.start_time, "Session"],
            ["End Time", telemetry.end_time or "N/A", "Session"],
            ["Total Duration (ms)", telemetry.total_duration or 0, "Performance"],
            ["Question Count", telemetry.question_count, "Execution"],
            ["Verification Checks", telemetry.verification_checks, "Execution"],
            ["Inconsistencies Found", telemetry.inconsistencies, "Quality"],
            ["Token Budget Used", telemetry.token_budget_used, "Performance"],
        ]

        # Add quality metrics
        for metric, value in telemetry.quality_metrics.items():
            metrics_data.append(
                [f"Quality - {metric.title()}", f"{value:.4f}", "Quality"]
            )

        # Add phase durations
        for phase, duration in telemetry.phase_durations.items():
            metrics_data.append(
                [f"Duration - {phase.title()}", f"{duration}ms", "Performance"]
            )

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(metrics_data)

        return output_path

    def generate_html_dashboard(
        self,
        validation_results: List[ValidationResult],
        test_results: List[TestResult],
        telemetry: TelemetryData,
        filename: Optional[str] = None,
    ) -> Path:
        """Generate HTML dashboard with comprehensive results."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dtp_dashboard_{timestamp}.html"

        output_path = self.output_dir / filename

        # Calculate summary statistics
        total_validations = len(validation_results)
        passed_validations = sum(1 for r in validation_results if r.passed)
        validation_success_rate = (
            (passed_validations / total_validations * 100)
            if total_validations > 0
            else 0
        )

        total_tests = len(test_results)
        passed_tests = sum(1 for r in test_results if r.passed)
        test_success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0

        # Group validation results by pattern
        validation_patterns = {}
        for result in validation_results:
            if result.pattern_id not in validation_patterns:
                validation_patterns[result.pattern_id] = []
            validation_patterns[result.pattern_id].append(result)

        # Template context
        context = {
            "title": "Deep Thinking Protocol Validation Dashboard",
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "telemetry": telemetry,
            "validation_summary": {
                "total": total_validations,
                "passed": passed_validations,
                "failed": total_validations - passed_validations,
                "success_rate": validation_success_rate,
            },
            "test_summary": {
                "total": total_tests,
                "passed": passed_tests,
                "failed": total_tests - passed_tests,
                "success_rate": test_success_rate,
            },
            "validation_patterns": validation_patterns,
            "test_results": test_results,
            "quality_metrics": telemetry.quality_metrics,
        }

        # Generate HTML
        if self.jinja_env:
            try:
                template = self.jinja_env.get_template("dashboard.html")
                html_content = template.render(context)
            except Exception:
                html_content = self._generate_simple_html(context)
        else:
            html_content = self._generate_simple_html(context)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        return output_path

    def _generate_simple_html(self, context: Dict[str, Any]) -> str:
        """Generate simple HTML report without templates."""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{context["title"]}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .summary {{ display: flex; gap: 20px; margin: 20px 0; }}
                .card {{ background-color: #fff; border: 1px solid #ddd; padding: 15px; border-radius: 5px; flex: 1; }}
                .success {{ color: #28a745; }}
                .failure {{ color: #dc3545; }}
                .metric {{ margin: 5px 0; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{context["title"]}</h1>
                <p>Generated: {context["generated_at"]}</p>
                <p>Session: {context["telemetry"].session_id}</p>
            </div>
            
            <div class="summary">
                <div class="card">
                    <h3>Validation Results</h3>
                    <div class="metric">Total: {context["validation_summary"]["total"]}</div>
                    <div class="metric success">Passed: {context["validation_summary"]["passed"]}</div>
                    <div class="metric failure">Failed: {context["validation_summary"]["failed"]}</div>
                    <div class="metric">Success Rate: {context["validation_summary"]["success_rate"]:.1f}%</div>
                </div>
                
                <div class="card">
                    <h3>Test Results</h3>
                    <div class="metric">Total: {context["test_summary"]["total"]}</div>
                    <div class="metric success">Passed: {context["test_summary"]["passed"]}</div>
                    <div class="metric failure">Failed: {context["test_summary"]["failed"]}</div>
                    <div class="metric">Success Rate: {context["test_summary"]["success_rate"]:.1f}%</div>
                </div>
                
                <div class="card">
                    <h3>Quality Metrics</h3>
        """

        for metric, value in context["quality_metrics"].items():
            html += f'<div class="metric">{metric.title()}: {value:.3f}</div>'

        html += """
                </div>
            </div>
            
            <div class="card">
                <h3>Execution Summary</h3>
                <table>
                    <tr><th>Metric</th><th>Value</th></tr>
        """

        telemetry = context["telemetry"]
        metrics = [
            ("Questions Asked", telemetry.question_count),
            ("Verification Checks", telemetry.verification_checks),
            ("Inconsistencies Found", telemetry.inconsistencies),
            (
                "Total Duration",
                f"{telemetry.total_duration}ms" if telemetry.total_duration else "N/A",
            ),
        ]

        for metric, value in metrics:
            html += f"<tr><td>{metric}</td><td>{value}</td></tr>"

        html += """
                </table>
            </div>
        </body>
        </html>
        """

        return html

    def generate_junit_xml(
        self, test_results: List[TestResult], filename: Optional[str] = None
    ) -> Path:
        """Generate JUnit-compatible XML test results."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dtp_junit_{timestamp}.xml"

        output_path = self.output_dir / filename

        total_tests = len(test_results)
        failed_tests = sum(1 for r in test_results if not r.passed)
        total_time = (
            sum(r.duration_ms for r in test_results) / 1000
        )  # Convert to seconds

        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="DTP Validation Framework" tests="{total_tests}" failures="{failed_tests}" time="{total_time:.3f}">
"""

        for result in test_results:
            time_seconds = result.duration_ms / 1000
            xml_content += f'    <testcase classname="{result.test_type}" name="{result.test_id}" time="{time_seconds:.3f}"'

            if result.passed:
                xml_content += " />\n"
            else:
                xml_content += ">\n"
                xml_content += f'        <failure message="{result.error_message or "Test failed"}">{result.error_message or "No details available"}</failure>\n'
                xml_content += "    </testcase>\n"

        xml_content += "</testsuite>"

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        return output_path
