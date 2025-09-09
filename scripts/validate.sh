#!/bin/bash
# Deep Thinking Protocol Validation Script for Unix/Linux/macOS
# Usage: validate.sh [xml_file] [options]

set -e

# Default values
XML_FILE="examples/deep-thinking-protocol.xml"
OUTPUT_DIR="reports"
FORMAT="html,json"

# Function to show help
show_help() {
    cat << EOF
Deep Thinking Protocol Validation Framework

Usage: validate.sh [xml_file] [options]

Arguments:
  xml_file              Path to DTP XML document (default: examples/deep-thinking-protocol.xml)

Options:
  --output DIR          Output directory for reports (default: reports)
  --format FORMATS      Output formats: json,html,csv,junit (default: html,json)
  --help, -h            Show this help message

Examples:
  ./validate.sh
  ./validate.sh my-protocol.xml
  ./validate.sh --xml my-protocol.xml --output my-reports --format html,json,csv
EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --help|-h)
            show_help
            exit 0
            ;;
        --xml)
            XML_FILE="$2"
            shift 2
            ;;
        --output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --format)
            FORMAT="$2"
            shift 2
            ;;
        -*)
            echo "Unknown option: $1"
            show_help
            exit 1
            ;;
        *)
            XML_FILE="$1"
            shift
            ;;
    esac
done

echo "========================================"
echo "Deep Thinking Protocol Validation"
echo "========================================"
echo
echo "XML Document: $XML_FILE"
echo "Output Directory: $OUTPUT_DIR"
echo "Formats: $FORMAT"
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "ERROR: Python is not installed or not in PATH"
        echo "Please install Python 3.8+ and try again"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1-2)
REQUIRED_VERSION="3.8"

if ! $PYTHON_CMD -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
    echo "ERROR: Python 3.8+ is required, found $PYTHON_VERSION"
    exit 1
fi

# Check if XML file exists
if [[ ! -f "$XML_FILE" ]]; then
    echo "ERROR: XML file not found: $XML_FILE"
    echo "Please check the file path and try again"
    exit 1
fi

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Run the validation
echo "Running complete validation suite..."
echo

$PYTHON_CMD -m dtp_validation.cli validate-all "$XML_FILE" --output-dir "$OUTPUT_DIR" --format "$FORMAT"

if [[ $? -eq 0 ]]; then
    echo
    echo "========================================"
    echo "VALIDATION COMPLETED SUCCESSFULLY"
    echo "========================================"
    echo "Reports generated in: $OUTPUT_DIR"
else
    echo
    echo "========================================"
    echo "VALIDATION FAILED"
    echo "========================================"
    echo "Check the output above for details"
    exit 1
fi
