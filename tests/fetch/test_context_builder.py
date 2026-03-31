from pathlib import Path
from typing import cast

from bs4 import BeautifulSoup

from webshop_tech_detector.fetch.context_builder import build_detection_context
from webshop_tech_detector.models import FetchResult, ScanTarget


def test_build_detection_context_extracts_normalized_fetch_signals() -> None:
    fixture_path = Path(__file__).with_name("fixtures") / "homepage.html"
    html = fixture_path.read_text(encoding="utf-8")
    result = FetchResult(
        target=ScanTarget("example.com"),
        requested_url="https://example.com",
        final_url="https://www.example.com/storefront/",
        status_code=200,
        headers={"Server": "cloudflare", "X-Powered-By": "Express  "},
        cookies={"_shopify_y": " cookie-value ", "sessionid": "abc123"},
        body=html,
    )

    context = build_detection_context(result)

    assert context.headers == {"server": "cloudflare", "x-powered-by": "Express"}
    assert context.cookies == {"_shopify_y": "cookie-value", "sessionid": "abc123"}
    assert context.inline_js == (
        'window.Shopify = { shop: "example" };',
        'var wc_add_to_cart_params = { ajax_url: "/cart" };',
    )
    assert context.script_srcs == ("https://www.example.com/cdn/shop/t/12/assets/app.js",)
    assert context.link_hrefs == (
        "https://cdn.example.com",
        "https://www.example.com/assets/theme.css?v=1",
    )
    assert context.meta_tags == (
        {"charset": "utf-8"},
        {"name": "generator", "content": "Shopify"},
        {"property": "og:site_name", "content": "Example Store"},
    )
    assert context.dom is not None
    dom = cast(BeautifulSoup, context.dom)
    assert dom.find("div", id="app")["data-platform"] == "shopify"


def test_build_detection_context_handles_missing_html_body() -> None:
    result = FetchResult(
        target=ScanTarget("example.com"),
        requested_url="https://example.com",
        status_code=500,
        headers={"Server": "nginx"},
        body=None,
    )

    context = build_detection_context(result)

    assert context.headers == {"server": "nginx"}
    assert context.cookies == {}
    assert context.inline_js == ()
    assert context.script_srcs == ()
    assert context.link_hrefs == ()
    assert context.meta_tags == ()
    assert context.dom is None
