"""Point-in-time joins for temporal feature engineering.

Point-in-time (PIT) joins prevent temporal leakage by ensuring that
features are computed using only data that was available at the time
of prediction. Without PIT joins, you risk "looking into the future"
during training, which leads to overly optimistic metrics that don't
hold in production.

Example failure story:
    A support ticket classifier was trained with features like
    "average resolution time for this customer". The feature was
    computed using all historical data, including tickets resolved
    AFTER the ticket being classified. In production, accuracy
    dropped from 94% to 71% because the model couldn't use future
    information.

Introduced in Module 2.1 (Features & Training Data).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import polars as pl


@dataclass
class PointInTimeJoinConfig:
    """Configuration for a point-in-time join.

    Attributes:
        entity_col: Column identifying the entity (e.g., customer_id).
        time_col: Column with the timestamp for the left (event) table.
        feature_time_col: Column with the timestamp for the right (feature) table.
        max_lookback: Maximum time to look back for features (None = unlimited).
        require_exact_match: If True, require exact entity match (default True).
    """

    entity_col: str
    time_col: str
    feature_time_col: str
    max_lookback: timedelta | None = None
    require_exact_match: bool = True


class PointInTimeJoin:
    """Performs point-in-time joins to prevent temporal leakage.

    A point-in-time join retrieves the most recent feature values that
    were available at the time of each event. This ensures that training
    data only uses information that would have been available in production.

    Example:
        >>> events = pl.DataFrame({
        ...     "ticket_id": ["T1", "T2"],
        ...     "customer_id": ["C1", "C1"],
        ...     "created_at": [datetime(2024, 1, 15), datetime(2024, 2, 20)],
        ... })
        >>> features = pl.DataFrame({
        ...     "customer_id": ["C1", "C1", "C1"],
        ...     "computed_at": [datetime(2024, 1, 1), datetime(2024, 1, 10), datetime(2024, 2, 1)],
        ...     "avg_resolution_hours": [24.5, 20.3, 18.1],
        ... })
        >>> pit = PointInTimeJoin(PointInTimeJoinConfig(
        ...     entity_col="customer_id",
        ...     time_col="created_at",
        ...     feature_time_col="computed_at",
        ... ))
        >>> result = pit.join(events, features)
        >>> # T1 (Jan 15) gets features from Jan 10 (most recent before Jan 15)
        >>> # T2 (Feb 20) gets features from Feb 1 (most recent before Feb 20)
    """

    def __init__(self, config: PointInTimeJoinConfig) -> None:
        """Initialize the point-in-time join.

        Args:
            config: Configuration for the join.
        """
        self.config = config

    def join(
        self,
        events: pl.DataFrame,
        features: pl.DataFrame,
        feature_cols: list[str] | None = None,
    ) -> pl.DataFrame:
        """Perform a point-in-time join.

        For each row in events, finds the most recent feature row where:
        - entity matches (exact match on entity_col)
        - feature_time_col <= time_col (feature computed before event)
        - If max_lookback is set, feature_time_col >= time_col - max_lookback

        Args:
            events: DataFrame with events (left side of join).
            features: DataFrame with features (right side of join).
            feature_cols: Columns to include from features (default: all except
                entity_col and feature_time_col).

        Returns:
            Events DataFrame with feature columns added.

        Raises:
            ValueError: If required columns are missing.
        """
        entity_col = self.config.entity_col
        time_col = self.config.time_col
        feature_time_col = self.config.feature_time_col

        # Validate columns exist
        self._validate_columns(events, features)

        # Determine which feature columns to include
        if feature_cols is None:
            exclude_cols = {entity_col, feature_time_col}
            feature_cols = [c for c in features.columns if c not in exclude_cols]

        # Rename feature time column to avoid collision
        features_renamed = features.rename({feature_time_col: "_feature_time"})

        # Cross join to get all combinations
        # Then filter to valid point-in-time matches
        events_with_key = events.with_row_index("_event_idx")

        # Join on entity
        joined = events_with_key.join(
            features_renamed,
            on=entity_col,
            how="left",
        )

        # Filter: feature time must be <= event time
        joined = joined.filter(pl.col("_feature_time") <= pl.col(time_col))

        # Filter: respect max lookback if set
        if self.config.max_lookback is not None:
            lookback_micros = int(self.config.max_lookback.total_seconds() * 1_000_000)
            joined = joined.filter(
                pl.col(time_col).cast(pl.Datetime).dt.timestamp("us")
                - pl.col("_feature_time").cast(pl.Datetime).dt.timestamp("us")
                <= lookback_micros
            )

        # Keep only the most recent feature row per event
        result = (
            joined.sort("_feature_time", descending=True)
            .group_by("_event_idx")
            .agg(
                [
                    pl.col(time_col).first(),
                    pl.col(entity_col).first(),
                    pl.col("_feature_time").first(),
                ]
                + [pl.col(c).first() for c in feature_cols]
                + [pl.col(c).first() for c in events.columns if c not in [time_col, entity_col]]
            )
            .sort("_event_idx")
        )

        # Rejoin with original events to include rows with no feature match
        events_indexed = events.with_row_index("_event_idx")

        # Get all columns from result that came from features
        result_feature_cols = [c for c in result.columns if c in feature_cols or c == "_feature_time"]

        final = events_indexed.join(
            result.select(["_event_idx"] + result_feature_cols),
            on="_event_idx",
            how="left",
        ).drop("_event_idx")

        # Rename _feature_time back
        if "_feature_time" in final.columns:
            final = final.rename({"_feature_time": f"{feature_time_col}_matched"})

        return final

    def _validate_columns(
        self,
        events: pl.DataFrame,
        features: pl.DataFrame,
    ) -> None:
        """Validate that required columns exist."""
        entity_col = self.config.entity_col
        time_col = self.config.time_col
        feature_time_col = self.config.feature_time_col

        if entity_col not in events.columns:
            raise ValueError(f"Entity column '{entity_col}' not in events DataFrame")
        if time_col not in events.columns:
            raise ValueError(f"Time column '{time_col}' not in events DataFrame")
        if entity_col not in features.columns:
            raise ValueError(f"Entity column '{entity_col}' not in features DataFrame")
        if feature_time_col not in features.columns:
            raise ValueError(f"Feature time column '{feature_time_col}' not in features DataFrame")

    def validate_no_leakage(
        self,
        result: pl.DataFrame,
        time_col: str,
        feature_time_matched_col: str,
    ) -> dict[str, Any]:
        """Validate that no temporal leakage occurred.

        Checks that all matched feature times are <= event times.

        Args:
            result: Result of point-in-time join.
            time_col: Column with event timestamps.
            feature_time_matched_col: Column with matched feature timestamps.

        Returns:
            Validation result with 'valid' and details.
        """
        # Filter to rows with feature matches
        with_matches = result.filter(pl.col(feature_time_matched_col).is_not_null())

        if len(with_matches) == 0:
            return {
                "valid": True,
                "total_rows": len(result),
                "matched_rows": 0,
                "unmatched_rows": len(result),
                "leakage_rows": 0,
            }

        # Check for any rows where feature time > event time
        leakage = with_matches.filter(
            pl.col(feature_time_matched_col) > pl.col(time_col)
        )

        return {
            "valid": len(leakage) == 0,
            "total_rows": len(result),
            "matched_rows": len(with_matches),
            "unmatched_rows": len(result) - len(with_matches),
            "leakage_rows": len(leakage),
            "leakage_examples": leakage.head(5).to_dicts() if len(leakage) > 0 else [],
        }


def point_in_time_join(
    events: pl.DataFrame,
    features: pl.DataFrame,
    entity_col: str,
    time_col: str,
    feature_time_col: str,
    max_lookback: timedelta | None = None,
    feature_cols: list[str] | None = None,
) -> pl.DataFrame:
    """Convenience function for point-in-time joins.

    Args:
        events: DataFrame with events.
        features: DataFrame with features.
        entity_col: Column identifying the entity.
        time_col: Column with event timestamps.
        feature_time_col: Column with feature computation timestamps.
        max_lookback: Maximum time to look back for features.
        feature_cols: Columns to include from features.

    Returns:
        Events with feature columns added via point-in-time join.

    Example:
        >>> result = point_in_time_join(
        ...     events=tickets,
        ...     features=customer_features,
        ...     entity_col="customer_id",
        ...     time_col="created_at",
        ...     feature_time_col="computed_at",
        ...     max_lookback=timedelta(days=30),
        ... )
    """
    config = PointInTimeJoinConfig(
        entity_col=entity_col,
        time_col=time_col,
        feature_time_col=feature_time_col,
        max_lookback=max_lookback,
    )
    pit = PointInTimeJoin(config)
    return pit.join(events, features, feature_cols)
