"""
Setup configuration for Deep Thinking Protocol Validation Framework.

This setup.py provides backward compatibility for older Python versions
and build systems that don't support pyproject.toml.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
requirements = []
requirements_file = this_directory / "requirements.txt"
if requirements_file.exists():
    with open(requirements_file, "r", encoding="utf-8") as f:
        requirements = [
            line.strip()
            for line in f
            if line.strip() and not line.startswith("#") and not line.startswith("-")
        ]

setup(
    name="dtp-validation-framework",
    version="1.0.0",
    author="Deep Thinking Protocol Validation Team",
    author_email="validation@dtp-consortium.org",
    description="Comprehensive validation and testing framework for the Deep Thinking Protocol",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/dtp-consortium/validation-framework",
    project_urls={
        "Bug Tracker": "https://github.com/dtp-consortium/validation-framework/issues",
        "Documentation": "https://dtp-validation-framework.readthedocs.io/",
        "Source Code": "https://github.com/dtp-consortium/validation-framework",
    },
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Text Processing :: Markup :: XML",
        "Topic :: Scientific/Engineering",
        "Typing :: Typed",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-xdist>=3.0.0",
            "hypothesis>=6.0.0",
        ],
        "dev": [
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
            "pre-commit>=3.0.0",
            "tox>=4.0.0",
        ],
        "docs": ["sphinx>=5.0.0", "sphinx-rtd-theme>=1.2.0", "myst-parser>=1.0.0"],
        "viz": ["matplotlib>=3.6.0", "beautifulsoup4>=4.11.0"],
    },
    entry_points={
        "console_scripts": [
            "dtp-validate=dtp_validation.cli:main",
            "dtp-test=dtp_validation.processors.test_runner:main",
            "dtp-scxml=dtp_validation.processors.scxml_processor:main",
        ],
    },
    package_data={
        "dtp_validation": [
            "schemas/*.xsd",
            "schemas/*.sch",
            "schemas/*.scxml",
            "templates/*.html",
            "config/*.yaml",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "validation",
        "xml",
        "schema",
        "testing",
        "protocol",
        "deep-thinking",
        "scxml",
        "telemetry",
    ],
)
