def audit_version_bump(
    all_doc_metadata: dict, severity_levels: dict
) -> list[tuple[str, str, str]]:
    """
    Repository-audit seam for version mutations; it reports no findings.

    Version increases, identity and ADR immutability need a Git baseline, which a
    repository audit does not have. `engine/control/governance/mutation.py` enforces
    them for the working tree and for committed ranges (GDC-001 section 2.7). The CLI
    still invokes this seam on every repository audit.
    """
    return []
