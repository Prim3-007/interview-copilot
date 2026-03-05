---
description: Post-interview scorecard generator — summarize interview notes into a Hire/No-Hire recommendation.
---

# Generate Scorecard Workflow

This workflow is run **after** an interview has been conducted. It takes the existing Prep Package and the interviewer's notes, then produces a structured Hire / No-Hire recommendation scorecard.

## Prerequisites

1. A **Prep Package** must already exist in `output/` (generated via `/start-prep`).
2. The user should provide **interview notes** — either as:
   - A file at `notes.md` in the workspace root, OR
   - Inline text pasted into the chat.

---

## Step 1: Ingest Interview Notes

1. **Read the Prep Package** from the most recent file in `output/`.
2. **Read the interview notes** from `notes.md` or from the user's message.
3. Cross-reference the notes against the questions and gap analysis from the Prep Package.

---

## Step 2: Dimension Scoring

Score the candidate on each of the following dimensions using a 1–5 scale:

| Score | Label | Meaning |
|---|---|---|
| 5 | Exceptional | Top 5% — would raise the team's bar significantly |
| 4 | Strong | Clearly meets or exceeds the requirement |
| 3 | Meets Bar | Adequate — no concerns but nothing standout |
| 2 | Below Bar | Notable gaps or weak demonstration |
| 1 | Serious Concern | Fundamental misalignment or inability |

### Scoring Dimensions:

1. **Technical Depth**: Mastery of core skills from the JD.
2. **System Design / Architecture**: Ability to think at scale and make trade-offs.
3. **Problem Solving**: Approach to novel problems, debugging, and edge cases.
4. **Communication**: Clarity, conciseness, ability to explain complex ideas.
5. **Cultural Fit**: Alignment with company values and team dynamics.
6. **Growth Potential**: Trajectory, learning velocity, and ambition.
7. **Red Flag Resolution**: How well did the candidate address the gaps from the Prep Package?

---

## Step 3: Generate Scorecard

Create the scorecard file at:
```
/Users/ashwinsonawane/Desktop/AI/Prep/output/[Candidate_Name]_Scorecard.md
```

Use this structure:

```markdown
# Interview Scorecard: [Candidate Name]
> **Role**: [Job Title]
> **Interview Date**: [Date]
> **Interviewer**: [If provided, else "Not specified"]

---

## Overall Recommendation

**[STRONG HIRE / HIRE / LEAN HIRE / LEAN NO-HIRE / NO-HIRE]**

> [2-3 sentence justification summarizing the key factors behind this decision.]

---

## Dimension Scores

| Dimension | Score (1-5) | Notes |
|---|---|---|
| Technical Depth | [X] | [Key observations] |
| System Design | [X] | [Key observations] |
| Problem Solving | [X] | [Key observations] |
| Communication | [X] | [Key observations] |
| Cultural Fit | [X] | [Key observations] |
| Growth Potential | [X] | [Key observations] |
| Red Flag Resolution | [X] | [Key observations] |

**Average Score**: [X.X] / 5.0

---

## Key Strengths Demonstrated
- Bullet list of standout moments from the interview.

## Key Concerns
- Bullet list of areas where the candidate fell short.

## Gap Resolution Summary

| Gap (from Prep Package) | Resolved? | How |
|---|---|---|
| [Gap 1] | ✅ / ❌ | [Brief explanation] |

---

## Hiring Committee Notes
- Any additional context for the hiring committee.
- Suggested follow-up questions for next round (if applicable).
- Recommended level/band if different from JD posting.
```

---

## Step 4: Deliver

Notify the user that the scorecard is ready and provide the file path.
