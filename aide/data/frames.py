"""DataFrame utilities for interop between Polars and DuckDB.

These functions help ensure consistency between Polars and SQL-based
analysis, which is critical for reproducible data engineering.
"""

from typing import Any

import duckdb
import polars as pl


def polars_to_duckdb(df: pl.DataFrame, conn: duckdb.DuckDBPyConnection, name: str) -> None:
    """Register a Polars DataFrame as a DuckDB table.

    Args:
        df: Polars DataFrame to register.
        conn: DuckDB connection.
        name: Name for the table in DuckDB.

    Example:
        >>> df = pl.DataFrame({"a": [1, 2, 3]})
        >>> conn = duckdb.connect()
        >>> polars_to_duckdb(df, conn, "my_table")
        >>> conn.execute("SELECT * FROM my_table").fetchall()
        [(1,), (2,), (3,)]
    """
    # Convert to Arrow for efficient transfer
    arrow_table = df.to_arrow()
    conn.register(name, arrow_table)


def duckdb_to_polars(conn: duckdb.DuckDBPyConnection, query: str) -> pl.DataFrame:
    """Execute a DuckDB query and return results as Polars DataFrame.

    Args:
        conn: DuckDB connection.
        query: SQL query to execute.

    Returns:
        Polars DataFrame with query results.

    Example:
        >>> conn = duckdb.connect()
        >>> conn.execute("CREATE TABLE t AS SELECT 1 as a, 2 as b")
        >>> df = duckdb_to_polars(conn, "SELECT * FROM t")
        >>> df.shape
        (1, 2)
    """
    # In DuckDB 2.0+, execute() returns the connection with result methods
    result = conn.execute(query)
    # to_arrow_table() is the method in DuckDB 2.0+
    arrow_table = result.to_arrow_table()
    return pl.from_arrow(arrow_table)


def compare_results(
    polars_result: pl.DataFrame,
    sql_result: pl.DataFrame,
    sort_by: list[str] | None = None,
    tolerance: float = 1e-6,
) -> dict[str, Any]:
    """Compare Polars and SQL results for consistency.

    This function checks that two DataFrames contain equivalent data,
    which is essential when validating that Polars and SQL implementations
    produce the same results.

    Args:
        polars_result: DataFrame from Polars operations.
        sql_result: DataFrame from SQL query.
        sort_by: Columns to sort by before comparing (order-independent check).
        tolerance: Tolerance for floating-point comparisons.

    Returns:
        Dictionary with comparison results:
        - 'match': True if results are equivalent
        - 'shape_match': True if shapes are equal
        - 'schema_match': True if schemas are compatible
        - 'row_diffs': Number of differing rows (0 if match)
        - 'details': Additional details about mismatches
    """
    result: dict[str, Any] = {
        "match": False,
        "shape_match": False,
        "schema_match": False,
        "row_diffs": -1,
        "details": [],
    }

    # Check shape
    if polars_result.shape != sql_result.shape:
        result["details"].append(
            f"Shape mismatch: {polars_result.shape} vs {sql_result.shape}"
        )
        return result
    result["shape_match"] = True

    # Check column names (order doesn't matter)
    if set(polars_result.columns) != set(sql_result.columns):
        result["details"].append(
            f"Column mismatch: {polars_result.columns} vs {sql_result.columns}"
        )
        return result

    # Reorder columns to match
    sql_result = sql_result.select(polars_result.columns)
    result["schema_match"] = True

    # Sort if requested
    if sort_by:
        polars_result = polars_result.sort(sort_by)
        sql_result = sql_result.sort(sort_by)

    # Compare values
    try:
        # Cast both to same types for comparison
        for col in polars_result.columns:
            polars_dtype = polars_result[col].dtype
            sql_dtype = sql_result[col].dtype

            # Handle numeric type differences
            if polars_dtype.is_numeric() and sql_dtype.is_numeric():
                # Both numeric, compare with tolerance
                diff = (polars_result[col] - sql_result[col]).abs()
                max_diff = diff.max()
                if max_diff is not None and max_diff > tolerance:
                    result["details"].append(
                        f"Column '{col}' has max diff {max_diff} > tolerance {tolerance}"
                    )
                    result["row_diffs"] = int((diff > tolerance).sum())
                    return result
            else:
                # Non-numeric, direct comparison
                if not polars_result[col].equals(sql_result[col]):
                    mismatches = (polars_result[col] != sql_result[col]).sum()
                    result["details"].append(f"Column '{col}' has {mismatches} mismatches")
                    result["row_diffs"] = int(mismatches)
                    return result

        result["match"] = True
        result["row_diffs"] = 0
        return result

    except Exception as e:
        result["details"].append(f"Comparison error: {e}")
        return result


def schema_to_dict(df: pl.DataFrame) -> dict[str, str]:
    """Convert DataFrame schema to a dictionary.

    Args:
        df: Polars DataFrame.

    Returns:
        Dictionary mapping column names to type strings.

    Example:
        >>> df = pl.DataFrame({"id": [1], "name": ["Alice"]})
        >>> schema_to_dict(df)
        {'id': 'Int64', 'name': 'String'}
    """
    return {col: str(dtype) for col, dtype in df.schema.items()}
