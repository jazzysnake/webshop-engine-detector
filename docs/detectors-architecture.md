# Detectors Architecture

## Goal

Define a normalized detector taxonomy for the webshop engine detector CLI so signals can be modeled consistently across all supported engines.

The taxonomy is homepage-oriented and designed for a reusable detector framework rather than bespoke per-engine classes.

## Design Decisions

1. `backend_identity` stays as a separate top-level detector type.
2. Detectors should be implemented as reusable generic matcher classes plus configured detector instances.

## Core Detector Taxonomy

### 1. `cookie`

Inspects response cookies.

Best used for highly platform-specific cookie names.

Examples:

- UNAS: `UnasID`, `UnasServiceProxyID`
- Shopify: `_shopify_essential`, `_shopify_y`, `_shopify_s`
- OpenCart: `OCSESSID`

### 2. `header`

Inspects response headers.

Usually medium confidence unless the platform is explicitly named.

Examples:

- Shopify: `powered-by: Shopify`
- Shoprenter: `vary: Currency,Language,CustomerGroup,...`

### 3. `js_global`

Looks for inline JavaScript globals or configuration objects.

This is one of the strongest homepage-only detector types.

Examples:

- UNAS: `UNAS`, `UNAS.shop`, `UNAS.design`
- Shoprenter: `ShopRenter`, `ShopRenter.shop`, `ShopRenter.theme`
- Shopify: `window.ShopifyAnalytics`, `__st`, `__TREKKIE_SHIM_QUEUE`
- WooCommerce: `wc_add_to_cart_params`, `woocommerce_params`, `wc_cart_fragments_params`

### 4. `backend_identity`

Detects an explicit backend or shop identity exposed on the homepage.

This is kept separate from `js_global` because it usually provides direct and highly distinctive platform identity.

Examples:

- Shoprenter: `ShopRenter.shop.domain = *.myshoprenter.hu`
- Shopify: `Shopify.shop = *.myshopify.com`

### 5. `meta_tag`

Looks for platform-specific `<meta>` tags.

Examples:

- Shopify: `meta#shopify-digital-wallet`
- Shopify: `meta[name="shopify-checkout-api-token"]`
- WooCommerce: `meta name="generator" content="WooCommerce ..."`

### 6. `script_tag`

Looks for specific `<script>` tags, IDs, or script source conventions.

Examples:

- Shopify: `script#shopify-features`
- Shopify: checkout preload scripts

### 7. `asset_host`

Matches hostnames used by homepage assets.

This is especially useful for hosted platforms.

Examples:

- Shoprenter: `*.cdn.shoprenter.hu`

### 8. `asset_path`

Matches asset path patterns found in `src` or `href` values.

This is one of the most reusable detector types.

Examples:

- UNAS: `!/common_packages/`, `!/common_design/`, `/temp/shop_<id>_<hash>.css`
- Shoprenter: `/web/compiled/js/base.js`
- Shopify: `/cdn/shopifycloud/`
- OpenCart: `catalog/view/javascript/...`, `catalog/view/theme/...`
- WooCommerce: `/wp-content/plugins/woocommerce/assets/...`

### 9. `html_pattern`

Matches raw HTML substrings or regex patterns.

Good for comments, inline snippets, or platform-specific strings.

Examples:

- UNAS: `<!-- UnasElement {type:editor} -->`
- Shopify: `shopify.content_for_header.start`

### 10. `dom_marker`

Matches parsed DOM structures, classes, IDs, or attributes.

Usually medium or low confidence unless highly unique.

Examples:

- UNAS: `id="ud_shop_start"`, `page_shop_start`
- OpenCart: `route-common-home`
- WooCommerce: `woocommerce`, `woocommerce-shop`, `product type-product`

### 11. `route_pattern`

Matches URLs, form actions, or embedded route patterns found on the homepage.

Useful, but often risky if used alone.

Examples:

- UNAS: `/shop_ajax/...`, `shop_search.php`
- OpenCart: `index.php?route=...`
- WooCommerce: `/?add-to-cart=...`

## Confidence Tiers

Default confidence by detector family:

### High-confidence families

- `backend_identity`
- `js_global`
- `meta_tag`
- `asset_host`
- `cookie` when the cookie name is platform-specific

### Medium-confidence families

- `asset_path`
- `script_tag`
- `header`

### Low-confidence or supporting families

- `dom_marker`
- `route_pattern`
- `html_pattern`, unless the string is highly platform-specific

## Engine Mapping

### UNAS

Primary:

- `cookie`
- `js_global`
- `asset_path`

Secondary:

- `route_pattern`
- `dom_marker`
- `html_pattern`

### Shoprenter

Primary:

- `js_global`
- `backend_identity`
- `asset_host`
- `asset_path`

Secondary:

- `header`
- `route_pattern`
- `html_pattern`

### Shopify

Primary:

- `backend_identity`
- `meta_tag`
- `script_tag`
- `asset_path`
- `header`

Secondary:

- `cookie`
- `html_pattern`

### OpenCart

Primary:

- `cookie`
- `route_pattern`
- `asset_path`

Secondary:

- `dom_marker`
- `html_pattern`

### WooCommerce

Primary:

- `meta_tag`
- `js_global`
- `asset_path`

Secondary:

- `dom_marker`
- `route_pattern`

## Match Scopes

To keep detectors consistent, detector instances should declare where they inspect data.

Suggested scopes:

- `headers`
- `cookies`
- `final_url`
- `html_raw`
- `inline_js`
- `meta_tags`
- `script_srcs`
- `link_hrefs`
- `dom`

## Reusable Detector Model

The implementation should prefer generic detector implementations with configured detector instances.

Examples of reusable detector implementations:

1. exact substring detector
2. regex detector
3. cookie-name detector
4. header-value detector
5. asset host detector
6. asset path detector
7. DOM class or ID detector

Each engine-specific signal should then be registered as a configured detector instance rather than implemented as a custom class unless the matching logic is truly special.

## Detector Modeling Principles

The implementation model should follow these rules:

1. detectors own matching behavior through a `detect()` method
2. detector configuration lives on detector instances
3. `Evidence` is descriptive only and does not carry weight
4. aggregation owns all scoring decisions
5. detector IDs are predefined, stable, and coarse so downstream scoring can remain simple

## Detector Identity

Detector IDs should be predefined, stable, and intentionally coarse.

They form the contract between the detector layer and the aggregation layer.

Examples of coarse IDs:

- `unas.cookie`
- `shoprenter.backend_identity`
- `shopify.meta_tag`
- `opencart.route_pattern`
- `woocommerce.js_global`

This allows downstream scoring to stay decoupled from raw matching details.

## Detector Interface Shape

The detector system should use a small common interface:

```python
class Detector(ABC):
    detector_id: DetectorId
    engine: Engine
    detector_type: DetectorType

    @abstractmethod
    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        ...
```
```

If a detector differs only in configuration, it should be represented as a configured instance of a reusable detector class, not as a dedicated engine-specific subclass.

## Evidence Model Principle

Detectors should emit evidence records describing what was found.

Evidence should not contain weights because scoring depends on the wider aggregation context and on which other detectors fired.

Typical evidence fields should include:

- `detector_id`
- `scope`
- `summary`
- `value`

## Aggregation Boundary

The aggregation layer should:

- collapse evidence into fired detector IDs
- process those detector IDs in a separate scoring and classification flow

This architecture keeps detection and scoring cleanly separated.

## Recommended Priority Order

The detector taxonomy should be treated in roughly this priority order for homepage-only detection:

1. `backend_identity`
2. `js_global`
3. `meta_tag`
4. `cookie`
5. `asset_host`
6. `asset_path`
7. `script_tag`
8. `header`
9. `route_pattern`
10. `dom_marker`
11. `html_pattern`

## Practical Takeaway

The detector architecture should be built around a small set of reusable matching primitives and a normalized taxonomy of homepage signal types. Platform-specific logic should mostly live in configured detector instances, while the framework remains generic and consistent across UNAS, Shoprenter, Shopify, OpenCart, and WooCommerce.
