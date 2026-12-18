#!/usr/bin/env python3
"""AI Blog Outline Generator v2.

Turn a topic + target keyword into a ready-to-write SEO blog outline:
meta title/description (with character counts), slug, search intent,
A/B title variants, H2/H3 structure with a word budget per section,
internal-link ideas, and an FAQ skeleton with FAQPage JSON-LD schema.

v2 adds: keyword-cluster planning (one pillar article + supporting
articles), an internal-linking map for the cluster, and a full content
brief (intent, audience, angle, must-cover points, CTA, schema).

Pure Python stdlib. No API keys, no network.

Usage:
  python3 outline.py --topic "AI agents for small business" \
      --keyword "ai agents for small business" --audience "small business owners"
  python3 outline.py --topic "GEO audit" --keyword "geo services cost in india" \
      --cluster --output cluster.md
  python3 outline.py --topic "AI agents" --keyword "ai agents" --brief
"""
import argparse
import json
import re
import sys
from pathlib import Path


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:70].rstrip("-")


def title_case(text: str) -> str:
    small = {"a", "an", "the", "for", "of", "in", "on", "to", "and", "vs"}
    words = text.strip().split()
    return " ".join(w if (i and w.lower() in small) else (w.upper() if w.lower() in {"ai", "seo", "geo", "saas"} else w[:1].upper() + w[1:])
                    for i, w in enumerate(words))


def meta_title(topic: str, keyword: str, year: int = 2027) -> str:
    base = title_case(topic)
    candidate = f"{base}: Complete Guide ({year})"
    if keyword.lower() not in candidate.lower() and len(keyword) + len(base) < 45:
        candidate = f"{title_case(keyword)} — {base} ({year})"
    return candidate[:60].rstrip(" -—:")


def meta_description(topic: str, keyword: str, audience: str) -> str:
    who = audience or "beginners"
    desc = (f"Learn {topic.lower()} step by step. Practical {keyword} guide for {who}: "
            f"what it is, how it works, costs, mistakes to avoid, and a simple action plan.")
    return desc[:155].rsplit(" ", 1)[0].rstrip(",;:") if len(desc) > 155 else desc


# ------------------------------------------------------------------- v2 ----
def detect_intent(keyword: str) -> dict:
    """Classify search intent from keyword wording (simple rule heuristic)."""
    k = keyword.lower()
    rules = [
        ("transactional", ("buy", "price", "pricing", "cost", "hire", "service",
                           "services", "agency", "near me", "order", "discount"),
         "Reader is close to paying. Lead with price ranges, packages and a clear CTA."),
        ("comparison", (" vs ", "versus", "alternative", "alternatives", "compare",
                        "comparison", "difference between"),
         "Reader is choosing between options. Use a comparison table and a verdict."),
        ("commercial", ("best", "top", "review", "reviews", "tools", "software",
                        "recommended"),
         "Reader is shortlisting. Rank options honestly with pros, cons and prices."),
        ("informational", ("how", "what", "why", "guide", "tutorial", "examples",
                           "meaning", "explained", "checklist", "tips"),
         "Reader wants to learn. Answer first, then steps, examples and mistakes."),
    ]
    for intent, signals, advice in rules:
        if any(s in k for s in signals):
            return {"intent": intent, "advice": advice}
    return {"intent": "informational",
            "advice": "No strong buying signal. Teach first, sell softly at the end."}


def title_variants(topic: str, keyword: str, year: int = 2027) -> list[dict]:
    """A/B/C title options: guide, benefit-led, and question-led."""
    t, k = title_case(topic), title_case(keyword)
    variants = [
        ("A — Guide", meta_title(topic, keyword, year)),
        ("B — Benefit", f"{k}: Practical Steps, Costs and Mistakes ({year})"[:60].rstrip(" -—:")),
        ("C — Question", f"What Is {t}? A Beginner-Friendly Answer ({year})"[:60].rstrip(" -—:")),
    ]
    return [{"variant": v, "title": title, "chars": len(title)} for v, title in variants]


SECTION_PLAN = [
    # (key, share of total words)
    ("Introduction (answer-first)", 0.07),
    ("Definition — what it is, in plain English", 0.15),
    ("How it works, step by step", 0.22),
    ("Options compared", 0.20),
    ("Costs, time and what to expect", 0.13),
    ("Common mistakes to avoid", 0.10),
    ("Simple action plan for this week", 0.08),
    ("FAQ", 0.05),
]


def section_word_counts(words: int) -> list[dict]:
    """Split the target word count across sections (rounded to nearest 10)."""
    plan, allocated = [], 0
    for i, (name, share) in enumerate(SECTION_PLAN):
        if i == len(SECTION_PLAN) - 1:
            count = max(50, words - allocated)
        else:
            count = max(50, round(words * share / 10) * 10)
            allocated += count
        plan.append({"section": name, "words": count})
    return plan


def faq_items(topic: str, keyword: str, audience: str) -> list[dict]:
    k, who = keyword.strip().lower(), audience.strip() or "beginners"
    return [
        {"question": f"What is {k}?",
         "answer": f"{title_case(topic)} explained in 2–3 plain-English sentences, "
                   "with one small real example."},
        {"question": f"How much does {k} cost?",
         "answer": "Give a realistic price range, label estimates as estimates, "
                   "and link to the costs section of the article."},
        {"question": f"Is {k} worth it for {who}?",
         "answer": "Honest yes/no with the conditions where it pays off — no hype."},
        {"question": f"How long does {k} take to show results?",
         "answer": "Realistic timeline, plus what to measure every week."},
    ]


def faq_schema(topic: str, keyword: str, audience: str) -> str:
    """FAQPage JSON-LD. Replace the guidance answers with real ones first."""
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": item["question"],
             "acceptedAnswer": {"@type": "Answer", "text": item["answer"]}}
            for item in faq_items(topic, keyword, audience)
        ],
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def keyword_cluster(topic: str, keyword: str, audience: str = "") -> list[dict]:
    """One pillar article + supporting articles around the target keyword."""
    k, who = keyword.strip().lower(), audience.strip() or "beginners"
    specs = [
        ("pillar", keyword.strip(), 2200,
         "Complete guide that every supporting article links back to."),
        ("supporting", f"how {k} works", 1500, "Step-by-step explainer."),
        ("supporting", f"{k} cost", 1300, "Prices, packages and what affects cost."),
        ("supporting", f"best {k} tools", 1600, "Honest tool shortlist with pros/cons."),
        ("supporting", f"{k} mistakes to avoid", 1200, "Beginner pitfalls and fixes."),
        ("supporting", f"{k} checklist", 1000, "Tick-box checklist / lead magnet."),
        ("supporting", f"{k} examples", 1300, "Real-world examples with numbers."),
        ("supporting", f"{k} for {who}", 1400, f"Audience-specific angle for {who}."),
    ]
    cluster = []
    for role, kw, words, angle in specs:
        cluster.append({
            "role": role, "keyword": kw, "slug": f"/{slugify(kw)}/",
            "title": meta_title(kw, kw), "intent": detect_intent(kw)["intent"],
            "words": words, "angle": angle,
        })
    return cluster


def internal_linking_map(cluster: list[dict]) -> list[dict]:
    """Pillar links to all supporting posts; each supporting post links back
    to the pillar plus its two nearest siblings (no orphan pages)."""
    pillar = cluster[0]
    supporting = cluster[1:]
    links = [{"from": pillar["slug"], "to": [c["slug"] for c in supporting],
              "anchor_hint": "link each supporting topic from the matching pillar section"}]
    for i, item in enumerate(supporting):
        siblings = [supporting[(i + 1) % len(supporting)]["slug"],
                    supporting[(i + 2) % len(supporting)]["slug"]]
        links.append({"from": item["slug"], "to": [pillar["slug"], *siblings],
                      "anchor_hint": "pillar link in intro or conclusion; siblings where relevant"})
    return links


def build_cluster_plan(topic: str, keyword: str, audience: str = "") -> str:
    cluster = keyword_cluster(topic, keyword, audience)
    links = internal_linking_map(cluster)
    lines = [f"# Keyword Cluster Plan — {title_case(topic)}", "",
             f"- **Pillar keyword:** {keyword.strip().lower()}",
             f"- **Articles:** {len(cluster)} (1 pillar + {len(cluster) - 1} supporting)",
             f"- **Total target words:** {sum(c['words'] for c in cluster)}", "",
             "| Role | Keyword | Intent | Words | Slug | Working title |",
             "|---|---|---|---:|---|---|"]
    for c in cluster:
        lines.append(f"| {c['role']} | {c['keyword']} | {c['intent']} | {c['words']} "
                     f"| {c['slug']} | {c['title']} |")
    lines += ["", "## Angles", ""]
    lines += [f"- **{c['keyword']}** — {c['angle']}" for c in cluster]
    lines += ["", "## Internal linking map", ""]
    for link in links:
        lines.append(f"- `{link['from']}` → " + ", ".join(f"`{t}`" for t in link["to"]))
        lines.append(f"  - _{link['anchor_hint']}_")
    lines += ["", "## Publishing order", "",
              "1. Pillar first, so supporting posts have something to link to.",
              "2. Cost + checklist next (closest to buying intent / lead capture).",
              "3. Then how-it-works, tools, examples, mistakes, audience angle.",
              "4. After each post, add its link into the pillar and re-check anchors.",
              "", "_Generated by ai-blog-outline-generator v2 — validate keywords "
              "with real search data before committing._", ""]
    return "\n".join(lines)


def build_brief(topic: str, keyword: str, audience: str = "", words: int = 1500) -> str:
    who = audience.strip() or "beginners"
    intent = detect_intent(keyword)
    lines = [f"# Content Brief — {title_case(topic)}", "",
             f"- **Target keyword:** {keyword.strip().lower()}",
             f"- **Slug:** /{slugify(keyword)}/",
             f"- **Audience:** {who}",
             f"- **Search intent:** {intent['intent']} — {intent['advice']}",
             f"- **Target length:** ~{words} words",
             f"- **Angle:** practical, beginner-friendly, real examples and honest "
             f"costs; no hype, no guaranteed results.",
             "- **CTA:** one clear next step at the end (checklist, audit, or contact).",
             "", "## Title variants (A/B test)", ""]
    lines += [f"- **{v['variant']}** ({v['chars']}/60): {v['title']}"
              for v in title_variants(topic, keyword)]
    lines += ["", "## Word budget by section", "",
              "| Section | Words |", "|---|---:|"]
    lines += [f"| {s['section']} | {s['words']} |" for s in section_word_counts(words)]
    lines += ["", "## Must cover", "",
              "- Direct answer in the first 2 sentences (answer-first intro).",
              "- One comparison table (option / best for / price / limits).",
              "- Realistic cost ranges, estimates labelled as estimates.",
              "- At least 3 internal links (pillar, related guide, service page).",
              "- FAQ section + FAQPage schema below (replace guidance answers).",
              "", "## FAQ schema (JSON-LD)", "", "```json",
              faq_schema(topic, keyword, audience), "```", "",
              "_Generated by ai-blog-outline-generator v2._", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- outline --
def build_outline(topic: str, keyword: str, audience: str = "", words: int = 1500) -> str:
    t, k = topic.strip(), keyword.strip().lower()
    who = audience.strip() or "beginners"
    mt, md = meta_title(t, k), meta_description(t, k, who)
    intent = detect_intent(k)
    budget = {s["section"]: s["words"] for s in section_word_counts(words)}
    sections = [
        (f"What Is {title_case(t)}? (Plain-English Definition)",
         budget["Definition — what it is, in plain English"],
         ["One-sentence definition a beginner can repeat",
          f"Why {k} matters now, with one real example",
          "Who it is for — and who should skip it"]),
        (f"How {title_case(t)} Works, Step by Step",
         budget["How it works, step by step"],
         ["Step 1–3 walkthrough with a small example",
          "Tools or inputs needed before starting",
          "What good output looks like (show, don't just tell)"]),
        (f"{title_case(k)}: Options Compared",
         budget["Options compared"],
         ["Comparison table: option, best for, price, limits",
          "Free vs paid — when paying is worth it",
          "My honest recommendation for " + who]),
        ("Costs, Time and What to Expect",
         budget["Costs, time and what to expect"],
         ["Realistic price ranges (label estimates as estimates)",
          "Time to first result and ongoing effort",
          "Hidden costs people forget"]),
        ("Common Mistakes to Avoid",
         budget["Common mistakes to avoid"],
         ["Mistake 1: copying generic advice without testing",
          "Mistake 2: skipping the basics / setup",
          "Mistake 3: no measurement, so no improvement"]),
        ("Simple Action Plan for This Week",
         budget["Simple action plan for this week"],
         ["Day 1–2: setup checklist",
          "Day 3–5: first small win",
          "Day 6–7: measure, fix, repeat"]),
    ]
    lines = [
        f"# {mt}", "",
        f"- **Target keyword:** {k}",
        f"- **Slug:** /{slugify(k)}/",
        f"- **Audience:** {who}",
        f"- **Search intent:** {intent['intent']} — {intent['advice']}",
        f"- **Target length:** ~{words} words (per-section budget below)",
        f"- **Meta title ({len(mt)}/60):** {mt}",
        f"- **Meta description ({len(md)}/155):** {md}",
        "",
        "## Title variants (A/B test)",
        "",
    ]
    lines += [f"- **{v['variant']}** ({v['chars']}/60): {v['title']}"
              for v in title_variants(t, k)]
    lines += [
        "",
        f"## Introduction (answer-first, ~{budget['Introduction (answer-first)']} words)",
        f"- Open with the direct answer about {k} in the first 2 sentences.",
        "- One practical example or number. Then: what this guide covers.",
        "",
    ]
    for h2, section_words, bullets in sections:
        lines.append(f"## {h2} (~{section_words} words)")
        lines += [f"- {b}" for b in bullets]
        lines.append("")
    lines += [
        "## Internal links to add",
        "- Link to your main service/product page related to this topic.",
        "- Link to 2 related guides; link back from those guides to this post.",
        "- One call to action at the end (checklist, audit, or contact).",
        "- Planning a cluster? Run with `--cluster` for the full linking map.",
        "",
        f"## FAQ (~{budget['FAQ']} words)",
    ]
    for item in faq_items(t, k, who):
        lines += [f"### {item['question']}", f"_{item['answer']}_", ""]
    lines += [
        "## FAQ schema (JSON-LD — replace guidance answers before publishing)",
        "",
        "```json",
        faq_schema(t, k, who),
        "```",
        "",
        "## Conclusion",
        "- Recap the action plan in 3 bullets. End with one clear next step.",
        "",
        "_Generated by ai-blog-outline-generator v2 — a writing skeleton, "
        "add your own examples, data and voice before publishing._", "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Generate an SEO blog outline in markdown.")
    p.add_argument("--topic", required=True, help="Blog topic, e.g. 'AI agents for small business'")
    p.add_argument("--keyword", required=True, help="Target keyword, e.g. 'ai agents for small business'")
    p.add_argument("--audience", default="", help="Who it is for, e.g. 'small business owners'")
    p.add_argument("--words", type=int, default=1500, help="Target word count (default 1500)")
    p.add_argument("--cluster", action="store_true",
                   help="Output a keyword-cluster plan + internal linking map instead")
    p.add_argument("--brief", action="store_true",
                   help="Output a content brief (intent, A/B titles, budget, schema) instead")
    p.add_argument("--schema", help="Also write FAQ JSON-LD schema to this .json file")
    p.add_argument("--output", help="Write markdown here (default: print to stdout)")
    args = p.parse_args(argv)
    if args.words < 300:
        print("Error: --words should be at least 300", file=sys.stderr)
        return 1
    if args.cluster:
        text = build_cluster_plan(args.topic, args.keyword, args.audience)
    elif args.brief:
        text = build_brief(args.topic, args.keyword, args.audience, args.words)
    else:
        text = build_outline(args.topic, args.keyword, args.audience, args.words)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(text)
    if args.schema:
        Path(args.schema).parent.mkdir(parents=True, exist_ok=True)
        Path(args.schema).write_text(
            faq_schema(args.topic, args.keyword, args.audience) + "\n", encoding="utf-8")
        print(f"Wrote {args.schema} (FAQ JSON-LD)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
