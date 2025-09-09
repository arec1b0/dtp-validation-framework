@echo off
REM Deep Thinking Protocol Validation Script for Windows
REM Usage: validate.bat [xml_file] [options]

setlocal enabledelayedexpansion

REM Default values
set XML_FILE=examples\deep-thinking-protocol.xml
set OUTPUT_DIR=reports
set FORMAT=html,json

REM Parse command line arguments
:parse_args
if "%~1"=="" goto :run_validation
if "%~1"=="--help" goto :show_help
if "%~1"=="-h" goto :show_help
if "%~1"=="--xml" (
    set XML_FILE=%~2
    shift
    shift
    goto :parse_args
)
if "%~1"=="--output" (
    set OUTPUT_DIR=%~2
    shift
    shift
    goto :parse_args
)
if "%~1"=="--format" (
    set FORMAT=%~2
    shift
    shift
    goto :parse_args
)
if not "%~1"=="" (
    set XML_FILE=%~1
)
shift
goto :parse_args

:show_help
echo Deep Thinking Protocol Validation Framework
echo.
echo Usage: validate.bat [xml_file] [options]
echo.
echo Arguments:
echo   xml_file              Path to DTP XML document (default: examples\deep-thinking-protocol.xml)
echo.
echo Options:
echo   --output DIR          Output directory for reports (default: reports)
echo   --format FORMATS      Output formats: json,html,csv,junit (default: html,json)
echo   --help, -h            Show this help message
echo.
echo Examples:
echo   validate.bat
echo   validate.bat my-protocol.xml
echo   validate.bat --xml my-protocol.xml --output my-reports --format html,json,csv
goto :eof

:run_validation
echo ========================================
echo Deep Thinking Protocol Validation
echo ========================================
echo.
echo XML Document: %XML_FILE%
echo Output Directory: %OUTPUT_DIR%
echo Formats: %FORMAT%
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    exit /b 1
)

REM Check if XML file exists
if not exist "%XML_FILE%" (
    echo ERROR: XML file not found: %XML_FILE%
    echo Please check the file path and try again
    exit /b 1
)

REM Create output directory if it doesn't exist
if not exist "%OUTPUT_DIR%" (
    mkdir "%OUTPUT_DIR%"
)

REM Run the validation
echo Running complete validation suite...
echo.

python -m dtp_validation.cli validate-all "%XML_FILE%" --output-dir "%OUTPUT_DIR%" --format %FORMAT%

if errorlevel 1 (
    echo.
    echo ========================================
    echo VALIDATION FAILED
    echo ========================================
    echo Check the output above for details
    exit /b 1
) else (
    echo.
    echo ========================================
    echo VALIDATION COMPLETED SUCCESSFULLY
    echo ========================================
    echo Reports generated in: %OUTPUT_DIR%
)

endlocal
