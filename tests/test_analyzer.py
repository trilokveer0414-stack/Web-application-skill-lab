"""Unit tests for the Previous Year Question Analyzer engine."""

from __future__ import annotations

import unittest

from app.analyzer import analyze_questions, parse_questions
from app.config import load_config


class TestParser(unittest.TestCase):
    def test_parses_year_headers_numbered_lists_and_marks(self) -> None:
        raw = """
        --- 2022 ---
        1. Explain 3NF and BCNF normalization. (10 marks)
        2. What are ACID properties in transactions? [5M]

        --- 2024 ---
        Q1. Differentiate between BCNF and 3NF. (10 marks)
        Q2. Explain two-phase locking protocol. (8 marks)
        """
        parsed = parse_questions(raw)
        self.assertEqual(len(parsed), 4)
        self.assertEqual(parsed[0].year, 2022)
        self.assertEqual(parsed[0].marks, 10)
        self.assertEqual(parsed[1].marks, 5)
        self.assertEqual(parsed[2].year, 2024)
        self.assertEqual(parsed[2].question_type, "Compare / Differentiate")

    def test_splits_inline_question_marks(self) -> None:
        raw = "What is paging? What is thrashing? Why do page faults happen?"
        parsed = parse_questions(raw)
        self.assertEqual(len(parsed), 3)

    def test_empty_input_returns_empty_list(self) -> None:
        self.assertEqual(parse_questions("   \n\n  "), [])


class TestAnalyzer(unittest.TestCase):
    def test_identifies_top_five_dbms_topics(self) -> None:
        sample = """
        --- 2022 ---
        1. Explain 1NF, 2NF, 3NF, and BCNF normalization. (10 marks)
        2. Explain ACID properties in database transactions. (8 marks)
        3. Draw an ER diagram for a library system. (10 marks)
        4. Compare B-tree and B+ tree indexing. (6 marks)
        5. Write SQL queries using JOIN and GROUP BY. (8 marks)
        --- 2023 ---
        1. Differentiate between BCNF and Third Normal Form. (10 marks)
        2. Explain two-phase locking and conflict serializability. (10 marks)
        3. Explain functional dependency and transitive dependency. (5 marks)
        4. Compare relational algebra and relational calculus. (6 marks)
        5. Write a short note on clustered indexing. (5 marks)
        --- 2024 ---
        1. Explain 3NF and BCNF normalization with lossless decomposition. (10 marks)
        2. What are ACID properties of a transaction? Discuss isolation levels. (10 marks)
        3. Explain log-based recovery and checkpointing. (8 marks)
        """
        result = analyze_questions(sample, top_n=5)
        self.assertEqual(result["summary"]["totalQuestions"], 13)
        self.assertEqual(len(result["topTopics"]), 5)
        self.assertEqual(result["topTopics"][0]["name"], "Database Normalization")
        self.assertEqual(result["topTopics"][0]["frequency"], 4)
        self.assertEqual(result["topTopics"][0]["rank"], 1)
        self.assertEqual(result["summary"]["yearsCovered"], [2022, 2023, 2024])
        self.assertTrue(len(result["repeatedQuestions"]) >= 1)

    def test_unsupervised_fallback_clusters_history_topics(self) -> None:
        sample = """
        1. Analyze the causes of the Industrial Revolution in Britain.
        2. Examine how the Industrial Revolution transformed urban labor.
        3. Discuss the economic impact of the Industrial Revolution.
        4. Evaluate the impact of the Treaty of Versailles on Europe.
        5. Assess the consequences of the Treaty of Versailles on peace.
        6. Compare the French Revolution and American Revolution.
        """
        result = analyze_questions(sample, top_n=5)
        top_names = [t["name"] for t in result["topTopics"]]
        self.assertTrue(any("Industrial Revolution" in name for name in top_names))
        self.assertTrue(any("Treaty" in name or "Versailles" in name for name in top_names))

    def test_custom_topic_hints_take_priority(self) -> None:
        sample = """
        1. Explain photosynthesis light reaction in green plants.
        2. Describe Calvin cycle in plants.
        3. Explain glycolysis pathway in cells.
        """
        result = analyze_questions(sample, top_n=3, topic_hints="Plant Energy, Glycolysis Pathway")
        names = [t["name"] for t in result["topTopics"]]
        self.assertIn("Plant Energy", names)
        self.assertIn("Glycolysis Pathway", names)
        self.assertEqual(result["topTopics"][0]["frequency"], 2)

    def test_empty_input_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            analyze_questions("   ")

    def test_config_loads_defaults(self) -> None:
        cfg = load_config()
        self.assertEqual(cfg.default_top_n, 5)
        self.assertGreaterEqual(cfg.max_input_chars, 1000)


if __name__ == "__main__":
    unittest.main()
