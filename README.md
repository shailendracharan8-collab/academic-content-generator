# Content Generator Project

A lightweight research writing project that can generate structured academic paper drafts from a topic through either an offline local generator or the OpenAI Responses API.

## What It Includes

- A CLI for generating paper content from the terminal
- A no-dependency local web app for entering a topic and viewing the result
- An offline provider that works without network access
- An optional OpenAI provider that calls the Responses API when `OPENAI_API_KEY` is configured
- A reusable prompt layer based on your academic writing instructions

## Generated Sections

The generator produces:

- Title
- Abstract
- Introduction
- Literature Review
- Methodology
- Results & Discussion
- Conclusion

## Requirements

- Python 3.10+

## CLI Usage

Offline mode:

```bash
python3 main.py "Artificial Intelligence in Personalized Education"
```

OpenAI mode:

```bash
OPENAI_API_KEY=your_key_here python3 main.py --provider openai --model gpt-5.2 "Artificial Intelligence in Personalized Education"
```

If no topic is passed, the CLI will ask for it interactively.

## Web App Usage

Start the app:

```bash
python3 app.py
```

Then open:

```text
http://127.0.0.1:8000
```

Use the form to enter a topic, choose the provider, and generate the paper draft.

## Deploy on Render

This project is ready for Render deployment.

### Option 1: Blueprint deploy with `render.yaml`

1. Push this project to GitHub.
2. In Render, choose `New +` and then `Blueprint`.
3. Connect your GitHub repository.
4. Render will detect [render.yaml](/Users/shailendra/Documents/Codex/2026-04-22-create-a-content-generator-project-you/render.yaml).
5. Review the service settings and create the web service.

### Option 2: Manual web service

If you prefer to create the service manually in Render, use:

- Runtime: `Python`
- Build Command: `pip install -r requirements.txt`
- Start Command: `python app.py`

### Environment Variables

Set these in the Render dashboard:

- `OPENAI_API_KEY`
  Required only if you want the OpenAI provider in production.
- `OPENAI_MODEL`
  Optional. Defaults to `gpt-5.2`.

### Health Check

The app exposes a health endpoint at:

```text
/healthz
```

### Important Notes for Render

- The app now binds to Render's `PORT` environment variable automatically.
- It also binds to `0.0.0.0`, which is required for external hosting.
- Offline mode works immediately after deployment.
- OpenAI mode will work after you add `OPENAI_API_KEY` in Render.

## OpenAI Configuration

Set your API key before using the OpenAI provider:

```bash
export OPENAI_API_KEY=your_key_here
```

Optional model override:

```bash
export OPENAI_MODEL=gpt-5.2
```

If no model is provided, the project defaults to `gpt-5.2`.

## Verify

```bash
python3 test_generator.py
```

## Notes

The offline mode is fully local and is useful for fast drafting or restricted environments. The OpenAI mode is designed for higher-quality generative output, but generated text should still be reviewed, fact-checked, and refined before academic submission.
