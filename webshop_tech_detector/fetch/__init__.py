"""Fetch-layer package scaffold."""

from webshop_tech_detector.fetch.client import FetchClient, normalize_target_url
from webshop_tech_detector.fetch.context_builder import build_detection_context

__all__ = ["FetchClient", "build_detection_context", "normalize_target_url"]
