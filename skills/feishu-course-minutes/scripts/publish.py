"""Create or extend an index without replacing unrelated document content."""

import re
from xml.etree import ElementTree as ET


def rows(c):
    for date, row in sorted(c.rows.items()):
        v = row.get("verified")
        if not v or v["token"] != row.get("minute"):
            continue
        s = v["duration_ms"] // 1000
        note = row.get("coverage_note") or row.get("note") or "已有录音"
        fields = [
            str(row["no"]),
            date[5:7] + " 月 " + date[8:] + " 日",
            str(row.get("count") or "—"),
            f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}",
            c.base + "minutes/" + row["minute"],
            note,
        ]
        yield date, fields


def render(c):
    data = dict(rows(c))
    if not data:
        raise ValueError("没有已核验的妙记")
    urls = [f[4] for f in data.values()]
    if len(set(urls)) != len(data):
        raise ValueError("同一妙记绑定多个课次")
    total = sum(c.rows[k]["verified"]["duration_ms"] for k in data) // 1000
    summary = f"已核实 {len(data)} 条妙记，合计 {total // 3600}:{total // 60 % 60:02d}:{total % 60:02d}。"
    lines = [
        summary,
        "",
        "| 课次 | 日期 | 源视频段数 | 妙记时长 | 链接 | 说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for fields in data.values():
        f = [re.sub(r"[\r\n|\[\]<>]", " ", x) for x in fields]
        f[4] = f"[查看妙记]({fields[4]})"
        lines.append("| " + " | ".join(f) + " |")
    return "\n".join(lines) + "\n", summary, data


def extend_table(xml, data):
    root = ET.fromstring(xml)
    tables = root.findall(".//table")
    if len(tables) != 1:
        raise ValueError("索引表格不唯一，请人工核对")
    table = tables[0]
    headers = ["".join(h.itertext()).strip() for h in table.findall("thead/tr/th")]
    if headers != ["课次", "日期", "源视频段数", "妙记时长", "链接", "说明"]:
        raise ValueError("现有表头与模板不同，保持原文")
    body = table.find("tbody")
    if body is None:
        raise ValueError("表格缺少正文")
    bydate = {fields[1]: fields for fields in data.values()}
    seen = set()
    for row in body.findall("tr"):
        cells = row.findall("td")
        if len(cells) != 6:
            raise ValueError("表格结构已改变")
        day = "".join(cells[1].itertext()).strip()
        link = cells[4].find(".//a")
        if (
            day in seen
            or day not in bydate
            or link is None
            or link.get("href") != bydate[day][4]
        ):
            raise ValueError("已有课次与台账冲突，保持原文")
        seen.add(day)
    if seen == set(bydate):
        return None
    for node in table.iter():
        if node.tag not in {"table", "thead", "tbody", "tr", "td", "th", "p", "a"}:
            raise ValueError("含特殊内容，保留原表")
    bid = table.attrib["id"]
    for node in table.iter():
        node.attrib.pop("id", None)
    for day, fields in bydate.items():
        if day in seen:
            continue
        row = ET.SubElement(body, "tr")
        for i, x in enumerate(fields):
            p = ET.SubElement(ET.SubElement(row, "td"), "p")
            if i == 4:
                ET.SubElement(p, "a", href=x).text = "查看妙记"
            else:
                p.text = x
    body[:] = sorted(body, key=lambda row: "".join(row.findall("td")[1].itertext()))
    return bid, ET.tostring(table, encoding="unicode")


def publish(c, apply):
    md, summary, data = render(c)
    (c.path / "index.md").write_text(md, encoding="utf-8")
    if not apply:
        return
    st = c.state
    if st.get("pending"):
        raise ValueError("先核对未完成的写入回执")
    if not st.get("index"):
        c.write(
            st,
            "index",
            "docs",
            "+create",
            "--title",
            c.cfg["course"] + "｜" + c.cfg["term"] + "课堂妙记索引",
            "--doc-format",
            "markdown",
            "--content",
            "@index.md",
            "--parent-token",
            c.dest(),
            result=lambda d: d["document"]["document_id"],
        )

    def fetch():
        return c.call(
            "docs", "+fetch", "--doc", st["index"], "--doc-format", "markdown"
        )["document"]

    current = fetch()
    if any(f[4] not in current["content"] for f in data.values()):
        if not st.get("summary") or st["summary"] not in current["content"]:
            raise ValueError("请先核对现有索引的摘要、课次和文档标识")
        x = c.call("docs", "+fetch", "--doc", st["index"], "--detail", "with-ids")[
            "document"
        ]
        if x["revision_id"] != current["revision_id"]:
            raise ValueError("文档已被修改，请重新核对")
        change = extend_table(x["content"], data)
        if change:
            bid, xml = change
            (c.path / "table.xml").write_text(xml, encoding="utf-8")
            c.call(
                "docs",
                "+update",
                "--doc",
                st["index"],
                "--command",
                "block_replace",
                "--block-id",
                bid,
                "--content",
                "@table.xml",
                "--revision-id",
                str(x["revision_id"]),
            )
            current = fetch()

    def validate(doc):
        for row in data.values():
            if doc["content"].count(row[4]) != 1 or not any(
                row[1] in l and row[4] in l for l in doc["content"].splitlines()
            ):
                raise ValueError("回读日期或妙记链接失败，检查原文后继续")

    validate(current)
    old = st.get("summary")
    if old and old in current["content"] and st.get("indexed") == sorted(data):
        print(c.base + "docx/" + st["index"])
        return
    if old and old != summary and current["content"].count(old) == 1:
        c.call(
            "docs",
            "+update",
            "--doc",
            st["index"],
            "--command",
            "str_replace",
            "--pattern",
            old,
            "--content",
            summary,
            "--revision-id",
            str(current["revision_id"]),
        )
        current = fetch()
        validate(current)
    if summary not in current["content"]:
        raise ValueError("摘要与台账不符，保留用户修改")
    st.update(summary=summary, indexed=sorted(data), revision=current["revision_id"])
    c.flush()
    print(c.base + "docx/" + st["index"])
