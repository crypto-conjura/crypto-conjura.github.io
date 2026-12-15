"""The topic overview and the linked listings should count the same pages."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from gen_topics import topic_counts


class TopicCountTests(unittest.TestCase):
    def test_successor_replaces_withdrawn_statement(self):
        archived = {"category": "withdrawn", "topics": ["shared", "old"]}
        current = {"category": "research-open", "topics": ["shared", "new"]}
        self.assertEqual(topic_counts([archived, current]), {"shared": 1, "new": 1})
        self.assertEqual(archived["topics"], ["shared", "old"])
