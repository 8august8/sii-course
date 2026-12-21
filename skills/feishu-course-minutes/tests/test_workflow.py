"""Offline tests. No user data, login or network access."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import course as c
import media
import publish

DAY = "2020-09-01"
ITEMS = [
    {"name": "0901示例课程1-02.mp4", "token": "second"},
    {"name": "0901示例课1-01.mp4", "token": "first"},
]


class RecordingSource(unittest.TestCase):
    def test_directory_lookup(self):
        pages = [
            {"files": [{"name": "示例课", "type": "file", "token": "file1"}],
             "has_more": True, "next_page_token": "next"},
            {"files": [{"name": "０９ 示例 课", "type": "folder", "token": "folder1"}]},
        ]
        with patch.object(c.Feishu, "call", side_effect=pages) as call:
            result = c.resolve_source("demo", "示例课程", ["示例课"])
        self.assertEqual(result, (c.folder(c.COURSE_ROOT)[0], "folder1"))
        self.assertEqual(call.call_args.args[-2:], ("--page-token", "next"))

    def test_no_guessing(self):
        folders = [dict(name="示例课", type="folder", token=t) for t in ("first", "second")]
        with patch.object(c.Feishu, "files", return_value=folders):
            for name in ("示例", "示例课"):
                self.assertRaisesRegex(ValueError, "--source", c.resolve_source, "demo", name, [])
        with patch.object(c.Feishu, "files", side_effect=RuntimeError("missing_scope")):
            self.assertRaisesRegex(RuntimeError, "--source", c.resolve_source, "demo", "示例课", [])

    @patch.object(c.Feishu, "call", side_effect=AssertionError("unexpected cloud call"))
    def test_source_cannot_be_destination(self, _call):
        url = "https://example.feishu.cn/drive/folder/source"
        a = SimpleNamespace(profile="demo", course="示例课", term="秋", year=2026,
                            source=url, dest=url, alias=None)
        with self.assertRaisesRegex(ValueError, "独立个人目录"):
            c.init(None, a)


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        cfg = {
            "profile": "demo",
            "source": "https://example.invalid/drive/folder/source",
            "course": "示例课",
            "year": 2020,
            "term": "秋",
            "aliases": ["示例课程"],
        }
        c.save(self.root / "course.json", cfg)
        c.save(
            self.root / "state.json",
            {
                "binding": [cfg[k] for k in ("profile", "source", "course", "year")],
                "lessons": {},
            },
        )
        folder = patch.object(c, "folder", return_value=("example.invalid", "source"))
        folder.start()
        self.addCleanup(folder.stop)
        self.co = c.Course(self.root, self.root / "work")
        guard = patch.object(
            c.Course, "call", side_effect=AssertionError("unexpected cloud call")
        )
        guard.start()
        self.addCleanup(guard.stop)

    def rec(self, items=ITEMS, hits=None):
        return self.co.classify(items, hits or {})["dates"][DAY]

    def test_order_candidates_and_conflicts(self):
        self.assertEqual(list(self.rec()["files"]), ["first", "second"])
        self.assertIn("不连续", self.rec(ITEMS[:1])["status"])
        dup = ITEMS + [dict(ITEMS[0], token="third")]
        self.assertIn("多个文件", self.rec(dup)["status"])
        self.co.cfg["choose"] = {DAY: ["first", "second"]}
        self.assertEqual(self.rec(dup)["status"], "待转")
        self.assertIn("可能已有", self.rec(hits={"demo1": DAY + " 课堂录音"})["status"])
        self.assertRaises(ValueError, c.parse, self.co.cfg, "2021-09-01示例课1-01.mp4")

    def test_same_day_unrelated_title(self):
        self.co.call = Mock(
            side_effect=[
                {"items": []},
                {"items": []},
                {"items": [{"token": "token1", "display_info": "算法介绍"}]},
            ]
        )
        self.assertIn("复核", self.rec(hits=self.co.search(ITEMS))["status"])

    def test_pagination(self):
        self.co.call = Mock(
            side_effect=[
                {"files": ITEMS[:1], "has_more": True, "page_token": "page2"},
                {"files": ITEMS[1:]},
            ]
        )
        self.assertEqual(self.co.inventory(None), ITEMS)
        self.assertEqual(self.co.call.call_args.args[-2:], ("--page-token", "page2"))

    def test_write_uncertain(self):
        self.co.cfg["direct"] = [DAY]
        self.co.call = Mock(
            side_effect=[{"auth_result": True}, {"auth_result": True}, TimeoutError()]
        )
        rec = self.rec(ITEMS[1:])
        self.assertRaises(TimeoutError, self.co.submit, DAY, rec)
        fresh = c.Course(self.root)
        self.assertEqual(fresh.rows[DAY]["pending"], "minute")
        self.assertIn("未知", fresh.classify(ITEMS[1:], {})["dates"][DAY]["status"])
        self.assertRaises(ValueError, fresh.submit, DAY, rec)

    def test_no_download_permission(self):
        self.co.call = Mock(return_value={"candidates": []})
        with patch.object(media, "binary", return_value="unused"):
            self.assertRaises(PermissionError, self.co.submit, DAY, self.rec())
        self.assertEqual(self.co.call.call_count, 1)
        self.assertFalse(self.co.rows[DAY].get("minute"))

    def test_submit_verify_and_replay(self):
        co = self.co
        co.call = Mock(
            side_effect=[
                {"folder_token": "folder1"},
                {"size": 150, "file_token": "file1"},
                {"minute_token": "minute1"},
            ]
        )
        rec = self.rec()
        with patch.object(
            media, "prepare", return_value={"duration": 120, "bytes": 150}
        ):
            co.submit(DAY, rec)
        self.assertEqual(self.rec()["status"], "已有")
        self.assertRaises(ValueError, co.submit, DAY, rec)
        self.assertEqual(co.call.call_count, 3)
        upload = co.call.call_args_list[1].args
        self.assertEqual(upload[upload.index("--folder-token") + 1], "folder1")
        self.assertRaises(ValueError, publish.render, co)
        row = co.rows[DAY]

        def reply(*args, cwd=None):
            if args[1] == "minutes":
                return {
                    "minute": {
                        "duration": 120000,
                        "title": row["name"],
                        "token": "minute1",
                    }
                }
            (Path(cwd) / "file.txt").write_text(
                "".join(
                    f"讲者 00:01:{s:02d}.000 " + "示例" * 100 + "\n"
                    for s in (1, 15, 29, 58)
                ),
                encoding="utf-8",
            )
            return {
                "minutes": [
                    {
                        "minute_token": "minute1",
                        "artifacts": {"summary": "摘要", "transcript_file": "file.txt"},
                    }
                ]
            }

        co.call = reply
        co.verify(DAY, row)
        self.assertEqual(row["verified"]["last"], "00:01:58")
        self.assertFalse(list(co.work.iterdir()))
        md, summary, data = publish.render(co)
        self.assertNotIn("drive/folder/", md)
        self.assertEqual(md.count("/minutes/"), 1)
        co.state.update(index="index1", summary=summary, indexed=sorted(data))
        co.call = Mock(return_value={"document": {"revision_id": 1, "content": md}})
        publish.publish(co, True)
        self.assertEqual(co.call.call_count, 1)

    def test_short_recording(self):
        self.co.call = Mock(
            return_value={"minute": {"token": "clip1", "duration": 4000}}
        )
        self.assertRaises(ValueError, self.co.verify, DAY, {"minute": "clip1"})

    def test_table_preserves_notes(self):
        header = "".join(
            "<th>" + s + "</th>"
            for s in ("课次", "日期", "源视频段数", "妙记时长", "链接", "说明")
        )
        xml = (
            '<doc><table id="tab"><thead><tr>'
            + header
            + '</tr></thead><tbody><tr><td>1</td><td>09 月 01 日</td><td>2</td><td>1:00:00</td><td><a href="item1">查看</a></td><td>自写备注</td></tr></tbody></table></doc>'
        )
        data = {DAY: ["1", "09 月 01 日", "2", "1:00:00", "item1", "说明"]}
        self.assertIsNone(publish.extend_table(xml, data))
        data["2020-09-08"] = ["2", "09 月 08 日", "1", "1:10:00", "item2", "新增"]
        bid, results = publish.extend_table(xml, data)
        self.assertEqual(bid, "tab")
        self.assertIn("自写备注", results)
        self.assertIn("item2", results)
        self.assertRaises(
            ValueError, publish.extend_table, xml.replace("item1", "other"), data
        )

    def test_changed_scan(self):
        c.save(self.root / "scan.json", self.co.classify(ITEMS, {}))
        self.co.inventory = Mock(return_value=ITEMS[1:])
        self.co.search = Mock(return_value={})
        self.assertRaises(
            ValueError,
            c.submit,
            self.co,
            SimpleNamespace(apply=True, date=[DAY], inventory=None),
        )

    def test_media(self):
        try:
            media.binary()
        except RuntimeError:
            self.skipTest("FFmpeg not installed")
        files = [self.root / f"{n:04}.mp4" for n in range(2)]
        for n, p in enumerate(files):
            media.ff(
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=size=320x180:rate=10:duration=7",
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency={440 + 100 * n}:duration=7",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-shortest",
                str(p),
            )
        self.assertRaises(
            ValueError, media.merge, [files[0], files[0]], self.root / "duplicate.mp4"
        )
        result = media.merge(files, self.root / "out.mp4")
        self.assertAlmostEqual(result["duration"], 14, delta=0.2)
        self.assertEqual(len(result["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
