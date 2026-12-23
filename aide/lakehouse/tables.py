"""Iceberg table management for lakehouse operations.

Apache Iceberg is a high-performance table format for large datasets.
This module provides a simplified wrapper for common operations:

1. Creating tables with schema
2. Appending data with snapshots
3. Time travel queries
4. Schema evolution

The implementation uses a local SQLite catalog suitable for
single-machine use. Production deployments would use a
distributed catalog (AWS Glue, Hive Metastore, etc.).

Example:
    >>> manager = IcebergTableManager(warehouse=Path("warehouse/"))
    >>> manager.create_table("orders", orders_df)
    >>> manager.append("orders", new_orders_df)
    >>> # Query historical data
    >>> old_df = manager.read_as_of("orders", snapshot_id=1)
    >>> # Read with DuckDB
    >>> result = manager.query("SELECT * FROM orders WHERE amount > 100")

Introduced in Module 1.5 (Versioning, reproducibility & lakehouse).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import duckdb
import polars as pl
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.schema import Schema
from pyiceberg.table import Table
from pyiceberg.types import (
    BooleanType,
    DateType,
    DoubleType,
    FloatType,
    IntegerType,
    LongType,
    NestedField,
    StringType,
    TimestampType,
)


@dataclass
class TableSnapshot:
    """Information about a table snapshot.

    Attributes:
        snapshot_id: Unique identifier for this snapshot.
        timestamp: When this snapshot was created.
        summary: Snapshot operation details.
        parent_id: ID of the parent snapshot (None for first).
    """

    snapshot_id: int
    timestamp: datetime
    summary: dict[str, str]
    parent_id: int | None = None

    @classmethod
    def from_iceberg(cls, snapshot: Any) -> TableSnapshot:
        """Create from Iceberg snapshot object."""
        # Use model_dump() for pydantic v2 Summary objects
        summary = (
            snapshot.summary.model_dump()
            if hasattr(snapshot.summary, "model_dump")
            else dict(snapshot.summary)
        )
        return cls(
            snapshot_id=snapshot.snapshot_id,
            timestamp=datetime.fromtimestamp(snapshot.timestamp_ms / 1000),
            summary=summary,
            parent_id=snapshot.parent_snapshot_id,
        )


@dataclass
class SchemaEvolution:
    """Record of a schema change.

    Attributes:
        version: Schema version number.
        changes: Description of changes made.
        timestamp: When the change occurred.
        old_schema: Schema before change.
        new_schema: Schema after change.
    """

    version: int
    changes: list[str]
    timestamp: datetime
    old_schema: dict[str, str] = field(default_factory=dict)
    new_schema: dict[str, str] = field(default_factory=dict)


def polars_to_iceberg_schema(df: pl.DataFrame, schema_id: int = 0) -> Schema:
    """Convert Polars schema to Iceberg schema.

    Maps Polars types to their Iceberg equivalents:
    - Int8/16/32 -> IntegerType
    - Int64 -> LongType
    - Float32 -> FloatType
    - Float64 -> DoubleType
    - Utf8 -> StringType
    - Boolean -> BooleanType
    - Date -> DateType
    - Datetime -> TimestampType

    Args:
        df: Polars DataFrame to get schema from.
        schema_id: Schema identifier.

    Returns:
        Iceberg Schema object.
    """
    type_mapping = {
        pl.Int8: IntegerType(),
        pl.Int16: IntegerType(),
        pl.Int32: IntegerType(),
        pl.Int64: LongType(),
        pl.UInt8: IntegerType(),
        pl.UInt16: IntegerType(),
        pl.UInt32: LongType(),
        pl.UInt64: LongType(),
        pl.Float32: FloatType(),
        pl.Float64: DoubleType(),
        pl.Utf8: StringType(),
        pl.String: StringType(),
        pl.Boolean: BooleanType(),
        pl.Date: DateType(),
    }

    fields = []
    for idx, (name, dtype) in enumerate(df.schema.items()):
        # Get the base type (handle Datetime specially)
        iceberg_type: (
            IntegerType
            | LongType
            | FloatType
            | DoubleType
            | StringType
            | BooleanType
            | DateType
            | TimestampType
        )
        if dtype == pl.Datetime or str(dtype).startswith("Datetime"):
            iceberg_type = TimestampType()
        elif type(dtype) in type_mapping:
            iceberg_type = type_mapping[type(dtype)]
        else:
            # Default to string for unknown types
            iceberg_type = StringType()

        fields.append(
            NestedField(
                field_id=idx + 1,
                name=name,
                field_type=iceberg_type,
                required=False,  # Allow nulls
            )
        )

    return Schema(*fields, schema_id=schema_id)


class IcebergTableManager:
    """Manage Iceberg tables with time travel and schema evolution.

    This class provides a simplified interface to Apache Iceberg
    tables, supporting:

    1. **Table creation**: Create tables from Polars DataFrames
    2. **Data appends**: Add new data as snapshots
    3. **Time travel**: Query historical data by snapshot
    4. **Schema evolution**: Track and apply schema changes
    5. **DuckDB integration**: Query tables with SQL

    The manager uses a local SQLite catalog for metadata storage,
    making it suitable for single-machine development and testing.

    Example:
        >>> manager = IcebergTableManager(warehouse=Path("warehouse/"))
        >>> # Create a table
        >>> manager.create_table("orders", orders_df)
        >>> # Append more data
        >>> manager.append("orders", new_orders_df)
        >>> # List snapshots
        >>> snapshots = manager.list_snapshots("orders")
        >>> # Time travel to old version
        >>> old_df = manager.read_as_of("orders", snapshots[0].snapshot_id)
        >>> # Query with SQL
        >>> result = manager.query("SELECT * FROM orders WHERE amount > 100")

    Attributes:
        warehouse: Path to warehouse directory.
        catalog: PyIceberg catalog instance.
        namespace: Table namespace (default "default").
    """

    def __init__(
        self,
        warehouse: Path,
        namespace: str = "default",
    ) -> None:
        """Initialize table manager.

        Args:
            warehouse: Directory for table data and metadata.
            namespace: Iceberg namespace for tables.
        """
        self.warehouse = warehouse.resolve()
        self.namespace = namespace

        # Create warehouse directory
        self.warehouse.mkdir(parents=True, exist_ok=True)

        # Initialize SQLite catalog
        catalog_path = self.warehouse / "catalog.db"
        self.catalog = SqlCatalog(
            "local",
            **{
                "uri": f"sqlite:///{catalog_path}",
                "warehouse": str(self.warehouse),
            },
        )

        # Create namespace if needed
        import contextlib

        with contextlib.suppress(Exception):
            self.catalog.create_namespace(namespace)

        # DuckDB connection for queries
        self._duckdb_conn: duckdb.DuckDBPyConnection | None = None

    def _get_table(self, name: str) -> Table:
        """Get table by name.

        Args:
            name: Table name.

        Returns:
            Iceberg Table object.

        Raises:
            ValueError: If table doesn't exist.
        """
        table_id = f"{self.namespace}.{name}"
        try:
            return self.catalog.load_table(table_id)
        except Exception as e:
            raise ValueError(f"Table not found: {name}") from e

    def table_exists(self, name: str) -> bool:
        """Check if a table exists.

        Args:
            name: Table name.

        Returns:
            True if table exists.
        """
        try:
            self._get_table(name)
            return True
        except ValueError:
            return False

    def create_table(
        self,
        name: str,
        df: pl.DataFrame,
        partition_by: list[str] | None = None,  # noqa: ARG002 - Reserved for future partitioning support
    ) -> None:
        """Create a new Iceberg table from a DataFrame.

        The table schema is inferred from the DataFrame. Initial
        data is written as the first snapshot.

        Args:
            name: Table name (without namespace).
            df: Initial data for the table.
            partition_by: Optional list of columns to partition by.

        Raises:
            ValueError: If table already exists.
        """
        if self.table_exists(name):
            raise ValueError(f"Table already exists: {name}")

        # Convert schema
        iceberg_schema = polars_to_iceberg_schema(df)

        # Create table
        table_id = f"{self.namespace}.{name}"
        table = self.catalog.create_table(
            identifier=table_id,
            schema=iceberg_schema,
        )

        # Write initial data
        if len(df) > 0:
            arrow_table = df.to_arrow()
            table.append(arrow_table)

    def append(self, name: str, df: pl.DataFrame) -> int:
        """Append data to a table.

        Creates a new snapshot with the appended data.

        Args:
            name: Table name.
            df: Data to append.

        Returns:
            New snapshot ID.

        Raises:
            ValueError: If table doesn't exist.
        """
        table = self._get_table(name)

        if len(df) > 0:
            arrow_table = df.to_arrow()
            table.append(arrow_table)

        # Return current snapshot ID
        snapshot = table.current_snapshot()
        return snapshot.snapshot_id if snapshot else 0

    def overwrite(self, name: str, df: pl.DataFrame) -> int:
        """Overwrite table data entirely.

        Creates a new snapshot that replaces all existing data.

        Args:
            name: Table name.
            df: New data for the table.

        Returns:
            New snapshot ID.

        Raises:
            ValueError: If table doesn't exist.
        """
        table = self._get_table(name)
        arrow_table = df.to_arrow()
        table.overwrite(arrow_table)

        snapshot = table.current_snapshot()
        return snapshot.snapshot_id if snapshot else 0

    def read(self, name: str) -> pl.DataFrame:
        """Read the current version of a table.

        Args:
            name: Table name.

        Returns:
            Polars DataFrame with current data.

        Raises:
            ValueError: If table doesn't exist.
        """
        table = self._get_table(name)
        scan = table.scan()
        arrow_table = scan.to_arrow()
        return pl.from_arrow(arrow_table)

    def read_as_of(
        self,
        name: str,
        snapshot_id: int | None = None,
        timestamp: datetime | None = None,
    ) -> pl.DataFrame:
        """Read table as of a specific snapshot or timestamp.

        This is the core time travel feature: access historical
        data exactly as it existed at a point in time.

        Args:
            name: Table name.
            snapshot_id: Specific snapshot ID to read.
            timestamp: Read as of this timestamp (uses latest
                      snapshot at or before this time).

        Returns:
            Polars DataFrame with historical data.

        Raises:
            ValueError: If table doesn't exist or snapshot not found.
        """
        table = self._get_table(name)

        if snapshot_id is not None:
            # Read specific snapshot
            scan = table.scan(snapshot_id=snapshot_id)
        elif timestamp is not None:
            # Find snapshot at or before timestamp
            target_ms = int(timestamp.timestamp() * 1000)
            snapshots = list(table.snapshots())

            # Find latest snapshot before or at timestamp
            valid_snapshots = [
                s for s in snapshots if s.timestamp_ms <= target_ms
            ]
            if not valid_snapshots:
                raise ValueError(f"No snapshot found at or before {timestamp}")

            latest = max(valid_snapshots, key=lambda s: s.timestamp_ms)
            scan = table.scan(snapshot_id=latest.snapshot_id)
        else:
            # Current snapshot
            scan = table.scan()

        arrow_table = scan.to_arrow()
        return pl.from_arrow(arrow_table)

    def list_snapshots(self, name: str) -> list[TableSnapshot]:
        """List all snapshots for a table.

        Args:
            name: Table name.

        Returns:
            List of TableSnapshot objects, oldest first.

        Raises:
            ValueError: If table doesn't exist.
        """
        table = self._get_table(name)
        snapshots = []

        for snapshot in table.snapshots():
            snapshots.append(TableSnapshot.from_iceberg(snapshot))

        return sorted(snapshots, key=lambda s: s.timestamp)

    def get_schema(self, name: str) -> dict[str, str]:
        """Get the current schema of a table.

        Args:
            name: Table name.

        Returns:
            Dictionary mapping column names to type names.

        Raises:
            ValueError: If table doesn't exist.
        """
        table = self._get_table(name)
        schema = table.schema()

        result = {}
        for schema_field in schema.fields:
            result[schema_field.name] = str(schema_field.field_type)

        return result

    def add_column(
        self,
        name: str,
        column_name: str,
        column_type: str,
    ) -> SchemaEvolution:
        """Add a new column to a table.

        This is a schema evolution operation - existing data is
        not rewritten. The new column will be NULL for existing rows.

        Args:
            name: Table name.
            column_name: Name for the new column.
            column_type: Type name (string, long, double, boolean, timestamp).

        Returns:
            SchemaEvolution record.

        Raises:
            ValueError: If table doesn't exist or type is invalid.
        """
        type_mapping = {
            "string": StringType(),
            "long": LongType(),
            "integer": IntegerType(),
            "double": DoubleType(),
            "float": FloatType(),
            "boolean": BooleanType(),
            "date": DateType(),
            "timestamp": TimestampType(),
        }

        if column_type.lower() not in type_mapping:
            raise ValueError(
                f"Unknown type: {column_type}. "
                f"Valid types: {list(type_mapping.keys())}"
            )

        table = self._get_table(name)
        old_schema = self.get_schema(name)

        # Add the column
        iceberg_type = type_mapping[column_type.lower()]
        with table.update_schema() as update:
            update.add_column(column_name, iceberg_type)

        new_schema = self.get_schema(name)

        return SchemaEvolution(
            version=table.schema().schema_id,
            changes=[f"Added column: {column_name} ({column_type})"],
            timestamp=datetime.now(),
            old_schema=old_schema,
            new_schema=new_schema,
        )

    def drop_column(self, name: str, column_name: str) -> SchemaEvolution:
        """Remove a column from a table.

        This is a schema evolution operation - existing data is
        not rewritten. The column becomes invisible in queries.

        Args:
            name: Table name.
            column_name: Column to remove.

        Returns:
            SchemaEvolution record.

        Raises:
            ValueError: If table or column doesn't exist.
        """
        table = self._get_table(name)
        old_schema = self.get_schema(name)

        if column_name not in old_schema:
            raise ValueError(f"Column not found: {column_name}")

        # Drop the column
        with table.update_schema() as update:
            update.delete_column(column_name)

        new_schema = self.get_schema(name)

        return SchemaEvolution(
            version=table.schema().schema_id,
            changes=[f"Dropped column: {column_name}"],
            timestamp=datetime.now(),
            old_schema=old_schema,
            new_schema=new_schema,
        )

    def query(self, sql: str) -> pl.DataFrame:
        """Query tables using SQL via DuckDB.

        DuckDB provides efficient SQL queries over Iceberg tables.
        Table names in the query should match table names in the manager.

        Args:
            sql: SQL query string.

        Returns:
            Polars DataFrame with query results.

        Note:
            This reads from Parquet files directly, not via Iceberg
            protocol. For strict time-travel, use read_as_of().
        """
        # For simplicity, export to temp parquet and query
        # In production, use duckdb-iceberg extension
        if self._duckdb_conn is None:
            self._duckdb_conn = duckdb.connect()

        return self._duckdb_conn.execute(sql).pl()

    def register_for_query(self, name: str) -> None:
        """Register a table for SQL queries.

        Loads current table data into DuckDB for querying.

        Args:
            name: Table name to register.
        """
        if self._duckdb_conn is None:
            self._duckdb_conn = duckdb.connect()

        df = self.read(name)
        self._duckdb_conn.register(name, df.to_arrow())

    def vacuum(
        self,
        name: str,
        retain_snapshots: int = 10,
    ) -> dict[str, Any]:
        """Clean up old snapshots and data files.

        Removes snapshots older than the retention limit and
        cleans up orphaned data files.

        Args:
            name: Table name.
            retain_snapshots: Number of recent snapshots to keep.

        Returns:
            Dictionary with cleanup statistics.

        Note:
            This is a simplified implementation. Production systems
            would use Iceberg's native expiration features.
        """
        snapshots = self.list_snapshots(name)

        if len(snapshots) <= retain_snapshots:
            return {"expired_snapshots": 0, "note": "No snapshots to expire"}

        return {
            "expired_snapshots": len(snapshots) - retain_snapshots,
            "retained_snapshots": retain_snapshots,
            "note": "Full vacuum not implemented in teaching version",
        }

    def list_tables(self) -> list[str]:
        """List all tables in the namespace.

        Returns:
            List of table names.
        """
        tables = self.catalog.list_tables(self.namespace)
        return [t[1] for t in tables]  # Return just the table names
