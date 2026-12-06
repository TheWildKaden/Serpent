import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import serpent

class SerpentTests(unittest.TestCase):
    def test_dataset_import_and_query(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'data.jsonl'
            data.write_text(json.dumps({'source': 'test', 'text': 'Serpent coding assistant'}) + '\n')
            with patch.object(serpent, 'DB', Path(folder) / 'test.sqlite3'):
                self.assertEqual(serpent.ingest(data), 1)
                self.assertEqual(json.loads(serpent.dataset_search('coding'))[0]['source'], 'test')
                self.assertEqual(json.loads(serpent.dataset_search('unmatched')), [])
                self.assertEqual(json.loads(serpent.dataset_search('" OR *')), [])

    def test_invalid_dataset_not_partially_inserted(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'data.jsonl'
            data.write_text('{"text":"valid"}\n{"text":12}\n')
            with patch.object(serpent, 'DB', Path(folder) / 'test.sqlite3'):
                with self.assertRaises(ValueError):
                    serpent.ingest(data)
                self.assertFalse(serpent.DB.exists())

    def test_private_and_mixed_dns_rejected(self):
        for addresses in [('127.0.0.1',), ('93.184.216.34', '10.0.0.1'), ('::1',)]:
            with patch('serpent.socket.getaddrinfo', return_value=[(None,None,None,None,(ip,80)) for ip in addresses]):
                with self.assertRaises(ValueError):
                    serpent.public_url('https://example.com')

    def test_non_http_and_credentials_rejected(self):
        for url in ('file:///etc/passwd', 'https://user:password@example.com', 'ftp://example.com'):
            with self.assertRaises(ValueError):
                serpent.public_url(url)

if __name__ == '__main__':
    unittest.main()
