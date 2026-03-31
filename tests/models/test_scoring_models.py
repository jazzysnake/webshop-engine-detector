import pytest

from webshop_tech_detector.models import (
    ClassificationPolicy,
    ClassificationResult,
    DetectorId,
    Engine,
    EngineScore,
    ScoringPolicy,
)


def test_scoring_policy_normalizes_keys_and_validates_positive_max_scores() -> None:
    policy = ScoringPolicy(
        detector_weights={"shopify.meta_tag": 3},
        combo_bonuses={frozenset({"shopify.meta_tag", "shopify.script_tag"}): 1.5},
        max_scores={"shopify": 10},
    )

    assert policy.detector_weights[DetectorId.SHOPIFY_META_TAG] == 3.0
    assert policy.combo_bonuses[frozenset({DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG})] == 1.5
    assert policy.max_scores[Engine.SHOPIFY] == 10.0


def test_scoring_policy_rejects_non_positive_max_scores() -> None:
    with pytest.raises(ValueError, match="max_scores"):
        ScoringPolicy(max_scores={Engine.SHOPIFY: 0})


def test_classification_policy_rejects_out_of_range_values() -> None:
    with pytest.raises(ValueError, match="threshold"):
        ClassificationPolicy(threshold=1.1, min_margin=0.1)

    with pytest.raises(ValueError, match="min_margin"):
        ClassificationPolicy(threshold=0.5, min_margin=-0.1)


def test_engine_score_freezes_fired_detector_ids_into_frozenset() -> None:
    score = EngineScore(
        engine=Engine.SHOPIFY,
        fired_detector_ids={"shopify.meta_tag", DetectorId.SHOPIFY_SCRIPT_TAG},
        raw_score=5,
        normalized_score=0.5,
    )

    assert score.fired_detector_ids == frozenset(
        {DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}
    )
    assert score.matched is True


def test_classification_result_sorts_scores_and_requires_consistent_valid_engine() -> None:
    shopify = EngineScore(
        engine=Engine.SHOPIFY,
        fired_detector_ids={DetectorId.SHOPIFY_META_TAG},
        raw_score=8,
        normalized_score=0.8,
    )
    woocommerce = EngineScore(
        engine=Engine.WOOCOMMERCE,
        fired_detector_ids={DetectorId.WOOCOMMERCE_META_TAG},
        raw_score=6,
        normalized_score=0.6,
    )

    result = ClassificationResult(
        engine=Engine.SHOPIFY,
        is_valid=True,
        scores=(woocommerce, shopify),
    )

    assert result.scores == (shopify, woocommerce)
    assert result.top_score is shopify


def test_classification_result_rejects_invalid_result_with_engine() -> None:
    with pytest.raises(ValueError, match="must be None"):
        ClassificationResult(engine=Engine.SHOPIFY, is_valid=False, scores=())
