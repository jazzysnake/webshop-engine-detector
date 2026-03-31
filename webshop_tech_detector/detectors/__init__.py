"""Detector framework, metadata, and configured registry exports."""

from webshop_tech_detector.detectors.asset import AssetHostDetector, AssetPathDetector
from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.detectors.cookie import CookieNameDetector
from webshop_tech_detector.detectors.dom import DomSelectorDetector
from webshop_tech_detector.detectors.header import HeaderContainsDetector
from webshop_tech_detector.detectors.meta_tag import MetaTagDetector, MetaTagRule
from webshop_tech_detector.detectors.metadata import (
    DETECTOR_ENGINES,
    DETECTOR_METADATA,
    DETECTOR_TYPES,
    DetectorMetadata,
)
from webshop_tech_detector.detectors.regex_scope import RegexScopeDetector
from webshop_tech_detector.detectors.registry import DETECTORS, DETECTORS_BY_ID

__all__ = [
    "AssetHostDetector",
    "AssetPathDetector",
    "CookieNameDetector",
    "DETECTORS",
    "DETECTORS_BY_ID",
    "DETECTOR_ENGINES",
    "DETECTOR_METADATA",
    "DETECTOR_TYPES",
    "Detector",
    "DetectorMetadata",
    "DomSelectorDetector",
    "HeaderContainsDetector",
    "MetaTagDetector",
    "MetaTagRule",
    "RegexScopeDetector",
]
