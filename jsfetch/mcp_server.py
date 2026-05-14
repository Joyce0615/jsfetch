#!/usr/bin/env python3
"""MCP server exposing jsfetch as a tool for LLM agents."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .render import render_page

mcp = FastMCP("jsfetch")


@mcp.tool()
def jsfetch(
    url: str,
    selector: str | None = None,
    output_format: str = "text",
    wait_until: str = "networkidle",
    timeout_ms: int = 30000,
    wait_after_ms: int = 0,
) -> str:
    """Fetch a URL using a headless browser with full JS rendering.

    Use this when a normal HTTP fetch returns a loading spinner, empty page,
    or "enable JavaScript" message instead of real content.

    Args:
        url: The page URL to fetch and render.
        selector: Optional CSS selector to extract a specific element.
        output_format: "text" for plain text, "html" for raw HTML, "json" for structured output.
        wait_until: Page load state — "networkidle", "load", or "domcontentloaded".
        timeout_ms: Max wait time in milliseconds.
        wait_after_ms: Extra delay after load state (for slow-rendering pages).

    Returns:
        Rendered page content in the requested format.
    """
    result = render_page(
        url,
        wait_until=wait_until,
        timeout_ms=timeout_ms,
        wait_after_ms=wait_after_ms,
        selector=selector,
    )

    if output_format == "json":
        import json
        return json.dumps({
            "url": result.url,
            "final_url": result.final_url,
            "title": result.title,
            "status": result.status,
            "text": result.text,
        }, indent=2, ensure_ascii=False)

    if output_format == "html":
        return result.html

    # Default: text
    header = f"# {result.title}\n\n" if result.title else ""
    return header + result.text


def main():
    mcp.run()


if __name__ == "__main__":
    main()
