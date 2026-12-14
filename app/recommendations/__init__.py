"""EnergiSense recommendations package.

Public API:
    generate_recommendations(df, anomalies, prediction) -> dict
"""

from .engine import generate_recommendations

__all__ = ["generate_recommendations"]
