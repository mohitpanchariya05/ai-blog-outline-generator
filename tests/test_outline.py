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
