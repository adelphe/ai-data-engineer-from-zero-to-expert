"""Tests for G0 Data Detective lab.

Each test is worth the points indicated in LAB.md.
"""

import polars as pl
import pytest

from modules.L0.G0_data_detective.lab.profiler import (
    FindingsReport,
    calculate_health_score,
    check_business_rules,
    find_duplicate_ids,
    find_encoding_issues,
    find_outliers,
    generate_report,
    get_recommendation,
    has_encoding_issue,
    profile_completeness,
    profile_structure,
    verify_with_sql,
)

# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def simple_df() -> pl.DataFrame:
    """Simple DataFrame for basic tests."""
    return pl.DataFrame(
        {
            "id": ["A001", "A002", "A003", "A004", "A005"],
            "name": ["Alice", "Bob", "Charlie", "David", "Eve"],
            "total": [100.0, 200.0, 150.0, 300.0, 250.0],
            "email": [
                "alice@example.com",
                "bob@example.com",
                None,
                "david@example.com",
                "eve@example.com",
            ],
        }
    )


@pytest.fixture
def duplicate_df() -> pl.DataFrame:
    """DataFrame with duplicate IDs."""
    return pl.DataFrame(
        {
            "id": ["A001", "A002", "A001", "A003", "A002"],  # A001 and A002 are duplicated
            "name": ["Alice", "Bob", "Alice Copy", "Charlie", "Bob Copy"],
            "total": [100.0, 200.0, 100.0, 150.0, 200.0],
        }
    )


@pytest.fixture
def encoding_df() -> pl.DataFrame:
    """DataFrame with encoding issues."""
    return pl.DataFrame(
        {
            "id": ["E001", "E002", "E003", "E004", "E005"],
            "name": [
                "Normal Name",
                "Café Name",  # Normal UTF-8
                "M\u00c3\u00bcller",  # Mojibake
                "Test\ufffdValue",  # Replacement char
                "Bad\x00Char",  # Null character
            ],
            "total": [100.0, 200.0, 150.0, 300.0, 250.0],
        }
    )


@pytest.fixture
def business_rules_df() -> pl.DataFrame:
    """DataFrame with business rule violations."""
    return pl.DataFrame(
        {
            "id": ["B001", "B002", "B003", "B004", "B005", "B006", "B007"],
            "price": [100.0, -50.0, 200.0, 150.0, 300.0, 100.0, 100.0],  # B002 negative
            "total": [100.0, 50.0, 200.0, 150.0, -300.0, 100.0, 100.0],  # B005 negative
            "discount": [0.1, 0.2, 0.5, 0.3, 0.1, 0.1, 0.1],  # B003 > 0.4
            "email": [
                "valid@test.com",
                "also.valid@test.com",
                "nope",  # Invalid - no @
                "missing@domain",  # Invalid - no .
                "good@email.org",
                "another@one.net",
                "last@valid.io",
            ],
            "created_at": [
                "2024-01-01T10:00:00",
                "2024-01-02T10:00:00",
                "2024-01-03T10:00:00",
                "2024-01-04T10:00:00",
                "2024-01-05T10:00:00",
                "2024-01-06T10:00:00",
                "2024-01-07T10:00:00",
            ],
            "delivered_at": [
                "2024-01-05T10:00:00",  # OK
                "2024-01-01T10:00:00",  # Before order!
                None,
                "2024-01-10T10:00:00",  # OK
                None,
                "2024-01-05T10:00:00",  # Before order!
                None,
            ],
        }
    )


@pytest.fixture
def outlier_df() -> pl.DataFrame:
    """DataFrame with statistical outliers."""
    # Normal values: 100-200, outliers: 1000+
    return pl.DataFrame(
        {
            "id": [f"O{i:03d}" for i in range(1, 21)],
            "total": [
                100.0,
                110.0,
                120.0,
                130.0,
                140.0,
                150.0,
                160.0,
                170.0,
                180.0,
                190.0,
                100.0,
                110.0,
                120.0,
                130.0,
                140.0,
                150.0,
                160.0,
                1500.0,
                2000.0,
                50.0,  # 1500 and 2000 are outliers, 50 might be low outlier
            ],
        }
    )


@pytest.fixture
def messy_df() -> pl.DataFrame:
    """Full messy DataFrame for integration testing."""
    from modules.L0.G0_data_detective.lab.generate_data import generate_messy_export

    return generate_messy_export(n_rows=500, defect_rate=0.08)


# =============================================================================
# Task 1: Profile Structure (10 points)
# =============================================================================


def test_profile_structure(simple_df: pl.DataFrame):
    """Test structure profiling returns correct counts and types."""
    result = profile_structure(simple_df)

    assert result["row_count"] == 5, f"Expected 5 rows, got {result['row_count']}"
    assert result["column_count"] == 4, f"Expected 4 columns, got {result['column_count']}"
    assert "id" in result["columns"], "Missing 'id' in columns"
    assert "total" in result["columns"], "Missing 'total' in columns"
    assert isinstance(result["memory_bytes"], int), "memory_bytes should be int"
    assert result["memory_bytes"] > 0, "memory_bytes should be positive"


# =============================================================================
# Task 2: Profile Completeness (10 points)
# =============================================================================


def test_profile_completeness(simple_df: pl.DataFrame):
    """Test completeness calculation is correct."""
    result = profile_completeness(simple_df)

    # email has 1 null out of 5 = 20%
    assert "email" in result, "email column not in result"
    assert abs(result["email"] - 20.0) < 0.1, f"Expected 20% null for email, got {result['email']}"

    # id should have 0% null
    assert "id" in result, "id column not in result"
    assert result["id"] == 0.0, f"Expected 0% null for id, got {result['id']}"


# =============================================================================
# Task 3: Find Duplicates (15 points)
# =============================================================================


def test_find_duplicates(duplicate_df: pl.DataFrame):
    """Test duplicate detection finds all duplicate rows."""
    result = find_duplicate_ids(duplicate_df, "id")

    # A001 appears 2x, A002 appears 2x = 4 duplicate rows total
    assert result["count"] == 4, f"Expected 4 duplicate rows, got {result['count']}"

    # Both A001 and A002 should be identified as duplicate IDs
    assert set(result["duplicate_ids"]) == {"A001", "A002"}, (
        f"Expected duplicate IDs A001 and A002, got {result['duplicate_ids']}"
    )

    # Sample should have entries
    assert len(result["sample"]) > 0, "Sample should not be empty"
    assert len(result["sample"]) <= 5, "Sample should have at most 5 rows"


# =============================================================================
# Task 4: Encoding Issues (10 points)
# =============================================================================


def test_encoding_issues(encoding_df: pl.DataFrame):
    """Test encoding issue detection."""
    result = find_encoding_issues(encoding_df)

    # E003, E004, E005 have issues
    assert result["count"] >= 2, f"Expected at least 2 rows with issues, got {result['count']}"
    assert "name" in result["columns_affected"], "name column should be affected"
    assert len(result["examples"]) > 0, "Should have example values"


def test_has_encoding_issue_replacement_char():
    """Test detection of replacement character."""
    assert has_encoding_issue("Test\ufffdValue") is True


def test_has_encoding_issue_mojibake():
    """Test detection of mojibake patterns."""
    assert has_encoding_issue("M\u00c3\u00bcller") is True  # Müller mojibake


def test_has_encoding_issue_control_char():
    """Test detection of control characters."""
    assert has_encoding_issue("Bad\x00Char") is True


def test_has_encoding_issue_normal():
    """Test that normal text passes."""
    assert has_encoding_issue("Normal Text") is False
    assert has_encoding_issue("Café") is False  # Valid UTF-8
    assert has_encoding_issue(None) is False


# =============================================================================
# Task 5: Business Rules (15 points)
# =============================================================================


def test_business_rules(business_rules_df: pl.DataFrame):
    """Test all business rules are checked."""
    violations = check_business_rules(business_rules_df)

    # Should find violations
    assert len(violations) > 0, "Should detect some violations"

    # Get rule names
    rule_names = {v["rule"] for v in violations}

    # Should detect negative price
    assert "positive_price" in rule_names, "Should detect negative prices"

    # Should detect high discount (> 0.4)
    assert "valid_discount" in rule_names, "Should detect high discounts"

    # Should detect bad emails
    assert "valid_email" in rule_names, "Should detect invalid emails"

    # Each violation should have required fields
    for v in violations:
        assert "rule" in v, "Violation should have 'rule'"
        assert "count" in v, "Violation should have 'count'"
        assert v["count"] > 0, "Violation count should be positive"


def test_business_rules_negative_price():
    """Test negative price detection specifically."""
    df = pl.DataFrame(
        {
            "id": ["X001", "X002"],
            "price": [-100.0, 50.0],
        }
    )
    violations = check_business_rules(df)
    price_violations = [v for v in violations if v["rule"] == "positive_price"]
    assert len(price_violations) == 1
    assert price_violations[0]["count"] == 1


def test_business_rules_high_discount():
    """Test high discount detection specifically."""
    df = pl.DataFrame(
        {
            "id": ["X001", "X002", "X003"],
            "discount": [0.1, 0.5, 0.45],  # Last two exceed 0.4
        }
    )
    violations = check_business_rules(df)
    discount_violations = [v for v in violations if v["rule"] == "valid_discount"]
    assert len(discount_violations) == 1
    assert discount_violations[0]["count"] == 2


# =============================================================================
# Task 6: Statistical Outliers (10 points)
# =============================================================================


def test_outliers(outlier_df: pl.DataFrame):
    """Test outlier detection using IQR method."""
    result = find_outliers(outlier_df, "total")

    # Should find outliers
    assert result["count"] >= 2, f"Expected at least 2 outliers, got {result['count']}"

    # 1500 and 2000 should definitely be outliers
    assert 1500.0 in result["outliers"] or 2000.0 in result["outliers"], (
        "Should identify extreme values as outliers"
    )

    # Bounds should be set
    assert result["lower_bound"] is not None, "lower_bound should be set"
    assert result["upper_bound"] is not None, "upper_bound should be set"
    assert result["lower_bound"] < result["upper_bound"], (
        "lower_bound should be less than upper_bound"
    )


def test_outliers_missing_column():
    """Test outlier detection with missing column."""
    df = pl.DataFrame({"id": ["X001"], "other": [100.0]})
    result = find_outliers(df, "total")
    assert result["count"] == 0
    assert result["outliers"] == []


# =============================================================================
# Task 7: SQL Verification (10 points)
# =============================================================================


def test_sql_verification(duplicate_df: pl.DataFrame):
    """Test SQL verification matches Polars results."""
    result = verify_with_sql(duplicate_df, "id")

    assert "polars_count" in result, "Should have polars_count"
    assert "sql_count" in result, "Should have sql_count"
    assert "match" in result, "Should have match"

    # Both should find 4 duplicate rows
    assert result["polars_count"] == 4, (
        f"Polars should find 4 duplicates, got {result['polars_count']}"
    )
    assert result["sql_count"] == 4, f"SQL should find 4 duplicates, got {result['sql_count']}"
    assert result["match"] is True, "Polars and SQL should agree"


def test_sql_verification_no_duplicates(simple_df: pl.DataFrame):
    """Test SQL verification with no duplicates."""
    result = verify_with_sql(simple_df, "id")
    assert result["polars_count"] == 0
    assert result["sql_count"] == 0
    assert result["match"] is True


# =============================================================================
# Task 8: Generate Report (10 points)
# =============================================================================


def test_generate_report(messy_df: pl.DataFrame):
    """Test report generation combines all analyses."""
    report = generate_report(messy_df, "id")

    # Check report has all required fields
    assert isinstance(report, FindingsReport), "Should return FindingsReport"
    assert report.structure["row_count"] == messy_df.height
    assert isinstance(report.completeness_issues, list)
    assert isinstance(report.duplicate_count, int)
    assert isinstance(report.encoding_issue_count, int)
    assert isinstance(report.business_rule_violations, list)
    assert isinstance(report.outlier_count, int)
    assert 0 <= report.health_score <= 100
    assert report.recommendation in ("safe", "review_needed", "do_not_use")


def test_generate_report_health_score_calculation():
    """Test health score calculation logic."""
    # Create data with known issues
    completeness = {"col1": 10.0, "col2": 6.0, "col3": 1.0}  # 2 cols > 5%
    duplicates = {"count": 5}  # Has duplicates
    encoding = {"count": 3}  # Has encoding issues
    violations = [{"rule": "r1", "count": 2}, {"rule": "r2", "count": 1}]  # 2 rules
    outliers = {"count": 5}  # 5 outliers

    score = calculate_health_score(completeness, duplicates, encoding, violations, outliers)

    # 100 - 10 (2 cols) - 10 (dupes) - 10 (encoding) - 10 (2 rules) - 10 (5 outliers) = 50
    assert score == 50, f"Expected 50, got {score}"


# =============================================================================
# Task 8 continued: Recommendation (10 points)
# =============================================================================


def test_report_recommendation():
    """Test recommendation follows scoring rules."""
    assert get_recommendation(85) == "safe"
    assert get_recommendation(80) == "safe"
    assert get_recommendation(79) == "review_needed"
    assert get_recommendation(50) == "review_needed"
    assert get_recommendation(49) == "do_not_use"
    assert get_recommendation(0) == "do_not_use"


def test_report_recommendation_boundaries():
    """Test recommendation at exact boundaries."""
    assert get_recommendation(80) == "safe"
    assert get_recommendation(79) == "review_needed"
    assert get_recommendation(50) == "review_needed"
    assert get_recommendation(49) == "do_not_use"


# =============================================================================
# Integration Tests
# =============================================================================


def test_full_pipeline(messy_df: pl.DataFrame):
    """Integration test: full profiling pipeline on messy data."""
    report = generate_report(messy_df, "id")

    # Messy data should have issues
    assert report.duplicate_count > 0, "Messy data should have duplicates"

    # Health score should not be perfect
    assert report.health_score < 100, "Messy data should not have perfect health"

    # Details should be populated
    assert report.details.get("completeness") is not None
    assert report.details.get("duplicates") is not None


def test_all_functions_callable():
    """Smoke test: all required functions exist and are callable."""
    # Create minimal test data
    df = pl.DataFrame({"id": ["X001"], "total": [100.0]})

    # All functions should not raise NotImplementedError
    try:
        profile_structure(df)
        profile_completeness(df)
        find_duplicate_ids(df, "id")
        has_encoding_issue("test")
        find_encoding_issues(df)
        check_business_rules(df)
        find_outliers(df, "total")
        verify_with_sql(df, "id")
        calculate_health_score({}, {"count": 0}, {"count": 0}, [], {"count": 0})
        get_recommendation(100)
        generate_report(df, "id")
    except NotImplementedError as e:
        pytest.fail(f"Function not implemented: {e}")
