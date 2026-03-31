# Webshop Characteristics

## Purpose

This document captures the most meaningful homepage-detectable characteristics for the webshop engines researched so far:

- UNAS
- Shoprenter
- Shopify
- OpenCart
- WooCommerce

The focus is on signals that are useful for a homepage-only detector CLI.

## UNAS

### Strongest signals

These appear to be the most reliable homepage-only indicators of UNAS:

1. Response cookies:
   - `UnasID`
   - `UnasServiceProxyID`
2. Inline JavaScript globals:
   - `var UNAS = UNAS || {};`
   - `UNAS.shop = ...`
   - `UNAS.design = ...`
   - `unas_design_url`
   - `unas_shop_url`
3. UNAS-specific asset/path conventions:
   - `!/common_packages/`
   - `!/common_design/`
   - `/temp/shop_<shopid>_<hash>.css`
   - `/temp/shop_<shopid>_<hash>.js`
4. Homepage references to UNAS core endpoints:
   - `/shop_ajax/...`
   - `/shop_search.php`
   - `/shop_cart.php`
   - `/shop_order_track.php`

### Supporting signals

These are useful as secondary evidence, but should not decide detection alone:

- `id="ud_shop_start"`
- classes such as `page_shop_start`
- theme/version classes such as `design_ver4`, `design_ver5`
- HTML comments like `<!-- UnasElement {type:editor} -->`

### Example snippets

```html
<script>var UNAS = UNAS || {};</script>
<script>UNAS.shop={...}</script>
<script>UNAS.design={...}</script>
<script>var unas_design_url="https://example.com/!common_design/base/002501/";</script>
```

```http
Set-Cookie: UnasID=da601fa32c739dd767ff776f6e7777b1
Set-Cookie: UnasServiceProxyID=s46~ProxyOK
```

```text
https://example.com/!common_packages/jquery/own/shop_common/exploded/common.js
https://example.com/!common_design/custom/.../element/layout_hu_header_logo-400x120_1_default.webp
https://example.com/temp/shop_69091_245aa49b530e2fff22726a1263b63735.css
```

### Detection guidance

- High confidence if cookies or UNAS JS globals are present
- Medium confidence if UNAS asset/path patterns appear in multiple places
- Low confidence for DOM classes, comments, or individual PHP endpoints alone

### False-positive concerns

- A single endpoint like `shop_search.php` is not unique enough by itself
- DOM classes can be mimicked or changed by theme updates
- Cookie banner or generic storefront markup is not useful alone

## Shoprenter

### Strongest signals

These appear to be the most reliable homepage-only indicators of Shoprenter:

1. Inline JavaScript global object:
   - `ShopRenter`
   - `ShopRenter.shop`
   - `ShopRenter.theme`
   - `ShopRenter.page`
2. Backend domain exposure:
   - `ShopRenter.shop.domain` pointing to `*.myshoprenter.hu`
3. Asset hostnames:
   - `*.cdn.shoprenter.hu`
4. Recurring compiled asset paths:
   - `/web/compiled/js/base.js`
   - `/web/compiled/js/vue/manifest.bundle.js`
   - `/web/compiled/js/vue/customerEventDispatcher.bundle.js`

### Supporting signals

These are useful as secondary evidence, but should be low-weight on their own:

- `ShopRenter.theme` values exposing theme families like `budapest`, `tokyo`, `starter2`, `hamburg`
- `set-cookie: device=desktop`
- `vary: Currency,Language,CustomerGroup,admin_logged_in,device,auroraMarketingCookieAccepted,token,Authorization`
- `Aurora...` JS names or event names
- `hx:include` fragments
- `index.php?route=...`

### Example snippets

```html
<script>
var ShopRenter=ShopRenter||{};
ShopRenter.shop={"name":"idrinks","domain":"idrinks.myshoprenter.hu"};
</script>
```

```text
https://idrinks.cdn.shoprenter.hu/catalog/view/theme/starter2_global/minified/template/assets/base.css
https://blitzwolf.cdn.shoprenter.hu/web/compiled/js/base.js
```

```js
ShopRenter.theme={"name":"budapest_global","family":"budapest","parent":""}
ShopRenter.theme={"name":"tokyo_turquoise","family":"tokyo","parent":"bootstrap"}
```

```http
set-cookie: device=desktop
vary: Currency,Language,CustomerGroup,admin_logged_in,device,auroraMarketingCookieAccepted,token,Authorization
```

### Detection guidance

- High confidence if the `ShopRenter` global exists or `*.cdn.shoprenter.hu` assets are present
- High confidence if `ShopRenter.shop.domain` resolves to `*.myshoprenter.hu`
- Medium confidence for core compiled asset paths when combined with other Shoprenter hints
- Low confidence for OpenCart-style routes or theme-specific markup alone

### False-positive concerns

- `index.php?route=...` overlaps with OpenCart-style routing and should not be used as a primary signal
- theme names are not unique enough on their own
- some headers or cookies may change with infrastructure changes

## Shopify

### Strongest signals

These appear to be the most reliable homepage-only indicators of Shopify:

1. Inline JavaScript globals and shop identity:
   - `Shopify`
   - `Shopify.shop = "*.myshopify.com"`
   - `Shopify.theme`
2. Shopify-specific meta and script tags:
   - `meta#shopify-digital-wallet`
   - `meta[name="shopify-checkout-api-token"]`
   - `script#shopify-features[type="application/json"]`
3. Shopify-specific asset and preload paths:
   - `/cdn/shopifycloud/`
   - `/checkouts/internal/preloads.js`
   - `shop.app/checkouts/internal/preloads.js?shop_id=...`
4. Shopify analytics/bootstrap markers:
   - `var __st = ...`
   - `window.ShopifyAnalytics`
   - `window.__TREKKIE_SHIM_QUEUE`
   - `shopify.content_for_header.start`
5. Response header or cookie support:
   - `powered-by: Shopify`
   - `_shopify_essential`
   - `_shopify_y`
   - `_shopify_s`

### Supporting signals

These are useful as secondary evidence, but should not decide detection alone:

- same-host `/cdn/shop/...` asset paths
- `cdn.shopify.com` references without stronger Shopify markers
- theme names such as `Dawn`
- app or embed references like `shopify://apps/...`

### Example snippets

```html
<script>
var Shopify = Shopify || {};
Shopify.shop = "taza-chocolate-3.myshopify.com";
Shopify.theme = {"schema_name":"Dawn","schema_version":"13.0.0"};
</script>
```

```html
<meta id="shopify-digital-wallet" name="shopify-digital-wallet" content="/9747668/digital_wallets/dialog">
<meta name="shopify-checkout-api-token" content="...">
<script id="shopify-features" type="application/json">{"shopId":9747668,"predictiveSearch":true}</script>
```

```html
<script async src="/checkouts/internal/preloads.js?locale=en-US"></script>
<script async src="https://shop.app/checkouts/internal/preloads.js?locale=en-US&shop_id=58759544988"></script>
<script defer src="//artisaire.com/cdn/shopifycloud/storefront/assets/shopify_pay/storefront-65b4c6d7.js"></script>
```

```http
powered-by: Shopify
set-cookie: _shopify_essential=...
set-cookie: _shopify_y=...
set-cookie: _shopify_s=...
```

### Detection guidance

- High confidence if `Shopify.shop` points to `*.myshopify.com`
- High confidence if Shopify-specific meta tags and checkout/preload assets are present together
- Medium confidence for analytics/bootstrap markers when combined with other Shopify evidence
- Low confidence for generic CDN references or theme names alone

### False-positive concerns

- `cdn.shopify.com` alone is not sufficient because other sites can embed Shopify assets or widgets
- app embeds may mention Shopify without the site itself being a Shopify storefront
- headless Shopify setups may hide many classic homepage markers

## OpenCart

### Strongest signals

These appear to be the most reliable homepage-only indicators of OpenCart:

1. Response cookies:
   - `OCSESSID`
2. Homepage route patterns:
   - `index.php?route=checkout/cart/add`
   - `index.php?route=account/wishlist/add`
   - `index.php?route=product/compare/add`
   - `index.php?route=product/search`
   - `index.php?route=common/cart/info`
3. OpenCart asset paths:
   - `catalog/view/javascript/common.js`
   - `catalog/view/javascript/bootstrap/...`
   - `catalog/view/theme/<theme>/...`
4. Supporting cookie combinations:
   - `OCSESSID`
   - `language`
   - `currency`
5. DOM/class route hints:
   - `route-common-home`

### Supporting signals

These are useful as secondary evidence, but should be low-weight on their own:

- `Powered by OpenCart` footer text
- default OpenCart footer comments
- `<base href="...">`
- default IDs/classes such as `#wishlist-total`, `#cart`, `#menu`, `#search`
- OpenCart 4 custom elements like `<common-search>` or `<common-cart>`

### Example snippets

```http
Set-Cookie: OCSESSID=edbd6c175b5e18f737228b4391; path=/
Set-Cookie: language=en-gb; path=/
Set-Cookie: currency=USD; path=/
```

```html
<html class="... oc3 ... route-common-home ...">
```

```json
{"add_cart_url":"index.php?route=checkout/cart/add","add_wishlist_url":"index.php?route=account/wishlist/add","add_compare_url":"index.php?route=product/compare/add"}
```

```text
catalog/view/javascript/common.js
catalog/view/javascript/bootstrap/css/bootstrap.min.css
catalog/view/theme/default/stylesheet/stylesheet.css
catalog/view/theme/journal3/...
```

### Detection guidance

- High confidence if `OCSESSID` appears together with OpenCart route or asset patterns
- Medium confidence for multiple `index.php?route=...` matches on the homepage
- Medium confidence for `catalog/view/...` assets when combined with cookie or DOM evidence
- Low confidence for footer text, default IDs, or `<base href>` alone

### False-positive concerns

- `index.php?route=` alone is not specific enough
- `language` and `currency` cookies are too generic without `OCSESSID`
- many stores hide route URLs behind rewritten links, so absence does not rule OpenCart out

## WooCommerce

### Strongest signals

These appear to be the most reliable homepage-only indicators of WooCommerce:

1. Direct generator marker:
   - `meta name="generator" content="WooCommerce ..."`
2. WooCommerce JavaScript globals:
   - `wc_add_to_cart_params`
   - `woocommerce_params`
   - `wc_cart_fragments_params`
   - `wc_ajax_url`
3. WooCommerce asset paths:
   - `/wp-content/plugins/woocommerce/assets/...`
4. Body and page classes:
   - `woocommerce`
   - `woocommerce-page`
   - `woocommerce-shop`
   - `post-type-archive-product`
   - `woocommerce-no-js`
5. Product loop and add-to-cart markup:
   - `product type-product`
   - `woocommerce-LoopProduct-link`
   - `woocommerce_thumbnail`
   - `/?add-to-cart=...`
   - `add_to_cart_button ajax_add_to_cart`
6. Block-based mini-cart markers:
   - `wc-block-mini-cart`
   - `data-wp-interactive="woocommerce/mini-cart"`

### Supporting signals

These are useful as secondary evidence, but should not decide detection alone:

- generic WordPress markers such as `/wp-json/`
- `meta name="generator" content="WordPress ..."`
- `link rel="https://api.w.org/"`
- Woo-related extension assets without core Woo markers

### Example snippets

```html
<meta name="generator" content="WooCommerce 9.4.2" />
```

```js
var wc_add_to_cart_params = {"ajax_url":"\/wp-admin\/admin-ajax.php","wc_ajax_url":"\/?wc-ajax=%%endpoint%%"};
var wc_cart_fragments_params = {"cart_hash_key":"wc_cart_hash_...","fragment_name":"wc_fragments_..."};
var woocommerce_params = {"ajax_url":"/wp-admin/admin-ajax.php","wc_ajax_url":"/?wc-ajax=%%endpoint%%"};
```

```text
https://example.com/wp-content/plugins/woocommerce/assets/client/blocks/wc-blocks.css
https://example.com/wp-content/plugins/woocommerce/assets/js/frontend/woocommerce.min.js
https://example.com/wp-content/plugins/woocommerce/assets/js/frontend/add-to-cart.min.js
```

```html
<body class="home ... woocommerce-shop woocommerce woocommerce-page woocommerce-no-js">
<li class="product type-product ...">
<a class="woocommerce-LoopProduct-link woocommerce-loop-product__link">
<a href="/?add-to-cart=3009" class="button product_type_simple add_to_cart_button ajax_add_to_cart">
```

### Detection guidance

- High confidence if the WooCommerce generator meta is present
- High confidence if Woo JS globals with `wc_ajax_url` are present
- Medium confidence for core Woo asset paths combined with Woo body classes or add-to-cart markers
- Low confidence for generic WordPress markers alone

### False-positive concerns

- WordPress markers do not imply WooCommerce
- a site may have Woo installed without the homepage clearly acting as a storefront
- headless Woo storefronts can hide most classic homepage indicators

## Practical Detector Priority

If we implement detectors across the researched platforms, the highest-value shortlist is:

1. UNAS cookie detector
2. UNAS JavaScript global detector
3. UNAS asset path detector
4. Shoprenter JavaScript global detector
5. Shoprenter `*.myshoprenter.hu` domain detector
6. Shoprenter CDN hostname detector
7. Shoprenter compiled asset path detector
8. Shopify `Shopify.shop = *.myshopify.com` detector
9. Shopify meta/script tag detector
10. Shopify checkout/preload asset detector
11. OpenCart `OCSESSID` cookie detector
12. OpenCart route-pattern detector
13. OpenCart `catalog/view/...` asset detector
14. WooCommerce generator meta detector
15. WooCommerce `wc_*` JavaScript globals detector
16. WooCommerce asset path detector

## Key Takeaway

Across all researched engines, the best homepage-only characteristics are platform-specific JavaScript globals, asset hostnames/paths, and a small number of distinctive cookie, header, or backend-domain signals. Route patterns, DOM classes, comments, theme markers, and generic CMS traces are useful only as supporting evidence.
