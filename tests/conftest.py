"""
Pytest configuration and shared fixtures for DTP validation tests.
"""

import pytest
import tempfile
import os
from pathlib import Path


@pytest.fixture
def sample_dtp_xml():
    """Provide a sample DTP XML document for testing."""
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<dtp:protocol
  xmlns:dtp="urn:spec:dtp:v1.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="urn:spec:dtp:v1.0 dtp-v1.0.xsd"
  version="1.0.0"
  profile="standard"
  xml:id="DTP-TEST-001">
  
  <dtp:constitution>
    <dtp:axioms>
      <dtp:axiom id="A1" priority="1" immutable="true">
        Never omit verification phase for complex analysis tasks
      </dtp:axiom>
      <dtp:axiom id="A2" priority="1" immutable="true">
        Maintain factual-methodological-contextual analytical triad
      </dtp:axiom>
      <dtp:axiom id="A3" priority="1" immutable="true">
        Minimum 30 questions in structured self-dialogue
      </dtp:axiom>
    </dtp:axioms>
    <dtp:parameters>
      <dtp:param name="question_min" default="30" min="10" max="200" type="integer"/>
      <dtp:param name="verification_min" default="10" min="5" max="50" type="integer"/>
    </dtp:parameters>
  </dtp:constitution>
  
  <dtp:role>
    <dtp:identity>Deep Thinking Assistant</dtp:identity>
  </dtp:role>
  
  <dtp:purpose>
    <dtp:enhancement target="response_quality">
      <dtp:benefit>Systematic exploration</dtp:benefit>
    </dtp:enhancement>
  </dtp:purpose>
  
  <dtp:activation>
    <dtp:triggers>
      <dtp:trigger type="explicit" priority="1">
        <dtp:phrases>
          <dtp:phrase>Use deep thinking</dtp:phrase>
        </dtp:phrases>
      </dtp:trigger>
    </dtp:triggers>
  </dtp:activation>
  
  <dtp:process>
    <dtp:phase id="P1" name="Initial Assessment and Strategy Formation" sequence="1">
      <dtp:description>Analyze problem</dtp:description>
    </dtp:phase>
    <dtp:phase id="P2" name="Structured Self-Dialogue" sequence="2">
      <dtp:minQuestions>30</dtp:minQuestions>
      <dtp:maxQuestions>100</dtp:maxQuestions>
      <dtp:questionTypes>
        <dtp:questionType name="Definitional">What exactly are we solving?</dtp:questionType>
        <dtp:questionType name="Analytical">Breaking down the problem</dtp:questionType>
        <dtp:questionType name="Exploratory">What possibilities exist?</dtp:questionType>
        <dtp:questionType name="Evaluative">Comparing alternatives</dtp:questionType>
        <dtp:questionType name="Implementational">How to realize solutions</dtp:questionType>
        <dtp:questionType name="Verification">How to validate correctness</dtp:questionType>
      </dtp:questionTypes>
    </dtp:phase>
    <dtp:phase id="P3" name="Three-Level Analytical Framework" sequence="3">
      <dtp:levels>
        <dtp:level name="Factual Analysis">
          <dtp:focus>Goal clarification</dtp:focus>
          <dtp:focus>Requirements identification</dtp:focus>
          <dtp:focus>Data gathering</dtp:focus>
          <dtp:focus>Constraints definition</dtp:focus>
          <dtp:focus>Assumptions separation</dtp:focus>
        </dtp:level>
        <dtp:level name="Methodological Analysis">
          <dtp:focus>Methods identification</dtp:focus>
          <dtp:focus>Frameworks selection</dtp:focus>
          <dtp:focus>Processes definition</dtp:focus>
          <dtp:focus>Alternatives evaluation</dtp:focus>
          <dtp:focus>Precedents review</dtp:focus>
        </dtp:level>
        <dtp:level name="Contextual Analysis">
          <dtp:focus>Ecosystem mapping</dtp:focus>
          <dtp:focus>Dependencies identification</dtp:focus>
          <dtp:focus>Stakeholders analysis</dtp:focus>
          <dtp:focus>Implications assessment</dtp:focus>
          <dtp:focus>Trends consideration</dtp:focus>
        </dtp:level>
      </dtp:levels>
    </dtp:phase>
    <dtp:phase id="P4" name="Proactive Problem Identification" sequence="4">
      <dtp:description>Search for issues</dtp:description>
    </dtp:phase>
    <dtp:phase id="P5" name="Verification Phase" sequence="5">
      <dtp:minVerificationQuestions>10</dtp:minVerificationQuestions>
      <dtp:maxVerificationQuestions>20</dtp:maxVerificationQuestions>
    </dtp:phase>
  </dtp:process>
  
  <dtp:requirements>
    <dtp:requirement priority="critical">Always conduct minimum 30 questions</dtp:requirement>
    <dtp:requirement priority="critical">Monitor three analysis levels</dtp:requirement>
    <dtp:requirement priority="critical">Verification phase is mandatory</dtp:requirement>
  </dtp:requirements>
  
</dtp:protocol>"""

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".xml", delete=False, encoding="utf-8"
    ) as f:
        f.write(xml_content)
        temp_file = f.name

    yield temp_file

    # Cleanup
    os.unlink(temp_file)


@pytest.fixture
def sample_xsd_schema():
    """Provide a minimal XSD schema for testing."""
    xsd_content = """<?xml version="1.0" encoding="UTF-8"?>
<xsd:schema targetNamespace="urn:spec:dtp:v1.0"
    xmlns:dtp="urn:spec:dtp:v1.0"
    xmlns:xsd="http://www.w3.org/2001/XMLSchema" 
    elementFormDefault="qualified">
    
    <xsd:element name="protocol" type="dtp:ProtocolType"/>
    
    <xsd:complexType name="ProtocolType">
        <xsd:sequence>
            <xsd:element name="constitution" type="xsd:anyType"/>
            <xsd:element name="role" type="xsd:anyType"/>
            <xsd:element name="purpose" type="xsd:anyType"/>
            <xsd:element name="activation" type="xsd:anyType"/>
            <xsd:element name="process" type="xsd:anyType"/>
        </xsd:sequence>
        <xsd:attribute name="version" type="xsd:string" use="required"/>
        <xsd:attribute name="profile" type="xsd:string" use="required"/>
    </xsd:complexType>
    
</xsd:schema>"""

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".xsd", delete=False, encoding="utf-8"
    ) as f:
        f.write(xsd_content)
        temp_file = f.name

    yield temp_file

    # Cleanup
    os.unlink(temp_file)


@pytest.fixture
def temp_output_dir():
    """Provide a temporary output directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir

    # Cleanup
    import shutil

    shutil.rmtree(temp_dir, ignore_errors=True)
