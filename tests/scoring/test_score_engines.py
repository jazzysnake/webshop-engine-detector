from webshop_tech_detector.models import DetectorId, Engine, ScoringPolicy
from webshop_tech_detector.scoring.score_engines import score_engines


def test_score_engines_applies_weights_and_combo_bonus_before_normalization() -> None:
    policy = ScoringPolicy(
        detector_weights={
            DetectorId.SHOPIFY_META_TAG: 4,
            DetectorId.SHOPIFY_SCRIPT_TAG: 3,
            DetectorId.WOOCOMMERCE_META_TAG: 2,
        },
        combo_bonuses={frozenset({DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}): 1.5},
        max_scores={
            Engine.UNAS: 10,
            Engine.SHOPRENTER: 10,
            Engine.SHOPIFY: 10,
            Engine.OPENCART: 10,
            Engine.WOOCOMMERCE: 8,
        },
    )

    scores = score_engines(
        [DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG, DetectorId.WOOCOMMERCE_META_TAG],
        policy,
    )

    scores_by_engine = {score.engine: score for score in scores}
    shopify_score = scores_by_engine[Engine.SHOPIFY]
    woocommerce_score = scores_by_engine[Engine.WOOCOMMERCE]

    assert shopify_score.fired_detector_ids == frozenset(
        {DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}
    )
    assert shopify_score.raw_score == 8.5
    assert shopify_score.normalized_score == 0.85
    assert woocommerce_score.raw_score == 2.0
    assert woocommerce_score.normalized_score == 0.25


def test_score_engines_deduplicates_repeated_detector_ids() -> None:
    policy = ScoringPolicy(
        detector_weights={DetectorId.SHOPIFY_META_TAG: 4},
        combo_bonuses={},
        max_scores={engine: 10 for engine in Engine},
    )

    scores = score_engines(
        [DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_META_TAG],
        policy,
    )

    shopify_score = next(score for score in scores if score.engine is Engine.SHOPIFY)

    assert shopify_score.fired_detector_ids == frozenset({DetectorId.SHOPIFY_META_TAG})
    assert shopify_score.raw_score == 4.0
    assert shopify_score.normalized_score == 0.4


def test_score_engines_returns_one_score_for_every_engine() -> None:
    policy = ScoringPolicy(
        detector_weights={DetectorId.UNAS_COOKIE: 3},
        combo_bonuses={},
        max_scores={engine: 10 for engine in Engine},
    )

    scores = score_engines([DetectorId.UNAS_COOKIE], policy)

    assert [score.engine for score in scores] == list(Engine)
    assert next(score for score in scores if score.engine is Engine.UNAS).normalized_score == 0.3
    assert all(score.raw_score == 0.0 for score in scores if score.engine is not Engine.UNAS)
