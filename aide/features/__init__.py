"""Feature engineering and training data preparation for ML/AI.

This package provides tools for creating high-quality training datasets:
- Point-in-time joins: Prevent temporal leakage in feature creation
- Label quality: Measure inter-annotator agreement (Cohen's Kappa)
- Class balance: Analyze and report class distribution
- SFT builder: Create supervised fine-tuning datasets
- DPO builder: Create preference pair datasets

Introduced in Module 2.1 (Features & Training Data).
"""

from aide.features.labels import (
    LabelQualityReport,
    cohens_kappa,
    compute_label_distribution,
    compute_label_quality,
    fleiss_kappa,
)
from aide.features.pit_join import (
    PointInTimeJoin,
    PointInTimeJoinConfig,
    point_in_time_join,
)
from aide.features.training_data import (
    DPOExample,
    DPOExport,
    SFTExample,
    SFTExport,
    TrainingDataBuilder,
    TrainingDataConfig,
    TrainingDataValidation,
)

__all__ = [
    # Point-in-time joins
    "PointInTimeJoin",
    "PointInTimeJoinConfig",
    "point_in_time_join",
    # Label quality
    "cohens_kappa",
    "fleiss_kappa",
    "compute_label_quality",
    "compute_label_distribution",
    "LabelQualityReport",
    # Training data
    "SFTExample",
    "SFTExport",
    "DPOExample",
    "DPOExport",
    "TrainingDataBuilder",
    "TrainingDataConfig",
    "TrainingDataValidation",
]
