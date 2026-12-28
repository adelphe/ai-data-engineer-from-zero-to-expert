"""Label quality metrics for ML training data.

When humans label data for ML, they often disagree. Understanding the
level of agreement tells you how consistent (and thus reliable) your
labels are. Poor label quality leads to poor model performance - you
can't train a model to do something humans can't consistently agree on.

Key metrics:
- Cohen's Kappa: Agreement between two raters, corrected for chance
- Fleiss' Kappa: Agreement among multiple raters
- Class distribution: Balance of labels

Introduced in Module 2.1 (Features & Training Data).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import polars as pl


def cohens_kappa(
    rater1: list[Any],
    rater2: list[Any],
) -> float:
    """Compute Cohen's Kappa for two raters.

    Cohen's Kappa measures inter-rater agreement, accounting for the
    possibility of agreement occurring by chance. It ranges from -1 to 1:
    - 1.0: Perfect agreement
    - 0.0: Agreement no better than chance
    - <0: Agreement worse than chance (systematic disagreement)

    Interpretation guidelines (Landis & Koch, 1977):
    - 0.0-0.20: Slight agreement
    - 0.21-0.40: Fair agreement
    - 0.41-0.60: Moderate agreement
    - 0.61-0.80: Substantial agreement
    - 0.81-1.00: Almost perfect agreement

    Args:
        rater1: Labels from first rater.
        rater2: Labels from second rater.

    Returns:
        Cohen's Kappa coefficient.

    Raises:
        ValueError: If the lists have different lengths.

    Example:
        >>> labels_alice = ["spam", "spam", "ham", "ham", "spam"]
        >>> labels_bob = ["spam", "spam", "ham", "spam", "spam"]
        >>> kappa = cohens_kappa(labels_alice, labels_bob)
        >>> # ~0.615 (substantial agreement)
    """
    if len(rater1) != len(rater2):
        raise ValueError(f"Raters have different lengths: {len(rater1)} vs {len(rater2)}")

    n = len(rater1)
    if n == 0:
        return 0.0

    # Build confusion matrix
    labels = sorted(set(rater1) | set(rater2))
    label_to_idx = {label: i for i, label in enumerate(labels)}
    k = len(labels)

    matrix = np.zeros((k, k), dtype=int)
    for r1, r2 in zip(rater1, rater2):
        matrix[label_to_idx[r1], label_to_idx[r2]] += 1

    # Observed agreement: proportion of items both raters agree on
    p_observed = np.trace(matrix) / n

    # Expected agreement by chance
    # (probability both raters choose each label by chance)
    row_sums = matrix.sum(axis=1) / n  # P(rater1 chooses each label)
    col_sums = matrix.sum(axis=0) / n  # P(rater2 chooses each label)
    p_expected = np.sum(row_sums * col_sums)

    # Cohen's Kappa formula
    if p_expected == 1.0:
        return 1.0  # Perfect agreement or single class
    return (p_observed - p_expected) / (1 - p_expected)


def fleiss_kappa(
    ratings_matrix: list[list[int]],
) -> float:
    """Compute Fleiss' Kappa for multiple raters.

    Fleiss' Kappa extends Cohen's Kappa to any number of raters. Each
    item is rated by multiple raters, but different items may be rated
    by different raters.

    The input is a matrix where:
    - Each row is an item (data point)
    - Each column is a category
    - Each cell contains the number of raters who assigned that category

    Args:
        ratings_matrix: Matrix of shape (n_items, n_categories) where
            each cell is the count of raters who assigned that category.
            Each row should sum to the same number (number of raters).

    Returns:
        Fleiss' Kappa coefficient.

    Example:
        >>> # 4 items rated by 3 raters each into 2 categories
        >>> # Item 1: 3 raters said "spam", 0 said "ham"
        >>> # Item 2: 2 raters said "spam", 1 said "ham"
        >>> # Item 3: 1 rater said "spam", 2 said "ham"
        >>> # Item 4: 0 raters said "spam", 3 said "ham"
        >>> matrix = [[3, 0], [2, 1], [1, 2], [0, 3]]
        >>> kappa = fleiss_kappa(matrix)
    """
    matrix = np.array(ratings_matrix)
    n_items, n_categories = matrix.shape

    if n_items == 0 or n_categories == 0:
        return 0.0

    n_raters = matrix.sum(axis=1)[0]  # Assume all rows have same number of raters

    # Proportion of all assignments that went to each category
    p_j = matrix.sum(axis=0) / (n_items * n_raters)

    # For each item, compute the proportion of agreeing pairs
    # P_i = (1 / n(n-1)) * sum_j(n_ij * (n_ij - 1))
    p_i = np.zeros(n_items)
    for i in range(n_items):
        agreements = 0
        for j in range(n_categories):
            n_ij = matrix[i, j]
            agreements += n_ij * (n_ij - 1)
        p_i[i] = agreements / (n_raters * (n_raters - 1)) if n_raters > 1 else 0

    # Overall observed agreement
    p_bar = np.mean(p_i)

    # Expected agreement by chance
    p_e = np.sum(p_j ** 2)

    # Fleiss' Kappa
    if p_e == 1.0:
        return 1.0
    return (p_bar - p_e) / (1 - p_e)


def compute_label_distribution(
    labels: list[Any] | pl.Series,
) -> dict[str, Any]:
    """Compute class distribution statistics.

    Understanding class balance is crucial for ML:
    - Imbalanced classes can bias models toward majority class
    - Severe imbalance may require sampling strategies or class weights
    - Distribution changes between train/test indicate potential issues

    Args:
        labels: List or Series of labels.

    Returns:
        Dictionary with:
        - counts: Count per class
        - proportions: Proportion per class
        - n_classes: Number of unique classes
        - majority_class: Most common class
        - minority_class: Least common class
        - imbalance_ratio: Ratio of majority to minority class
        - is_balanced: True if imbalance_ratio < 3

    Example:
        >>> labels = ["spam"] * 90 + ["ham"] * 10
        >>> dist = compute_label_distribution(labels)
        >>> dist["imbalance_ratio"]  # 9.0 (severely imbalanced)
    """
    if isinstance(labels, pl.Series):
        labels = labels.to_list()

    if len(labels) == 0:
        return {
            "counts": {},
            "proportions": {},
            "n_classes": 0,
            "majority_class": None,
            "minority_class": None,
            "imbalance_ratio": 1.0,
            "is_balanced": True,
        }

    # Count occurrences
    counts: dict[Any, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1

    total = len(labels)
    proportions = {k: v / total for k, v in counts.items()}

    # Find majority and minority
    sorted_by_count = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    majority_class = sorted_by_count[0][0]
    minority_class = sorted_by_count[-1][0]

    majority_count = counts[majority_class]
    minority_count = counts[minority_class]

    imbalance_ratio = majority_count / minority_count if minority_count > 0 else float("inf")

    return {
        "counts": counts,
        "proportions": proportions,
        "n_classes": len(counts),
        "majority_class": majority_class,
        "minority_class": minority_class,
        "imbalance_ratio": imbalance_ratio,
        "is_balanced": imbalance_ratio < 3.0,
    }


@dataclass
class LabelQualityReport:
    """Report summarizing label quality for a dataset.

    Attributes:
        n_items: Number of labeled items.
        n_raters: Number of raters.
        rater_names: Names of the raters.
        cohens_kappa_pairs: Kappa for each pair of raters.
        average_kappa: Average kappa across all pairs.
        distribution: Class distribution statistics.
        agreement_interpretation: Human-readable interpretation.
        issues: List of potential quality issues.
    """

    n_items: int
    n_raters: int
    rater_names: list[str]
    cohens_kappa_pairs: dict[tuple[str, str], float]
    average_kappa: float
    distribution: dict[str, Any]
    agreement_interpretation: str
    issues: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "n_items": self.n_items,
            "n_raters": self.n_raters,
            "rater_names": self.rater_names,
            "cohens_kappa_pairs": {
                f"{k[0]}_vs_{k[1]}": v for k, v in self.cohens_kappa_pairs.items()
            },
            "average_kappa": self.average_kappa,
            "distribution": self.distribution,
            "agreement_interpretation": self.agreement_interpretation,
            "issues": self.issues,
        }


def _interpret_kappa(kappa: float) -> str:
    """Interpret Cohen's Kappa value."""
    if kappa < 0:
        return "worse than chance"
    elif kappa < 0.2:
        return "slight"
    elif kappa < 0.4:
        return "fair"
    elif kappa < 0.6:
        return "moderate"
    elif kappa < 0.8:
        return "substantial"
    else:
        return "almost perfect"


def compute_label_quality(
    df: pl.DataFrame,
    rater_columns: list[str],
    item_col: str | None = None,
) -> LabelQualityReport:
    """Compute comprehensive label quality metrics.

    Analyzes agreement between multiple raters and identifies potential
    quality issues in the labeled data.

    Args:
        df: DataFrame with rater labels.
        rater_columns: Columns containing labels from each rater.
        item_col: Optional column identifying items (for reporting).

    Returns:
        LabelQualityReport with detailed quality metrics.

    Example:
        >>> df = pl.DataFrame({
        ...     "ticket_id": ["T1", "T2", "T3", "T4"],
        ...     "alice": ["spam", "spam", "ham", "ham"],
        ...     "bob": ["spam", "spam", "ham", "spam"],
        ...     "carol": ["spam", "spam", "spam", "ham"],
        ... })
        >>> report = compute_label_quality(df, ["alice", "bob", "carol"])
    """
    n_items = len(df)
    n_raters = len(rater_columns)

    # Compute pairwise Cohen's Kappa
    kappa_pairs: dict[tuple[str, str], float] = {}
    kappas: list[float] = []

    for i, rater1 in enumerate(rater_columns):
        for rater2 in rater_columns[i + 1 :]:
            labels1 = df[rater1].to_list()
            labels2 = df[rater2].to_list()
            kappa = cohens_kappa(labels1, labels2)
            kappa_pairs[(rater1, rater2)] = kappa
            kappas.append(kappa)

    average_kappa = np.mean(kappas) if kappas else 0.0

    # Get consensus labels (majority vote) for distribution
    all_labels = []
    for col in rater_columns:
        all_labels.extend(df[col].to_list())

    distribution = compute_label_distribution(all_labels)

    # Identify issues
    issues = []

    if average_kappa < 0.4:
        issues.append(
            f"Low inter-rater agreement (κ={average_kappa:.2f}). "
            "Consider clearer labeling guidelines or more rater training."
        )

    if distribution["imbalance_ratio"] > 10:
        issues.append(
            f"Severe class imbalance ({distribution['imbalance_ratio']:.1f}:1). "
            "Consider oversampling, undersampling, or class weights."
        )

    # Check for rater outliers (one rater systematically different)
    if n_raters >= 3:
        for rater in rater_columns:
            rater_kappas = [
                v
                for (r1, r2), v in kappa_pairs.items()
                if rater in (r1, r2)
            ]
            if rater_kappas and np.mean(rater_kappas) < average_kappa - 0.2:
                issues.append(
                    f"Rater '{rater}' shows lower agreement with others. "
                    "Consider reviewing their labels."
                )

    return LabelQualityReport(
        n_items=n_items,
        n_raters=n_raters,
        rater_names=rater_columns,
        cohens_kappa_pairs=kappa_pairs,
        average_kappa=average_kappa,
        distribution=distribution,
        agreement_interpretation=_interpret_kappa(average_kappa),
        issues=issues,
    )
