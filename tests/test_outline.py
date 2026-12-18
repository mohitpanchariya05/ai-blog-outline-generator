import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import outline


class TestOutline(unittest.TestCase):
    def test_slugify(self):
        self.assertEqual(outline.slugify("GEO Services Cost in India!"),
                         "geo-services-cost-in-india")

    def test_meta_lengths(self):
        self.assertLessEqual(len(outline.meta_title("AI agents for small business",
                                                    "ai agents for small business")), 60)
        self.assertLessEqual(len(outline.meta_description("AI agents", "ai agents",
                                                          "owners")), 155)

    def test_outline_contains_keyword_faq_and_slug(self):
        text = outline.build_outline("AI agents for small business",
                                     "ai agents for small business",
                                     "small business owners", 1800)
        self.assertIn("/ai-agents-for-small-business/", text)
        self.assertIn("## FAQ", text)
        self.assertIn("Common Mistakes", text)
        self.assertIn("small business owners", text)


if __name__ == "__main__":
    unittest.main()


class TestOutlineV2(unittest.TestCase):
    def test_detect_intent(self):
        self.assertEqual(outline.detect_intent("geo services cost in india")["intent"],
                         "transactional")
        self.assertEqual(outline.detect_intent("chatgpt vs gemini")["intent"], "comparison")
        self.assertEqual(outline.detect_intent("best ai tools")["intent"], "commercial")
        self.assertEqual(outline.detect_intent("how ai agents work")["intent"],
                         "informational")

    def test_keyword_cluster_and_linking_map(self):
        cluster = outline.keyword_cluster("GEO audit", "geo audit", "small businesses")
        self.assertEqual(cluster[0]["role"], "pillar")
        self.assertGreaterEqual(len(cluster), 7)
        slugs = [c["slug"] for c in cluster]
        self.assertEqual(len(slugs), len(set(slugs)))
        links = outline.internal_linking_map(cluster)
        # Pillar links to every supporting post; every post links to pillar.
        self.assertEqual(set(links[0]["to"]), set(slugs[1:]))
        for link in links[1:]:
            self.assertIn(slugs[0], link["to"])
        plan = outline.build_cluster_plan("GEO audit", "geo audit", "small businesses")
        self.assertIn("Internal linking map", plan)

    def test_title_variants_and_word_budget(self):
        variants = outline.title_variants("AI agents", "ai agents")
        self.assertEqual(len(variants), 3)
        self.assertTrue(all(v["chars"] <= 60 for v in variants))
        budget = outline.section_word_counts(1800)
        self.assertAlmostEqual(sum(s["words"] for s in budget), 1800, delta=60)

    def test_faq_schema_is_valid_jsonld(self):
        import json
        data = json.loads(outline.faq_schema("AI agents", "ai agents", "owners"))
        self.assertEqual(data["@type"], "FAQPage")
        self.assertEqual(len(data["mainEntity"]), 4)
        self.assertIn("acceptedAnswer", data["mainEntity"][0])

    def test_brief_contains_intent_and_schema(self):
        brief = outline.build_brief("GEO audit", "geo audit cost", "agencies", 1500)
        self.assertIn("transactional", brief)
        self.assertIn("FAQPage", brief)
        self.assertIn("Title variants", brief)
