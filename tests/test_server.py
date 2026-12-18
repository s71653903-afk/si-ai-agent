import sqlite3
import tempfile
import unittest
from pathlib import Path

import server


class ConversationStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "test.sqlite3"
        server.init_database(self.database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_conversation_messages_persist_and_delete_as_a_unit(self):
        conversation_id = server.create_conversation(path=self.database)
        server.save_exchange(
            conversation_id,
            "سؤال تجريبي",
            "إجابة تجريبية",
            "openai",
            path=self.database,
        )

        self.assertTrue(server.conversation_exists(conversation_id, self.database))
        self.assertEqual(
            server.load_history(conversation_id, path=self.database),
            [
                {"role": "user", "content": "سؤال تجريبي"},
                {"role": "assistant", "content": "إجابة تجريبية"},
            ],
        )
        self.assertEqual(server.list_conversations(self.database)[0]["title"], "سؤال تجريبي")

        with sqlite3.connect(self.database) as db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))
            remaining = db.execute(
                "SELECT COUNT(*) FROM messages WHERE conversation_id=?",
                (conversation_id,),
            ).fetchone()[0]
        self.assertEqual(remaining, 0)

    def test_knowledge_retrieval_returns_relevant_documents(self):
        server.add_knowledge(
            "سياسة الإرجاع",
            "يمكن إعادة المنتجات خلال ثلاثين يومًا من تاريخ الشراء.",
            path=self.database,
        )
        server.add_knowledge(
            "دليل الدعم",
            "تواصل مع فريق الدعم عبر البريد الإلكتروني.",
            path=self.database,
        )

        results = server.retrieve_knowledge("ما سياسة الإرجاع للمنتجات؟", path=self.database)

        self.assertEqual([item["title"] for item in results], ["سياسة الإرجاع"])
        self.assertEqual(len(server.list_knowledge(self.database)), 2)

    def test_legacy_message_database_is_migrated_without_losing_history(self):
        legacy_database = Path(self.temp_dir.name) / "legacy.sqlite3"
        with sqlite3.connect(legacy_database) as db:
            db.execute(
                "CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT, "
                "role TEXT, content TEXT, provider TEXT, created_at DATETIME)"
            )
            db.execute(
                "INSERT INTO messages VALUES (1, 'old-browser-session', 'user', "
                "'رسالة قديمة', NULL, CURRENT_TIMESTAMP)"
            )
            db.execute(
                "INSERT INTO messages VALUES (2, 'old-browser-session', 'assistant', "
                "'رد قديم', 'openai', CURRENT_TIMESTAMP)"
            )

        server.init_database(legacy_database)
        conversation = server.list_conversations(legacy_database)[0]

        self.assertEqual(conversation["title"], "رسالة قديمة")
        self.assertEqual(
            server.load_history(conversation["id"], path=legacy_database),
            [
                {"role": "user", "content": "رسالة قديمة"},
                {"role": "assistant", "content": "رد قديم"},
            ],
        )


if __name__ == "__main__":
    unittest.main()
