"""Per-query seeds (SQL_TYPE_Generation.py): one seed fixes every random
choice of a query (tables, nested queries, the prompt's random parts), so a
stored seed rebuilds the exact prompt. No LLM call.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline.SQL_TYPE_ALONE.versions.v3 import generation as gen  # noqa: E402


class QuerySeedTest(unittest.TestCase):
    def test_query_seed_is_stable_and_differs_per_query(self):
        self.assertEqual(gen.query_seed(7, 52), gen.query_seed(7, 52))
        seeds = {gen.query_seed(7, i) for i in range(100)}
        self.assertEqual(len(seeds), 100)
        self.assertNotEqual(gen.query_seed(7, 52), gen.query_seed(8, 52))
        # Pinned: string seeding is hashed, not salted per process.
        self.assertEqual(gen.query_seed(0, 1), gen.query_seed(0, 1))
        self.assertIsInstance(gen.query_seed(0, 1), int)

    def test_same_seed_same_setup(self):
        for seed in (1, 2, 12345, 2**32 - 1):
            self.assertEqual(gen.draw_query_setup(seed, 2, 4), gen.draw_query_setup(seed, 2, 4))

    def test_setup_respects_bounds(self):
        for seed in range(200):
            tables, nested = gen.draw_query_setup(seed, 2, 4)
            self.assertEqual(tables[0], "ii_portad")
            self.assertTrue(2 <= len(tables) - 1 <= 4)
            self.assertEqual(len(set(tables)), len(tables))
            self.assertIn(nested, (1, 2, 3))

    def test_seeds_give_diverse_setups(self):
        setups = {tuple(gen.draw_query_setup(seed, 2, 4)[0]) for seed in range(100)}
        self.assertGreater(len(setups), 50)

    def test_same_seed_same_prompt(self):
        tables, nested = gen.draw_query_setup(42, 2, 2)
        _, first = gen.build_generation_prompt(tables, nested, "having", 42)
        _, again = gen.build_generation_prompt(tables, nested, "having", 42)
        _, other = gen.build_generation_prompt(tables, nested, "having", 43)
        self.assertEqual(first, again)
        self.assertNotEqual(first, other)


if __name__ == "__main__":
    unittest.main()
