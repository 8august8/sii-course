"""Feishu lecture workflow. All cloud writes require an explicit action and --apply."""

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

import media

HOME = Path.home() / ".local/share/feishu-course-minutes"
COURSE_ROOT = "https://sii-czxy.feishu.cn/drive/folder/OFa4fYG2ply0p7d0FficHyD6n8b"
TOKEN = re.compile(r"[a-zA-Z0-9_-]{5,128}")
# Examples: 0916课程名1-01.mp4, 2026-09-16 课程名 第1课-02（备注）.mp4
FILENAME = re.compile(
    r"(?:(20\d\d)[._-]?)?(\d\d)[._-]?(\d\d)[ _-]*(.+?)\s*第?(\d+)(?:课|讲)?[-_ ]+(\d+)(?:[（(].*?[）)])?\.mp4$",
    re.IGNORECASE,
)


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def token(t):
    check(isinstance(t, str) and TOKEN.fullmatch(t), "无效的资源标识")
    return t


def read(p):
    return p.read_text(encoding="utf-8")


def load(p):
    return json.loads(read(p))


def save(p, data):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=p.parent, delete=False
    ) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, p)


def show(data):
    print(json.dumps(data, ensure_ascii=False, indent=2), flush=True)


def folder(url):
    u = urlsplit(url)
    m = re.fullmatch("/drive/folder/([a-zA-Z0-9_-]+)/?", u.path)
    check(
        u.scheme == "https" and re.fullmatch(r"[a-z0-9-]+\.feishu\.cn", u.netloc) and m,
        "请提供真实租户的飞书云盘文件夹链接",
    )
    return u.netloc, token(m[1])


def norm(x):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", x)).casefold()


def parse(cfg, name):
    m = FILENAME.fullmatch(name.strip())
    if not m:
        raise ValueError("无法识别文件名")
    year, mm, dd, course, no, part = m.groups()
    check(
        norm(course.strip(" _-"))
        in {norm(n) for n in [cfg["course"], *cfg.get("aliases", [])]},
        "课程名不匹配",
    )
    date = dt.date(int(year or cfg["year"]), int(mm), int(dd))
    check(date.year == cfg["year"] and int(part) > 0 and int(no) > 0, "年份或段号异常")
    return date.isoformat(), int(no), int(part)


def group(cfg, items):
    groups = {}
    review = []
    known = {}
    for item in items:
        name = item["name"]
        if not name.lower().endswith(".mp4"):
            review.append([name, "未处理的文件或子目录"])
            continue
        t = token(item["token"])
        if t in known:
            check(known[t] == name, "同一标识对应不同名称")
            continue
        known[t] = name
        try:
            day, no, part = parse(cfg, name)
        except ValueError as e:
            review.append([name, str(e)])
            continue
        groups.setdefault(day, []).append((no, part, t, name))
    rows = {}
    for date, values in sorted(groups.items()):
        picks = cfg.get("choose", {}).get(date)
        if picks:
            check(set(picks) <= {i[2] for i in values}, f"{date} 选定的文件不在源目录")
            picked = [i for i in values if i[2] in picks]
            check(
                {i[:2] for i in picked} == {i[:2] for i in values},
                "选择不能丢失课次或段号",
            )
            values = picked
        values.sort()
        nums = [x[1] for x in values]
        reason = ""
        if len({i[0] for i in values}) != 1:
            reason = "同日多个课次"
        elif len(set(nums)) != len(nums):
            reason = "同段有多个文件，请核对音频"
        elif nums != list(range(1, len(nums) + 1)):
            reason = "段号不连续"
        rows[date] = {
            "no": str(values[0][0]),
            "files": {i[2]: i[3] for i in values},
            "issue": reason,
        }
    return rows, review


def title(cfg, date, no):
    return f"{cfg['course']} 第{no}课（{date}）"


def hms(ms):
    sec = ms // 1000
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}"


class Feishu:
    def __init__(self, profile, path=None):
        self.profile = profile
        self.path = path

    def call(self, *args, cwd=None, exe=None):
        env = None
        if exe:
            check(
                args[:2] == ("drive", "+preview")
                and "--type" in args
                and args[args.index("--type") + 1] == "mp4_360p",
                "分段工具仅用于预览",
            )
            env = {
                **os.environ,
                "COURSE_PREVIEW_TOKEN": args[args.index("--file-token") + 1],
            }
        cmd = [
            str(exe or "lark-cli"),
            "--profile",
            self.profile,
            "--as",
            "user",
            *args,
        ]
        p = subprocess.run(
            cmd,
            cwd=cwd or self.path,
            check=False,
            capture_output=True,
            encoding="utf-8",
            env=env,
        )
        try:
            obj = json.loads(p.stdout or p.stderr)
        except ValueError:
            raise RuntimeError(f"{args[:2]} 返回非 JSON，检查 CLI 与账号")
        check(isinstance(obj, dict), "CLI 响应格式异常")
        if p.returncode or not obj.get("ok"):
            err = obj.get("error") or {}
            results = (obj.get("data") or {}).get("minutes") or []
            if err.get("code") == 2091003 or any(
                i.get("status") == "processing" for i in results
            ):
                raise Processing()
            raise RuntimeError(
                f"{args[:2]} {err.get('code', '')} {str(err.get('message', '调用失败'))[:220]}"
            )
        return obj["data"]

    def pages(self, *args):
        seen = set()
        cursor = []
        while True:
            data = self.call(*args, *cursor)
            items = data.get("items", data.get("files"))
            check(isinstance(items, list), "API 未返回可识别列表")
            yield from items
            if not data.get("has_more"):
                break
            page = data.get("page_token") or data.get("next_page_token")
            check(page and page not in seen, "分页不完整")
            seen.add(page)
            cursor = ["--page-token", page]

    def files(self, parent):
        return self.pages(
            "drive", "files", "list", "--folder-token", parent, "--page-size", "100"
        )


def resolve_source(profile, course, aliases):
    host, root = folder(COURSE_ROOT)
    names = {norm(name) for name in [course, *aliases]}
    matches = set()
    try:
        for item in Feishu(profile).files(root):
            if item.get("type") != "folder":
                continue
            label = norm(item["name"])
            if label in names or re.sub(r"^\d+[._、-]?", "", label) in names:
                matches.add(token(item["token"]))
    except (RuntimeError, ValueError, OSError) as exc:
        raise RuntimeError(f"无法完整读取学院课程目录，请检查权限或用 --source 指定课程文件夹。{exc}") from exc
    check(len(matches) == 1, f"匹配到 {len(matches)} 个课程目录，请核对课程名或用 --source 指定")
    return host, matches.pop()


class Course(Feishu):
    def __init__(self, path, work=None):
        self.work = work
        self.cfg = load(path / "course.json")
        super().__init__(self.cfg["profile"], path)
        self.state = load(path / "state.json")
        self.rows = self.state["lessons"]
        self.host, self.src = folder(self.cfg["source"])
        check(
            [self.cfg[x] for x in ("profile", "source", "course", "year")]
            == self.state["binding"],
            "账号、目录、课程名或年份与台账不符。新课程请另建目录",
        )
        self.base = "https://" + self.host + "/"

    def flush(self):
        save(self.path / "state.json", self.state)

    def inventory(self, manual):
        if not manual:
            return list(self.files(self.src))
        items = load(manual)
        check(isinstance(items, list) and items, "清单不能为空")
        for start in range(0, len(items), 40):
            part = items[start : start + 40]
            body = {
                "request_docs": [
                    {"doc_token": token(i["token"]), "doc_type": "file"} for i in part
                ],
                "with_url": True,
            }
            metas = self.call(
                "drive", "metas", "batch_query", "--data", json.dumps(body)
            )["metas"]
            found = {i["doc_token"]: i for i in metas}
            for i in part:
                m = found.get(i["token"])
                check(
                    m
                    and m["title"] == i["name"]
                    and urlsplit(m.get("url", "")).hostname == self.host,
                    "手工清单与飞书文件名、权限或租户不符",
                )
        return items

    def search(self, items):
        result = {}
        for name in dict.fromkeys([self.cfg["course"], *self.cfg.get("aliases", [])]):
            for i in self.pages(
                "minutes",
                "+search",
                "--owner-ids",
                "me",
                "--query",
                name,
                "--page-size",
                "30",
            ):
                result[token(i["token"])] = re.sub(
                    r"<[^>]*>", "", (i["display_info"] or "无标题").splitlines()[0]
                )
        days, _ = group(self.cfg, items)
        for day in days:
            if day in self.rows and self.rows[day].get("minute"):
                continue
            if day > dt.date.today().isoformat():
                continue
            for i in self.pages(
                "minutes",
                "+search",
                "--owner-ids",
                "me",
                "--start",
                day,
                "--end",
                day,
                "--page-size",
                "30",
            ):
                t = token(i["token"])
                name = re.sub(
                    r"<[^>]*>", "", (i["display_info"] or "无标题").splitlines()[0]
                )
                result[t] = day + " " + result.get(t, name)
        return result

    def classify(self, items, hits):
        grouped, review = group(self.cfg, items)
        output = {}
        for date, g in grouped.items():
            row = self.rows.get(date, {})
            candidates = [
                t
                for t, n in hits.items()
                if (
                    date in n
                    or date[5:].replace("-", "") in n
                    or re.search(r"第\s*" + g["no"] + r"\s*[课讲]", n)
                )
                and t not in self.cfg.get("ignore", {}).get(date, [])
            ]
            if row.get("minute"):
                status = "已有" if not g["issue"] else "复核：已有妙记，" + g["issue"]
                if row.get("files") and row["files"] != g["files"]:
                    status = "复核：已有课次的来源改变"
            elif row.get("pending"):
                status = "复核：写入结果未知"
            elif date > dt.date.today().isoformat():
                status = "复核：未来日期"
            elif g["issue"]:
                status = "复核：" + g["issue"]
            elif candidates:
                status = "复核：可能已有妙记"
            else:
                status = "续办" if row.get("file") else "待转"
            output[date] = {**g, "status": status, "candidates": candidates}
        return {"dates": output, "unmatched": review, "search": hits}

    def scan(self, manual):
        items = self.inventory(manual)
        plan = self.classify(items, self.search(items))
        save(self.path / "scan.json", plan)
        return plan

    def write(self, row, field, *args, result, cwd=None):
        if row.get(field):
            return row[field]
        check(not row.get("pending"), "上次写入结果未知，先核查飞书")
        row["pending"] = field
        self.flush()
        data = self.call(*args, cwd=cwd)
        row[field] = token(result(data))
        del row["pending"]
        self.flush()
        return row[field]

    def dest(self):
        return self.write(
            self.state,
            "destination",
            "drive",
            "+create-folder",
            "--name",
            self.cfg["course"] + "_妙记合辑",
            result=lambda d: d["folder_token"],
        )

    def prepare_dir(self):
        self.work.mkdir(mode=0o700, parents=True, exist_ok=True)
        return tempfile.TemporaryDirectory(dir=self.work)

    def submit(self, date, rec, ranged=None):
        check(rec["status"] in ("待转", "续办"), "只可提交已排除冲突的缺项")
        row = self.rows.setdefault(date, {})
        check(not row.get("minute") and not row.get("pending"), "已提交或回执未知")
        files = rec["files"]
        if "files" in row:
            check(row["files"] == files, "来源变化，请复核")
        row.update(
            no=rec["no"],
            files=files,
            count=len(files),
            name=title(self.cfg, date, rec["no"]),
        )
        if not row.get("file"):
            if date in self.cfg.get("direct", []):
                check(len(files) == 1, "直接提交仅用于单段")
                t = next(iter(files))
                for action in ("export", "copy"):
                    check(
                        self.call(
                            "drive",
                            "permission.members",
                            "auth",
                            "--type",
                            "file",
                            "--token",
                            t,
                            "--action",
                            action,
                        ).get("auth_result")
                        is True,
                        "无直接使用权限",
                    )
                row.update(file=t, note="单段录课直接提交", direct=True)
                self.flush()
            else:
                with self.prepare_dir() as tmp:
                    cwd = Path(tmp)
                    row.update(media.prepare(list(files), cwd, self.call, ranged))
                    row["note"] = "按段号合并" if len(files) > 1 else "单段录课"

                    def uploaded(d):
                        check(int(d["size"]) == row["bytes"], "上传长度不符")
                        return d["file_token"]

                    self.write(
                        row,
                        "file",
                        "drive",
                        "+upload",
                        "--file",
                        "lesson.mp4",
                        "--name",
                        row["name"] + ".mp4",
                        "--folder-token",
                        self.dest(),
                        result=uploaded,
                        cwd=cwd,
                    )
        self.write(
            row,
            "minute",
            "minutes",
            "+upload",
            "--file-token",
            token(row["file"]),
            result=lambda d: d["minute_token"],
        )

    def verify(self, date, row):
        t = token(row["minute"])
        m = self.call("minutes", "minutes", "get", "--minute-token", t)["minute"]
        check(m["token"] == t, "妙记标识不符")
        ms = int(m["duration"])
        if row.get("duration"):
            check(abs(ms / 1000 - row["duration"]) < 3, "妙记时长与视频不一致")
        check(ms > 10000, "录音过短，需人工复核")
        if row.get("file") and not row.get("direct"):
            check(row["name"] in m["title"], "妙记标题不匹配")
        with self.prepare_dir() as tmp:
            b = self.call(
                "minutes",
                "+detail",
                "--minute-tokens",
                t,
                "--transcript",
                "--summary",
                "--chapter",
                "--output-dir",
                "text",
                cwd=tmp,
            )["minutes"][0]
            check(b["minute_token"] == t, "逐字稿标识不符")
            if b.get("error") and b.get("status") != "processing":
                raise RuntimeError("飞书返回逐字稿读取错误")
            art = b.get("artifacts") or {}
            if not art.get("summary") or not art.get("transcript_file"):
                raise Processing()
            p = (Path(tmp) / art["transcript_file"]).resolve()
            check(p.is_relative_to(Path(tmp).resolve()), "逐字稿文件不在工作目录")
            text = read(p)
        stamps = re.findall(r"(?:^|\s)(\d\d:\d\d:\d\d)\.\d+", text)
        check(len(text) > 500 and len(stamps) > 3, "逐字稿过短或无时间戳")
        h, mn, s = map(int, stamps[-1].split(":"))
        last = h * 3600 + mn * 60 + s
        check(0 < last <= ms / 1000 + 2, "末段时间戳异常")
        if ms / 1000 - last > 600 and not row.get("coverage_note"):
            raise ValueError(
                "逐字稿末段距结束超过十分钟，复核后在台账标注 coverage_note"
            )
        row["verified"] = {
            "token": t,
            "title": m["title"],
            "duration_ms": ms,
            "chars": len(text),
            "chapters": len(art.get("chapters") or []),
            "last": stamps[-1],
            "summary": True,
        }
        self.flush()


class Processing(Exception):
    pass


@contextmanager
def locked(path):
    lock = path / ".busy"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError("台账使用中，检查活跃进程和写入回执后再处理残留锁")
    try:
        yield
    finally:
        lock.rmdir()


def init(path, a):
    check(a.profile and a.course and a.year and a.term, "缺少课程参数")
    check(
        re.fullmatch(r"[A-Za-z0-9._-]+", a.profile) and not a.profile.startswith("-"),
        "检查 profile",
    )
    check(
        all(
            s.strip() and s.isprintable() for s in [a.course, a.term, *(a.alias or [])]
        ),
        "课程和学期不可为空或包含控制字符",
    )
    if a.source is None:
        host, t = resolve_source(a.profile, a.course, a.alias or [])
    else:
        host, t = folder(a.source)
    cfg = {
        "profile": a.profile,
        "source": f"https://{host}/drive/folder/{t}",
        "course": a.course,
        "year": a.year,
        "term": a.term,
        "aliases": a.alias or [],
        "choose": {},
        "ignore": {},
        "direct": [],
    }
    st = {
        "lessons": {},
        "binding": [cfg[x] for x in ("profile", "source", "course", "year")],
    }
    if a.dest:
        target, st["destination"] = folder(a.dest)
        check(host == target and st["destination"] != t, "请指定同租户的独立个人目录")
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    save(path / "course.json", cfg)
    save(path / "state.json", st)
    print(path)


def link(c, a):
    check(len(a.date) == 1 and a.minute and a.no, "指定唯一日期、课次和妙记 token")
    d = a.date[0]
    t = token(a.minute)
    check(
        dt.date.fromisoformat(d).year == c.cfg["year"] and d not in c.rows,
        "日期或台账冲突",
    )
    check(all(t != x.get("minute") for x in c.rows.values()), "该妙记已被使用")
    check(a.no.isdigit() or a.no == "—", "课次应为数字或 —")
    row = {"no": a.no, "minute": t, "note": a.note or "已有课堂录音", "count": a.count}
    c.verify(d, row)
    c.rows[d] = row
    c.flush()


def submit(c, a):
    check(a.apply and a.date, "提交需指定 --date 和 --apply")
    previous = load(c.path / "scan.json")
    items = c.inventory(a.inventory)
    fresh = c.classify(items, c.search(items))
    check(not c.state.get("pending"), "存在未核对的写入")
    for d in set(a.date):
        check(
            d in fresh["dates"] and fresh["dates"][d] == previous["dates"].get(d),
            f"{d} 清单有变，请重新 scan",
        )
        check(fresh["dates"][d]["status"] in ("待转", "续办"), f"{d} 不可提交")
    for d in sorted(set(a.date)):
        c.submit(d, fresh["dates"][d], a.ranged)
        print(
            d, "已提交，等待核验", c.base + "minutes/" + c.rows[d]["minute"], flush=True
        )


def verify(c, a):
    failed = False
    for d in sorted(set(a.date) or c.rows.keys()):
        r = c.rows[d]
        if not r.get("minute"):
            print(d, "待核查上传或提交回执")
            failed = True
            continue
        if r.get("verified", {}).get("token") == r["minute"] and not a.refresh:
            print(d, "沿用已核记录")
            continue
        try:
            c.verify(d, r)
            print(d, "已核", hms(r["verified"]["duration_ms"]), r["verified"]["last"])
        except Processing:
            print(d, "生成中，稍后再核")
            failed = True
        except (ValueError, RuntimeError, OSError, KeyError) as e:
            print(d, "未核实", e)
            failed = True
    if failed:
        raise SystemExit(2)


def main():
    import publish

    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument(
        "action",
        choices=("init", "status", "plan", "scan", "submit", "link", "verify", "index"),
    )
    p.add_argument("key", help="本地课程代号，按学期和账号区分")
    p.add_argument("--home", type=Path, default=HOME)
    p.add_argument(
        "--work",
        type=Path,
        default=Path(".scratch")
        / (dt.date.today().strftime("%Y%m%d") + "-course-minutes"),
    )
    p.add_argument("--source", help="指定课程文件夹，省略时从学院录课总目录按课名查找")
    for x in ("profile", "course", "term", "dest", "minute", "no", "note"):
        p.add_argument("--" + x)
    p.add_argument("--year", type=int)
    p.add_argument("--count", type=int)
    p.add_argument("--alias", action="append")
    p.add_argument("--date", action="append", default=[])
    p.add_argument("--inventory", type=Path)
    p.add_argument("--ranged", type=Path, help="可选分段预览程序")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    check(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.key),
        "课程代号只用英文、数字、下划线和连字符",
    )
    path = a.home.expanduser().resolve() / a.key
    if a.action == "init":
        return init(path, a)
    if a.ranged:
        a.ranged = a.ranged.expanduser().resolve()
        check(a.ranged.is_file(), "缺少分段预览工具")
    if a.action != "init":
        check(
            not any([a.profile, a.course, a.source, a.term, a.year, a.dest, a.alias]),
            "请用 init 建立课程配置，之后按代号调用",
        )
    check(path.is_dir(), "请先初始化课程")
    with locked(path):
        c = Course(path, a.work.resolve())
        if a.action == "status":
            show(
                {
                    "course": c.cfg["course"],
                    "term": c.cfg["term"],
                    "index": c.state.get("index"),
                    "pending": c.state.get("pending"),
                    "dates": {
                        d: (
                            "写入待查"
                            if r.get("pending")
                            else "已核"
                            if r.get("verified")
                            else "待核"
                            if r.get("minute")
                            else "未提交"
                        )
                        for d, r in sorted(c.rows.items())
                    },
                }
            )
        elif a.action == "plan":
            check(a.inventory, "离线预演需 --inventory")
            show(c.classify(load(a.inventory), {}))
        elif a.action == "scan":
            show(c.scan(a.inventory))
        elif a.action == "submit":
            submit(c, a)
        elif a.action == "link":
            link(c, a)
        elif a.action == "verify":
            verify(c, a)
        elif a.action == "index":
            publish.publish(c, a.apply)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, KeyError, OSError, RuntimeError, Processing) as e:
        sys.exit(str(e) or "生成中或结果待查，勿重复提交")
