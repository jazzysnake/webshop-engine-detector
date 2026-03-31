"""Build detection-friendly context from homepage fetch results."""

from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from webshop_tech_detector.models import DetectionContext, FetchResult


def build_detection_context(result: FetchResult) -> DetectionContext:
    """Parse one fetch result into normalized detector inputs."""

    html = result.body or ""
    soup = BeautifulSoup(html, "html.parser") if html else None

    inline_js: list[str] = []
    script_srcs: list[str] = []
    link_hrefs: list[str] = []
    meta_tags: list[dict[str, str]] = []

    if soup is not None:
        for script_tag in soup.find_all("script"):
            src = _read_attr(script_tag, "src")
            if src:
                script_srcs.append(_resolve_url(result.effective_url, src))
                continue

            script_body = script_tag.string if script_tag.string is not None else script_tag.get_text()
            script_body = script_body.strip()
            if script_body:
                inline_js.append(script_body)

        for link_tag in soup.find_all("link"):
            href = _read_attr(link_tag, "href")
            if href:
                link_hrefs.append(_resolve_url(result.effective_url, href))

        for meta_tag in soup.find_all("meta"):
            attrs = {
                str(key).lower(): _normalize_attr_value(value)
                for key, value in meta_tag.attrs.items()
                if _normalize_attr_value(value)
            }
            if attrs:
                meta_tags.append(attrs)

    return DetectionContext(
        result=result,
        headers={key.strip().lower(): value.strip() for key, value in result.headers.items()},
        cookies={key.strip(): value.strip() for key, value in result.cookies.items()},
        final_url=result.effective_url,
        html_raw=result.body,
        inline_js=inline_js,
        meta_tags=meta_tags,
        script_srcs=script_srcs,
        link_hrefs=link_hrefs,
        dom=soup,
    )


def _read_attr(tag: object, name: str) -> str | None:
    value = getattr(tag, "get", lambda *_args, **_kwargs: None)(name)
    if value is None:
        return None

    normalized = _normalize_attr_value(value)
    return normalized or None


def _normalize_attr_value(value: object) -> str:
    if isinstance(value, list):
        return " ".join(str(item).strip() for item in value if str(item).strip())

    return str(value).strip()


def _resolve_url(base_url: str, value: str) -> str:
    return urljoin(base_url, value)
