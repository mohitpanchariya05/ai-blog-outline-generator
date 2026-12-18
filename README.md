# AI Blog Outline Generator

A Python CLI that turns a topic and target keyword into a ready-to-write
**SEO blog outline**: meta title and description with character counts, URL
slug, answer-first introduction prompt, H2 structure with writing bullets,
internal-link ideas, and an FAQ skeleton. Built by Mohit Panchariya for
planning AI/tech articles before writing them.

Pure Python 3 standard library. No API keys, no network calls — it produces
an honest writing skeleton; you add your own examples, data and voice.

## Usage

```bash
python3 outline.py --topic "AI agents for small business" \
    --keyword "ai agents for small business" \
    --audience "small business owners" \
    --words 1800 \
    --output examples/sample_outline.md
```

Omit `--output` to print to the terminal. `--words` sets the target length
and per-section budget.

## Verified demo

```
$ python3 outline.py --topic "AI agents for small business" \
    --keyword "ai agents for small business" \
    --audience "small business owners" --words 1800 \
    --output examples/sample_outline.md
Wrote examples/sample_outline.md
```

Generated meta fields from that run:

- Meta title (51/60): `AI Agents for Small Business: Complete Guide (2027)`
- Slug: `/ai-agents-for-small-business/`
- Sections include definition, step-by-step, options compared, costs,
  common mistakes, a one-week action plan, internal links and FAQ.

Full output: [`examples/sample_outline.md`](examples/sample_outline.md).

## Tests

```bash
python3 -m unittest discover -s tests -v   # 3 tests
```

## Roadmap

- Keyword variants / search-intent templates (how-to, vs, cost, best-of)
- WordPress-ready export (blocks / Rank Math fields)
- Hindi/Hinglish outline mode
