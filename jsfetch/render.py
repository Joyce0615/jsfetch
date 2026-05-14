"""Core rendering logic using Playwright."""

from __future__ import annotations

import re
from dataclasses import dataclass
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout


@dataclass
class RenderResult:
    url: str
    final_url: str
    title: str
    text: str
    html: str
    status: int | None


def render_page(
    url: str,
    *,
    wait_until: str = "networkidle",
    timeout_ms: int = 30_000,
    wait_after_ms: int = 0,
    selector: str | None = None,
) -> RenderResult:
    """Launch a headless browser, navigate to *url*, and return rendered content.

    Parameters
    ----------
    url:
        The page to fetch.
    wait_until:
        Playwright load state — "networkidle", "load", or "domcontentloaded".
    timeout_ms:
        Max time (ms) to wait for the page to reach *wait_until*.
    wait_after_ms:
        Extra time (ms) to sleep after load state is reached (useful for
        pages that keep rendering after network goes quiet).
    selector:
        Optional CSS selector — if given, wait for this element to appear
        before extracting content. Narrows the returned text/html to just
        that element.
    """
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        status = None

        def capture_status(response):
            nonlocal status
            if response.url == page.url and status is None:
                status = response.status

        page.on("response", capture_status)

        try:
            resp = page.goto(url, wait_until=wait_until, timeout=timeout_ms)
            if resp:
                status = resp.status
        except PwTimeout:
            pass  # extract whatever rendered so far

        if wait_after_ms > 0:
            page.wait_for_timeout(wait_after_ms)

        target = page
        if selector:
            try:
                handle = page.wait_for_selector(selector, timeout=timeout_ms)
                if handle:
                    target = handle
            except PwTimeout:
                pass  # fall back to full page

        title = page.title()
        final_url = page.url

        if selector and target is not page:
            text = target.inner_text()
            html = target.inner_html()
        else:
            text = page.inner_text("body")
            html = page.content()

        # Collapse excessive whitespace in text output
        text = re.sub(r"\n{3,}", "\n\n", text).strip()

        browser.close()

    return RenderResult(
        url=url,
        final_url=final_url,
        title=title,
        text=text,
        html=html,
        status=status,
    )
