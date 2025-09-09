<?xml version="1.0" encoding="UTF-8"?>
<schema xmlns="http://purl.oclc.org/dsdl/schematron"
        xmlns:dtp="urn:spec:dtp:v1.0"
        queryBinding="xslt2">

  <title>Deep Thinking Protocol Constitutional Invariants</title>
  <ns prefix="dtp" uri="urn:spec:dtp:v1.0"/>

  <!-- Constitutional Axiom Enforcement -->
  <pattern id="constitutional-axioms">
    <title>Constitutional Axioms Must Be Preserved</title>
    
    <rule context="dtp:protocol">
      <assert test="dtp:constitution/dtp:axioms/dtp:axiom[@id='A1']">
        Constitutional Axiom A1 (Verification Phase) must be present and immutable.
      </assert>
      <assert test="dtp:constitution/dtp:axioms/dtp:axiom[@id='A2']">
        Constitutional Axiom A2 (Analytical Triad) must be present and immutable.
      </assert>
      <assert test="dtp:constitution/dtp:axioms/dtp:axiom[@id='A3']">
        Constitutional Axiom A3 (30 Question Minimum) must be present and immutable.
      </assert>
    </rule>

    <rule context="dtp:axiom[@priority='1']">
      <assert test="@immutable='true'">
        Priority 1 axioms must be immutable.
      </assert>
    </rule>
  </pattern>

  <!-- Analytical Triad Enforcement -->
  <pattern id="analytical-triad">
    <title>Three-Level Analytical Framework Must Be Complete</title>
    
    <rule context="dtp:process">
      <assert test="dtp:phase[dtp:levels/dtp:level[@name='Factual Analysis']]">
        Process must include Factual Analysis level.
      </assert>
      <assert test="dtp:phase[dtp:levels/dtp:level[@name='Methodological Analysis']]">
        Process must include Methodological Analysis level.
      </assert>
      <assert test="dtp:phase[dtp:levels/dtp:level[@name='Contextual Analysis']]">
        Process must include Contextual Analysis level.
      </assert>
    </rule>

    <rule context="dtp:level[@name='Factual Analysis']">
      <assert test="count(dtp:focus) >= 5">
        Factual Analysis must have at least 5 focus areas.
      </assert>
    </rule>

    <rule context="dtp:level[@name='Methodological Analysis']">
      <assert test="count(dtp:focus) >= 5">
        Methodological Analysis must have at least 5 focus areas.
      </assert>
    </rule>

    <rule context="dtp:level[@name='Contextual Analysis']">
      <assert test="count(dtp:focus) >= 5">
        Contextual Analysis must have at least 5 focus areas.
      </assert>
    </rule>
  </pattern>

  <!-- Question Minimum Enforcement -->
  <pattern id="question-minimums">
    <title>Question Minimums Must Be Enforced</title>
    
    <rule context="dtp:phase[@name='Structured Self-Dialogue']">
      <assert test="number(dtp:minQuestions) >= 30">
        Structured Self-Dialogue must allocate minimum 30 questions.
      </assert>
      <assert test="number(dtp:maxQuestions) >= number(dtp:minQuestions)">
        Maximum questions must be greater than or equal to minimum questions.
      </assert>
    </rule>

    <rule context="dtp:phase[@name='Verification Phase']">
      <assert test="number(dtp:minVerificationQuestions) >= 10">
        Verification Phase must allocate minimum 10 verification questions.
      </assert>
      <assert test="number(dtp:maxVerificationQuestions) >= number(dtp:minVerificationQuestions)">
        Maximum verification questions must be greater than or equal to minimum.
      </assert>
    </rule>
  </pattern>

  <!-- Process Phase Integrity -->
  <pattern id="process-integrity">
    <title>Process Phase Integrity and Sequencing</title>
    
    <rule context="dtp:process">
      <assert test="count(dtp:phase) >= 5">
        Process must contain at least 5 phases.
      </assert>
      <assert test="dtp:phase[@name='Initial Assessment and Strategy Formation']">
        Process must include Initial Assessment and Strategy Formation phase.
      </assert>
      <assert test="dtp:phase[@name='Structured Self-Dialogue']">
        Process must include Structured Self-Dialogue phase.
      </assert>
      <assert test="dtp:phase[@name='Three-Level Analytical Framework']">
        Process must include Three-Level Analytical Framework phase.
      </assert>
      <assert test="dtp:phase[@name='Proactive Problem Identification']">
        Process must include Proactive Problem Identification phase.
      </assert>
      <assert test="dtp:phase[@name='Verification Phase']">
        Process must include Verification Phase.
      </assert>
    </rule>

    <rule context="dtp:phase[@name='Structured Self-Dialogue']">
      <assert test="count(dtp:questionTypes/dtp:questionType) >= 6">
        Structured Self-Dialogue must include all 6 question types.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Definitional']">
        Must include Definitional question type.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Analytical']">
        Must include Analytical question type.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Exploratory']">
        Must include Exploratory question type.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Evaluative']">
        Must include Evaluative question type.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Implementational']">
        Must include Implementational question type.
      </assert>
      <assert test="dtp:questionTypes/dtp:questionType[@name='Verification']">
        Must include Verification question type.
      </assert>
    </rule>
  </pattern>

  <!-- Parameter Constraints -->
  <pattern id="parameter-constraints">
    <title>Constitutional Parameter Constraints</title>
    
    <rule context="dtp:param[@name='question_min']">
      <assert test="number(@default) >= 30">
        Default minimum questions must be at least 30.
      </assert>
      <assert test="number(@min) >= 10">
        Absolute minimum questions must be at least 10.
      </assert>
    </rule>

    <rule context="dtp:param[@name='verification_min']">
      <assert test="number(@default) >= 10">
        Default minimum verification questions must be at least 10.
      </assert>
      <assert test="number(@min) >= 5">
        Absolute minimum verification questions must be at least 5.
      </assert>
    </rule>

    <rule context="dtp:param[@name='complexity_scale_max']">
      <assert test="number(@default) >= 5">
        Default complexity scale maximum must be at least 5.
      </assert>
    </rule>
  </pattern>

  <!-- Communication Invariants -->
  <pattern id="communication-invariants">
    <title>Communication Guidelines Must Be Preserved</title>
    
    <rule context="dtp:communication/dtp:rules">
      <assert test="dtp:rule[contains(text(), 'Do NOT mention or reference deep thinking process')]">
        Must preserve transparency rule about not mentioning process.
      </assert>
      <assert test="dtp:rule[contains(text(), 'Maintain normal communication style')]">
        Must preserve rule about maintaining normal communication style.
      </assert>
    </rule>
  </pattern>

  <!-- Integration Constraints -->
  <pattern id="integration-constraints">
    <title>Integration Guidelines Must Be Maintained</title>
    
    <rule context="dtp:integration/dtp:principles">
      <assert test="dtp:principle[contains(text(), 'Enhance but do not override existing assistant personality')]">
        Must preserve principle about not overriding existing personality.
      </assert>
      <assert test="dtp:principle[contains(text(), 'Core instructions take precedence')]">
        Must preserve principle about core instruction precedence.
      </assert>
    </rule>
  </pattern>

  <!-- Critical Requirements -->
  <pattern id="critical-requirements">
    <title>Critical Requirements Must Be Present</title>
    
    <rule context="dtp:requirements">
      <assert test="dtp:requirement[@priority='critical' and contains(text(), '30 questions')]">
        Must include critical requirement about 30 questions minimum.
      </assert>
      <assert test="dtp:requirement[@priority='critical' and contains(text(), 'three analysis levels')]">
        Must include critical requirement about monitoring three analysis levels.
      </assert>
      <assert test="dtp:requirement[@priority='critical' and contains(text(), 'Verification phase is mandatory')]">
        Must include critical requirement about mandatory verification phase.
      </assert>
    </rule>
  </pattern>

  <!-- Version and Compatibility -->
  <pattern id="version-compatibility">
    <title>Version and Compatibility Constraints</title>
    
    <rule context="dtp:protocol">
      <assert test="matches(@version, '^\d+\.\d+\.\d+$')">
        Version must follow semantic versioning pattern (MAJOR.MINOR.PATCH).
      </assert>
      <assert test="@xml:id">
        Protocol must have a unique identifier.
      </assert>
    </rule>
  </pattern>

  <!-- Telemetry and Observability Readiness -->
  <pattern id="observability-readiness">
    <title>Protocol Must Support Observability</title>
    
    <rule context="dtp:phase">
      <assert test="@id">
        Each phase must have a unique identifier for telemetry tracking.
      </assert>
      <assert test="@sequence">
        Each phase must have a sequence number for execution ordering.
      </assert>
    </rule>

    <rule context="dtp:axiom">
      <assert test="@id">
        Each axiom must have a unique identifier for compliance tracking.
      </assert>
    </rule>
  </pattern>

</schema>
