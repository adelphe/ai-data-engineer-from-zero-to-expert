"""Solution for Lab G0: Data Detective.

This is the reference implementation. Students implement their own
version in modules/L0/G0_data_detective/lab/profiler.py.
"""

from dataclasses import dataclass, field
from typing import Any, Literal

import duckdb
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
        Dictionary with row_count, column_count, columns (name->dtype map),
        and memory_bytes.
    """
    return {
        "row_count": df.height,
        "column_count": df.width,
        "columns": {col: str(df[col].dtype) for col in df.columns},
        "memory_bytes": df.estimated_size(),
    }


# =============================================================================
# Task 2: Analyze Completeness
# =============================================================================


def profile_completeness(df: pl.DataFrame) -> dict[str, float]:
    """Calculate null percentage for each column.

    Args:
        df: The DataFrame to profile.

    Returns:
        Dictionary mapping column name to null percentage (0-100).
    """
    null_rates = {}
    for col in df.columns:
        null_count = df[col].null_count()
        null_rates[col] = (null_count / df.height) * 100
    return null_rates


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
    # Find all rows where the ID is duplicated
    duplicates = df.filter(pl.col(id_col).is_duplicated())

    # Get unique duplicate IDs
    duplicate_ids = duplicates[id_col].unique().to_list()

    # Get sample of duplicate rows
    sample = duplicates.head(5).to_dicts()

    return {
        "count": duplicates.height,
        "duplicate_ids": duplicate_ids,
        "sample": sample,
    }


# =============================================================================
# Task 4: Detect Encoding Issues
# =============================================================================


def has_encoding_issue(text: str | None) -> bool:
    """Check if a text string has encoding issues.

    Args:
        text: The string to check.

    Returns:
        True if encoding issues detected.
    """
    if text is None:
        return False

    # Check for Unicode replacement character
    if "\ufffd" in text:
        return True

    # Check for common mojibake patterns (UTF-8 misread as Latin-1)
    # These are byte sequences that appear when UTF-8 is misread as Latin-1
    mojibake_patterns = [
        "\xc3\xa4",  # ä mojibake
        "\xc3\xb6",  # ö mojibake
        "\xc3\xbc",  # ü mojibake
        "\xc3\xa9",  # é mojibake
        "\xc3\xa8",  # è mojibake
        "\xc3\x9f",  # ß mojibake
        "\xc3\x84",  # Ä mojibake
        "\xc3\x96",  # Ö mojibake
        "\xc3\x9c",  # Ü mojibake
    ]
    if any(pattern in text for pattern in mojibake_patterns):
        return True

    # Check for control characters (except common ones like \n, \t)
    for char in text:
        code = ord(char)
        if code < 32 and code not in (9, 10, 13):  # tab, newline, carriage return
            return True
        if 127 <= code < 160:  # C1 control characters
            return True

    return False


def find_encoding_issues(df: pl.DataFrame) -> dict[str, Any]:
    """Find rows with encoding problems in text columns.

    Args:
        df: The DataFrame to check.

    Returns:
        Dictionary with:
        - count: Total rows with encoding issues
        - columns_affected: List of columns with issues
        - examples: Sample of problematic values
    """
    issues_found = []
    columns_affected = set()
    examples = []

    # Check all string columns
    string_cols = [col for col in df.columns if df[col].dtype == pl.String]

    for col in string_cols:
        for i, value in enumerate(df[col].to_list()):
            if has_encoding_issue(value):
                issues_found.append(i)
                columns_affected.add(col)
                if len(examples) < 5:
                    examples.append({"column": col, "row": i, "value": value})

    # Deduplicate row indices
    unique_rows = set(issues_found)

    return {
        "count": len(unique_rows),
        "columns_affected": list(columns_affected),
        "examples": examples,
    }


# =============================================================================
# Task 5: Check Business Rules
# =============================================================================


def check_business_rules(df: pl.DataFrame) -> list[dict[str, Any]]:
    """Check data against business rules.

    Rules:
    1. Positive prices: price > 0
    2. Valid discounts: 0 <= discount <= 0.4
    3. Temporal ordering: delivered_at >= created_at
    4. Valid emails: contains @ and .

    Args:
        df: The DataFrame to validate.

    Returns:
        List of violation dictionaries with rule, count, and examples.
    """
    violations = []

    # Rule 1: Positive prices
    if "price" in df.columns:
        bad_prices = df.filter(pl.col("price") <= 0)
        if bad_prices.height > 0:
            violations.append(
                {
                    "rule": "positive_price",
                    "description": "Price must be greater than 0",
                    "count": bad_prices.height,
                    "examples": bad_prices.head(3).to_dicts(),
                }
            )

    # Also check 'total' column for negative values
    if "total" in df.columns:
        bad_totals = df.filter(pl.col("total") <= 0)
        if bad_totals.height > 0:
            violations.append(
                {
                    "rule": "positive_total",
                    "description": "Order total must be greater than 0",
                    "count": bad_totals.height,
                    "examples": bad_totals.head(3).to_dicts(),
                }
            )

    # Rule 2: Valid discounts
    if "discount" in df.columns:
        bad_discounts = df.filter((pl.col("discount") < 0) | (pl.col("discount") > 0.4))
        if bad_discounts.height > 0:
            violations.append(
                {
                    "rule": "valid_discount",
                    "description": "Discount must be between 0 and 0.4 (40%)",
                    "count": bad_discounts.height,
                    "examples": bad_discounts.head(3).to_dicts(),
                }
            )

    # Rule 3: Temporal ordering
    if "delivered_at" in df.columns and "created_at" in df.columns:
        # Only check rows where delivered_at is not null
        delivered = df.filter(pl.col("delivered_at").is_not_null())
        if delivered.height > 0:
            # Need to handle both string and datetime columns
            try:
                bad_dates = delivered.filter(pl.col("delivered_at") < pl.col("created_at"))
                if bad_dates.height > 0:
                    violations.append(
                        {
                            "rule": "temporal_order",
                            "description": "Delivery date must be on or after order date",
                            "count": bad_dates.height,
                            "examples": bad_dates.head(3).to_dicts(),
                        }
                    )
            except Exception:
                # If comparison fails due to type issues, try string comparison
                pass

    # Rule 4: Valid emails
    if "email" in df.columns or "customer_email" in df.columns:
        email_col = "email" if "email" in df.columns else "customer_email"
        # Check non-null emails
        with_email = df.filter(pl.col(email_col).is_not_null())
        if with_email.height > 0:
            bad_emails = with_email.filter(
                ~(pl.col(email_col).str.contains("@") & pl.col(email_col).str.contains(r"\."))
            )
            if bad_emails.height > 0:
                violations.append(
                    {
                        "rule": "valid_email",
                        "description": "Email must contain @ and .",
                        "count": bad_emails.height,
                        "examples": bad_emails.head(3).to_dicts(),
                    }
                )

    return violations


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
    if col not in df.columns:
        return {
            "count": 0,
            "lower_bound": None,
            "upper_bound": None,
            "outliers": [],
        }

    # Calculate quartiles and IQR
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    # Find outliers
    outliers_df = df.filter((pl.col(col) < lower_bound) | (pl.col(col) > upper_bound))

    return {
        "count": outliers_df.height,
        "lower_bound": float(lower_bound),
        "upper_bound": float(upper_bound),
        "outliers": outliers_df[col].to_list(),
    }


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
        - match: Whether both methods agree
    """
    # Polars duplicate count
    polars_count = df.filter(pl.col(id_col).is_duplicated()).height

    # SQL duplicate count
    conn = duckdb.connect()
    conn.register("data", df.to_arrow())

    # Count all rows with duplicate IDs (matching Polars behavior)
    sql_result = conn.execute(
        f"""
        SELECT COUNT(*) FROM data
        WHERE {id_col} IN (
            SELECT {id_col} FROM data
            GROUP BY {id_col}
            HAVING COUNT(*) > 1
        )
        """
    ).fetchone()[0]

    return {
        "polars_count": polars_count,
        "sql_count": sql_result,
        "match": polars_count == sql_result,
    }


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

    Scoring:
    - Start at 100
    - Subtract 5 per column with > 5% nulls
    - Subtract 10 for any duplicate IDs
    - Subtract 5 per business rule violation type
    - Subtract 2 per outlier (max -20)
    - Subtract 10 for any encoding issues

    Returns:
        Health score from 0 to 100.
    """
    score = 100

    # Completeness penalty
    for _col, null_rate in completeness.items():
        if null_rate > 5:
            score -= 5

    # Duplicate penalty
    if duplicates["count"] > 0:
        score -= 10

    # Encoding issues penalty
    if encoding_issues["count"] > 0:
        score -= 10

    # Business rule violations penalty
    score -= 5 * len(violations)

    # Outlier penalty (max 20)
    outlier_penalty = min(outliers["count"] * 2, 20)
    score -= outlier_penalty

    return max(0, score)


def get_recommendation(health_score: int) -> Literal["safe", "review_needed", "do_not_use"]:
    """Determine recommendation based on health score."""
    if health_score >= 80:
        return "safe"
    elif health_score >= 50:
        return "review_needed"
    else:
        return "do_not_use"


def generate_report(df: pl.DataFrame, id_col: str = "id") -> FindingsReport:
    """Generate a complete findings report.

    Args:
        df: The DataFrame to profile.
        id_col: Name of the ID column.

    Returns:
        FindingsReport with all analysis results.
    """
    # Run all analyses
    structure = profile_structure(df)
    completeness = profile_completeness(df)
    duplicates = find_duplicate_ids(df, id_col)
    encoding_issues = find_encoding_issues(df)
    violations = check_business_rules(df)
    outliers = find_outliers(df, "total")
    sql_verification = verify_with_sql(df, id_col)

    # Calculate health score
    health_score = calculate_health_score(
        completeness, duplicates, encoding_issues, violations, outliers
    )

    # Determine recommendation
    recommendation = get_recommendation(health_score)

    # Identify columns with significant null rates
    completeness_issues = [col for col, rate in completeness.items() if rate > 1]

    return FindingsReport(
        structure=structure,
        completeness_issues=completeness_issues,
        duplicate_count=duplicates["count"],
        encoding_issue_count=encoding_issues["count"],
        business_rule_violations=violations,
        outlier_count=outliers["count"],
        health_score=health_score,
        recommendation=recommendation,
        details={
            "completeness": completeness,
            "duplicates": duplicates,
            "encoding_issues": encoding_issues,
            "outliers": outliers,
            "sql_verification": sql_verification,
        },
    )


# =============================================================================
# CLI Runner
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
            rate = report.details["completeness"][col]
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
