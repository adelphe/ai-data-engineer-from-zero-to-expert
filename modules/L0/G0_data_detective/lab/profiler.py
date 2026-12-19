"""Lab G0: Data Detective.

Profile a messy data export to discover and document quality issues.

Your task is to implement each function according to its docstring,
then run the tests to verify your implementation.
"""

from dataclasses import dataclass, field
from typing import Any, Literal

import polars as pl


@dataclass
class FindingsReport:
    """Complete data profiling report."""

    structure: dict[str, Any]
    completeness_issues: list[str]
    duplicate_count: int
    encoding_issue_count: int
    business_rule_violations: list[dict[str, Any]]
    outlier_count: int
    health_score: int
    recommendation: Literal["safe", "review_needed", "do_not_use"]
    details: dict[str, Any] = field(default_factory=dict)


# =============================================================================
# Task 1: Profile Data Structure
# =============================================================================


def profile_structure(df: pl.DataFrame) -> dict[str, Any]:
    """Analyze DataFrame structure.

    Args:
        df: The DataFrame to profile.

    Returns:
        Dictionary with:
        - row_count: Number of rows
        - column_count: Number of columns
        - columns: Dict mapping column name to dtype string
        - memory_bytes: Estimated memory usage
    """
    # TODO: Implement this function
    # Hint: Use df.height, df.width, df.columns, df.estimated_size()
    # Test: test_profile_structure
    raise NotImplementedError("Implement profile_structure")


# =============================================================================
# Task 2: Analyze Completeness
# =============================================================================


def profile_completeness(df: pl.DataFrame) -> dict[str, float]:
    """Calculate null percentage for each column.

    Args:
        df: The DataFrame to profile.

    Returns:
        Dictionary mapping column name to null percentage (0-100).
        Example: {"email": 2.5, "total": 0.0}
    """
    # TODO: Implement this function
    # Hint: Loop through columns, use df[col].null_count()
    # Remember: percentage = (nulls / total) * 100
    # Test: test_profile_completeness
    raise NotImplementedError("Implement profile_completeness")


# =============================================================================
# Task 3: Find Duplicate IDs
# =============================================================================


def find_duplicate_ids(df: pl.DataFrame, id_col: str = "id") -> dict[str, Any]:
    """Find rows with duplicate ID values.

    Args:
        df: The DataFrame to check.
        id_col: Name of the ID column.

    Returns:
        Dictionary with:
        - count: Total number of rows with duplicate IDs
        - duplicate_ids: List of ID values that appear more than once
        - sample: First 5 duplicate rows as dicts
    """
    # TODO: Implement this function
    # Hint: Use pl.col(id_col).is_duplicated() to find duplicate rows
    # Test: test_find_duplicates
    raise NotImplementedError("Implement find_duplicate_ids")


# =============================================================================
# Task 4: Detect Encoding Issues
# =============================================================================


def has_encoding_issue(text: str | None) -> bool:
    """Check if a text string has encoding issues.

    Args:
        text: The string to check.

    Returns:
        True if encoding issues detected.

    Look for:
    - Unicode replacement character (U+FFFD)
    - Mojibake patterns like "Ã¤", "Ã¶", "â€"
    - Control characters (ASCII 0-31 except tab/newline)
    """
    # TODO: Implement this function
    # Hint: Check for "\ufffd" and mojibake patterns
    # Test: test_encoding_issues
    raise NotImplementedError("Implement has_encoding_issue")


def find_encoding_issues(df: pl.DataFrame) -> dict[str, Any]:
    """Find rows with encoding problems in text columns.

    Args:
        df: The DataFrame to check.

    Returns:
        Dictionary with:
        - count: Total rows with encoding issues
        - columns_affected: List of columns with issues
        - examples: Sample of problematic values (up to 5)
    """
    # TODO: Implement this function
    # Hint: Check all string columns (df[col].dtype == pl.String)
    # Test: test_encoding_issues
    raise NotImplementedError("Implement find_encoding_issues")


# =============================================================================
# Task 5: Check Business Rules
# =============================================================================


def check_business_rules(df: pl.DataFrame) -> list[dict[str, Any]]:
    """Check data against business rules.

    Rules to check:
    1. Positive prices: price > 0 (also check 'total' column)
    2. Valid discounts: 0 <= discount <= 0.4
    3. Temporal ordering: delivered_at >= created_at
    4. Valid emails: contains @ and .

    Args:
        df: The DataFrame to validate.

    Returns:
        List of violation dictionaries with:
        - rule: Rule name (e.g., "positive_price")
        - description: What the rule checks
        - count: Number of violations
        - examples: First 3 violating rows
    """
    # TODO: Implement this function
    # Hint: Use df.filter() with pl.col() expressions
    # Test: test_business_rules
    raise NotImplementedError("Implement check_business_rules")


# =============================================================================
# Task 6: Find Statistical Outliers
# =============================================================================


def find_outliers(df: pl.DataFrame, col: str = "total") -> dict[str, Any]:
    """Find statistical outliers using IQR method.

    Outliers are values < Q1 - 1.5*IQR or > Q3 + 1.5*IQR.

    Args:
        df: The DataFrame to analyze.
        col: Numeric column to check for outliers.

    Returns:
        Dictionary with:
        - count: Number of outlier rows
        - lower_bound: Lower threshold
        - upper_bound: Upper threshold
        - outliers: List of outlier values
    """
    # TODO: Implement this function
    # Hint: Use df[col].quantile(0.25) and df[col].quantile(0.75)
    # Test: test_outliers
    raise NotImplementedError("Implement find_outliers")


# =============================================================================
# Task 7: Verify Findings with SQL
# =============================================================================


def verify_with_sql(df: pl.DataFrame, id_col: str = "id") -> dict[str, Any]:
    """Verify duplicate finding using SQL.

    Args:
        df: The DataFrame to check.
        id_col: Name of the ID column.

    Returns:
        Dictionary with:
        - polars_count: Duplicate count from Polars
        - sql_count: Duplicate count from SQL
        - match: Whether both methods agree (bool)
    """
    # TODO: Implement this function
    # Hint: Use duckdb.connect() and conn.register("data", df.to_arrow())
    # SQL to count duplicate rows:
    #   SELECT COUNT(*) FROM data
    #   WHERE id IN (SELECT id FROM data GROUP BY id HAVING COUNT(*) > 1)
    # Test: test_sql_verification
    raise NotImplementedError("Implement verify_with_sql")


# =============================================================================
# Task 8: Generate Findings Report
# =============================================================================


def calculate_health_score(
    completeness: dict[str, float],
    duplicates: dict[str, Any],
    encoding_issues: dict[str, Any],
    violations: list[dict[str, Any]],
    outliers: dict[str, Any],
) -> int:
    """Calculate overall data health score.

    Scoring rules:
    - Start at 100
    - Subtract 5 per column with > 5% nulls
    - Subtract 10 for any duplicate IDs
    - Subtract 5 per business rule violation type
    - Subtract 2 per outlier (max -20)
    - Subtract 10 for any encoding issues

    Returns:
        Health score from 0 to 100.
    """
    # TODO: Implement this function
    # Test: test_generate_report
    raise NotImplementedError("Implement calculate_health_score")


def get_recommendation(health_score: int) -> Literal["safe", "review_needed", "do_not_use"]:
    """Determine recommendation based on health score.

    Rules:
    - score >= 80: "safe"
    - score >= 50: "review_needed"
    - score < 50: "do_not_use"
    """
    # TODO: Implement this function
    # Test: test_report_recommendation
    raise NotImplementedError("Implement get_recommendation")


def generate_report(df: pl.DataFrame, id_col: str = "id") -> FindingsReport:
    """Generate a complete findings report.

    This function should:
    1. Run all profile/check functions
    2. Calculate health score
    3. Determine recommendation
    4. Return a FindingsReport with all results

    Args:
        df: The DataFrame to profile.
        id_col: Name of the ID column.

    Returns:
        FindingsReport with all analysis results.
    """
    # TODO: Implement this function
    # Hint: Call all your other functions and combine results
    # Test: test_generate_report
    raise NotImplementedError("Implement generate_report")


# =============================================================================
# CLI Runner (provided - no need to modify)
# =============================================================================


def print_report(report: FindingsReport) -> None:
    """Print a human-readable version of the report."""
    print("\n" + "=" * 60)
    print("DATA DETECTIVE REPORT")
    print("=" * 60)

    print("\n## Structure")
    print(f"  Rows: {report.structure['row_count']:,}")
    print(f"  Columns: {report.structure['column_count']}")
    print(f"  Memory: {report.structure['memory_bytes'] / 1024:.1f} KB")

    print("\n## Completeness Issues")
    if report.completeness_issues:
        for col in report.completeness_issues:
            rate = report.details.get("completeness", {}).get(col, 0)
            print(f"  - {col}: {rate:.1f}% null")
    else:
        print("  None")

    print(f"\n## Duplicates: {report.duplicate_count} rows")

    print(f"\n## Encoding Issues: {report.encoding_issue_count} rows")

    print("\n## Business Rule Violations")
    if report.business_rule_violations:
        for v in report.business_rule_violations:
            print(f"  - {v['rule']}: {v['count']} violations")
    else:
        print("  None")

    print(f"\n## Statistical Outliers: {report.outlier_count}")

    print("\n" + "-" * 60)
    print(f"HEALTH SCORE: {report.health_score}/100")
    print(f"RECOMMENDATION: {report.recommendation.upper().replace('_', ' ')}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    import sys
    from pathlib import Path

    if len(sys.argv) < 2:
        print("Usage: python profiler.py <path_to_parquet>")
        sys.exit(1)

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    df = pl.read_parquet(file_path)
    report = generate_report(df)
    print_report(report)
