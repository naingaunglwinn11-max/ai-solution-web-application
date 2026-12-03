"""Editorial content for the fictional consultancy. Every record has a stable URL."""
from dataclasses import dataclass

from photography import SERVICE_PHOTOS


@dataclass(frozen=True)
class Entry:
    slug: str
    title: str
    category: str
    summary: str
    image: str
    sections: tuple[tuple[str, str], ...]
    service: str = ""
    provenance: str = "Professional edition"
    technology: str = ""

    @property
    def minutes(self):
        words = sum(len(copy.split()) for _, copy in self.sections)
        return max(1, (words + 179) // 180)

    @property
    def photo(self):
        return SERVICE_PHOTOS.get(self.image)

    @property
    def asset(self):
        if self.photo:
            return self.photo.asset
        extension = "svg" if self.image.startswith(("case-", "editorial-")) else "webp"
        return f"images/{self.image}.{extension}"


INDUSTRIES = (
    ("Retail & e-commerce", "Inventory, demand planning and customer journeys."),
    ("Technology", "Service desk workflows, cloud integration and software delivery."),
    ("Finance & banking", "Traceable approvals, document checks and reporting."),
    ("Healthcare", "Administrative coordination and scheduling with clear data boundaries."),
)

APPROACH = (
    ("Discovery", "Map the existing workflow, owners and exceptions. Agree on an observable baseline."),
    ("Design", "Set the data boundaries and make the proposed workflow visible before development."),
    ("Build & validate", "Prototype a focused journey, connect one system and test recovery as well as the happy path."),
    ("Improve", "Review the evidence with operators and decide what to change or expand."),
)

SCENARIOS = (
    ("Knowledge", "How can employees find internal information faster?",
     "Start with a central collection of approved policies, procedures and frequently requested information. Give every answer a source link and a named escalation route when guidance is incomplete.", "virtual-assistants"),
    ("Approvals", "How can we improve our approval process?",
     "Map how a request moves today. Bring repetitive tasks into one intake form, add routing rules with named owners and send exceptions to a human reviewer. Track time to decision against the old process.", "workflow-automation"),
    ("Prototyping", "How can we test a new software idea?",
     "Define the problem and pick one core user journey. Build a focused prototype with representative data, ask users to complete the same task and use their feedback to decide what to build next.", "rapid-prototyping"),
    ("Business insights", "How can we monitor business performance?",
     "Agree on meaningful KPIs, identify reliable data sources and reconcile sample totals. An operational dashboard should make its dates, filters and calculation rules visible.", "analytics-insights"),
)

SERVICES = (
    Entry("workflow-automation", "AI Workflow Automation", "Operations",
          "Give routine requests a clear route from intake to resolution.", "automation", (
        ("The problem", "Approvals stall when requests arrive in different formats and ownership changes across teams."),
        ("What we design", "One intake form, role-based routing and a review queue with a visible decision history."),
        ("Implementation", "Map exceptions with the people doing the work. Pilot one request type with manual escalation before expanding."),
        ("Capabilities", "The coursework offering covered data processing, approvals, reporting and task routing. Use structured intake and automated reporting to replace repeated transcribing and make the handoff visible."),
        ("Tools and outcomes", "Flask, relational records and ordinary integrations support consistent handoffs and traceable decisions. Compare elapsed time, correction rate and staff effort with the pre-pilot baseline."),
    )),
    Entry("virtual-assistants", "Intelligent Virtual Assistants", "Employee experience",
          "Help employees find trusted answers and take the next step in everyday workflows.", "assistant", (
        ("Knowledge assistance", "The proposed assistant would surface approved policy or onboarding guidance with a clear reference to its source."),
        ("Workflow support", "Example interactions include finding a checklist, opening the correct request form and escalating to a named team."),
        ("Integration approach", "Start with a small approved knowledge collection. Define identity and permissions before connecting a service desk or enterprise search."),
        ("Prototype and evaluation", "Use predetermined scenarios to check relevance, response time and safe escalation before wider testing."),
    )),
    Entry("rapid-prototyping", "Rapid AI Prototyping", "Product design",
          "Test a focused product idea with a small, usable prototype.", "prototype", (
        ("The problem", "A broad concept makes it difficult to agree on what should be built and how to measure progress."),
        ("What we design", "Clickable journeys, small working integrations and clear criteria for deciding whether to continue."),
        ("Implementation", "Choose one user journey, use fictional or approved inputs, and collect structured feedback against the same tasks."),
        ("Tools and outcomes", "Accessible HTML, Jinja and synthetic fixtures help teams validate the flow before committing to a full service. Decide in advance what a successful task completion looks like and where the prototype should hand off to the existing process."),
    )),
    Entry("secure-systems", "Secure AI Systems", "Governance",
          "Design clear boundaries around sensitive information and administrative actions.", "security", (
        ("The problem", "A prototype becomes harder to govern when data access and operational permissions are left undefined."),
        ("What we design", "Role boundaries, data retention decisions, protected management actions and a clear escalation process."),
        ("Implementation", "Review who can see and change each record. Verify controls using disposable test data."),
        ("Tools and outcomes", "Session controls, server-side validation and relational constraints make the intended boundaries explicit."),
    )),
    Entry("analytics-insights", "Data Analytics & Insights", "Analytics",
          "Turn shared operational records into reports that teams can explain and use.", "analytics", (
        ("The problem", "Teams can report different numbers when the definition of a request or reporting period is unclear."),
        ("What we design", "A metric dictionary and lightweight views of volume, unresolved work and trends."),
        ("Implementation", "Reconcile every displayed measure against its underlying records and check representative edge cases."),
        ("Tools and outcomes", "SQL and concise reports help teams trace a result to its source and agree on the next action."),
    )),
    Entry("integration-deployment", "AI Integration & Deployment", "Engineering",
          "Plan how new tools will connect to existing systems and run reliably.", "integration", (
        ("The problem", "An isolated pilot usually leaves service ownership, operational access and deployment decisions open."),
        ("What we design", "Documented interfaces, configuration boundaries and a repeatable setup and rollback procedure. Separate app settings from operator credentials and agree who owns deployment, monitoring and recovery."),
        ("Implementation", "Check the data contract with one integration first, then verify failure and recovery behaviors before rollout."),
        ("Tools and outcomes", "HTTPS termination, a WSGI service and a separately configured database support a controlled release."),
    )),
)

PROJECTS = (
    Entry("approval-workspace", "AI Workflow Automation System", "Operations",
          "An illustrative automation case study for routing workplace requests to the right reviewer.", "case-workflow", (
        ("Problem and requirements", "A shared mailbox hides ownership. A requester needs a structured intake form, and a reviewer needs a reliable decision queue."),
        ("Proposed architecture", "Intake and source records → business rules and decision support → reviewer queue → status and audit reporting."),
        ("Key capabilities", "Route approvals by priority and owner, validate inputs at intake, show exceptions and bottlenecks in a shared dashboard and keep a timestamped decision history."),
        ("Technology options", "The coursework used Python, automation tooling and REST APIs as example technologies. A rules-first pilot can exercise the workflow before introducing any model."),
        ("Implementation and trade-offs", "Start with a small role matrix and explicit exception handling. A more complex workflow editor can wait until recurring cases are clear."),
        ("Expected benefits", "Teams could identify stranded requests and reconcile decisions without searching across messages."),
    ), "workflow-automation", "Adapted coursework case study", "Python, REST APIs, workflow rules"),
    Entry("knowledge-desk", "Employee knowledge desk", "Employee experience",
          "An illustrative onboarding and workplace-policy assistant.", "case-knowledge", (
        ("Problem and requirements", "New employees need the current procedure and a clear route to a person when guidance is incomplete."),
        ("Proposed architecture", "Approved documents → indexed knowledge collection → answer with citation → escalation to a service team."),
        ("Implementation and trade-offs", "Pilot a narrow policy set with predefined examples. Use human escalation when content is missing or permissions are unclear. Test a known policy, a question with no answer and a question from a user who cannot see the underlying document."),
        ("Expected benefits", "A well-governed assistant could reduce repeated questions while keeping ownership of policy with the people who maintain it. Evaluate answer coverage, appropriate escalation and the accuracy of source references using the same workflow cases."),
    ), "virtual-assistants", technology="Information retrieval, access controls"),
    Entry("operations-pulse", "Predictive Analytics Dashboard", "Analytics",
          "An illustrative forecasting dashboard for demand, operational trends and exceptions.", "case-predictive", (
        ("Problem and requirements", "Managers need volume, open work and resolution status defined consistently before using trends to allocate staff. The original scenario also called for predictive models, anomaly detection and KPI monitoring to give decision-makers a view of upcoming demand."),
        ("Proposed architecture", "Historical operational records → validated KPI and trend dataset → forecasting baseline and exception checks → review dashboard."),
        ("Implementation and trade-offs", "Start with counts and a seasonal-naive baseline. Verify totals against small fixtures, keep forecast and measured data visually distinct and review unusual weeks before presenting the results. The original example mentioned Python, Tableau and forecasting models."),
        ("Expected benefits", "One source of truth could help owners identify backlogs and explain the operational picture."),
    ), "analytics-insights", "Adapted coursework case study", "Python, Tableau, forecasting"),
    Entry("integration-pilot", "Integration pilot", "Engineering",
          "An illustrative prototype for reconciling records across two internal tools.", "case-integration", (
        ("Problem and requirements", "Two services use different identifiers for the same request. Staff need a way to reconcile them without overwriting source data."),
        ("Proposed architecture", "Source exports → validated mapping → exception queue → reviewed reconciliation result."),
        ("Implementation and trade-offs", "Use a repeatable importer and visible exceptions. The pilot accepts a limited data format to keep reconciliation auditable."),
        ("Expected benefits", "A clear exception trail could reduce ambiguity while preserving ownership of source records."),
    ), "integration-deployment", technology="File mapping, validation, override queue"),
)

# These six recovered listing concepts received new editorial detail for the portfolio.
PROJECTS += (
    Entry("intelligent-task-scheduler", "Intelligent Task Scheduler", "Artificial Intelligence",
          "Allocate work with explicit deadlines, staff availability and skill requirements.", "case-scheduler", (
        ("Problem", "A shared task list hides conflicts when multiple teams need the same specialist or resource."),
        ("Proposed architecture", "Incoming tasks → capacity and deadline checks → suggested allocation → team lead sign-off."),
        ("Trade-off", "Put predictable constraints before complex optimisation, and keep a manual route for emergency work."),
    ), "workflow-automation", "Coursework listing expanded for this edition", "Scheduling rules, relational records"),
    Entry("ai-document-processing", "AI Document Processing", "Artificial Intelligence",
          "Extract useful fields from varied documents with an explicit review path.", "case-document", (
        ("Problem", "Incoming forms vary in layout and key fields are often copied into separate registers."),
        ("Proposed architecture", "Document intake → extraction → required-field checks → reviewer and export."),
        ("Trade-off", "Use approved document formats, keep confidence visible and do not overwrite the source file."),
    ), "secure-systems", "Coursework listing expanded for this edition", "Document parsing, validation, audit queue"),
    Entry("customer-insights-platform", "Customer Insights Platform", "Analytics",
          "Summarise shared patterns using approved and appropriately aggregated data.", "case-customer", (
        ("Problem", "Teams use conflicting definitions for engagement and cannot reconcile totals between reports."),
        ("Proposed architecture", "Approved activity records → consistent aggregates → segmented metrics → interpretation review."),
        ("Trade-off", "Report only useful groups with sufficient volume. Keep scope and denominator visible throughout."),
    ), "analytics-insights", "Coursework listing expanded for this edition", "SQL aggregates, reporting"),
    Entry("sales-forecasting-engine", "Sales Forecasting Engine", "Analytics",
          "Compare clear planning baselines with simple forecasts before using them for inventory.", "case-sales", (
        ("Problem", "Seasonal changes and unusual periods can make past sales misleading for the next order cycle."),
        ("Proposed architecture", "Period totals → baseline forecasts → back-test → review of uncertainty and stock implications."),
        ("Trade-off", "Use holdout periods and publish the comparison baseline. Keep planning overrides visible to users."),
    ), "analytics-insights", "Coursework listing expanded for this edition", "Time series, baseline evaluation"),
    Entry("intelligent-process-automation", "Intelligent Process Automation", "Automation",
          "Automate well-defined steps and surface workflow exceptions for human review.", "case-process", (
        ("Problem", "Routine requests follow predictable paths, but missing information frequently interrupts the process."),
        ("Proposed architecture", "Intake check → rule-based task → operational exception queue → decision log."),
        ("Trade-off", "Map failure paths and retries before expanding. The system owner should be able to stop repeated mistakes."),
    ), "workflow-automation", "Coursework listing expanded for this edition", "Workflow rules, exception handling"),
    Entry("automated-approval-system", "Automated Approval System", "Automation",
          "Route reviews with clear ownership, deadlines and a recorded decision history.", "case-approval", (
        ("Problem", "Requests in shared inboxes lack a reliable way to see who must approve and by when."),
        ("Proposed architecture", "Submitted request → approval matrix → reviewer notification → status history."),
        ("Trade-off", "Model delegated reviewers explicitly so absence and escalation do not silently bypass controls."),
    ), "workflow-automation", "Coursework listing expanded for this edition", "Role matrix, approvals, event log"),
)


ARTICLES = (
    Entry("choose-your-first-automation", "How AI Automation Is Reshaping Modern Businesses", "Automation",
          "How to identify a repeatable workflow with a clear owner and a useful boundary.", "photo-automation", (
        ("Why automation matters", "The original coursework article described fragmented workflows, manual handling and disconnected systems. Start by observing how a routine request actually moves: who receives it, where people re-enter data and which sign-offs matter. A predictable request type gives the first pilot repeatable evidence."),
        ("Core benefits", "A single intake and consistent routing can reduce duplicate work, make incomplete requests visible and give managers a traceable way to see delayed decisions. Benefits remain hypotheses until measured."),
        ("Where the pattern applies", "Retail teams can apply it to stock exceptions, finance teams to invoice review and operations teams to service requests. The design changes when decisions are irreversible or require professional judgment."),
        ("Getting started", "Choose work with stable inputs and an owner who understands exceptions. Design a manual override and validate one integration while preserving the existing route for out-of-scope requests."),
        ("Measure the existing process", "Record elapsed time, correction rate and common exceptions before making changes. In the pilot, use the same definitions and comparable request groups. Faster results alone tell little if staff spend more time correcting records."),
        ("Preserve an escalation route", "Give people a way to stop or review decisions that are ambiguous. A smaller, well-understood rollout is easier to support."),
    ), "workflow-automation", "Adapted coursework article · AI-Solution editorial"),
    Entry("design-a-trustworthy-assistant", "Design a trustworthy employee assistant", "Employee experience",
          "A practical starting point for permissions, knowledge ownership and escalation.", "photo-knowledge", (
        ("Define the knowledge boundary", "Decide which documents are authoritative, who owns them and what people can access before designing responses."),
        ("Write examples with uncertainty", "Include cases with a supported answer, a missing answer and a request outside the tool’s access. Show which source supports each useful answer."),
        ("Test the handoff", "Ask participants to escalate a sample request and check whether they know which team will receive it."),
    ), "virtual-assistants"),
    Entry("prototype-one-journey", "Prototype one journey end to end", "Product design",
          "Use a small product experiment to replace broad assumptions with evidence.", "photo-prototype", (
        ("Pick an observable outcome", "Choose a task a participant can finish in a single session. Agree on what successful completion looks like."),
        ("Control the fixtures", "Use repeatable input data and test a representative error to learn whether the interface supports recovery."),
        ("Decide what to carry forward", "Record the changes participants struggled with and prioritise changes that matter to the core journey."),
    ), "rapid-prototyping"),
    Entry("make-kpis-traceable", "Make workplace KPIs traceable", "Analytics",
          "Define a metric and verify its inputs before relying on a dashboard.", "photo-kpi", (
        ("Name the unit of measurement", "Make clear whether a report counts people, requests or events. Decide how reopened requests and duplicate records will be treated."),
        ("Reconcile an expected result", "Use a small dataset where the correct total can be computed independently. Compare the record groups used by each chart."),
        ("Explain filters", "Show the date range and filters next to the metric so people can reproduce the same view."),
    ), "analytics-insights"),
    Entry("release-a-pilot-safely", "Prepare a maintainable pilot release", "Engineering",
          "Practical questions about configuration, review, and rollback.", "photo-release", (
        ("Separate environments", "Keep local fixture data and deployment configuration separate. Document how authorised operators set credentials."),
        ("Check recovery", "Make a recoverable backup before changing the database. Rehearse validating and rolling back the intended changes."),
        ("Assign ownership", "Set out who monitors errors, responds to enquiries and maintains the operating instructions."),
    ), "integration-deployment"),
)

ARTICLES += (
    Entry("turning-data-into-strategic-advantage", "Turning Data Into Strategic Advantage with AI", "Analytics",
          "Start with an operational question, then work backwards to the data and evaluation it needs.", "photo-strategy", (
        ("Make the decision explicit", "Describe who needs the output, what they can do with it and how often they will use it. A weekly stock decision needs reliable availability and lead-time records before it needs a model."),
        ("Compare against a baseline", "Use a simple historical or rules-based estimate first. Evaluate any predictive improvement against a later period, then look at the cost of being wrong."),
        ("Assign ownership", "A useful report explains its scope, when the inputs last refreshed and who can act on an exception. Keep unresolved issues visible instead of hiding them behind averages."),
    ), "analytics-insights", "Coursework listing expanded for this edition"),
    Entry("ethics-and-governance-in-ai", "Ethics and Governance in AI", "Future of AI",
          "Build review and data boundaries into the way a team approves an AI-assisted feature.", "editorial-governance", (
        ("Limit the data", "Define which data the pilot needs, where it comes from and when it will be removed. Check whether less detailed data can answer the same question."),
        ("Give people a route to challenge outcomes", "Name a reviewer, define exceptions and explain how staff can correct an input or question a recommendation."),
        ("Plan for change", "Evidence ages as workflows or populations change. Schedule a review and decide who can disable a feature while an issue is investigated."),
    ), "secure-systems", "Coursework listing expanded for this edition"),
    Entry("robotic-process-automation", "Robotic Process Automation in Enterprises", "Automation",
          "Choose a stable task, document ordinary failures and keep the original workflow recoverable.", "editorial-operations", (
        ("Choose a bounded task", "Automating a repetitive export works when inputs, permissions and expected outputs are stable. Start where an operator can explain each step."),
        ("Treat retries carefully", "Distinguish a pending action from a completed one so a second run does not produce duplicate updates. Send ambiguous results to review."),
        ("Watch for drift", "The shape of a site or file can change after release. Monitor rejected records and validate a small reconciliation sample after changes."),
    ), "workflow-automation", "Coursework listing expanded for this edition"),
)


EVENTS = (
    Entry("automation-workshop", "AI Workflow Masterclass", "Illustrative workshop",
          "A fictional session about choosing useful automation boundaries.", "event-workshop", (
        ("Example agenda", "Identify the owner, draw the normal path, map exception routes and choose a pilot. Participants would sketch the intake and agree how to test a delayed approval."),
    ), "workflow-automation", "Restored coursework event concept"),
    Entry("assistant-prototype-demo", "Virtual Assistant Product Launch", "Illustrative product demo",
          "A fictional walkthrough of knowledge requests and human escalation.", "event-launch", (
        ("Example agenda", "Try an answer backed by a known source, a missing answer and a request that needs a human handoff."),
    ), "virtual-assistants", "Restored coursework event concept"),
    Entry("innovation-summit", "AI Innovation Summit", "Illustrative conference",
          "The coursework conference concept, presented as a sample learning programme.", "event-summit", (
        ("Example programme", "Begin with a session on practical automation, continue with a short analytics walkthrough, and close with a discussion about responsible boundaries and human review."),
        ("Discussion exercise", "Bring one operational example and identify what evidence a team would need before proposing an AI-assisted pilot."),
    ), "secure-systems", "Restored coursework event concept"),
)

CATALOG = {"services": SERVICES, "portfolio": PROJECTS, "blog": ARTICLES, "events": EVENTS}
