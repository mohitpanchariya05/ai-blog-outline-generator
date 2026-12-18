# AI Blog Outline Generator

A Python CLI that turns a topic and target keyword into a ready-to-write
**SEO blog outline**: meta title and description with character counts, URL
slug, search-intent detection, A/B title variants, H2 structure with a word
budget per section, internal-link ideas, and an FAQ skeleton with FAQPage
JSON-LD schema. Built by Mohit Panchariya for planning AI/tech articles
before writing them.

**v2:** keyword-cluster planning (1 pillar + 7 supporting articles with
intent, word targets and angles), an internal-linking map for the whole
cluster, content-brief mode, per-section word counts, A/B/C title variants,
and FAQ schema export.

Pure Python 3 standard library. No API keys, no network calls — it produces
an honest writing skeleton; you add your own examples, data and voice.

## Usage

Single article outline (intent, A/B titles, section budgets, FAQ + schema):

```bash
python3 outline.py --topic "AI agents for small business" \
    --keyword "ai agents for small business" \
    --audience "small business owners" \
    --words 1800 \
    --output examples/sample_outline.md \
    --schema examples/sample_faq_schema.json
```

Keyword cluster + internal linking map:

```bash
python3 outline.py --topic "GEO audit" --keyword "geo audit" \
    --audience "small businesses" --cluster \
    --output examples/sample_cluster.md
```

Content brief (intent, angle, must-cover points, budget, schema):

```bash
python3 outline.py --topic "GEO audit" --keyword "geo audit cost" \
    --audience "small businesses" --words 1500 --brief \
    --output examples/sample_brief.md
```

Omit `--output` to print to the terminal. `--words` sets the target length;
the budget is split across sections (definition, how-it-works, comparison,
costs, mistakes, action plan, FAQ).

## How it works

- **Search intent** — rule-based from keyword wording: `cost/price/hire` →
  transactional, `vs/alternative` → comparison, `best/top/tools` →
  commercial, `how/what/guide` → informational, each with writing advice.
- **Keyword cluster** — pillar guide plus supporting angles (how it works,
  cost, best tools, mistakes, checklist, examples, audience-specific),
  each with slug, intent and word target.
- **Internal linking map** — pillar links to every supporting post; each
  supporting post links back to the pillar plus two siblings, so no page
  is orphaned.
- **FAQ schema** — valid FAQPage JSON-LD; replace the guidance answers
  with real answers before publishing.

## Verified demo

```
$ python3 outline.py --topic "AI agents for small business" \
    --keyword "ai agents for small business" \
    --audience "small business owners" --words 1800 \
    --output examples/sample_outline.md --schema examples/sample_faq_schema.json
Wrote examples/sample_outline.md
Wrote examples/sample_faq_schema.json (FAQ JSON-LD)

$ python3 outline.py --topic "GEO audit" --keyword "geo audit" \
    --audience "small businesses" --cluster --output examples/sample_cluster.md
Wrote examples/sample_cluster.md
```

Generated from those runs:

- Meta title (51/60): `AI Agents for Small Business: Complete Guide (2027)`
- Slug: `/ai-agents-for-small-business/`
- Cluster: **8 articles, 11,500 target words** — pillar `/geo-audit/`
  (2,200 words) + supporting posts incl. `/geo-audit-cost/`
  (transactional) and `/best-geo-audit-tools/` (commercial), with a full
  internal-linking map and publishing order.

Full outputs: [`examples/sample_outline.md`](examples/sample_outline.md),
[`examples/sample_cluster.md`](examples/sample_cluster.md),
[`examples/sample_brief.md`](examples/sample_brief.md),
[`examples/sample_faq_schema.json`](examples/sample_faq_schema.json).

## Tests

```bash
python3 -m unittest discover -s tests -v   # 8 tests
```

## Roadmap

- WordPress-ready export (blocks / Rank Math fields)
- Hindi/Hinglish outline mode
- Cannibalisation check across cluster keywords
