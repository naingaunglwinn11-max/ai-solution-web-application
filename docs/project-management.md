# Project planning and delivery

AI-Solution was my CET333 Product Development assignment for the University of Sunderland BSc (Hons) Computer Systems Engineering. I interpreted the brief for a fictional Sunderland technology company, elicited requirements in simulated client tutorials, planned the work, designed the interface, implemented the Flask application and documented testing and local handover. Subsequent portfolio work used AI assistance to recover, review, extend and present the application.

## Business need and feasibility

Prospective clients needed to discover software solutions and send enquiries. Staff needed a way to work through submissions and choose which reviews appeared publicly. The smallest viable product was a responsive catalogue with a contact form and a private administrative area. The coursework expanded it to include projects, articles, galleries and reviews.

| Area | Planning decision and trade-off |
|---|---|
| Scope and resources | Use a familiar Python/Flask stack, reusable templates and relational storage, with the development machine also serving as the local verification environment. |
| Cost and time | The simulated brief set a two-month target. The submitted schedule covers 14 October 2025 to the recorded 1 January 2026 handover meeting, a span of 80 calendar days inclusive. The report describes this as a 12-week plan with 200 estimated hours. These are planning figures, without timesheets or reconciled actual cost figures. |
| Feedback and scope | Prototype review established priorities for content, service details and moderated reviews. See [client decisions](requirements.md#simulated-client-engagement). |
| Privacy and access | Keep enquiry and review emails in the database. Add protected administrator access and require HTTPS for any public deployment. |
| Deployment | The earlier WBS planned hosting and domain work. The final schedule records a local deployment workstream and a handover meeting. Hosted availability requires separate evidence. |

## Original WBS and reconstruction

| Evidence | What it contains |
|---|---|
| [Earlier standalone WBS](academic-evidence/wbs-earlier.webp) | Six branches, including live hosting and domain work. Source: original standalone WBS image. |
| [Submitted WBS](academic-evidence/wbs-final.webp) | Five phases ending in local deployment, final documentation and handover. Source: submitted report p. 12 and the separately archived schedule/WBS document. |
| [Readable reconstructed WBS](diagrams/work-breakdown.svg) | All 36 child tasks in their five phase groupings, derived from the submitted WBS and dated schedule. The diagram represents work scope. |

![Five-phase project Gantt showing the scheduled overlap and three simulated meeting milestones](diagrams/project-schedule.svg)

[Open the Gantt chart at full size](diagrams/project-schedule.svg) · [Editable schedule CSV](academic-evidence/schedule.csv) · [Original schedule 1](academic-evidence/schedule-1.webp) · [2](academic-evidence/schedule-2.webp) · [3](academic-evidence/schedule-3.webp) · [4](academic-evidence/schedule-4.webp)

| Scheduled phase | Estimated dates | Estimated effort |
|---|---|---:|
| Initiation, planning and analysis | 14–30 October 2025 | 44 h |
| UI/UX design and prototyping | 31 October–15 December 2025 | 42 h |
| System development | 16 November–16 December 2025 | 70 h |
| Testing and quality assurance | 17–22 December 2025 | 24 h |
| Local deployment, documentation and handover | 23–30 December 2025, plus handover on 1 January 2026 | 20 h |
| **Total estimated effort** | | **200 h** |

The CSV retains five summary rows and 36 tasks, both sets of dates, the source estimates and named deliverables. The source has no dependency column. Recorded dates mirror the estimates except for task 1.7, whose start moved from 29 to 30 October. The phase 5 summary ends on 30 December while its meeting row extends to 1 January. The dated plan overlaps design and development even though the methodology narrative describes design approval before development. The original editable spreadsheet was unavailable. This reconstruction preserves those discrepancies so readers can inspect the planning record.

## Methodology

The report describes a hybrid iterative–Agile approach. The structured phase plan provided work packages and checkpoints. Within phases I sought feedback, implemented changes incrementally and retested affected journeys. The case study retains the report’s methodology label. The archived material documents tutorial checkpoints and revisions, with no separate sprint backlog available.

1. **Discover and plan.** Establish requirements, technology constraints, work packages and feedback checkpoints.
2. **Prototype and review.** Produce wireframes and review page structure, service navigation, branding and content.
3. **Build and iterate.** Connect public pages, forms, the database and administrator tools. Revise the prototype in response to the simulated client review.
4. **Test and refine.** Check each component and integrated route across representative layouts. Correct issues and repeat verification.
5. **Handover.** Document setup, the evaluated features, remaining dependencies and reflection.

[Requirements and stakeholder decisions](requirements.md) · [Original design and current architecture](design-and-architecture.md) · [Evaluation](testing-and-evaluation.md)

```mermaid
flowchart LR
    P["Plan scope and risks"] --> D["Design and prototype"]
    D --> B["Build a feature"]
    B --> T["Integrate and test"]
    T --> H["Document and hand over"]
    T -->|"Revise after feedback"| B
    B -->|"Revisit layout or scope"| D
```

The report identifies database integration, layout consistency and secure authentication as the main risks. I reduced the cost of rework by prototyping and testing the contact and admin paths early. The report describes using Excel to map dependencies and critical paths; the surviving images show dates and tasks without an inspectable dependency network. My reflection identifies earlier usability feedback and more automated testing as improvements to the original process. [Selected historical report excerpts](academic-report-excerpts.pdf)
