from __future__ import annotations

import os
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from providers import GenerationError, generate_content


PAGE_TITLE = "Academic Content Generator"
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))


def render_page(
    *,
    topic: str = "",
    provider: str = "offline",
    model: str = "",
    output: str = "",
    error: str = "",
) -> str:
    safe_topic = escape(topic)
    safe_model = escape(model)
    safe_output = escape(output)
    safe_error = escape(error)
    offline_selected = "selected" if provider == "offline" else ""
    openai_selected = "selected" if provider == "openai" else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{PAGE_TITLE}</title>
  <style>
    :root {{
      --bg: #f3efe7;
      --panel: rgba(255, 252, 246, 0.92);
      --ink: #1d2a38;
      --muted: #5f6b76;
      --accent: #b14d2f;
      --accent-strong: #89361d;
      --line: rgba(29, 42, 56, 0.12);
      --shadow: 0 22px 60px rgba(34, 44, 58, 0.14);
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(177, 77, 47, 0.16), transparent 28%),
        radial-gradient(circle at bottom right, rgba(23, 91, 122, 0.12), transparent 22%),
        linear-gradient(135deg, #ece4d7 0%, #f6f1e8 48%, #efe8dc 100%);
      min-height: 100vh;
    }}
    .shell {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 40px 20px 56px;
    }}
    .hero {{
      margin-bottom: 22px;
    }}
    .eyebrow {{
      margin: 0 0 8px;
      font-size: 0.85rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--accent);
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    h1 {{
      margin: 0;
      font-size: clamp(2.2rem, 6vw, 4.3rem);
      line-height: 0.95;
      max-width: 9ch;
      font-weight: 700;
    }}
    .subtitle {{
      max-width: 760px;
      margin: 14px 0 0;
      color: var(--muted);
      font-size: 1.05rem;
      line-height: 1.7;
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid rgba(255, 255, 255, 0.6);
      box-shadow: var(--shadow);
      border-radius: 28px;
      overflow: hidden;
      backdrop-filter: blur(10px);
    }}
    .grid {{
      display: grid;
      grid-template-columns: 360px 1fr;
    }}
    .controls {{
      padding: 26px;
      border-right: 1px solid var(--line);
      background: linear-gradient(180deg, rgba(255,255,255,0.55), rgba(255,255,255,0.18));
    }}
    .output {{
      padding: 26px;
    }}
    label {{
      display: block;
      margin: 0 0 8px;
      font-size: 0.95rem;
      font-weight: 700;
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    .field {{
      margin-bottom: 18px;
    }}
    textarea,
    input,
    select {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px 16px;
      font: inherit;
      color: var(--ink);
      background: rgba(255, 255, 255, 0.92);
    }}
    textarea {{
      min-height: 190px;
      resize: vertical;
      line-height: 1.6;
    }}
    .output textarea {{
      min-height: 620px;
      white-space: pre-wrap;
    }}
    .hint {{
      margin: 8px 0 0;
      color: var(--muted);
      font-size: 0.9rem;
      line-height: 1.5;
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    button {{
      border: 0;
      border-radius: 999px;
      background: linear-gradient(135deg, var(--accent), var(--accent-strong));
      color: white;
      padding: 14px 18px;
      width: 100%;
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    button:hover {{
      filter: brightness(1.04);
    }}
    .error {{
      margin: 0 0 16px;
      padding: 13px 15px;
      border-radius: 16px;
      background: rgba(177, 77, 47, 0.1);
      color: #7a2511;
      border: 1px solid rgba(177, 77, 47, 0.2);
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    .meta {{
      margin: 0 0 16px;
      color: var(--muted);
      font-size: 0.92rem;
      font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    @media (max-width: 860px) {{
      .grid {{
        grid-template-columns: 1fr;
      }}
      .controls {{
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }}
      .output textarea {{
        min-height: 420px;
      }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <section class="hero">
      <p class="eyebrow">Research Writing Studio</p>
      <h1>Academic Content Generator</h1>
      <p class="subtitle">Generate a clean, research-oriented draft with formal structure for a given topic. Use the offline generator for quick local drafting, or switch to OpenAI when you want model-backed output through the Responses API.</p>
    </section>
    <section class="panel">
      <div class="grid">
        <form class="controls" method="post">
          <div class="field">
            <label for="topic">Research Topic</label>
            <textarea id="topic" name="topic" placeholder="Example: Blockchain for Secure Electronic Health Records">{safe_topic}</textarea>
          </div>
          <div class="field">
            <label for="provider">Provider</label>
            <select id="provider" name="provider">
              <option value="offline" {offline_selected}>Offline generator</option>
              <option value="openai" {openai_selected}>OpenAI Responses API</option>
            </select>
            <p class="hint">Offline mode works without network access. OpenAI mode requires <code>OPENAI_API_KEY</code>.</p>
          </div>
          <div class="field">
            <label for="model">OpenAI Model</label>
            <input id="model" name="model" value="{safe_model}" placeholder="Default: gpt-5.2">
            <p class="hint">Leave blank to use <code>OPENAI_MODEL</code> or the default model.</p>
          </div>
          <button type="submit">Generate Paper Draft</button>
        </form>
        <section class="output">
          {"<p class='error'>" + safe_error + "</p>" if safe_error else ""}
          <p class="meta">Generated content appears here in the requested paper format.</p>
          <textarea readonly placeholder="Your generated paper will appear here.">{safe_output}</textarea>
        </section>
      </div>
    </section>
  </main>
</body>
</html>"""


class ContentGeneratorHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/healthz":
            self._send_text("ok")
            return
        self._send_html(render_page())

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length).decode("utf-8")
        form = parse_qs(raw_body)

        topic = form.get("topic", [""])[0].strip()
        provider = form.get("provider", ["offline"])[0].strip() or "offline"
        model = form.get("model", [""])[0].strip()

        if not topic:
            self._send_html(
                render_page(
                    topic=topic,
                    provider=provider,
                    model=model,
                    error="Please enter a research topic before generating content.",
                )
            )
            return

        try:
            output = generate_content(topic, provider_name=provider, model=model or None)
            self._send_html(
                render_page(
                    topic=topic,
                    provider=provider,
                    model=model,
                    output=output,
                )
            )
        except GenerationError as exc:
            self._send_html(
                render_page(
                    topic=topic,
                    provider=provider,
                    model=model,
                    error=str(exc),
                )
            )

    def log_message(self, format: str, *args) -> None:
        return

    def _send_html(self, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ContentGeneratorHandler)
    print(f"Serving {PAGE_TITLE} at http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
