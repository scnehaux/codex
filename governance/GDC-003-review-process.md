---
doc_meta:
  id: GDC-003
  title: Architecture Review Process
  owner: Architecture Authority
  version: 2.0.0
  status: approved
  classification: public
  governed_by: [GDC-000]
  review_cycle_days: 90
  created_date: 2026-01-01
  last_reviewed: 2026-12-16
---

# Architecture Review Process

## 1. Context & Scope

This document defines the formal evaluation process, review rubric, and audit procedures used to assess architectural artifacts (GDC, EAD, STD, PAD, SAD, TDD, ADR) against the Scnehaux Architecture Documentation Quality Framework ([GDC-002](./GDC-002-quality-rubric.md)).

While automated CI/CD linter tools enforce structural syntax, this manual process serves as the qualitative **Strategic Oversight & Human Fallback** mechanism. It is conducted by Certified Reviewers and the Architecture Review Board (ARB).

---

## 2. Policy Framework

### 2.1 Evaluation Rubric & Score Sheet

Reviewers must evaluate the target document against the following 10 parameters. When required, the score sheet must be filled out as a markdown snippet and attached directly to the Pull Request.

| #   | Criterion                          | Enterprise Requirement (10/10 Standard)                                                                                                                                                    | Result            | Reviewer Notes |
| --- | :--------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------- | :------------- |
| 1   | **Clarity & Precision**            | Zero ambiguity. Words like "scalable", "fast", or "secure" are banned unless strictly quantified. No motivational filler.                                                                  | Pass / Fail / N/A |                |
| 2   | **Living Scope Boundaries**        | System boundaries rigidly defined. For SADs, ensure C4 Level 1/2 topology maps are clear, and prevent implementation encyclopedia leaks.                                                   | Pass / Fail / N/A |                |
| 3   | **Traceability & Inheritance**     | Project-level ADRs/STDs inherit from global standards via the `governed_by` list. SADs map to a governing Platform PAD.                                                                    | Pass / Fail / N/A |                |
| 4   | **Architectural Drivers**          | Explicit listing of functional constraints, business goals, assumptions, and **integration of past Incident/COE learnings**.                                                               | Pass / Fail / N/A |                |
| 5   | **Measurable NFRs**                | Latency (P95/P99), Throughput (RPS), Availability (%), and Error Budgets are documented with concrete targets.                                                                             | Pass / Fail / N/A |                |
| 6   | **Cross-Cutting Concerns**         | Strictly addresses Observability (SLIs/SLOs/Tracing) and Security (_Data Classification_, **Zero-Trust boundaries**).                                                                      | Pass / Fail / N/A |                |
| 7   | **Trade-Offs**                     | Documents the _Alternatives Considered_ (why other patterns were rejected) and the conscious technical compromises made.                                                                   | Pass / Fail / N/A |                |
| 8   | **Risk & Graceful Degradation**    | Blast Radius and SPOFs are mapped. **Must define how the system degrades gracefully under failure.**                                                                                       | Pass / Fail / N/A |                |
| 9   | **TDD Lifecycle & Fates**          | Ensures the [_TDD Fate Matrix_](./GDC-011-tdd-guideline.md#241-tdd-fate-matrix) is executed (Class A archived to `designs/historical/`; Class B and C deleted, never folded into the SAD). | Pass / Fail / N/A |                |
| 10  | **Governance & Namespace Hygiene** | Adheres strictly to structural templates. All files must conform to scalable federated namespaces (e.g. `ADR-IAM-000`).                                                                    | Pass / Fail / N/A |                |

---

### 2.2 High-Risk Pivots (ARB Escalation Triggers)

While the Peer Reviewer executes the rubric above, the Architecture Review Board (ARB) must take over if the PR triggers a high-risk pivot. It is the strict responsibility of the **Peer Reviewer** to identify these conditions and escalate the Pull Request by explicitly tagging the ARB for formal review. ARB escalation is **mandatory** under the following conditions:

| Trigger Type                       | Description & Hard Thresholds                                                                                                          |
| :--------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------- |
| **Structural Architecture Audits** | Evaluating brand new, or significantly modified, Enterprise Architecture (EAD), Domain (PAD), or core System (SAD) documents.          |
| **Exception & Waiver Requests**    | Reviewing Pull Requests that explicitly request an exception or waiver from an established engineering standard.                       |
| **Security & Compliance Risks**    | Modifying architectures containing core IAM logic, sensitive data (PCI/PII/HIPAA), or altering network zero-trust boundaries.          |
| **Cross-Domain Coupling**          | Introducing a new synchronous hard-dependency between two previously isolated bounded contexts (violating PAD isolation).              |
| **Public Contract Breaking**       | Introducing backward-incompatible changes to external-facing Public APIs or enterprise-wide event schemas.                             |
| **Significant Financial Impact**   | Architectural changes projected to increase cloud infrastructure or vendor licensing costs by $>20\%$ within the domain.               |
| **Vendor Lock-In Decisions**       | Integrating a deeply-coupled 3rd-party SaaS or managed service where future migration would require $>3$ months of engineering effort. |
| **Technology Radar Shifts**        | Moving a core technology standard from the `adopt` ring of the Technology Radar to `hold` ([GDC-004](./GDC-004-tech-lifecycle.md)).    |

---

### 2.3 ARB Strategic Audit Dimensions

While Peer Reviewers enforce the 10 parameters above (Micro/Document Quality), the Architecture Review Board (ARB) evaluates the proposal against **7 Macro Dimensions**.

> [!IMPORTANT]
>
> The Core Philosophy of the ARB Audit The ARB does not audit syntax or formatting, it audits **Time and Liability**. Every new framework, database, or architectural pivot introduces technical debt that accelerates system decay. The ultimate essence of an ARB Audit is to serve as the **"Timekeeper of the Architecture"**, ensuring that a decision made today does not degrade a 10-year enterprise architecture into a 5-year legacy burden.

The ARB assumes the document is already structurally perfect before interrogating the following dimensions:

1. **Enterprise Alignment (EAD/STD Compliance)**:
   - Does this pivot contradict the Enterprise Architecture (EAD)?
   - If requesting a standard waiver, is the justification mathematically sound and fully compliant with the Exception criteria defined in GDC-010?
2. **Systemic Blast Radius & Coupling**:
   - Does this decision tightly couple two previously decoupled domains (violating PAD boundaries)?
   - If this component fails, does the failure cascade globally?
3. **TCO & Tech Lifecycle (GDC-004)**:
   - Does this introduce a fragmented technology that Platform Engineering/SRE cannot support?
   - Does it use technologies in the `adopt` ring of the Technology Radar, and avoid technologies in the `hold` ring?
4. **Enterprise Risk Posture**:
   - Does this introduce unacceptable security, compliance, or data sovereignty risks (e.g., exposing PII to a lower trust zone)?
5. **Reversibility (One-Way vs. Two-Way Doors)**:
   - Is this an irreversible "One-Way Door" decision (e.g., core database engine, public API contract)? If so, it requires extreme scrutiny.
   - Can we roll back from this decision gracefully if the hypothesis fails?
6. **Build vs. Buy vs. Adopt (Opportunity Cost)**:
   - Are we falling into the "Not Invented Here" syndrome?
   - Why are we building a custom solution instead of leveraging an existing Enterprise Standard or managed cloud service?
7. **Scalability Ceiling (The 10x Horizon)**:
   - Does this architecture have a known structural upper bound?
   - At what exact traffic scale (10x, 100x) will this design fundamentally break and require a complete rewrite?

---

### 2.4 Review Turnaround SLA

To prevent review bottlenecks from degrading engineering velocity, all review tiers are bound by strict turnaround commitments:

| Review Tier               | Maximum Turnaround  | Escalation if Breached                           |
| :------------------------ | :------------------ | :----------------------------------------------- |
| Peer Review (Standard PR) | **3 business days** | Assign a secondary reviewer from the owning team |
| ARB Review (High-Risk PR) | **5 business days** | Escalate to Architecture Authority lead          |
| Waiver Decision           | **5 business days** | Per [GDC-004 §4.2](GDC-004-tech-lifecycle.md)    |

If a reviewer fails to respond within the SLA, the PR author may escalate by tagging the next-level authority defined in the approval matrix (§3.2). An SLA breach does not grant auto-approval; it grants escalation rights.

---

## 3. The Git Workflow & Access Control

Because Scnehaux uses a Docs-as-Code ecosystem, the Architecture Review Process is entirely executed via Git Pull Requests. We do not use external ticketing systems for formal document approvals.

### 3.1 Branching Strategy

This canonical repository (`scnehaux/codex`) follows a simplified Trunk-Based Development model.

> [!IMPORTANT]
>
> The root commit defined by GDC-000 §2.6.1 is the sole Genesis Bootstrap exception to the Pull Request path. The exception expires when that root commit exists and MUST NOT be reused for any later change.

- **The `main` Branch**: The absolute source of truth. It is strictly protected. Direct pushes to `main` are universally blocked.
- **Short-Lived Branches**: All changes must be made on feature branches (e.g., `feature/add-payment-sad` or `update/iam-pad-v1.1`).
- **No Environment Branches**: Because this is documentation and not executable code, there are no `dev`, `staging`, or `release` branches.
- **Immutable Release Tags**: A governance release tag (`governance-vMAJOR.MINOR.PATCH`) MUST NOT be deleted or moved after it is created, and no actor can bypass this rule. A defective release is corrected by a new release, never by rewriting its tag.

### 3.2 Branch Protection & Merge Rules

Every Pull Request targeting `main` must satisfy the following algorithmic and human gates:

1. **The Machine Gate (GDC-001)**: The CI/CD Linter must return an `Exit 0`. If the linter fails, the Pull Request is hard-blocked.
2. **The Human Gate (Lead Approval)**: Because architecture documentation acts as a binding contract, standard "Peer Review" is insufficient. The normative target is at least **1 independent governed approval** by the **Lead** of the respective owning team according to the following matrix. SCM provider enforcement MUST project this requirement without becoming the semantic authority.

   **Bootstrap exception:** The exception MUST be explicit, retain the Pull Request path and all machine gates, and expire when the independent qualified reviewer count reaches 2. While fewer than 2 independent qualified reviewers are available, the provider-neutral SCM policy may temporarily project **0 mandatory approvals** and disable mandatory code-owner approval. The provider adapter MUST NOT invent, broaden, or silently retain this exception.

| Document Type              | Target Scope        | Required Lead Approver (PR Reviewer)                                        |
| :------------------------- | :------------------ | :-------------------------------------------------------------------------- |
| **GDC** (Governance)       | Enterprise Policy   | **ARB** (Architecture Review Board)                                         |
| **EAD** (Enterprise)       | Enterprise Strategy | **ARB** (Architecture Review Board)                                         |
| **STD** (Standard)         | Contextual Policy   | **Inherited Lead** (ARB for Global STDs, Domain/System Lead for Local STDs) |
| **PAD** (Platform)         | Domain Capability   | **Domain Team Lead**                                                        |
| **SAD** (Software)         | System Solution     | **System Team Lead**                                                        |
| **TDD** (Technical Design) | Component Blueprint | **Component Team Lead**                                                     |
| **ADR** (Decision Record)  | Contextual Pivot    | **Inherited Lead** (ARB for Global ADRs, Domain/System Lead for Local ADRs) |

3. **The ARB Gate (Two Escalation Paths)**: The Architecture Review Board (ARB) must approve the Pull Request if it reaches their desk via either of these two paths:
   - **Path A (Automated Git Routing)**: The Pull Request modifies globally restricted documents (e.g., GDC, EAD, or ADR). The `CODEOWNERS` file automatically requests ARB review; ARB approval becomes a provider-enforced merge block when the bootstrap exception above expires. _Exception for Trivial Changes: If the Pull Request is strictly a typo, formatting, or dead-link fix (a `Patch` version bump), any single ARB member may "Fast-Track" approve the PR in seconds without conducting a formal 7-dimension audit._
   - **Path B (Human Escalation)**: The Pull Request modifies a standard domain document (PAD/SAD), but its content triggers a "High-Risk Pivot" (see [Section 2.2: High-Risk Pivots (ARB Escalation Triggers)](#22-high-risk-pivots-arb-escalation-triggers)). Because Git cannot read business context, the Peer Reviewer is strictly prohibited from merging and MUST manually escalate the Pull Request by tagging the ARB.
4. **Merge Strategy & Cleanup**: Only `Squash and Merge` is permitted to ensure the `main` branch history remains clean, linear, and readable. Upon a successful merge, the source feature branch MUST be automatically deleted to prevent branch clutter.

### 3.3 Conflict Mitigation Strategy

Merge conflicts in documentation repositories can be highly disruptive. Scnehaux mitigates this risk structurally:

1. **Modular Decentralization**: The architecture is physically decoupled into individual files per system (e.g., `iam.sad.md`, `finance.sad.md`) rather than a monolithic `Architecture.md`.
2. **Domain Ownership**: Engineers primarily edit documents within their specific domain boundaries. Cross-domain concurrent edits are statistically rare.
3. **Short-Lived Branches**: Trunk-based development requires branches to be merged quickly. Holding branches open for extended periods is an anti-pattern.

If a rare collision occurs, standard Git rebasing protocols apply. The later PR must pull the latest `main` and manually resolve the conflict prior to merging.

---

## 4. Temporal Governance & Document Lifecycle

### 4.1 Tri-Date Concept

In the Scnehaux ecosystem, `reviewed` is not the same as `updated`. An architecture can stay unchanged for a year and still need periodic review to confirm that the design still matches the current system. Document metadata therefore carries three dates:

1. **`created_date` (required for every document)**: the date the document was first created. It is immutable.
   - _Purpose_: the anchor for document age limits, in particular for `draft` documents.
2. **`last_updated` (optional)**: the date the document content last changed.
   - _Purpose_: shows how actively the document is revised.
3. **`last_reviewed` (required only for the baseline-bearing status that the artifact's guideline defines)**: the date the document was last audited or approved.
   - _Purpose_: detects _Architecture Rot_ (stale designs). A baseline-bearing document is due for its next review within its `review_cycle_days` (365 days when unset); an overdue review raises a `review_age_violation` warning.

### 4.1.1 Temporal Integrity Contract

Governance dates are executable controls, not descriptive metadata.

The canonical temporal contract is:

- governed date strings use `YYYY-MM-DD` only
- invalid calendar dates fail schema validation
- `created_date`, `last_updated`, and `last_reviewed` MUST NOT be later than the governance evaluation date
- `created_date` MUST NOT be later than `last_updated` when both are present
- `created_date` MUST NOT be later than `last_reviewed` when both are present
- `review_cycle_days` MUST be between 1 and 3650 days
- CI/tests MAY set `SCNEHAUX_EVALUATION_DATE=YYYY-MM-DD` to make temporal evaluation deterministic
- an invalid `SCNEHAUX_EVALUATION_DATE` is a fatal governance configuration error

Date syntax is enforced by JSON Schema `FormatChecker`. Temporal ordering and future-date rules are enforced by the temporal governance validator. Lifecycle-age and review-age calculations consume the same evaluation clock.

### 4.2 Lifecycle State, Validation Profile, and Admission Authority

Lifecycle state, validation strictness, lifecycle age, and architecture admission authority are independent governance dimensions.

A lifecycle value MUST NOT grant a validation bypass by itself. The validation profile is selected by the artifact-aware lifecycle registry.

Current validation policy:

- GDC `draft` uses full validation
- EAD, PAD, SAD, and TDD `draft` use relaxed validation while they remain eligible pre-baseline work
- STD has no `draft` state; its four phases `assessed`, `trial`, `adopted` and `hold` ([GDC-007 §2.3.4](./GDC-007-std-guideline.md#234-metadata-schema-properties)) use full validation
- PAD and SAD `chartered` remain full-validation states until a separate metamodel policy explicitly changes that contract
- ADR `proposed` remains full validation
- `approved`, ADR `accepted`, ADR `rejected`, `deprecated`, and ADR `superseded` remain full validation
- unknown lifecycle values fail closed to full validation and are rejected by the artifact schema

Lifecycle age is declared per artifact lifecycle state, not globally by status spelling.

Current lifecycle-age policy:

- EAD, PAD, SAD, and TDD `draft` are ordinary architecture work-in-progress and have a 30-day age limit from `created_date`
- GDC `draft` has no generic 30-day TTL because governance-baseline construction is not ordinary architecture work-in-progress
- ADR `proposed` has no generic TTL in the current control-plane baseline
- `deprecated` and ADR `superseded` preserve auditable baseline history and have no generic deletion TTL
- a lifecycle state has no age constraint unless its registry entry explicitly declares one

Architecture admission is evaluated independently by the repository governance auditor. A relaxed-validation document does not gain architecture-admission authority.

---

## 5. Enforcement Mechanism

### 5.1 Scoring & Action Protocols

- **Score Calculation**: Sum the "Pass" counts. Max score is 10. Minimum approval threshold is 9/10.
- **Reject (Score < 9)**: The document fails to meet the minimum threshold and must be revised. It cannot be merged.
- **Approve (Score $\ge$ 9)**: The document is approved. GDC-002 §4 names the bands: 9 is Enterprise-Ready and 10 is Governance-Grade.
- **Exceptions**: If a criterion is fundamentally "Not Applicable" (N/A) for a specific document type, the reviewer must mark it as Pass but explicitly document the justification in the Reviewer Notes.

---

## 6. Severity & Exceptions

### 6.1 Critical Fail Conditions

A document is immediately **Rejected** regardless of its overall score if it triggers any of the following critical fail conditions:

1. **Security Isolation Breach**: Recommending or leaving open an unmitigated database RLS bypass, unsafe token signing rotation, or encryption violation.
2. **CQRS Boundary Breach**: Recommending patterns where application read queries bypass domain boundary API layers to load database structures directly.
3. **Invalid Exception Waivers**: Reference to an Exception ADR that violates the temporal or structural laws established in GDC-010.
4. **Missing Metadata Headers**: Absence of the required YAML frontmatter fields or incorrect sequential ID indexing.

## 7. Appendix: Architectural Trade-Offs

In accordance with the Quality Rubric (Trade-Offs), the ARB explicitly documents the compromises of this Review Process:

1. **Asynchronous Git PRs vs. Synchronous ARB Meetings**
   - _Why rejected_: Synchronous committee meetings bottleneck engineering velocity and rely on verbal agreements rather than written contracts.
   - _The Trade-Off_: We lose the high-bandwidth face-to-face debate of traditional architecture boards. In exchange, we gain an asynchronous, globally scalable, and fully auditable review process where the Git commit history is the absolute source of truth.
