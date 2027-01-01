import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import convert_files
from charset_mnbvc import api, common_utils, verify


class TestCustomExtensions(unittest.TestCase):
    def _create_sample_tree(self, root: Path):
        (root / "a.txt").write_bytes("你好世界".encode("utf-8"))
        (root / "b.json").write_bytes('{"msg": "测试"}'.encode("utf-8"))
        (root / "c.jsonl").write_bytes('{"k": "语料"}\n'.encode("utf-8"))
        (root / "d.yml").write_bytes("name: 测试\n".encode("utf-8"))
        (root / "README").write_bytes("no ext".encode("utf-8"))

    def test_scan_dir_supports_multiple_extensions_and_wildcard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_tree(root)

            # Default .txt should only match a.txt (not extensionless README!)
            _, txt_files = api.scan_dir(str(root))
            self.assertEqual([Path(p).name for p in txt_files], ["a.txt"])

            # Comma-separated json/jsonl
            _, json_files = api.scan_dir(str(root), ext=".json,.jsonl")
            self.assertEqual(sorted(Path(p).name for p in json_files), ["b.json", "c.jsonl"])

            # List/tuple without leading dot
            _, yml_files = api.scan_dir(str(root), ext=["yml", "json"])
            self.assertEqual(sorted(Path(p).name for p in yml_files), ["b.json", "d.yml"])

            # Wildcard matches all files
            _, all_files = api.scan_dir(str(root), ext="*")
            self.assertEqual(
                sorted(Path(p).name for p in all_files),
                ["README", "a.txt", "b.json", "c.jsonl", "d.yml"],
            )

    def test_get_file_paths_and_from_dir_accept_custom_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_tree(root)

            paths = common_utils.get_file_paths(str(root), suffix=".json,.jsonl")
            self.assertEqual(sorted(Path(p).name for p in paths), ["b.json", "c.jsonl"])

            all_paths = common_utils.get_file_paths(str(root), suffix="*")
            self.assertEqual(len(all_paths), 5)

            count, results = api.from_dir(str(root), mode=2, ext=".json,.jsonl")
            self.assertEqual(count, 2)
            self.assertEqual(sorted(Path(r[0]).name for r in results), ["b.json", "c.jsonl"])

    def test_convert_files_cli_ext_and_revert_non_txt(self):
        with patch.object(sys, "argv", ["convert_files.py", "-i", "/tmp/data", "-e", ".json,.jsonl"]):
            args = convert_files.parse_args()
        self.assertEqual(args.ext, ".json,.jsonl")

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample.jsonl"
            raw_content = '{"text": "你好"}'.encode("gb18030")
            target.write_bytes(raw_content)

            ok, msg = convert_files.convert_file_to_utf8((str(target), "gb18030"))
            self.assertTrue(ok, msg)
            self.assertEqual(target.read_text(encoding="utf-8"), '{"text": "你好"}')

            # Revert should restore original sample.jsonl rather than sample.txt
            self.assertTrue(convert_files.revert_files(str(target)))
            self.assertEqual(target.read_bytes(), raw_content)
            self.assertFalse((Path(tmp) / "sample.txt").exists())

    def test_verify_process_accepts_custom_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.jsonl").write_text('{"a": "中文"}\n', encoding="utf-8")
            # Should run cleanly without raising
            verify.process(str(root), suffix=".jsonl")


if __name__ == "__main__":
    unittest.main()
