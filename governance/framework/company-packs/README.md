# Company Packs

Company packs are optional governed declarative extension layers consumed by the
single Scnehaux `FrameworkCompiler`. A pack is not discovered by directory scanning:
it becomes active only when explicitly listed. The framework lists its own packs in
`governance/framework/contracts/extensions.yaml`; a repository that installs Codex lists
its packs in its own `codex.yaml` (see below).

Composition order is deterministic:

```text
core framework -> framework profile -> declared company packs -> ExecutableFramework
```

Each pack must use this top-level contract:

```yaml
contract_version: 1
kind: scnehaux-company-pack
pack_id: example-company
pack_version: 1.0.0
profile:
  id: scnehaux-codex-default
  version: 2
compatibility:
  framework:
    minimum: 0.3.0
    maximum_exclusive: 1.0.0
  ontology:
    minimum: 2.0.0
    maximum_exclusive: 3.0.0
operations: []
```

Each operation has exactly `mode`, `target`, and `definition`. The current governed
policy permits only additive `artifact-type` and `relationship-type` operations.
`governed-restriction` and `compatibility-preserving-override` are modeled explicitly
but default-denied. `forbidden-core-semantic-override` always fails closed.

An additive artifact type must define its artifact identity/family, unique repository
directory, complete lifecycle, schema path, and validator binding. Company-specific
validator modules must live under the `company_packs.*` Python namespace. An additive
relationship must provide the complete relationship ontology entry and may reference
core or previously composed artifact types.

A pack may not replace a core artifact type or relationship, reuse an occupied
repository root, or introduce a conflicting relationship metadata field for the same
source type. All such conflicts fail compilation.

Compatibility is explicit and fail-closed. Every pack declares half-open framework
and ontology ranges; the current compiled versions must fall inside both ranges before
any operation is applied. Core compatibility metadata also requires explicit migration
paths and deprecation policy. Compatibility, migration, or removals are never inferred
from pack contents or Python implementation details.

## Packs in a consumer repository

A repository that installs `scnehaux-codex` keeps its identity and its packs in its own
files. Nothing changes in the package. `codex.yaml` stands at the repository root:

```yaml
contract_version: 1
kind: scnehaux-codex-repository
repository: acme/architecture
visibility: private
owner: alice
operators:
  - login: alice
    id: 1001
company_packs:
  - governance/company-packs/acme.yaml
```

- `repository` is the full GitHub name.
- `visibility` is `public`, `private` or `internal`. A public repository accepts only
  documents with `classification: public`. Without `codex.yaml` the repository counts as
  public, which is the strictest choice.
- `operators` lists the trusted GitHub accounts. The numeric `id` stays the same when a
  login is renamed; `gh api users/<login> --jq .id` prints it. An email address is not an
  identity here. `owner` is one of the listed logins. The linter checks the list; it does
  not grant GitHub permissions.
- `company_packs` is optional. Each path must be below `governance/company-packs/`.

A consumer pack has the same format, with two differences:

- the schema path resolves below `schemas/` in the consumer repository
- the validator binding must be exactly the base validator, because linting a pull request
  must never run code from it:

```yaml
validator:
  module: engine.control.validators.base
  class: BaseValidator
```

The schema and the shared governance rules then validate the new artifact type.
`codex.yaml` is refused in a repository that has `governance/bootstrap-manifest.yaml`:
that manifest already declares `scnehaux/codex`, and a second declaration could weaken it.
