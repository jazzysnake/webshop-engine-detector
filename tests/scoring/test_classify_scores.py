from webshop_tech_detector.models import ClassificationPolicy, Engine, EngineScore
from webshop_tech_detector.scoring.classify_scores import classify_scores


def _score(engine: Engine, normalized_score: float, raw_score: float) -> EngineScore:
    return EngineScore(engine=engine, raw_score=raw_score, normalized_score=normalized_score)


def test_classify_scores_returns_valid_top_engine_when_threshold_and_margin_pass() -> None:
    result = classify_scores(
        [
            _score(Engine.WOOCOMMERCE, 0.55, 5.5),
            _score(Engine.SHOPIFY, 0.82, 8.2),
            _score(Engine.UNAS, 0.10, 1.0),
        ],
        ClassificationPolicy(threshold=0.7, min_margin=0.2),
    )

    assert result.is_valid is True
    assert result.engine is Engine.SHOPIFY
    assert [score.engine for score in result.scores] == [Engine.SHOPIFY, Engine.WOOCOMMERCE, Engine.UNAS]


def test_classify_scores_returns_invalid_when_threshold_fails() -> None:
    result = classify_scores(
        [_score(Engine.SHOPIFY, 0.49, 4.9), _score(Engine.WOOCOMMERCE, 0.20, 2.0)],
        ClassificationPolicy(threshold=0.5, min_margin=0.1),
    )

    assert result.is_valid is False
    assert result.engine is None
    assert [score.engine for score in result.scores] == [Engine.SHOPIFY, Engine.WOOCOMMERCE]


def test_classify_scores_returns_invalid_when_margin_fails() -> None:
    result = classify_scores(
        [_score(Engine.SHOPIFY, 0.72, 7.2), _score(Engine.WOOCOMMERCE, 0.70, 7.0)],
        ClassificationPolicy(threshold=0.6, min_margin=0.05),
    )

    assert result.is_valid is False
    assert result.engine is None


def test_classify_scores_handles_tie_as_invalid_and_keeps_sorted_scores() -> None:
    result = classify_scores(
        [_score(Engine.SHOPIFY, 0.8, 8.0), _score(Engine.WOOCOMMERCE, 0.8, 8.0)],
        ClassificationPolicy(threshold=0.7, min_margin=0.01),
    )

    assert result.is_valid is False
    assert result.engine is None
    assert [score.normalized_score for score in result.scores] == [0.8, 0.8]
