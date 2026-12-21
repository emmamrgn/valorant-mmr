import io
import unittest
from unittest.mock import patch

import numpy as np

from src.mmr_markov import MatchPoint, build_mmr_graph


class BuildMmrGraphTests(unittest.TestCase):
    def test_markov_model_uses_unmodified_competitive_history(self):
        history = [
            MatchPoint(
                date=f"2025-01-{i + 1:02}",
                elo=800 + i * 10,
                rr_delta=10 if i % 2 else -10,
                result="win" if i % 2 else "loss",
            )
            for i in range(10)
        ]
        simulations = np.zeros((1000, len(history)), dtype=int)

        with (
            patch("src.mmr_markov.fetch_mmr_history", return_value=history),
            patch("src.mmr_markov.fetch_radiant_threshold_rr", return_value=300),
            patch("src.mmr_markov.simulate_order2", return_value=simulations),
            patch("src.mmr_markov.plot_comparison", return_value=io.BytesIO()),
            patch("src.mmr_markov.ControlledMarkovChainOrder2.fit", autospec=True) as fit,
        ):
            image, threshold = build_mmr_graph("player", "tag", "eu")

        self.assertIsNotNone(image)
        self.assertEqual(threshold, 300)
        self.assertIs(fit.call_args.args[1], history)


if __name__ == "__main__":
    unittest.main()
class BuildMmrGraphTests(unittest.TestCase):
    def test_markov_model_uses_unmodified_competitive_history(self):
        history = [
            MatchPoint(
                date=f"2025-01-{i + 1:02}",
                elo=800 + i * 10,
                rr_delta=10 if i % 2 else -10,
                result="win" if i % 2 else "loss",
            )
            for i in range(10)
        ]
        simulations = np.zeros((1000, len(history)), dtype=int)

        with (
            patch("src.mmr_markov.fetch_mmr_history", return_value=history),
            patch("src.mmr_markov.fetch_radiant_threshold_rr", return_value=300),
            patch("src.mmr_markov.simulate_order2", return_value=simulations),
            patch("src.mmr_markov.plot_comparison", return_value=io.BytesIO()),
            patch("src.mmr_markov.ControlledMarkovChainOrder2.fit", autospec=True) as fit,
        ):
            image, threshold = build_mmr_graph("player", "tag", "eu")

        self.assertIsNotNone(image)
        self.assertEqual(threshold, 300)
        self.assertIs(fit.call_args.args[1], history)


if __name__ == "__main__":
    unittest.main()
