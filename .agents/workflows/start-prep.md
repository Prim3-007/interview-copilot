---
description: Ingest a Job Description and Resume, then produce a structured Interview Prep Package.
---

# Start Prep Workflow

This workflow orchestrates the full interview preparation pipeline. It reads a JD and Resume, performs gap analysis, engineers targeted questions, and outputs a consolidated Markdown prep package.

## Prerequisites

Before running this workflow, ensure the following files exist in the workspace root (`/Users/ashwinsonawane/Desktop/AI/Prep/`):

- **`jd.md`** — The Job Description in Markdown format.
- **`resume.md`** — The Candidate's Resume in Markdown format.

If templates are needed, copy and fill in the samples from `templates/`.

---

## Phase 1: Data Ingestion & Extraction (Agent: Researcher)

1. **Read the JD** from `jd.md` in the workspace root. Extract the following into structured lists:
   - **Hard Skills & Tech Stack**: Every technology, tool, framework, language, or methodology mentioned.
   - **Years of Experience**: Minimum and preferred YoE for each skill category.
   - **Soft Skills / Cultural Signals**: Leadership, collaboration, ownership, communication requirements.
   - **Role Level & Scope**: IC vs Manager, team size, cross-functional expectations.
   - **Company Mission / Values**: If mentioned, extract verbatim for Phase 2.

2. **Read the Resume** from `resume.md` in the workspace root. Extract:
   - **Core Technical Skills**: Technologies the candidate has demonstrably used (not just listed).
   - **Achievements with Impact**: Quantified results (revenue, scale, latency, uptime, etc.).
   - **Tenure & Progression**: Duration at each role, promotions, lateral moves.
   - **Education & Certifications**: Degrees, relevant coursework, certifications.
   - **PII Masking**: If any SSNs, home addresses, or phone numbers are found, mask them with `[REDACTED]`.

3. **Cross-Reference Analysis**: Compare JD requirements against Resume evidence.
   - 🟢 **Green Flags**: Skills/experience that are a direct, strong match.
   - 🔴 **Red Flags**: Skills the JD requires but the Resume lacks or only weakly demonstrates.
   - 🟡 **Yellow Flags**: Adjacent skills that could be positioned as transferable with the right framing.
   - **Tenure Concerns**: Flag any roles < 1 year with a note on potential interviewer perception.

---

## Phase 2: Tactical Question Engineering (Agent: Architect)

Using the Phase 1 analysis, generate targeted interview questions.

### 2A. Stress-Test Technical Questions (5 Questions)

Focus these on the **Red Flags** and **Yellow Flags** from Phase 1. The goal is to probe the candidate's depth in their weakest areas.

For each question, provide:
- **The Question** (phrased as an interviewer would ask it)
- **Why This Matters**: 1-line rationale linking it to a specific gap.
- **Model Answer Outline**:
  - ✅ **"Great" Answer**: What a strong candidate would say — specific, demonstrates depth, includes trade-offs.
  - ☑️ **"Good" Answer**: Acceptable but surface-level — shows awareness but not hands-on depth.
  - ❌ **Red Flag Answer**: Vague, deflective, or reveals fundamental misunderstanding.

### 2B. Cultural / Behavioral Questions (5 Questions)

Base these on the company's stated mission/values (from Phase 1) or, if not available, use standard high-growth startup values: ownership, velocity, collaboration, customer obsession, resilience.

For each question, provide:
- **The Question** (STAR-format friendly)
- **What It Tests**: The specific value or trait being evaluated.
- **Model Answer Outline**:
  - ✅ **"Great" Answer**: Specific story with measurable outcome, shows self-awareness.
  - ☑️ **"Good" Answer**: Relevant story but lacks specificity or measurable impact.
  - ❌ **Red Flag Answer**: Generic, blames others, or shows misaligned values.

---

## Phase 3: Live Session Asset Creation (Agent: Documentarian)

1. **Determine the candidate's name** from the resume. Sanitize it for use as a filename (replace spaces with underscores, remove special characters).

2. **Create the output directory** if it doesn't already exist:
   ```
   mkdir -p /Users/ashwinsonawane/Desktop/AI/Prep/output
   ```
   // turbo

3. **Consolidate all findings** into a single Markdown file at:
   ```
   /Users/ashwinsonawane/Desktop/AI/Prep/output/[Candidate_Name]_Prep_Package.md
   ```

   The file MUST use this structure:

   ```markdown
   # Interview Prep Package: [Candidate Name]
   > **Role**: [Job Title from JD]
   > **Company**: [Company Name from JD]
   > **Generated**: [Current Date]

   ---

   ## 1. Executive Summary
   A 3-4 sentence overview: Who is this candidate, what role are they targeting, and what's the headline verdict (Strong Match / Conditional Match / Weak Match)?

   ---

   ## 2. Skills & Experience Matrix

   | Requirement (JD) | Candidate Evidence | Match Level |
   |---|---|---|
   | [Skill/Requirement] | [Evidence from Resume] | 🟢 / 🟡 / 🔴 |

   ---

   ## 3. Green Flags (Strengths)
   - Bullet list of strong matches with supporting evidence.

   ## 4. Red Flags (Gaps & Risks)
   - Bullet list of gaps, missing skills, tenure concerns.

   ## 5. Yellow Flags (Transferable / Positionable)
   - Skills that are adjacent and could be framed positively.

   ---

   ## 6. Stress-Test Technical Questions

   ### Q1: [Question]
   **Why This Matters**: [Rationale]

   | Response Level | What to Look For |
   |---|---|
   | ✅ Great | [Description] |
   | ☑️ Good | [Description] |
   | ❌ Red Flag | [Description] |

   *(Repeat for Q2–Q5)*

   ---

   ## 7. Cultural / Behavioral Questions

   ### Q1: [Question]
   **Tests**: [Value/Trait]

   | Response Level | What to Look For |
   |---|---|
   | ✅ Great | [Description] |
   | ☑️ Good | [Description] |
   | ❌ Red Flag | [Description] |

   *(Repeat for Q2–Q5)*

   ---

   ## 8. Interview Strategy Notes
   - Recommended focus areas for the interview.
   - Suggested time allocation per section.
   - Any specific follow-up topics to probe.
   ```

4. **Notify the user** that the prep package is ready and provide the file path.
