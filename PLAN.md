# Scnehaux Codex Execution Plan

<!-- REPOSITORY-BOUNDARY-REBASELINE:START -->

## Repository Boundary Rebaseline

Current execution authority:

- `scnehaux/codex` is the reusable governance framework and executable control plane
- Canonical architecture instances move to a separate architecture repository
- Codex framework roots are `governance/`, `schemas/`, `templates/`, `engine/`, `generators/`, `scripts/`, and `tests/`
- Architecture consumer roots are `enterprise/`, `standards/`, `domains/`, `systems/`, `designs/`, and `decisions/`
- Numeric directory prefixes are retired; semantic ordering and dependency come from metadata and graph contracts
- Framework resources resolve from Codex; organization architecture policy instances resolve from the consumer repository
- Immutable Genesis evidence is interpreted from the root commit's own historical manifest and layout
- External SCM trust-boundary activation follows this repository-boundary rebaseline, not vice versa
- GitHub is the first reference SCM provider; provider-specific enforcement remains an adapter concern rather than core governance semantics

<!-- REPOSITORY-BOUNDARY-REBASELINE:END -->

## 0. Current Authority State

This plan is the current execution contract for `scnehaux/codex`

Historical reference-provider acceptance baseline (Phase 10 status closure):

```text
Canonical branch                  : main
Genesis root commit               : CREATED
Genesis SHA                       : 35ba5f427b8fcda41e8bb3a989cdf21cdf8e31cc
Observed Codex baseline            : 107f0dc53e873ef6d24a9f12cd28da7348f79331
Authority acceptance revision      : 360d9729310bf2903f4456f5b4464aaac17f873a
Architecture admission            : CLOSED
Governance lifecycle              : draft / 0.x
Live GitHub repository ruleset     : INSTALLED / ACTIVE (23193929)
Desired/effective drift            : ALIGNED at acceptance preflight
Phase 10 acceptance                : accepted scoped reference-provider evidence
Review bootstrap                   : active / 0 mandatory approvals
Privileged maintenance bootstrap   : disabled / permanent reader promoted
Governance 1.0 readiness            : NOT READY (later phases remain)
```

This snapshot is source-bound historical evidence, not an automatically refreshed
current-state feed. Phase 10 is closed for the accepted reference-provider scope;
Current Next Action (section 8) owns implementation sequencing.
Phase 11, Phase 12 and Phase 13 are closed. Governance 1.0.0 is released (tag `governance-v1.0.0`, section 6), and Governance 2.0.0 is released (tag `governance-v2.0.0`, Slice 14.4 in section 7); all twelve required GDCs are `approved`. Architecture admission remains closed. This status grants no standing publication.

Git history is the historical ledger

`normative-control-registry.yaml` is the control-level policy/evidence ledger

This document owns execution sequencing only

---

## 1. Operating Rules

Every implementation slice follows this sequence:

1. Define the invariant being closed
2. Inspect current implementation and tests
3. Identify the canonical semantic authority
4. Remove duplicate or stale authority before adding another one
5. Implement the smallest coherent production change
6. Add positive, negative, and failure-path tests
7. Run the narrowest relevant test set
8. Run canonical repository gates
9. Inspect generated-state drift
10. Inspect governed mutation/version impact
11. Inspect `git diff`
12. Update PLAN and ROADMAP only from observed evidence
13. Commit only when the slice acceptance criteria are satisfied

Never:

- lower a coverage or governance threshold to obtain green
- preserve dead compatibility APIs only to satisfy stale tests
- suppress linter findings instead of fixing the defect
- duplicate semantic rules across prose, schema, Python, and generators
- mark desired configuration as effective enforcement
- let the subject under governance become the sole authority that can weaken its own guardrail
- duplicate control-level status already owned by the normative control registry
- bulk-copy legacy architecture artifacts

---

## 2. Canonical Qualification Sequence

The active branch is not merge-ready until the following sequence is green from a clean checkout:

```bash
make scm-trust-boundary-check
make github-policy-check
make framework-contract-check
make lint-code
make lint-docs-format
make lint
make verify-generated
make check-waivers
make genesis-check
make mutation-check
SCNEHAUX_MUTATION_BASE_REF=main make mutation-ci-check
make governance-qualify
```

`SCNEHAUX_MUTATION_BASE_REF` is the pull request's base, as in the `Governance Qualification` workflow. The earlier fixed base `35ba5f4` predates the removal of the `00-governance/` tree and now reports those removals as raw deletions.

`make governance-qualify` is necessary but not sufficient for merge readiness because committed-delta validation and effective external SCM enforcement are separate controls. `make github-policy-check` remains the GitHub reference-provider projection gate alongside the implemented provider-neutral SCM contract.

---

# 3. PHASE 10 — SCM ENFORCEMENT AND STABILIZATION

**Status: DONE - scoped GitHub reference-provider acceptance under REC-D-018.**

Phase 10 closes the active branch before any new architecture-semantic refactor begins.

GitHub is the first reference SCM provider. The core enforcement architecture MUST remain provider-neutral so GitHub, GitLab, or a future SCM provider can be supported through adapters without redefining governance semantics.

## Slice 10.1 — Cross-Platform Formatting Contract

### Problem

`prettier_runner.py`, its tests, and the Makefile currently expose inconsistent command/API contracts

### Target

One canonical formatter contract:

```text
CLI
→ run_prettier(mode)
→ resolve pinned npx
→ construct exact arguments
→ platform execution adapter
```

Supported modes:

```text
check
write
```

### Required Work

- reconcile `prettier_runner.py` with its tests and Makefile
- expose one production API rather than parallel stale contracts
- make `--check` and `--write` explicit and mutually exclusive
- preserve shell-free execution on POSIX
- make Windows command execution explicit and deterministic
- keep Prettier version pinned

### Acceptance

- formatter unit tests green
- `make lint-docs-format` green
- `make format-docs` green
- no stale formatter test contract remains

---

## Slice 10.2 — Python Quality Baseline

### Problem

The new quality gate exposes existing and newly introduced Ruff violations

### Required Work

- remove unused imports and variables
- fix formatting violations
- do not add blanket ignores for production code
- distinguish Phase 10 regressions from Genesis baseline debt, but close both when they are inside the governed gate

### Acceptance

```text
make lint-code = PASS
```

---

## Slice 10.3 — Generated-State Reconciliation

### Required Work

- run all canonical generators
- run canonical document formatting after generation
- commit only generate-then-format canonical output
- verify idempotence from a clean checkout

### Acceptance

```text
make verify-generated = PASS
second generate-then-format run = zero diff
```

---

## Slice 10.4 — Governed Mutation and Version Reconciliation

### Current Policy

Current governance treats editorial, typo, dead-link, and formatting changes as Patch mutations

This stabilization slice MUST NOT weaken the mutation authority merely to make the active branch pass

### Required Work

- enumerate every governed document changed relative to Genesis
- identify whether each change is textual, metadata, or semantic
- apply the version increase required by the current governance contract
- preserve immutable document identity
- do not introduce semantic-vs-textual version separation in this slice

### Acceptance

```text
make mutation-check = PASS
make mutation-ci-check = PASS
```

A future semantic-version model may separate Git textual revision from architecture semantic revision, but that is a governed design change and not a Phase 10 stabilization shortcut

---

## Slice 10.5 — Internal Governance Qualification

### Required Work

Run the complete canonical qualification sequence from a clean checkout

### Acceptance

- all unit and integration tests pass
- all governed coverage thresholds pass
- lint has zero blocking findings
- generated state is reproducible
- Genesis root remains immutable
- committed mutation delta is valid

Only after Slice 10.5 is green may SCM enforcement work proceed to the external trust boundary.

---

## Slice 10.6 — SCM Enforcement Trust Boundary

### Invariants

A candidate change MUST NOT be able to become the sole authority that weakens the control used to qualify that same candidate change.

Repository boundary is not trust boundary.

The enforcement authority that prevents self-authorization MUST exist outside the candidate mutation being evaluated.

### Required Work

Define the provider-neutral trust model:

```text
Codex Core Governance
        ↓
SCM Enforcement Contract
        ↓
Provider Adapter
        ↓
External Provider / Server Authority
```

Current GitHub governance-critical paths include at minimum:

```text
.github/workflows/**
.github/CODEOWNERS
governance/github/**
engine/control/governance/**
scripts/*governance*
```

Future provider adapters MAY use different native paths and mechanisms. Those provider details MUST NOT become core governance semantics.

Acceptable trust anchors include provider organization/enterprise controls, independently anchored required workflows, server-side receive hooks, external controllers, or equivalent mechanisms whose authority cannot be weakened by the candidate change.

A third repository is NOT required merely to support multiple SCM providers. Splitting repositories MUST NOT be used as a substitute for a real trust boundary.

GitHub Free reference strategy:

```text
Repository ruleset
→ required check: Codex Governance Authority
→ expected source: dedicated GitHub App integration_id
→ external evaluator from pinned trusted revision
→ privileged explicit promotion
```

`Governance Qualification` remains candidate validation only. The candidate workflow MUST NOT emit `Codex Governance Authority`.

The provider-neutral contract remains reusable by GitLab. A future GitLab adapter binds the same external-authority semantics to a GitLab-native mechanism (for example a Self-Managed server-side receive hook or another independently administered provider control) without changing SCM core meaning.

### Acceptance

- enforcement architecture has an explicit authority boundary
- trust model rejects candidate-local repository state as sufficient guardrail authority
- provider-specific controls are outside core semantic authority
- enforcement boundary has negative tests
- GitHub can act as the first reference provider without becoming a Codex core dependency
- design-time trust validation MUST NOT be reported as proof of effective provider enforcement; activation evidence remains Slice 10.10

---

## Slice 10.7 — SCM Desired-State Semantic Validation

### Required Work

Introduce a provider-neutral SCM enforcement contract and keep provider-native configuration as an adapter projection.

Canonical direction:

```text
SCMEnforcementPolicy
        ↓
Provider Adapter
        ├─ GitHub ruleset / Actions / CODEOWNERS
        └─ GitLab protected branch / CI / approval controls
```

GitLab support is an extension point in this phase, not an implementation requirement.

Implementation boundary for this slice:

- `governance/scm/enforcement-policy.yaml` is the authored provider-neutral semantic authority
- `engine/control/governance/scm_policy.py` loads an immutable typed contract and validates shape/types without independently choosing policy values
- `engine/adapters/scm/github.py` validates GitHub native desired state as a projection of the authored SCM policy
- GitHub workflow semantics are parsed structurally; unscoped text-fragment matching is not semantic authority
- GitLab remains a first-class `scm-provider` extension point and must consume the same policy contract when implemented
- live/effective provider state remains Slice 10.9/10.10 and is not inferred from repository desired state

Refactor current GitHub desired-state validation so semantic meaning is not owned by text fragments or GitHub-native JSON.

Validate at minimum:

- protected/default branch intent
- change-through-review requirement
- force-push and deletion policy
- required qualification intent
- review and thread-resolution policy
- allowed merge strategy
- provider workflow trigger semantics
- provider permissions
- checkout/source safety properties
- required check/job mapping
- pinned provider action/runtime dependencies where supported
- provider-native ruleset/branch-policy semantics
- ownership semantics
- repository settings required by governance

`make github-policy-check` remains the GitHub reference-provider projection gate for the implemented provider-neutral SCM contract. Adapter extraction does not remove reference-provider validation.

### Acceptance

- one provider-neutral authored enforcement contract exists
- GitHub configuration is a provider projection, not the semantic authority
- provider adapters cannot redefine canonical governance meaning
- desired-state validation is structured and fail-closed
- provider-neutral policy validation remains separate from live-state observation

---

## Slice 10.8 — Review Bootstrap Exception

### Problem

Normative governance requires independent human approval while the current repository may not yet have a second independent qualified reviewer

### Required Work

Model the temporary exception in provider-neutral policy:

```text
normative target        : >=1 independent governed approval
bootstrap exception     : 0 mandatory approvals
reason                  : no second independent reviewer available
exit condition          : second qualified reviewer becomes available
```

Provider adapters translate that policy into their native review/approval controls.

The exception MUST be visible in governance policy and MUST have a deterministic exit condition.

Existing provider-specific normative wording in review governance MUST be reconciled through a separately governed GDC mutation rather than silently changed as roadmap prose.

---

## Slice 10.9 — SCM Live-State Observer

### Required Work

Observe actual provider state independently from repository desired configuration.

Model:

```text
Policy
→ Desired State
→ Provider Adapter
→ Privileged Reconciler / Admin Boundary
→ SCM Provider
→ Observer
→ Effective State
→ Evidence
```

The observer contract MUST be provider-neutral. Provider adapters supply native observation details.

### Acceptance

The system can distinguish:

```text
desired
installed
effective
drifted
```

And evidence identifies:

```text
provider
repository
observed_revision
observation_time
effective_policy
drift
```

---

## Slice 10.10 — Provider Activation and Negative Enforcement Evidence

Activate effective controls only after Slices 10.1–10.9 are ready.

GitHub is the first reference-provider activation. GitLab support does not block Phase 10 completion.

Required evidence against the activated reference provider:

1. direct push to `main` rejected
2. force push rejected
3. default branch deletion rejected
4. failing governance qualification cannot merge
5. required review behavior matches the active bootstrap policy
6. unresolved review thread blocks merge when required
7. stale review handling matches policy
8. only allowed merge method is accepted
9. post-install observer reports no desired/effective drift
10. provider-native configuration cannot redefine provider-neutral governance semantics

Configuration text alone is not evidence.

### Historical activation observation - 2026-09-18

The reference-provider ruleset is active on GitHub with no bypass actors and the
external `Codex Governance Authority` check source-bound to App integration
`4864946`. Missing-authority and wrong-source checks are provider-blocked; a real
direct Contents API write to `main` was rejected with repository-rule violations;
PR #22 completed the bootstrap installation through the required App check; and
PR #23 subsequently proved protected maintenance through the promoted permanent
reader with bootstrap disabled.

The live observer reports the desired ruleset as installed, provider enforcement
`ACTIVE`, and desired/effective drift `ALIGNED` at main
`362d5c072fe407c915e2307bc455720739b20154`.

At that historical checkpoint Phase 10 remained active. The later observations,
owner method decision and final preflight below close the scoped reference-provider
acceptance without rewriting those earlier evidence records.

### Scoped acceptance and governed status closure - 2026-09-21

The owner accepted REC-D-018: compose actual production qualification/Authority
paths, causally controlled disposable mechanisms, and current production state,
without widening the dedicated App installation. Authority PR #31 recorded the
assessment at `360d9729310bf2903f4456f5b4464aaac17f873a`:

- [Ten-row acceptance and scope limits](https://github.com/scnehaux/codex-authority/blob/360d9729310bf2903f4456f5b4464aaac17f873a/governance/evidence/phase10-acceptance-001.json).
- [Fresh effective/inherited/legacy preflight](https://github.com/scnehaux/codex-authority/blob/360d9729310bf2903f4456f5b4464aaac17f873a/governance/evidence/phase10-final-preflight-001.json).
- [Decision and claim ownership](https://github.com/scnehaux/codex-authority/blob/360d9729310bf2903f4456f5b4464aaac17f873a/docs/implementation-notes/0019-phase10-scoped-acceptance.md).

All ten obligations are accepted for the declared GitHub reference-provider scope.
The active named and effective rules match the tested controls; inherited rules add
no extra ruleset. An authorized admin read confirms no legacy protection layer.
The public observer reports installed / active / aligned. Fixtures remain archived
with zero open PRs and temporary reviewer access restored to Read.

This is not a successful full-mirror installation, independent human approval,
new native-Git default-deletion proof, or a guarantee of future provider state.
UNKNOWN and unsent operations retain zero proof credit. The visible zero-approval
review exception remains active; the separate privileged bootstrap is disabled.
Historical runtime and component false self-reports remain local to their original
scope. The new Authority acceptance record owns the system-level scoped assessment.

The status-closure PR must independently pass the current clean-checkout gates,
promoted runtime, durable permit boundary and dedicated-App source-bound check.
Its normal merge completes this status transition; the operational completion
record must retain that merge and subsequent publication disarm. Phase 11.1 was the
next planned slice at that point; closing this phase did not implement it.

### Phase 10 Exit

- clean-checkout internal qualification green
- provider-neutral SCM enforcement contract exists
- reference-provider adapter is installed and effective
- external trust boundary prevents self-authorization
- negative enforcement evidence is captured
- desired/effective drift is zero
- core governance does not depend on GitHub- or GitLab-specific semantics
- branch is merge-ready through the governed path

---

# 4. PHASE 11 — EXECUTABLE FRAMEWORK & DECLARATIVE SEMANTIC AUTHORITY

**Status: DONE — Slices 11.1-11.9 complete; see Phase 11 Exit below.**

Phase 11 separates authored framework semantics from Python implementation and establishes the first canonical repository trust boundary.

Core invariants:

- Runtime behavior MUST derive from an immutable `ExecutableFramework` deterministically compiled from governed declarative framework contracts
- Python implementation MUST NOT independently redefine framework semantics
- JSON Schema owns structural validation only; runtime governance configuration and semantic policy MUST live outside schemas
- No parsed, unvalidated, or revision-unbound artifact state may enter canonical knowledge compilation
- `ValidatedRepositorySnapshot` is the first canonical authority permitted to feed knowledge compilation
- Existing Scnehaux semantics are extracted, normalized, and formalized; Phase 11 MUST NOT silently redefine established governance meaning

## Slice 11.1 — Declarative Framework Contract

### Target

Define the governed authored inputs that describe a Scnehaux framework without requiring Python edits for ordinary semantic evolution.

Required contract families:

- framework identity and version
- artifact type declarations
- repository layout policy
- lifecycle policy
- relationship ontology
- schema bindings
- validator bindings
- governance and severity policy references
- extension declarations and compatibility metadata

### Acceptance

- declarative contracts have explicit schema/version identity
- contract loading is deterministic and fail-closed
- duplicate or conflicting semantic ownership is rejected
- existing runtime semantics can be represented without loss

### Slice 11.1 implementation evidence

Status: **DONE** — Codex PR #27 merged at `cd1bca0` after Authority check `106239586902` succeeded on exact head `f37a5c7`.

The authored entrypoint is `governance/framework/contract-set.yaml`, with nine
versioned family contracts under `governance/framework/contracts/`. The strict
loader rejects ambiguous YAML, unsafe family paths, conflicting ownership and
unsupported versions. `scripts/framework_contract_check.py` proves a lossless
mirror against the current artifact vocabulary, repository layout, lifecycle,
relationship, schema, validator, governance-reference and extension semantics.

Runtime authority intentionally remained with the legacy Python registries until
Slices 11.2 and 11.3 migrated those families. The equivalence gate is part of
canonical governance qualification, so the staged declarative mirror and runtime
cannot drift independently. This avoids both a flag-day cutover and a permanent
dual-authority model.

Implementation recommendations and trade-offs are recorded in
`governance/framework/README.md` as REC-11-001 through REC-11-003. Slice 11.4
owned the compiler/immutable `ExecutableFramework` boundary; Slice 11.1 did
not claim provenance-bound loading or runtime activation.

## Slice 11.2 — Artifact Type / Layout / Lifecycle Contracts

### Target

Remove independent runtime ownership of artifact vocabulary, repository topology, and lifecycle semantics from Python registries.

The declarative model MUST define:

- artifact type identity and family
- canonical repository location
- schema binding
- validator capability binding
- allowed lifecycle states
- semantic lifecycle class
- validation profile
- lifecycle age policy when applicable

### Acceptance

- `ARTIFACT_TYPES`, governed corpus roots, and lifecycle mappings no longer act as independent semantic authorities
- TDD has one explicit topology contract
- artifact discovery and type detection derive from compiled framework state
- semantic layout is not inferred from numbered directory names

### Slice 11.2 implementation evidence

Status: **DONE** — Codex PR #28 merged at `3ea9cb4` after Authority check `106448709626` succeeded on exact head `fc75857`.

`engine/control/framework/artifacts.py` compiles the governed artifact vocabulary,
lossless family identity, canonical roots, lifecycle policies, schema bindings and
validator bindings into one immutable runtime view. Repository discovery, metadata
type detection, lifecycle helpers, validator lookup, relationship artifact-type
recognition and maturity inventory now consume that view rather than independently
authored Python/schema lists.

`LIFECYCLE_REGISTRY` and hard-coded governed corpus roots are removed. JSON
Schema's artifact-directory mapping remains a checked projection for compatibility;
it cannot redefine runtime topology. TDD is explicitly and fail-closed bound to
`designs`. Because no prior cross-type family taxonomy existed, the Slice 11.2
contract records a lossless one-type/one-family identity and rejects reclassification
until a separately governed semantic decision exists.

Relationship rules themselves remained Python-authored only until Slice 11.3; the
full compiler and immutable `ExecutableFramework` followed in Slice 11.4. REC-11-004
records why this bounded typed subset view is preferable to prematurely creating a
second full runtime registry.

## Slice 11.3 — Relationship Ontology

### Target

Extract relationship semantics from Python into a versioned machine-readable ontology.

The ontology MUST define:

- relationship identity
- metadata field
- allowed source and target artifact types
- cardinality
- direction
- DAG participation
- inverse relation when applicable
- authority constraints
- lifecycle/status constraints where semantically required

### Acceptance

- `RELATIONSHIP_REGISTRY` is no longer authored in Python
- parser/frontmatter stores relationship instances only
- prose may explain ontology rules but cannot redefine them
- schema validation does not become the semantic relationship authority
- current Scnehaux relationship meaning is preserved unless changed by a separately governed decision

### Slice 11.3 implementation evidence

Status: **DONE** — Codex PR #29 merged at `c26a80d` after Authority check `106464580892` succeeded on exact head `da5294a`.

`engine/control/framework/relationships.py` compiles the governed relationship
ontology into immutable typed specs and rejects ambiguous source/field pairs,
unknown artifact types, invalid cardinalities/directions, inconsistent inverse
relations, and lifecycle/status constraints that are not valid for their source
or target artifact types.

`engine/control/governance/relationships.py` is now a compatibility/behavior
facade. Its `RELATIONSHIP_REGISTRY` is only a projection of compiled ontology;
the file no longer authors `RelationshipSpec(...)` declarations. Graph auditing,
repository assembly, rendering and metadata validation therefore consume the
declarative ontology without moving semantic authority into JSON Schema.

At this slice the pre-cutover relationship meaning was locked by ontology semantic digest
`7fa6c8a1114986f6a3d2095933b0f3cd8536f3012bedeb751438bf4ed4189e07`
and existing behavioral regression tests; `test_relationship_runtime.py` pins the current digest. REC-11-005 records why this dedicated
typed projection was temporary; Slice 11.4 now subsumes it into `ExecutableFramework`.

## Slice 11.4 — FrameworkCompiler + ExecutableFramework

### Target

Introduce a deterministic compilation boundary from declarative contracts to immutable runtime authority.

```text
Declarative Framework Contracts
        ↓
FrameworkCompiler
        ↓
ExecutableFramework
```

`ExecutableFramework` MUST expose typed immutable runtime registries/policies for:

- artifact types
- repository layout
- lifecycle
- relationship ontology
- schema bindings
- validator bindings
- governance/severity policy

### Acceptance

- equivalent declarative input always compiles to equivalent semantic state
- ambiguous, incomplete, or conflicting contracts fail compilation
- runtime consumers receive `ExecutableFramework` rather than loading semantic fragments independently
- compiled semantic state has a deterministic digest or equivalent identity

### Slice 11.4 implementation evidence

Status: **DONE** — Codex PR #30 merged at `f71a51f` after Authority check `106484885476` succeeded on exact head `a4e8454`.

`engine/control/framework/executable.py` is the composition root for all nine
framework contract families. `FrameworkCompiler` produces one frozen
`ExecutableFramework` exposing artifact vocabulary/families/layout/lifecycle,
schema and validator bindings, relationship ontology, governance/severity policy,
extension declarations, contract identity, and deterministic semantic identity.

Runtime artifact and relationship accessors now delegate to the singleton
`ExecutableFramework`; production lifecycle, relationship, parser, repository,
validator and generator consumers resolve migrated semantics through that root.
Fragment compilers remain internal migration/building blocks and test seams, not
independent runtime authorities.

At this slice the compiled semantic SHA-256 was
`6f7e79c82aea1342d7f8eed9d2181383bb52b349f30af3cdf7ea3c609cf14980`;
`test_executable_framework.py` pins the current digest. It normalizes semantically unordered relation/extension declarations, so equivalent
representations compile to the same identity while semantic changes change the
digest. REC-11-006 records the compiler composition and digest boundary.

## Slice 11.5 — Schema Boundary & Validation Pipeline

### Target

Restore the boundary:

```text
JSON Schema
= structural shape

ExecutableFramework
= runtime framework semantics

RelationshipOntology
= relationship semantics

Governance controls
= enforcement policy
```

Move non-structural runtime configuration out of `base.schema.json`, including repository layout and enforcement configuration that is not JSON-document shape.

Establish:

```text
SourceDocument
↓
ParsedArtifact
↓
ArtifactCandidate
↓
Deterministic Validation
↓
ValidationReport
```

### Acceptance

- JSON Schema no longer acts as repository/governance configuration storage
- document type detection derives from `ExecutableFramework`
- full structural, lifecycle, relationship, and governance validation occurs before canonical promotion
- invalid candidates remain available for diagnostics but cannot become canonical repository knowledge

### Slice 11.5 implementation evidence

Status: **DONE** — Codex PR #31 merged at `bfea97e` after Authority check `107120857771` succeeded on exact head `6adf528`.

`base.schema.json` is structural-only. Repository discovery policy, content rules,
severity mapping, blocking severities and the previously hard-coded NFR taxonomy are
owned by `governance/framework/contracts/governance-policy.yaml` and exposed through
`ExecutableFramework`. The CLI, validators, test support and generated governance
documentation consume that compiled policy rather than `x-global-config`.

`engine/control/validation/pipeline.py` establishes immutable `SourceDocument`,
`ParsedArtifact` and `ArtifactCandidate` states, deterministic `ValidationReport`
production and a fail-closed promotion boundary. Existing structural/domain
validators are reused rather than reimplemented. Malformed or invalid candidates
remain inspectable with deterministic findings but cannot be promoted; candidate
sets additionally fail promotion when relationship DAG validation fails.

This slice deliberately did not claim revision-bound provenance or a canonical
repository snapshot. Slices 11.6 and 11.7 closed those trust boundaries.
REC-11-007 records the schema/config authority and promotion-boundary decision.

## Slice 11.6 — Provenance-Bound Repository Ingestion

### Target

Bind canonical Git-backed architecture ingestion to immutable repository provenance without making generic `SourceReference` Git-specific.

Git-backed canonical ingestion MUST establish at minimum:

- repository identity
- architecture namespace
- immutable revision / commit SHA
- repository-relative source path
- source content digest

Generic source contracts remain provider-independent so future observed sources do not inherit Git-specific assumptions.

### Acceptance

- canonical Git ingestion cannot silently omit repository identity or revision
- artifact provenance can distinguish identical artifact IDs across repositories and revisions
- source content can be integrity-checked against its recorded digest
- provenance identity is deterministic and reconstructable

### Slice 11.6 local implementation evidence

Status: **DONE** — Codex PR #32 merged at `f13baed132b3acedefd953bb2128a0becb409352` after Authority check `107970800821` succeeded on exact head `fa733509974b048c587e9066690cfa7267313b77`. The local evidence below was recorded before that merge.

`engine/control/repository/git_ingestion.py` introduces immutable
`GitRepositoryContext`, `GitSourceProvenance`, `GitIngestedCandidate` and
`GitCandidateBatch` contracts plus `GitRepositoryReader` and the
`ingest_git_governed_corpus` entrypoint. The reader obtains regular-file blobs from
an exact full commit SHA and binds their raw-byte SHA-256 to repository identity,
architecture namespace and repository-relative path. Discovery uses compiled
framework layout and ignore policy. Unsafe or ambiguous paths, non-regular files,
invalid UTF-8 and mismatched content/provenance fail closed.

`SourceReference.content_digest` stays optional and provider-independent. The
assembler preserves supplied provenance on artifacts and relationships;
`SourceDocument` and the candidate identity preserve source namespace and digest.
Git provenance records and deterministic identities can be reconstructed without
reading mutable working-tree content. Repository identity and namespace are explicit
caller bindings; this does not authenticate a remote repository or grant approval.

Regression evidence is maintained in
`tests/control/repository/test_git_ingestion.py` and
`tests/control/repository/test_git_ingestion_regressions.py`, with supporting core,
assembler and pipeline tests. Local qualification passed: **1075 tests**,
**98.59% total coverage**, the **95% per-file coverage gate**, Ruff, Prettier,
generated-state reproducibility, framework/SCM checks, waiver checks, Genesis and
mutation/version integrity. GDC-001 is bumped to 0.1.10 for generated topography.
These results do not authorize external publication. Each submitted revision must
complete clean-checkout and committed-delta qualification against its actual base,
followed by exact-candidate Authority evidence and governed merge.

REC-11-008 records the proposed design recommendation; it does not claim owner
approval. This slice claimed no `ValidatedRepositorySnapshot`, canonical knowledge admission or
architecture admission; Slice 11.7 closed the snapshot boundary, and architecture admission is still closed.

## Slice 11.7 — ValidatedRepositorySnapshot

### Target

Create the first canonical repository trust boundary.

```text
ArtifactCandidate
↓
Deterministic Validation
↓
Revision-Bound Provenance
↓
ValidatedRepositorySnapshot
↓
Canonical Knowledge Compilation
```

The existing `RepositoryModel` compatibility surface may remain temporarily, but canonical knowledge compilation MUST consume only validated snapshot state.

### Acceptance

- malformed or semantically invalid artifacts cannot enter a validated snapshot
- unresolved required relationships cannot enter canonical knowledge
- snapshot identity includes framework identity and repository provenance
- KnowledgeGraph compilation rejects unvalidated repository state
- snapshot construction is deterministic for the same framework + repository revision

## Slice 11.8 — Framework Extension / Company Pack Model

### Target

Allow organization-specific semantics without core forks.

Layering:

```text
Scnehaux Core Framework
        ↓
Framework Profile
        ↓
Company Pack
        ↓
Governed Extensions
        ↓
FrameworkCompiler
```

Extension policy MUST distinguish:

- additive extension
- governed restriction
- compatibility-preserving override where explicitly allowed
- forbidden core semantic override

### Acceptance

- company-specific artifact types or relationship extensions do not require editing core Python
- extension conflicts fail closed
- core semantic replacement is forbidden by default
- compiled framework provenance identifies all contributing contract layers

Implementation candidate:

- `load_framework_contract_set` composes the governed core contract, exact framework profile, and explicitly declared company packs into one deterministic contract set.
- company packs declare typed operations; additive artifact types and relationship types are supported without core Python edits.
- governed restriction and compatibility-preserving override modes are distinct policy classes and default-denied until explicitly enabled by governed policy.
- forbidden core semantic overrides fail closed even when named explicitly.
- `ExecutableFramework.provenance` records core, profile, and company-pack layer identity/version/path plus immutable authored-layer SHA-256 evidence.
- semantic identity includes contributing layer identity/version/path while remaining insensitive to semantically unordered authored declaration ordering.
- validator plugins for company artifact types are isolated under the `company_packs.*` namespace; arbitrary import paths remain rejected.
- current core semantics remain unchanged when `company_packs` is empty.

Governed merge and exact-candidate Authority evidence completed for Slice 11.8. The company-pack composition boundary is now DONE.

## Slice 11.9 — Compatibility & Versioning

### Target

Make framework evolution explicit and reproducible.

Define:

- framework semantic version
- ontology version
- extension compatibility range
- migration rules
- deprecation policy
- compiled framework identity
- backward-compatibility expectations

### Acceptance

- incompatible framework changes are detectable before repository compilation
- framework/profile/company-pack combinations are reproducible
- semantic migrations are explicit rather than inferred
- historical repository revisions can be interpreted against the framework authority that governed them

Implementation candidate:

- framework semantic authority advanced from `0.1.0` to `0.2.0`, with the relationship ontology independently versioned as `1.0.0`; Slice 14.4 later moved them to `0.3.0` and `2.0.0`.
- `extensions.yaml`, which already owns `compatibility-metadata`, declares same-major backward compatibility, explicit-only migration, the historical authority origin, migration rules, and deprecation/removal policy.
- company packs must declare half-open framework and ontology compatibility ranges; incompatible packs fail before extension operations are composed.
- `ExecutableFramework.semantic_sha256` identifies normalized semantic meaning, while `authority_sha256` additionally binds the exact authored contract hash and all contributing core/profile/company-pack layer SHA-256 identities.
- semantically unordered declaration reordering may preserve semantic identity while changing exact authored authority identity.
- `ValidatedRepositorySnapshot` records framework version, ontology version, semantic SHA, contract SHA, authority SHA, and exact contributing layer identities/hashes so historical repository state remains bound to the authority that interpreted it.
- migration is never inferred: a path from the declared historical origin to the current framework/ontology pair must exist explicitly.
- deprecation declarations are explicit and removal requires a later major-version boundary.

Governed merge and exact-candidate Authority evidence completed for Slice 11.9. Compatibility and versioning are now DONE.

### Phase 11 Exit

**Status: DONE.** All Slice 11.1-11.9 acceptance boundaries have completed governed merge. The closure is scoped to the executable framework and canonical repository trust boundary; it did not itself declare Governance 1.0, which Phase 13 later released, and architecture admission remains CLOSED.

Phase 11 exit criteria:

- declarative framework contracts are the authored semantic authority
- `FrameworkCompiler` deterministically produces immutable `ExecutableFramework`
- artifact type, layout, lifecycle, relationship, schema-binding, validator-binding, and governance policy consumers derive from that runtime authority
- JSON Schema is restricted to structural validation responsibilities
- canonical Git ingestion is repository-, namespace-, revision-, path-, and digest-bound
- only `ValidatedRepositorySnapshot` may feed canonical knowledge compilation
- extension/company-pack semantics work without a core fork
- framework compatibility and semantic versioning are enforced

Phase 11 explicitly does NOT include:

- Artifact → Claim/Evidence projection
- ContextScope redesign
- IntentSpec/capability routing redesign
- model-provider, MCP, agent, or studio implementation

Those concerns begin only after the canonical repository trust boundary is established. Phase 12 later completed reproducibility and supply-chain closure, and Phase 13 released Governance 1.0.0.

# 5. PHASE 12 — REPRODUCIBILITY AND SUPPLY-CHAIN CLOSURE

Close remaining dependency and build reproducibility gaps before Governance 1.0

Required work includes:

- pin build backend deterministically
- eliminate floating Python dependency ranges in governance qualification
- define lock/hash policy
- make Node/Prettier resolution reproducible
- define runner/runtime version policy
- pin provider CI/action dependencies immutably where supported; keep current GitHub Actions on full commit SHAs
- document and test dependency update procedure

### Slice 12.1 — Deterministic Toolchain & Dependency Declarations

Pin the governance qualification environment before adding artifact hash locks:

- exact build backend version
- exact direct and observed transitive Python package declarations
- exact Python and Node versions in CI
- immutable full-SHA GitHub Action references
- machine-checkable rejection of floating dependency/tool declarations

This slice did not claim package artifact hash locking or npm lockfile closure, which Phase 12.2 closed, or dependency update workflow and policy closure, which Phase 12.3 closed.

### Slice 12.2 — Artifact Hash Locks & Locked Document Toolchain

Close artifact-integrity gaps for qualification installs:

- hash-lock the Python qualification artifact set for supported CI platforms
- require `pip --require-hashes` for governance qualification dependencies
- commit npm package metadata and lock Prettier with registry integrity
- replace network-resolving `npx --yes` execution with the local `npm ci` installed binary
- fail closed when either lock or local toolchain is missing/drifted

Phase 12.3 closed the dependency update workflow and policy.

### Slice 12.3 — Governed Dependency Update Procedure

Make dependency changes reviewable as atomic governed mutations rather than independent file edits:

- Python declaration, constraints, hash lock, and reproducibility policy move together
- npm declaration, lockfile, and reproducibility policy move together
- committed-delta CI rejects partial or lock-only updates
- the permanent readiness graph records policy, implementation, and test evidence

Governed merge completed via Codex PR #40 after exact-candidate Authority publication. All Phase 12 reproducibility invariants are now closed.

---

# 6. PHASE 13 — GOVERNANCE 1.0

**Status: DONE — Governance 1.0.0 RELEASED (`governance-v1.0.0`).**

Governance 1.0 may be released only when:

- all root-of-trust P0 controls are closed in the normative control registry
- current canonical qualification is green
- effective SCM enforcement is proven on the activated reference provider
- executable framework and declarative semantic authority are installed and validated
- ontology compatibility contract exists
- reproducible dependency/toolchain contract is closed
- required GDCs are approved and versioned for stable baseline
- release metadata binds governance, engine, ontology/schema, and source commit versions

## 6.1 Phase 13 Entry Observations

Observed at Codex `main` `6d08b695556f19ceff78e50996fa027cb95e862b` before any Phase 13 slice:

- the normative control registry holds 166 controls: 79 `verified`, 87 `pending`, 0 `gap`
- the registry has no field that identifies a root-of-trust P0 control; "root-of-trust P0" appears only in this plan and ROADMAP, so the first release criterion has no machine-checkable closure condition
- 37 pending controls still target retired phase labels (`Phase 6 Genesis Integrity`, `Phase 7 Version + Mutation`, `Phase 8 ...`, `Phase 9 Effective GitHub Enforcement`, `Slice 5.7 RepositoryModel + Zero-Corpus`) although Genesis and Phase 10 are closed; 50 pending controls target `Phase 10 Governance 1.0 Review`, which is now Phase 13
- all 41 GDC-000 controls record `source_file: GDC-0governance-policy.md`; the extractor fingerprints the real file name `GDC-000-governance-policy.md`, so the field is a descriptive artifact of numeric-prefix retirement, not a fingerprint defect
- all twelve required baseline GDCs are `draft` at `0.x.y`; GDC-000 §2.6 item 6 makes approval and promotion to `1.0.0` one act
- `ValidatedRepositorySnapshot`, repository graph compilation and graph simulation are exercised by tests but are not called by the CLI, scripts or integrations; `make lint` is not part of `Scnehaux Governance` CI
- `engine/control/framework/artifacts.py` rejects any layout where `TDD` is not `designs`, which is a semantic rule authored in Python
- `governance/github/authority-binding.yaml` is `desired_state_only: true` and still declares `activation.state: planned` and evaluator revision `23b05a8...`, while Authority `governance/attested-handover.json` promotes runtime package source `d835991...`
- no release metadata artifact, release verifier or release tag exists

These observations are inputs for the slices below, not completion claims.

## 6.2 Phase 13 Slice Ledger

Every slice follows the §1 operating rules, its own canonical qualification, exact-candidate Authority publication and governed merge.

### Slice 13.1 — Root-of-Trust Release Classification

Invariant: the first Governance 1.0 criterion becomes machine-checkable.

Status: DONE; Codex PR #46 merged at `86545a1324388fcc0777f7ca1f6ab1bcd2ab5def` after Authority check `120984021092` succeeded on exact head `9638a82b0dc40a6404dfbd5970a32c417810696f`. Authority PR #114 disarmed publication. All 166 controls carry an explicit release class and rationale: 72 root-of-trust, 11 governance-content and 83 consumer-artifact. Evidence remains 82 verified / 84 pending, including 29 pending root-of-trust controls. Local clean-tree qualification passed 1184 tests with 98.55% aggregate coverage and the per-file floor intact. Main post-merge control qualification passed; architecture admission remains closed.

- add an explicit release classification to every control record, as selected by REC-13-001
- registry structure checks fail closed on a missing or unknown classification
- governance readiness reports the pending root-of-trust set by control id
- no control changes evidence status in this slice

### Slice 13.2 — Registry Evidence Reconciliation

Invariant: no pending control targets a retired or closed phase without a recorded reason.

Status: DONE; the target-phase vocabulary and descriptive source-file correction merged in Codex PR #43. The retained-evidence reconciliation merged in Codex PR #44 after Authority check `111666125699` succeeded on its exact head; Authority PR #107 disarmed that publication. Three controls now map to retained evidence, producing 82 `verified` / 84 `pending` without changing normative statements:

- `CTRL-GDC-000-027`: current bootstrap provenance matches the immutable Genesis manifest; the real Genesis gate and its malformed-provenance tests supply deterministic evidence, replacing the generic human-review placeholder
- `CTRL-GDC-000-028`: owner-accepted REC-D-018 rows 2-3 and effective production rules support history protection within that historical reference-provider scope; native Git default deletion remains unobserved
- `CTRL-GDC-003-003`: the immutable root exists, and owner-accepted direct-push refusal plus production PR-only/no-bypass rules support expiry of the Genesis exception

The offline source-bound assessment is `governance/github/evidence/registry-reconciliation-001.json`. Historical Authority records are preserved with revision/blob pins and canonical content digests; scoped acceptance is not a fresh provider observation or standing publication capability. Four controls remained pending at that point; the evidence reconciliation 003 below closed them:

- `CTRL-GDC-000-026`: later qualification cannot reconstruct the missing pre-root full qualification record
- `CTRL-GDC-003-004`: PR-only controls and feature-branch examples do not establish the complete short-lived-branch obligation
- `CTRL-GDC-003-010`: automatic source-branch deletion remains unevidenced and was previously observed disabled; squash-method evidence does not close the cleanup requirement
- `CTRL-GDC-003-011`: strict-check configuration does not substitute for observed rejection of a behind-main PR

The evidence reconciliation 002 (`governance/github/evidence/registry-reconciliation-002.json`) pins the twelve owner ARB records and the Authority ARB gate at Authority revision `42c3ed6eaf5d32be941e6157a7630bab0774da9c` and examines them as review evidence (NIST SP 800-53A "examine"). It does not claim two-party review: every record has the author as approver, so SLSA Source Level 4 is not claimed and the residual risk belongs in the release notes (REC-13-003). The changes, each stated per control in the evidence file and the registry:

- seven root-of-trust controls become `verified` by examining the owner records: `CTRL-GDC-000-030`, `CTRL-GDC-000-032`, `CTRL-GDC-002-004`, `CTRL-GDC-003-001`, `CTRL-GDC-003-008`, `CTRL-GDC-003-018` and `CTRL-GDC-005-001`; `CTRL-GDC-003-001` and `CTRL-GDC-003-008` move from `repository-control` to `process-control`, because the Authority ARB gate, not a provider ruleset, enforces them
- four root-of-trust controls become `automated` / `verified` from executable rules and tests: `CTRL-GDC-000-010` (commit-bound GDC corpus qualification), `CTRL-GDC-001-006` (validator bindings), `CTRL-GDC-001-007` (a new test that domain validators override only `validate_type_specific`) and `CTRL-GDC-005-011` (`make verify-generated`)
- three GDC-000 maxims (`CTRL-GDC-000-006`, `-009`, `-017`) move from root-of-trust to `governance-content`: they state philosophy, not a mechanism that protects the authority chain (REC-13-001); with the ten pending governance-content controls they become `verified` as approved policy (the NIST SP 800-53 "-1" policy pattern), not as consumer conformance
- `CTRL-GDC-000-022` and `CTRL-GDC-003-002` move from root-of-trust to `consumer-artifact`: they can be exercised only on admitted architecture, and GDC changes are already protected by verified controls
- pending controls no longer target the closed Slices 13.3 and 13.5: five consumer-artifact controls move to Phase 14 and nine root-of-trust controls to this slice

Registry counts became 106 verified / 60 pending; 67 controls were root-of-trust, 14 governance-content and 85 consumer-artifact. Thirteen root-of-trust controls remained pending, all owned by this slice and closed by the reconciliations 003 and 004 below: `CTRL-GDC-000-026`, `CTRL-GDC-001-013`, `-014`, `-015`, `CTRL-GDC-002-003`, `CTRL-GDC-003-004`, `-005`, `-006`, `-010`, `-011`, `CTRL-GDC-005-010`, `-012` and `-013`. They needed a fresh Authority provider observation with negative tests, an owner review record, or an owner decision on the pre-root qualification record.

Codex PR #61 merged the reconciliation 002 at `af5255f9c6c91c2dd2b6f983513c0853744118e5` after exact-head Authority check `131221594671` on `380928d2c9bedaf0c240f2231a12a927d02194cb`; Authority #179, #180 and #181 attested, activated and disarmed the publication.

The evidence reconciliation 003 (`governance/github/evidence/registry-reconciliation-003.json`) pins Authority provider-negative-001 and -002 at revision `6c73661681d21d8e2715af16f10f776e563de507` (Authority #182). Three new disposable fixtures, each archived, isolate the remaining GitHub mechanics with single-variable controls: a pull request green on its exact head but behind `main` is refused and the same merge succeeds when only strict checks are relaxed; a same-named user commit status cannot satisfy an App-bound required check; merged head branches are deleted automatically. The fixtures also showed that production `Governance Qualification` had no source binding, so any writer could satisfy it with a commit status; the owner bound it to the GitHub Actions App in ruleset `23193929` on 2026-12-03, and a read-only observation confirms that exactly that field changed. The SCM policy now requires the binding (`qualification.candidate.source_bound`), the projection audit and live observer detect its removal, and the policy change is recorded as a reassessment of the Phase 10 accepted blob. The changes:

- six repository-control roots become `verified` by test: `CTRL-GDC-002-003`, `CTRL-GDC-003-004`, `-005`, `-006`, `-010` and `-011`
- `CTRL-GDC-000-026` becomes `verified` by examine as a compensating control: no pre-root qualification record exists and none is claimed (SLSA continuity); 54 of 56 first-parent `main` commits carry a successful Actions qualification, and the two exceptions (the Genesis root and an accidental direct push reverted 14 seconds later to the exact prior tree) predate the ruleset; the residual risk is accepted by the owner and belongs in the Governance 1.0 release notes

Registry counts became 113 verified / 53 pending. Six root-of-trust controls remained pending, all owned by this slice and closed by the reconciliation 004 below: `CTRL-GDC-001-013`, `-014`, `-015`, `CTRL-GDC-005-010`, `-012` and `-013`.

Codex PR #62 merged the reconciliation 003 at `85554fa90bc75349a640305ad3468fcd08246d9d` after exact-head Authority check `148900488818` on `27ea9c743ee0882ec0dc5d7174b26a10cce74f13`; Authority #183, #184 and #185 attested, activated and disarmed the publication.

The evidence reconciliation 004 (`governance/github/evidence/registry-reconciliation-004.json`) closes the last six roots with repository gates instead of a one-off review:

- GDC-001 2.10 dead code: every function, method and class under `engine/control` must be named by non-test code or bound by the framework contract, and ruff `ERA001` fails commented-out code on every linted path. The audit found nine definitions that only tests called; seven were removed and two (`extract_normative_statements`, `coverage_drift`) now run in the registry integrity audit at every CLI start, so a GDC normative statement without a registry record fails the engine, not only a test
- GDC-001 2.10 coverage: a test proves coverage measures all of `engine` with no omit, exclusion or pragma; the evidence records the per-file floor, the lowest file and the share of failure paths (`raise` statements) the regression executes, and lists the rest
- GDC-005 section 3 rule reconciliation: the committed mutation audit (`make mutation-ci-check`, run by Governance Qualification on every pull request) refuses a per-artifact rule change (schema or domain validator) unless the guideline's Semantic Definitions change or the commits declare `Rule-Semantics: unchanged`, and refuses a rule change that updates only one of the quality rubric and the review score sheet. A Semantic Definitions change is a GDC change, so it also needs a version bump and the owner review record (REC-13-003)

`CTRL-GDC-001-013`, `-014`, `CTRL-GDC-005-010`, `-012` and `-013` become `verified` by test and `CTRL-GDC-001-015` by examine, with the owner accepting the failure-path record on merge. Branch reachability, mutation testing, a production rule change and two-party review are not claimed. Registry counts became 119 verified / 47 pending; no root-of-trust control remained pending, and every pending control targeted Phase 14.

Codex PR #63 merged the reconciliation 004 at `f54367bcc80ae630176be1002a027d0b8d1ff2d7` after exact-head Authority check `149156411382` on `bbb8c69340e02ff95bb3aa3418a7d9187ec86ae3`; Authority #186, #187 and #188 attested, activated and disarmed the publication. Slice 13.2 is DONE.

The desired-only Authority binding remains explicitly justified in `governance/github/README.md`: evaluator, promoted runtime package and publisher identities are separate; historical system acceptance does not activate publication or change component proof flags.

- each of the 37 retired-phase controls becomes `verified` with implementation and test or Authority evidence references, or is re-targeted to a current Phase 13 or Phase 14 slice with the reason recorded
- `Phase 10 Governance 1.0 Review` targets are renamed to the current Phase 13 slice that owns them
- `target_phase` values are validated against the governed phase/slice vocabulary
- `source_file` records the real GDC file name
- `governance/github/authority-binding.yaml` is reconciled with Authority promotion evidence, or its desired-state-only `planned` value is explicitly justified; effective enforcement remains an observed-evidence claim only

### Slice 13.3 — Runtime Authority Closure

Invariant: canonical qualification validates the governed corpus through the executable framework path that Phase 11 declared authoritative.

Status: DONE; Codex PR #45 merged at `db18d03440afa2097f926314df53749a5d2bd7aa` after Authority check `111729656469` succeeded on exact head `8e2b8c088e484c0acc75255e2ebf95011b0fded4`. Authority PR #110 disarmed publication. The merged path qualifies the GDC corpus from a clean commit-bound checkout, threads the executable framework through assembly, validation and DAG promotion, retires public raw-artifact graph compilers, and runs repository lint in CI. The declarative layout owns the TDD root. Local qualification passed 1168 tests with 98.54% aggregate coverage and the per-file floor intact.

- governance qualification builds a `ValidatedRepositorySnapshot` of the current GDC corpus and fails closed on any rejected candidate
- framework-injected validation no longer falls back to module-level validator, lifecycle or relationship state
- the `TDD == designs` Python rule moves into the declarative layout or lifecycle contract
- raw-artifact graph compilation is either removed from the public surface or restricted to snapshot input
- the canonical CI path runs the repository lint/audit entrypoint, or its retirement is recorded with the replacing gate

### Slice 13.4 — Release Metadata Binding

Invariant: a Governance release is identified by one deterministic, verifiable manifest.

Status: DONE; Codex PR #47 merged at `0582d15b4c77dbc3c7eab8314a22c4db6a1c6c49` after dedicated App check `121288035795` succeeded on exact head `f8a145d00a885d8c4d606550d4efa05b19c10846`. The squash tree equals the published candidate tree. Authority PR #118 retained the actual publication outcome and restored disabled state with null activation. Local clean-checkout qualification passed 1266 tests with 98.59% aggregate coverage and the per-file floor intact; all four candidate CI checks passed, including Linux qualification. The implemented manifest/verifier and explicit release-candidate workflow bind exact Git source and independent publication evidence, reject pending roots and unapproved or unstable GDCs, and create no approval, tag or admission. That slice declared no actual Governance 1.0 manifest or tag; the 29 roots then pending and the individual owner ARB approvals were separate obligations, closed by Slices 13.2 and 13.5.

- implement the release manifest selected by REC-13-002
- a release verifier recomputes every bound identity from the exact source commit and fails closed on drift
- CI verifies the manifest whenever a release candidate is declared

### Slice 13.5 — Stable GDC Baseline

Invariant: every GDC in `required_baseline_ids` is `approved` at `>=1.0.0` through the review evidence selected by REC-13-003.

Status: DONE; this slice brought all twelve required GDCs to `approved` / `1.0.0`. The versions below are the versions this slice approved; Phase 14 has since re-versioned eight of them (section 7). GDC-000 is `approved` / `1.0.0`. Codex PR #48 merged at `a8ea1e313000883a5186db8d7e0675c6e2ce00f5` after dedicated App check `124511720935` succeeded on exact head `f01908ef03e361b60b5b298c75378d5ee60c53b3`. Authority PR #119 attested the head, #122 activated publication and #123 retained the outcome and restored disabled state with null activation. An earlier activation, #120, was merged with the previous candidate's values unchanged; it was expired and unusable, received no preview or publication, and #121 disarmed it.

Process deviation: the owner's REC-13-003 ARB approval record for that exact head (GDC-002 score 10/10, review date 2026-10-29, review bootstrap exception active, author and approver the same person) was created after the merge, in Authority PR #124, instead of before publication. A revert was not possible because governed versions cannot regress below `1.0.0`. The record states the deviation. To prevent recurrence, Authority PR #126 makes permit issuance fail closed for any candidate that promotes or re-versions an approved GDC without a valid exact-head record in `governance/arb-approvals/`.

GDC-001 is `approved` / `1.0.0`. Codex PR #50 merged at `785977e8afc4e2596a2d82c9e0aaf2bdb18e1be1` after dedicated App check `124666189317` succeeded on exact head `de7defe07c6aa0c7648e00c2fdcb129d4ecc5d5a`. The order required by REC-13-003 was kept: Authority PR #133 merged the owner's exact-head ARB approval record (GDC-002 score 10/10, review date 2026-10-31, review bootstrap exception active, author and approver the same person) before #134 attested the head, #135 activated publication and #136 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-001 to the implemented engine; eleven GDC-001 controls kept their ids, mappings, classes and evidence states with rebound statements or clauses and fingerprints.

GDC-002 is `approved` / `1.0.0`. Codex PR #51 merged at `7ead894fc19fdf72c0160e0cc2bf87420d63966e` after dedicated App check `125863102419` succeeded on exact head `19988ad917a07f19aba9d19c41ee0ec5d64e4c63`. The REC-13-003 order held: Authority PR #139 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-03, review bootstrap exception active, author and approver the same person) before #140 attested the head, #141 activated publication and #142 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-002 cross-references; all four GDC-002 control fingerprints were unchanged.

GDC-003 is `approved` / `1.0.0`. Codex PR #52 merged at `6e016957eb4ce5d883940d787952a234ff2189cc` after dedicated App check `126605602188` succeeded on exact head `0c992ccdd9a961082d0ff87e4b5635a1a45ce7a0`. The REC-13-003 order held: Authority PR #143 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-04, review bootstrap exception active, author and approver the same person) before #144 attested the head, #145 activated publication and #146 retained the outcome and restored disabled state with null activation. The candidate aligned GDC-003 with the other GDCs and the implemented controls; all 19 GDC-003 control fingerprints were unchanged.

GDC-004 is `approved` / `1.0.0`. Codex PR #53 merged at `7ab674aff330eefb3f74e835f966440f8da1153a` after dedicated App check `129695436778` succeeded on exact head `3e10ea381becb55b7d581a8da14872a98ec94fb0`. The REC-13-003 order held: Authority PR #147 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-04, review bootstrap exception active, author and approver the same person) before #148 attested the head, #149 activated publication and #150 retained the outcome and restored disabled state with null activation. The candidate aligned GDC-004 with the implemented engine; all 10 GDC-004 control fingerprints were unchanged. The missing `sunset_date` grace check is a documented gap, listed in the Phase 14 backlog.

GDC-005 is `approved` / `1.0.0`. Codex PR #54 merged at `fda84648ac11937f72487c8afbd6fcc7789b5b26` after dedicated App check `129759956098` succeeded on exact head `bf684b4783bf07c51bd1beacc589add94bc69883`. The REC-13-003 order held: Authority PR #151 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-10, review bootstrap exception active, author and approver the same person) before #152 attested the head, #153 activated publication and #154 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-005 to the repository and engine; `CTRL-GDC-005-004` and `CTRL-GDC-005-011` kept their ids, mappings, classes and evidence states with rebound statements and fingerprints.

GDC-006 is `approved` / `1.0.0`. Codex PR #55 merged at `6e8236b8e715dc3296f86831644c50932b33539d` after dedicated App check `130464125887` succeeded on exact head `9b5876dc90fe15173e63835b6e0a0ccfeb6b8b05`. The REC-13-003 order held: Authority PR #155 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-10, review bootstrap exception active, author and approver the same person) before #156 attested the head, #157 activated publication and #158 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-006 to GDC-000, the EAD schema and the EAD validator; `CTRL-GDC-006-003` kept its id, mapping, class and evidence state with a rebound statement and fingerprint.

GDC-007 is `approved` / `1.0.0`. Codex PR #56 merged at `9c5f45dc218cf8ab8b96db95d42ba62eb688858a` after dedicated App check `130486999326` succeeded on exact head `ab724e243dbc2c4e91729a15384c985a269f07e7`. The REC-13-003 order held: Authority PR #159 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-11, review bootstrap exception active, author and approver the same person) before #160 attested the head, #161 activated publication and #162 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-007 to the STD schema, the STD validator and the relationship and lifecycle contracts; `CTRL-GDC-007-010` kept its id, mapping, class and evidence state with a rebound statement and fingerprint.

GDC-008 is `approved` / `1.0.0`. Codex PR #57 merged at `879dffb7f64c4e088c06a9da0043562105d23692` after dedicated App check `130581070166` succeeded on exact head `2d3b1a5f8cc2db9012db3b9be938cd543898a73b`. The REC-13-003 order held: Authority PR #163 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-11, review bootstrap exception active, author and approver the same person) before #164 attested the head, #165 activated publication and #166 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-008 to GDC-000, the PAD schema, the PAD validator and the relationship and lifecycle contracts; `CTRL-GDC-008-001` and `CTRL-GDC-008-004` kept their ids, mappings, classes and evidence states with rebound statements and fingerprints.

GDC-009 is `approved` / `1.0.0`. Codex PR #58 merged at `75da9af4415ef9b4f930995e1047a241d32fc952` after dedicated App check `131046587442` succeeded on exact head `229289b07077dfa4a60049e17e4da3fc2d4253e2`. The REC-13-003 order held: Authority PR #167 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-12, review bootstrap exception active, author and approver the same person) before #168 attested the head, #169 activated publication and #170 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-009 to the SAD schema, the SAD validator, the technology radar rule and the relationship and lifecycle contracts, and resolved its duplicate `2.3` heading; `CTRL-GDC-009-003`, `-004`, `-005`, `-006` and `-014` kept their ids, mappings, classes and evidence states with rebound clauses or statements and fingerprints.

GDC-010 is `approved` / `1.0.0`. Codex PR #59 merged at `d5e197a5adff35672bea351a6a3b1a15e15f1154` after dedicated App check `131105917904` succeeded on exact head `e11aadd8b1d13d7b40cf0585c316224d56b77b96`. The REC-13-003 order held: Authority PR #171 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-12, review bootstrap exception active, author and approver the same person) before #172 attested the head, #173 activated publication and #174 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-010 to the ADR schema, the ADR validator, the waiver audit and the relationship and lifecycle contracts; `CTRL-GDC-010-003`, `-004` and `-011` kept their ids, mappings, classes and evidence states with rebound statements and fingerprints. Slice 14.1 (#65) fixed the waiver date-type runtime defect it disclosed.

GDC-011 is `approved` / `1.0.0`. Codex PR #60 merged at `2e84573acd574ab7dfc076bc200a30938ab8b9e5` after dedicated App check `131133297867` succeeded on exact head `06f4ec41e6f533234931882382982f082f2278ac`. The REC-13-003 order held: Authority PR #175 merged the owner's exact-head ARB approval record (GDC-002 score 9/10, review date 2026-11-12, review bootstrap exception active, author and approver the same person) before #176 attested the head, #177 activated publication and #178 retained the outcome and restored disabled state with null activation. The candidate corrected GDC-011 to the TDD schema, the TDD validator, the placement and Tech Radar rules and the relationship and lifecycle contracts; `CTRL-GDC-011-004` kept its id, mapping, class and evidence state with a rebound statement and fingerprint.

All twelve GDCs in `required_baseline_ids` reached `approved` / `1.0.0`, each with an owner exact-head ARB record in Authority (#124, #133, #139, #143, #147, #151, #155, #159, #163, #167, #171, #175). Slice 13.5 is DONE. Approval of the baseline does not declare Governance 1.0 and does not open architecture admission.

- GDC-000 is promoted first, because every other GDC is `governed_by` GDC-000
- each candidate carries a GDC-002 quality rubric score sheet with at least 9 passes and its normative-control delta
- approval and the `1.0.0` version change happen in the same governed change, per GDC-000 §2.6 item 6
- the ARB approval is an owner act; preparation of a candidate does not approve it
- the owner's exact-head ARB record is merged in Authority before the candidate's permit, publication and merge; a new candidate head needs a new record

### Slice 13.6 — Governance 1.0 Release

Invariant: Governance 1.0 is declared only from observed evidence.

Status: DONE. Governance 1.0.0 is released. The annotated tag `governance-v1.0.0` points at source commit `bbb8c69340e02ff95bb3aa3418a7d9187ec86ae3`, the exact head of Codex PR #63 that received Authority check `149156411382`; #63 squash merged at `f54367bcc80ae630176be1002a027d0b8d1ff2d7` with the same tree `0f49c4c64103b0475c1dc315ee0172635ac6a943`. Authority PR #188 retained the publication outcome (revision `c20cfe27387068d3a2170919fd6775b9be1d2bf2`), and Authority PR #189 retains the canonical manifest `governance/releases/governance-1.0.0.json` (SHA-256 `455df6ebf3fee967b097f027cf041c5b85fdc5310997885cb91da7c6ce983c70`) and the release notes at revision `07442d234173efc7abdb64a459bd66e4683847d4`. The owner declared the release candidate on 2026-12-10 by dispatching Governance Release Candidate run `48552468726`: it recomputed the manifest, verified the provider readback and passed canonical qualification on the source (1298 tests, 98.67% coverage, per-file floor intact, root-of-trust release criterion satisfied). `scripts/governance_release.py verify --tag governance-v1.0.0` then reported `tag_verified: true`. The GitHub release is <https://github.com/scnehaux/codex/releases/tag/governance-v1.0.0>.

The release notes state the accepted residual risks: one person is author and approver under the review bootstrap exception (REC-13-003), no pre-root qualification record exists (`CTRL-GDC-000-026`), the manifest is unsigned (SLSA Build L1, REC-13-002), effective enforcement is not proven, and the reconciliation 004 evidence limits apply. The owner also created tag ruleset `29195837` (`governance-release-tags`), which refuses deletion, update and force-push of `refs/tags/governance-v*` with no bypass actor; it is an owner-administered provider setting, and Slice 14.3 (#67) later added its SCM policy, projection and live observation. Architecture admission remains closed; Slice 14.1 (#65) fixed the waiver date-type runtime defect that had to precede it.

A test fixture in the release source cloned the repository with its tags and then created `governance-v1.0.0` itself, so qualification of `bbb8c69` fails in any checkout that already holds the real tag. Run `48552468726` qualified the source before the tag existed. The pull request that records this release makes the fixture clone without tags; re-qualifying 1.0.0 itself needs a checkout without the tag.

- every root-of-trust control is `verified`
- canonical qualification and the release verifier pass on the exact release commit
- the release manifest, Authority publication evidence and release tag bind the same commit
- PLAN and ROADMAP record the release; opening architecture admission belongs to Phase 14, not to this slice

## 6.3 Phase 13 Recommendations

Owner decision recorded on 2026-10-05 (Asia/Jakarta): the owner replied "oke gas" to the explicit selection of REC-13-001, REC-13-002 and REC-13-003. All three recommendations are accepted. This decision authorizes their implementation; it does not constitute an ARB approval of an individual GDC candidate.

### REC-13-001 — Define root-of-trust by integrity of the authority chain

**Status: accepted by owner on 2026-10-05.**

Recommendation: a control is root-of-trust when its failure would let an unauthorized, unverified or unreproducible change become canonical governance authority. In practice this covers controls that protect:

1. who may change the governed source and how (change restriction, PR-only path, no history rewrite)
2. separation between the candidate change and the authority that approves it
3. integrity verification of governed source, runtime and toolchain
4. provenance and archival of each governance release

Content-quality, authoring-style and consumer-artifact rules remain release obligations of their own phase, but they are not root-of-trust. Every control records exactly one class; root-of-trust controls must be `verified` before Governance 1.0, while other pending controls must name their owning later slice.

Alternatives considered:

- treat every `CRITICAL` control as P0: rejected, because severity measures lint blocking strength, not trust impact; for example the PAD and SAD cohesion rules are `CRITICAL` content rules with no artifacts to evaluate while admission is closed
- require all 166 controls verified: rejected, because the registry also holds consumer-artifact rules, for example EAD flatness (`CTRL-GDC-006-005`) and PAD/SAD asset containers (`CTRL-GDC-008-006`, `CTRL-GDC-009-009`), that cannot be exercised before Phase 14 admits artifacts

Trade-off and residual risk: classification is itself a judgment applied per control; Slice 13.1 must show the per-control class in its diff so the classification is reviewable, and changing a control's class later is a governed mutation.

References:

1. NIST SP 800-218, SSDF v1.1, PS.1: "Help prevent unauthorized changes to code, both inadvertent and intentional, which could circumvent or negate the intended security characteristics of the software." <https://doi.org/10.6028/NIST.SP.800-218>
2. NIST SP 800-218, PS.2: "Help software acquirers ensure that the software they acquire is legitimate and has not been tampered with."
3. NIST SP 800-218, PS.3.1: "Securely archive the necessary files and supporting data (e.g., integrity verification information, provenance data) to be retained for each software release."
4. NIST SP 800-53 Rev. 5, CM-5: "Define, document, approve, and enforce physical and logical access restrictions associated with changes to the system."
5. NIST SP 800-53 Rev. 5, SI-7: "Employ integrity verification tools to detect unauthorized changes to the following software, firmware, and information: [Assignment: organization-defined software, firmware, and information] ..."
6. NIST SP 800-53 Rev. 5, AC-5 discussion: "Separation of duties addresses the potential for abuse of authorized privileges and helps to reduce the risk of malevolent activity without collusion."

### REC-13-002 — Bind each release with a deterministic release manifest

**Status: accepted by owner on 2026-10-05.**

Recommendation: a committed, canonical JSON release manifest per Governance release binds:

- release version `MAJOR.MINOR.PATCH` (Semantic Versioning 2.0.0)
- exact source commit SHA
- every required baseline GDC id, version and Git blob SHA
- engine package version from `pyproject.toml`
- framework semantic version, ontology version, `semantic_sha256` and `authority_sha256` from `ExecutableFramework`
- schema file Git blob SHAs
- reproducibility policy digest and qualification toolchain pins
- the Authority publication evidence for the release commit

A verifier recomputes every field from the exact commit; the release tag points at that commit, and the manifest SHA-256 is published with the release.

Alternatives considered:

- Git tag only: rejected, because a tag identifies a commit but does not state which governance, framework and schema identities a consumer should verify
- signed SLSA provenance now: deferred, because Build L2 requires a hosted build platform with signed provenance, which Codex does not yet operate; the manifest fields are chosen to map onto SLSA `buildDefinition`/`resolvedDependencies` later

Trade-off and residual risk: the manifest is unsigned, so its integrity rests on the protected `main` ruleset and the Authority check; this corresponds to SLSA Build L1 ("can be used to prevent mistakes but is trivial to bypass or forge") and must be stated in the release notes.

References:

1. Semantic Versioning 2.0.0, item 5: "Version 1.0.0 defines the public API. The way in which the version number is incremented after this release is dependent on this public API and how it changes." <https://semver.org/spec/v2.0.0.html>
2. Semantic Versioning 2.0.0, item 4: "Major version zero (0.y.z) is for initial development. Anything MAY change at any time. The public API SHOULD NOT be considered stable."
3. SLSA v1.0 Provenance: provenance exists to "Describe how an artifact or set of artifacts was produced so that: Consumers of the provenance can verify that the artifact was built according to expectations." <https://slsa.dev/spec/v1.0/provenance>
4. SLSA v1.0 Levels, Build L1: "Package has provenance showing how it was built. Can be used to prevent mistakes but is trivial to bypass or forge."; Build L2: "Forging the provenance or evading verification requires an explicit 'attack', though this may be easy to perform." <https://slsa.dev/spec/v1.0/levels>
5. NIST SP 800-218, PS.2.1: "Make software integrity verification information available to software acquirers."; PS.3.2: "Collect, safeguard, maintain, and share provenance data for all components of each software release (e.g., in a software bill of materials [SBOM])."

### REC-13-003 — Record GDC approval explicitly while the review bootstrap exception is active

**Status: accepted by owner on 2026-10-05.**

Context: GDC-003 §3.2 names the ARB as the required approver for GDCs, and its bootstrap exception allows the SCM projection of 0 mandatory approvals while fewer than 2 independent qualified reviewers exist. A merge therefore does not by itself prove an ARB approval.

Recommendation: each Slice 13.5 GDC promotion carries an explicit, PR-bound approval record that names the approver acting as ARB, the exact candidate head, the GDC-002 score sheet result and the review-exception status. The record is created by the approver, never by the change author or an automated agent, and it lives on the PR as a provider review or in the independently administered Authority repository.

Alternatives considered:

- wait for 2 independent qualified reviewers before Governance 1.0: strongest separation, but it blocks the release on staffing rather than on evidence; acceptable if the owner prefers it
- treat merge as approval: rejected, because under the bootstrap exception it cannot distinguish approval from authorship

Trade-off and residual risk: with one administrator, author and approver may be the same person; the record makes this visible instead of preventing it. The bootstrap exception and this residual risk must be stated in the Governance 1.0 release notes and reassessed when the reviewer count reaches 2.

References:

1. NIST SP 800-53 Rev. 5, AC-5: "Identify and document [Assignment: organization-defined duties of individuals]; and Define system access authorizations to support separation of duties."
2. NIST SP 800-53 Rev. 5, CM-5 discussion: "Therefore, organizations permit only qualified and authorized individuals to access systems for purposes of initiating changes."
3. GDC-003 §3.2, bootstrap exception: "The exception MUST be explicit, retain the Pull Request path and all machine gates, and expire when the independent qualified reviewer count reaches 2."

---

# 7. PHASE 14 — ARCHITECTURE RE-ADMISSION

Admitted architecture instances live in the consumer repository `scnehaux/codex-architecture`; Codex framework roots never receive them.

No legacy bulk migration

Every legacy artifact is re-admitted as a new governed decision under current Codex semantics

For each artifact:

1. preserve legacy source as provenance
2. inspect current semantic correctness
3. normalize to current artifact model
4. validate abstraction boundary
5. validate lifecycle and classification
6. validate ontology relationships
7. validate technology policy
8. review architecture quality
9. admit through effective governed PR path

Admission order:

```text
EAD
→ STD
→ PAD
→ SAD
→ ADR / TDD
```

### Slice 14.1 — Waiver Date Integrity

Invariant: an accepted Exception ADR's `expiry_date` is one value whether YAML reads it as text or as a date, and every waiver rule evaluates it against the same governance evaluation date.

Status: DONE (Codex #65, merged at `321762d`; owner ARB record Authority #193, attestation #194, activation #195, disarm #196). GDC-010 disclosed the defect when it was approved (Codex PR #59): the waiver audit called `datetime.strptime` on `expiry_date`, so an unquoted `expiry_date: 2027-06-30`, which `yaml.safe_load` reads as a `datetime.date`, raised `TypeError` and stopped the audit, while `adr_validator.py` checked expiry only for that date form and silently skipped the quoted string that GDC-010 told authors to write. The candidate:

- reads `expiry_date` in the waiver audit and the ADR validator with the canonical governance date parser (`parse_canonical_date`), so both forms are the same value and a malformed or non-text value is a reported ERROR, not a crash
- evaluates expiry against `evaluation_date()` in the audit, the validator and `scripts/waiver-expiry-check.py`, the same deterministic date the metadata age rules use
- updates GDC-010 §2.2 and §2.3.4 to state that both forms are accepted, as `1.0.1`; this is a GDC change, so the owner's exact-head ARB record (REC-13-003) must be merged in Authority before its permit

No Exception ADR exists yet, because architecture admission is closed; the fix lands before the first admission act.

Disclosure: `1.0.1` was proposed as a patch without checking the GDC-005 classification table. The change alters how §2.3.4 is read (an unquoted date becomes valid and expiry is measured against the evaluation date), which the GDC-005 table classes above Patch; under the Slice 14.2 table it is Minor. GDC-010 keeps `1.0.1`, because the owner's ARB record is bound to that version and head; Slice 14.4 later moved it to `2.0.0`.

### Slice 14.2 — GDC Version Classification

Invariant: every GDC version bump has one class, decided by whether anything that conformed before the change can fail to conform after it.

Status: DONE (Codex #66, merged at `944dd6c`; owner ARB record Authority #197, attestation #198, activation #199, disarm #200). The GDC-005 `1.0.0` table classed "introducing new strict policies" as Major and "non-breaking constraints" as Minor, so one change could fit both; it named no reference for "breaking", gave no class to a change that reinterprets a rule, and gave none to removing or lowering an obligation. The Slice 14.1 patch classification exposed the gap. The candidate:

- replaces the GDC-005 §2.3.4 Semantic Versioning Classification table with conformance-based classes, aligned with Semantic Versioning 2.0.0: Major when something that conformed can fail or an obligation is removed or lowered, Minor when new or reinterpreted content is met by everything that conformed, Patch when meaning is unchanged; the higher class applies when two seem to apply
- classes its own change as Minor (`1.1.0`): it removes no obligation and invalidates no existing GDC version; this is a GDC change, so the owner's exact-head ARB record (REC-13-003) must be merged in Authority before its permit
- leaves the artifact classification tables of GDC-006 to GDC-011 unchanged: they version consumer artifacts, which stay out of scope until admission opens

The next GDC change, release-tag immutability in GDC-003, was classified under this table.

### Slice 14.3 — Release Tag Immutability and Registry Evidence Correction

Invariant: a governance release tag stays bound to its released commit, and no registry record claims more evidence than its rule provides.

Status: DONE (#67, merged at `202687b`; ARB record Authority #202, attestation #203, activation #204, disarm #205; Authority #201). Two Phase 14 backlog items closed in one pull request:

- **Release tags.** The owner created GitHub tag ruleset `29195837` for the Governance 1.0.0 release, but no normative clause, policy, projection or observer covered it, so removing or weakening it would go unnoticed. The candidate:
  - adds the GDC-003 §3.1 clause "Immutable Release Tags" (`MUST NOT` delete or move a `governance-vMAJOR.MINOR.PATCH` tag) as `1.1.0`; under the Slice 14.2 table this is Minor, because production already meets the new obligation; this is a GDC change, so the owner's exact-head ARB record (REC-13-003) must be merged in Authority before its permit
  - adds root-of-trust control `CTRL-GDC-003-020`
  - states the rule in the SCM policy as `release_tags` (contract version 3), projects it in `governance/github/release-tags-ruleset.json`, audits the projection and reports `release_tag_*` drift from the live observer when the production tag ruleset is missing, inactive or weakened
  - retains registry reconciliation 005: an owner-run refusal test (moving and deleting `governance-v1.0.0` through `git push` and the REST API is refused, while the same operations succeed on an uncovered control tag), a read-only production observation and the SCM policy reassessment; creating a new release tag is not restricted
- **Registry evidence.** The Slice 13.5 reviews (Codex #56 to #60) found eight consumer-artifact records marked `verified` with evidence that does not check their obligation. Reconciliation 005 returns them to `pending` with the honest mode: `CTRL-GDC-007-008` and `CTRL-GDC-011-001` stay automated and need a rule; `CTRL-GDC-008-002`, `CTRL-GDC-009-001`, `CTRL-GDC-009-006` and `CTRL-GDC-011-004` become ARB review items; `CTRL-GDC-010-012` becomes a process control; `CTRL-GDC-011-002` becomes the repository control it duplicates (`CTRL-GDC-001-017`). None is root-of-trust, so the release criterion is unaffected.

A separate Authority change makes the provider acceptance planner refuse a production snapshot whose `Governance Qualification` check has lost its GitHub Actions binding (Authority #201).

The setup-from-zero guide for both repositories, with the owner operation scripts versioned in Authority `ops/`, merged as Authority #206.

### Slice 14.4 — Slice 13.5 Review Design Decisions

Invariant: every rule a GDC states about a consumer artifact is the rule the engine runs, and every registry statement is the text its GDC renders.

Status: DONE (#68, merged at `5c0bdbaae25b69c271fb520043ada10c69daffdd` after exact-head Authority check `153253048998` on `1a9bd4297bd8cefd526880f99e30f2ebd51418a7`, with the same tree; owner ARB records Authority #207 and #208, attestation #214, activation #215, disarm #216). The eight remaining Slice 13.5 review items closed in one pull request. Seven GDCs change; each change can fail something that conformed or lowers an obligation, so each is Major (GDC-005 §2.3.4) and needed the owner's exact-head ARB record (REC-13-003) before its permit:

| GDC     | Version | Change                                                                                                                                                   |
| ------- | ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| GDC-000 | `2.0.0` | relationship table: an active TDD needs an approved parent SAD; a PAD lists at least one SAD                                                             |
| GDC-001 | `2.0.0` | §2.3.2 cites the exception ADR rule instead of `EAD-EXAMPLE-001`; ADRs are not versioned and their core sections are immutable once accepted or rejected |
| GDC-003 | `2.0.0` | STD has no `draft`; its four phases use full validation                                                                                                  |
| GDC-007 | `2.0.0` | an STD in `hold` is a WARNING (lowered from ERROR); the status enum is exactly `assessed`, `trial`, `adopted`, `hold`, with a lifecycle class each       |
| GDC-008 | `2.0.0` | PAD filenames are lowercase; an empty `fulfilled_by` is refused by the relationship contract (1..*), not by the PAD validator                            |
| GDC-010 | `2.0.0` | the immutability of accepted and rejected ADRs is enforced; a typo fix in a core section needs an `ADR-Editorial: <ADR id>` commit trailer               |
| GDC-011 | `2.0.0` | a `draft` or `approved` TDD needs every parent SAD `approved` (`structural_integrity_violation`, CRITICAL)                                               |

- **Ontology and framework.** Relationship ontology `2.0.0` (`tdd-parent-sad` gains the authority requirement, now named `approved-parent-for-active-source`; `pad-fulfilled-by` becomes `1..*`), so the framework moves to `0.3.0` with a `breaking` migration rule that requires an explicit transform. Company packs must declare ontology `2.0.0` or later.
- **ADR immutability.** `mutation.py` compares the Context, Decision Drivers, Decision and Consequences sections of an ADR whose baseline status is `accepted` or `rejected`, after whitespace normalisation; the status table and Compliance Impact stay editable. `committed_mutation.py` reads `ADR-Editorial` trailers from the candidate commits.
- **Statement extractor.** `_strip_inline_markdown` keeps inline-code content verbatim, so `CTRL-GDC-011-003` now stores `\d{3}[A-Z]*-` (#60). Twenty statements change their rendered text and are re-keyed with unchanged clauses; `CTRL-GDC-008-004` is re-keyed for the new lowercase filename rule.
- **Registry.** New control `CTRL-GDC-010-014` (the `ADR-Editorial` obligation). `CTRL-GDC-007-007`, `CTRL-GDC-007-008`, `CTRL-GDC-010-005`, `CTRL-GDC-010-008` and `CTRL-GDC-000-022` move to automated, verified evidence; `CTRL-GDC-007-008` closes the gap Reconciliation 005 recorded. `CTRL-GDC-010-010` (supersession by a new ADR) stays an ARB review item. All are consumer-artifact records, so the release criterion is unaffected.

Governance 2.0.0 is released. The annotated tag `governance-v2.0.0` points at source commit `1a9bd4297bd8cefd526880f99e30f2ebd51418a7`, the exact head of Codex PR #68 that received Authority check `153253048998`; #68 squash merged at `5c0bdbaae25b69c271fb520043ada10c69daffdd` with the same tree `401db126599dbebcf41c193c3bdae1067bfb7c50`. Authority PR #216 retained the publication outcome (revision `fa3e7c6f8f28e2b86b5e7e8d5f0a1010fa06b9f2`), and Authority PR #217 retains the canonical manifest `governance/releases/governance-2.0.0.json` (SHA-256 `1702cbef78494b2c86d62477c17db52137f7c4d92fef68845ffdcaf0ec4f4519`) and the release notes at revision `40eb2b7dcf8e5cd47a402745a6f145c54feda4b8`. The manifest binds the twelve required GDCs as `approved` (seven at `2.0.0`), engine `1.0.0`, framework `0.3.0` with ontology `2.0.0`, and no pending root-of-trust control. The owner declared the release candidate on 2026-12-16 by dispatching Governance Release Candidate run `49751183818`: it recomputed the manifest, verified the provider readback and passed canonical qualification on the source (1374 tests, 98.71% coverage, per-file floor intact, root-of-trust release criterion satisfied with 68 root-of-trust controls). A second dispatch with the same inputs (run `49806533995`) passed the same checks; the tag and release already existed, so creating them again was refused and nothing changed. `scripts/governance_release.py verify --tag governance-v2.0.0`, run from a clean checkout of the source commit, then reported `tag_verified: true`. The GitHub release is <https://github.com/scnehaux/codex/releases/tag/governance-v2.0.0>.

The 2.0.0 release notes keep the 1.0.0 residual risks unchanged: one person is author and approver under the review bootstrap exception (REC-13-003), no pre-root qualification record exists (`CTRL-GDC-000-026`), the manifest is unsigned (SLSA Build L1, REC-13-002), and effective enforcement is not proven. Registry counts at the release are 168 controls, 117 verified and 51 pending; every pending control is a consumer-artifact record that targets Phase 14.

### Slice 14.5 — Installable Package

Invariant: Codex runs in any repository from an installed package; `scnehaux/codex` holds the general package, and content of one organisation stays in that organisation's repositories.

Status: IN PROGRESS. The owner approved the direction on 2026-12-22: an open-source package (`scnehaux-codex`, command `scodex`), a basic tier first, and Scnehaux as an ordinary consumer in `scnehaux/codex-architecture`. Six steps:

1. **Package** (DONE, #72). An installed `scnehaux-linter` stopped with `framework-contract-file`, because the wheel held only Python code. This step:
   - copies the contracts, schemas, GDCs and registries into the wheel at build time (`setup.py`); the source files do not move
   - audits the rule files inside an installed package, and keeps the evidence audit, which needs this repository's tests and records, for a source checkout
   - resolves references to the GDCs in the package, so `governed_by: [GDC-006]` is valid in a repository without its own GDCs
   - adds the MIT `LICENSE` file that `pyproject.toml` already declared
   - counts a `pyproject.toml` change as a dependency update unless only named metadata keys, such as the package name, change
   - allows `setup.py` as the second permanent Python file at the repository root
   - tests the built package against an unrelated repository in the qualification suite
2. **Configuration.** One file per repository, `codex.yaml`, declares its GitHub name, visibility, owner, trusted accounts and company packs. This step:
   - reads the visibility of the repository under review, so a private consumer can hold an `internal` document; a repository without `codex.yaml` counts as public
   - composes company packs from the consumer repository, with schemas in that repository and without Python code from it
   - identifies a trusted account by GitHub login and numeric ID, never by email
   - refuses `codex.yaml` next to `governance/bootstrap-manifest.yaml`, so it cannot weaken the declaration of `scnehaux/codex`
3. **`scodex init`** creates the configuration, CI, CODEOWNERS and ruleset without overwriting existing files.
4. **`scodex doctor`** and `scodex operator`. A repository with no documents passes today with 0 files checked; `doctor` reports it.
5. **Trial** from zero in an empty GitHub organisation.
6. **Release** on PyPI as `0.x`; `1.0` follows the trial and the first use in `codex-architecture`.

The Authority publication cycle stays as it is for this repository. Offering it to consumers is a later tier.

Phase 14 backlog:

- a rebuild drill of the setup guide in a sandbox repository from a second workstation (deferred by the owner: no second device)
- `codex.yaml` can declare `private` in a repository that is public, because the linter compares the two only when CI sets `SCNEHAUX_REPOSITORY_VISIBILITY`; Slice 14.5 step 3 sets it in the generated CI
- one identity configuration file per repository: Slice 14.5 step 2 covers the package; the Authority identities still wait for the next re-genesis (deferred by the owner)
- the `sunset_date` grace check: the linter does not read the field yet, so a technology in the `hold` ring is blocked from its first day (GDC-004 §2.2 discloses this)
- the pinned evaluator runtime does not list `setup.py` among its critical paths, so a pull request that changes only that file is not marked critical; add it at the next runtime promotion
- linter delivery for consumer repositories: Slice 14.5 prepares a PyPI package; neither the reusable workflow nor the container image is published yet (GDC-001 discloses this)

---

# 8. Current Next Action

The current next action is:

```text
Phase 12 Reproducibility and Supply-Chain Closure: DONE
-> Phase 13 Governance 1.0: DONE
-> REC-13-001 through REC-13-003: ACCEPTED by owner (2026-10-05)
-> Slice 13.1 Root-of-Trust Release Classification: DONE (#46)
-> Slice 13.4 Release Metadata Binding: DONE (#47)
-> Slice 13.5 Stable GDC Baseline: GDC-000 approved 1.0.0 (#48; ARB record Authority #124)
-> Slice 13.5 Stable GDC Baseline: GDC-001 approved 1.0.0 (#50; ARB record Authority #133)
-> Slice 13.5 Stable GDC Baseline: GDC-002 approved 1.0.0 (#51; ARB record Authority #139)
-> Slice 13.5 Stable GDC Baseline: GDC-003 approved 1.0.0 (#52; ARB record Authority #143)
-> Slice 13.5 Stable GDC Baseline: GDC-004 approved 1.0.0 (#53; ARB record Authority #147)
-> Slice 13.5 Stable GDC Baseline: GDC-005 approved 1.0.0 (#54; ARB record Authority #151)
-> Slice 13.5 Stable GDC Baseline: GDC-006 approved 1.0.0 (#55; ARB record Authority #155)
-> Slice 13.5 Stable GDC Baseline: GDC-007 approved 1.0.0 (#56; ARB record Authority #159)
-> Slice 13.5 Stable GDC Baseline: GDC-008 approved 1.0.0 (#57; ARB record Authority #163)
-> Slice 13.5 Stable GDC Baseline: GDC-009 approved 1.0.0 (#58; ARB record Authority #167)
-> Slice 13.5 Stable GDC Baseline: GDC-010 approved 1.0.0 (#59; ARB record Authority #171)
-> Slice 13.5 Stable GDC Baseline: GDC-011 approved 1.0.0 (#60; ARB record Authority #175)
-> Slice 13.5 Stable GDC Baseline: DONE (12 of 12 required GDCs approved 1.0.0)
-> Slice 13.2 Registry Evidence Reconciliation: reconciliation 002 merged (#61); 13 pending roots
-> Slice 13.2 Registry Evidence Reconciliation: reconciliation 003 merged (#62); 6 pending roots
-> Slice 13.2 Registry Evidence Reconciliation: reconciliation 004 merged (#63); 0 pending roots; DONE
-> Slice 13.6 Governance 1.0 Release: governance-v1.0.0 released (manifest Authority #189)
-> Phase 14 Architecture Re-Admission: ACTIVE; admission closed; the first admission act (EAD) is next, when the owner decides
-> Slice 14.1 Waiver Date Integrity: DONE (#65; GDC-010 1.0.1; ARB record Authority #193)
-> Slice 14.2 GDC Version Classification: DONE (#66; GDC-005 1.1.0; ARB record Authority #197)
-> Slice 14.3 Release Tag Immutability and Registry Evidence Correction: DONE (#67; GDC-003 1.1.0; ARB record Authority #202)
-> Slice 14.4 Slice 13.5 Review Design Decisions: DONE (#68; GDC-000, 001, 003, 007, 008, 010, 011 at 2.0.0; ARB records Authority #207, #208)
-> Governance 2.0.0 release: governance-v2.0.0 released (manifest Authority #217; release-candidate run 49751183818)
-> Slice 14.5 Installable Package: IN PROGRESS; step 1 DONE (#72); step 2 of 6
```

Phase 10 reference-provider acceptance, Phase 11 executable-framework closure, and Phase 12 reproducibility closure are complete. Phase 13 is complete; Governance 1.0.0 and 2.0.0 are released. Architecture admission remains closed until its first Phase 14 act.

<!-- PHASE-STATUS:START -->

## Execution Status

- Genesis Integrity — DONE/CLOSED
- Version and Mutation Authority — IMPLEMENTED; candidate delta qualification required per slice
- Phase 10 SCM Enforcement and Stabilization — DONE, scoped reference-provider acceptance
- Phase 11 Executable Framework & Declarative Semantic Authority — DONE, Slices 11.1-11.9 governed and merged
- Phase 12 Reproducibility and Supply-Chain Closure — DONE
- Phase 13 Governance 1.0 — DONE; governance-v1.0.0 released
- Phase 14 Architecture Re-Admission — ACTIVE; Slices 14.1-14.4 done; 14.5 in progress; governance-v2.0.0 released; admission closed

<!-- PHASE-STATUS:END -->
