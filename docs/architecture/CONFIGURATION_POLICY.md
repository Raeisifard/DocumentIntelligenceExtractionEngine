# DIEE Configuration-First Architecture Policy

**Status:** Normative architecture rule\
**Scope:** Entire Document Intelligence Extraction Engine (DIEE)\
**Applies to:** All modules, services, adapters, pipelines, models, APIs and interfaces

---

## 1. Mandatory architectural principle

DIEE MUST follow a Configuration-First architecture.

Every parameter that can affect application behavior, available capabilities,
processing limits, resource consumption, integrations, model selection,
service availability or operational policies MUST be configurable.

Such parameters MUST NOT be scattered as hardcoded values throughout the
source code.

Configuration is an architectural responsibility, not an optional
implementation convenience.

This rule applies to all current and future modules, including components
that are not yet implemented.

## 2. Scope and interpretation

The requirement covers behavior-affecting parameters, including but not
limited to:

- Operational limits and thresholds.
- Supported input and output formats.
- File size, count and processing restrictions.
- Model identifiers, versions and runtime parameters.
- Service and feature availability.
- Pipeline stages and processing options.
- Timeouts, retries and concurrency.
- Resource allocation and performance controls.
- Storage locations and retention policies.
- Adapter-specific settings.
- API and integration behavior.

This rule does NOT require ordinary local variables, temporary values,
loop counters or implementation details with no independent operational
meaning to be externalized.

Security invariants, protocol requirements and fundamental correctness
constraints may remain enforced in code. They MUST NOT be made configurable
in a way that permits unsafe behavior.

## 3. Centralized configuration management

1. Configuration MUST have a clearly defined and centralized ownership model.
2. Modules MUST receive their settings through typed configuration objects
   or explicit dependency injection.
3. Modules MUST NOT independently read arbitrary environment variables or
   maintain competing copies of the same configuration.
4. Configuration MUST be validated before the affected service or processing
   component starts.
5. Configuration MUST have documented defaults where defaults are safe.
6. Missing mandatory settings MUST produce actionable errors.
7. Unknown or invalid settings MUST NOT be silently ignored.
8. Configuration names, types, units and allowed values MUST be documented.

A setting MUST have one authoritative definition. Duplicating the same
operational setting in API, UI and processing code is prohibited.

## 4. Configuration sources and precedence

The configuration system SHOULD support:

1. Safe built-in defaults.
2. An application configuration file.
3. Environment-variable overrides.
4. Explicit deployment-specific overrides where required.

The precedence order MUST be documented and deterministic.

Secrets, passwords, tokens, private keys and credentials MUST be supplied
through an appropriate secret-management mechanism or protected environment
configuration. They MUST NOT be committed to source control.

Configuration files containing ordinary non-secret settings SHOULD be
version-controlled with example values where useful.

## 5. File ingestion and upload configuration

All ingestion limits and accepted input formats MUST be configurable.

At minimum, the configuration model MUST support:

- Maximum upload size in bytes.
- Allowed file extensions.
- Allowed MIME types.
- Maximum number of files per request or batch.
- Maximum archive expansion size where archive processing is supported.
- Maximum archive entry count where applicable.
- Per-format processing limits where necessary.
- Temporary storage location.
- Upload and processing timeouts.
- Concurrent ingestion limits.
- Format detection and validation policies.

The application MUST NOT rely only on the client-provided filename or MIME
type to establish file safety or actual file format.

The server MUST enforce authoritative limits independently of client-side
validation.

The user interface MUST obtain the corresponding limits from the same
configuration source, preferably through a configuration or capability API.

A UI validation rule MUST NOT become a substitute for server-side enforcement.

Defaults MUST be conservative and explicitly documented.

## 6. AI and extraction model configuration

Model selection and model execution settings MUST be configurable.

For every model integration, the configuration design SHOULD support:

- Logical model role, such as OCR, layout analysis, embeddings, VLM or LLM.
- Provider or runtime backend.
- Model name and identifier.
- Model version or revision.
- Local model file or directory.
- Model artifact format and quantization.
- Context length and generation limits.
- Device selection and execution options.
- Memory and resource limits.
- Batch size and concurrency.
- Model-specific inference parameters.
- Enable/disable state.
- Fallback model or fallback policy, where supported.

Model names, paths, versions and runtime settings MUST NOT be embedded
directly in extraction pipeline implementations.

The application MUST be able to change a model or model version through
configuration without requiring source-code changes.

A model MUST NOT be silently replaced by another model when its configured
artifact is unavailable. Any fallback behavior must be explicitly configured
and observable.

Offline operation MUST remain possible when the selected deployment profile
requires it. Configuration MUST NOT silently introduce network-dependent
model downloads or remote inference.

## 7. Service and feature configuration

Every independently deployable or operationally meaningful service,
adapter, pipeline stage or feature MUST expose an enable/disable setting
where disabling it is architecturally meaningful.

Examples include:

- PDF native extraction.
- OCR.
- Layout analysis.
- Table extraction.
- Image extraction.
- Chart interpretation.
- Diagram reconstruction.
- Embedding generation.
- Semantic search.
- Full-text search.
- Model inference backends.
- Exporters.
- Optional API endpoints.
- Background workers.
- External integrations.

The configuration model SHOULD distinguish:

- Service enabled/disabled.
- Service available/unavailable.
- Service required/optional.
- Service healthy/unhealthy, when health monitoring exists.

Disabling a component MUST have deterministic behavior.

A disabled component MUST NOT be invoked indirectly by another pipeline
stage. Dependent components MUST either be disabled, use an explicitly
configured alternative, or fail with an actionable dependency error.

The system MUST NOT report a disabled capability as available.

Disabling an optional feature MUST NOT unintentionally disable unrelated
capabilities.

Security-critical controls MUST NOT be bypassable through feature flags.

## 8. Pipeline configuration

Processing pipelines MUST be assembled from configurable stages and options
where the processing architecture permits it.

Configuration SHOULD support:

- Stage enablement.
- Stage ordering where ordering is variable.
- Stage-specific parameters.
- Optional and required stages.
- Conditional execution policies.
- Retry and timeout policies.
- Intermediate artifact retention.
- Quality thresholds.
- Fallback behavior.

A stage MUST NOT be silently skipped because of an implementation default
when its configured policy requires it.

The pipeline MUST record enough configuration and model-version information
to make processing results reproducible.

## 9. Resource and operational configuration

The following settings SHOULD be configurable where applicable:

- Worker count.
- Maximum concurrent jobs.
- Queue limits.
- CPU and memory budgets.
- GPU selection and memory limits.
- Batch sizes.
- Timeouts.
- Retry counts and intervals.
- Temporary storage limits.
- Cache sizes and retention.
- Logging levels.
- Result retention policies.

Resource limits MUST be validated and MUST NOT permit unbounded processing
by accidental configuration.

## 10. Configuration validation and lifecycle

Configuration MUST be validated at startup or before the affected component
is activated.

Validation MUST include, where applicable:

- Data type and range.
- Required values.
- Path existence and accessibility.
- Model artifact availability.
- Supported file formats.
- Service dependencies.
- Conflicting settings.
- Resource feasibility.
- Security-sensitive combinations.

Invalid configuration MUST result in an actionable failure, not silent
fallback to an unrelated default.

The default configuration lifecycle is startup-time loading.

Runtime reload or dynamic configuration changes MUST be implemented only
when explicitly supported, with defined consistency and concurrency
semantics. A component MUST NOT observe partially applied configuration.

## 11. Configuration and user interface consistency

Where configuration affects user-visible capabilities or restrictions,
the UI MUST reflect the effective server configuration.

Examples:

- Allowed upload types.
- Maximum upload size.
- Available extraction capabilities.
- Available model options, if user-selectable.
- Enabled export formats.
- Available processing modes.

The server remains authoritative.

The UI MUST NOT advertise a capability that the server has disabled or
cannot provide.

## 12. Observability and reproducibility

Processing results SHOULD record the effective configuration values or a
versioned configuration snapshot sufficient to reproduce the processing
behavior.

At minimum, processing metadata SHOULD identify:

- Pipeline configuration version.
- Selected model identifiers and versions.
- Enabled processing stages.
- Relevant extraction parameters.
- Runtime/backend versions.

Secrets MUST never be included in logs, snapshots or processing metadata.

Configuration changes that materially affect extraction output SHOULD be
traceable.

## 13. Testing requirements

Every configuration feature MUST have tests covering applicable cases:

- Default values.
- Explicit overrides.
- Invalid values.
- Boundary values.
- Missing mandatory values.
- Enable/disable behavior.
- Dependency conflicts.
- Effective configuration consistency.
- Server-side enforcement.
- UI/API capability consistency where applicable.

Tests MUST verify that disabled components are not invoked.

Tests MUST verify that operational limits are read from configuration
rather than duplicated constants.

## 14. Hardcoding policy

The following are prohibited:

- Hardcoded upload limits in API handlers.
- Hardcoded accepted file types in multiple modules.
- Hardcoded model names or model paths in pipeline code.
- Hardcoded service enablement decisions.
- Hardcoded concurrency and timeout values scattered across services.
- Hidden defaults that change application behavior without documentation.
- Duplicate configuration sources for the same setting.

Any exception MUST be justified in architecture documentation and reviewed
as an explicit invariant or implementation constraint.

## 15. Implementation acceptance criteria

A module is not considered configuration-compliant until:

1. Its behavior-affecting settings are identified.
2. Those settings are represented in the central configuration model.
3. Values and constraints are validated.
4. Safe defaults are documented where appropriate.
5. Enable/disable behavior is deterministic.
6. Dependencies are validated.
7. Tests cover configuration and boundary behavior.
8. No duplicate hardcoded operational values remain.
9. Relevant documentation is updated.

Configuration compliance is part of Definition of Done for every new
service, adapter, pipeline stage and feature.

## 16. Mandatory rule for future development

Before implementing any new service, adapter, model integration, processing
stage, API capability or operational feature, developers MUST first identify
its configurable parameters and add them to the configuration model.

A feature MUST NOT be considered complete until its configuration,
validation, defaults, documentation and tests are complete.

This policy applies retroactively when existing components are next modified
or refactored, with priority given to operational limits, model selection,
service toggles and security-sensitive settings.
