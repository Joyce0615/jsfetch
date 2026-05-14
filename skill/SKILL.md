---
name: jsfetch
description: Fetches and renders JavaScript-heavy web pages using a headless browser. Use when WebFetch returns a loading spinner, empty page, "enable JavaScript" message, or a bare HTML shell with no real content. Handles SPAs (React, Vue, Angular), Ashby job boards, and any site requiring JS execution.
---

# jsfetch

Render JS-heavy pages that return empty shells on plain HTTP fetch.

## When to use

Use `jsfetch` when a normal fetch returns any of:
- "You need to enable JavaScript to run this app"
- A `<div id="root"></div>` with no content
- A loading spinner or skeleton screen
- An HTML page whose `<body>` has less than 100 characters of text

## Usage

```bash
# Plain text (default)
uv --directory /path/to/jsfetch run jsfetch "URL"

# Structured JSON (url, final_url, title, status, text, html)
uv --directory /path/to/jsfetch run jsfetch "URL" -f json

# Extract a specific element
uv --directory /path/to/jsfetch run jsfetch "URL" -s "div.content"

# Slow-rendering pages
uv --directory /path/to/jsfetch run jsfetch "URL" --wait-after 3000
```

## Workflow

1. Try `WebFetch` first (faster, no browser overhead)
2. If the response looks like a JS loading shell, use `jsfetch` to get the rendered content
3. Prefer `-f json` when you need both HTTP status and rendered text
4. Use `-s` with a CSS selector when the page is large and you only need a specific section
