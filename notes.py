# -*- coding: utf-8 -*-
"""离线会议纪要 CLI · 零依赖、虚构样例可跑通。

按 CLI-Anything 的思路：给「没有开放接口」的本地资料套一层结构化命令行，
输出 JSON 给 Agent 消费，同时输出 Markdown 给人看；数据只留本机，不联网。

用法：
    python notes.py sample.jsonl out.json
    python notes.py --self-test
"""
import json
import os
import re
import sys

CONCLUSION = re.compile(r"(决定|确定|通过|最终|拍板|达成一致|结论是)")
TODO = re.compile(r"(负责|跟进|补齐|提交|安排|确认一下|明天|后天|周[一二三四五]|之前|前完成)")
DISPUTE = re.compile(r"(不同意|有争议|再讨论|待定|分歧|风险|反对|但我觉得)")
TIME_RE = re.compile(r"(明天|后天|周[一二三四五]|\d{1,2}月\d{1,2}日|\d{1,2}[:：]\d{2})")
OWNER_RE = re.compile(
    r"(?:由|让|请|交给)\s*([A-Za-z\u4e00-\u9fa5]{2,6}?)\s*(?:负责|跟进|来|去|补齐|提交|安排)"
)


def analyze(lines):
    conclusions, todos, disputes = [], [], []
    for i, rec in enumerate(lines, 1):
        text = str(rec.get("text", "")).strip()
        who = str(rec.get("speaker", "")).strip()
        ts = str(rec.get("time", "")).strip()
        if not text:
            continue
        base = {"line": i, "speaker": who, "time": ts, "summary": text[:80]}
        if DISPUTE.search(text):
            base["need_human"] = "YES"
            disputes.append(base)
        elif CONCLUSION.search(text):
            base["need_human"] = "NO"
            conclusions.append(base)
        elif TODO.search(text):
            m = OWNER_RE.search(text)
            owner = m.group(1) if m else ""
            if not owner and re.match(r"^(我|我们)", text) and who:
                owner = who
            t = TIME_RE.search(text)
            base["owner"] = owner
            base["due"] = t.group(0) if t else ""
            base["need_human"] = "NO" if (base["owner"] and base["due"]) else "YES"
            todos.append(base)
    return {
        "conclusions": conclusions,
        "todos": todos,
        "disputes": disputes,
        "need_human_count": sum(
            1 for x in (conclusions + todos + disputes) if x["need_human"] == "YES"
        ),
    }


def to_md(res):
    out = ["# 会议纪要（离线生成，虚构样例）", ""]

    def section(title, items, cols):
        out.append("## " + title)
        if not items:
            out.append("- 无")
        for it in items:
            out.append("- " + " | ".join("%s=%s" % (c, it.get(c, "")) for c in cols))
        out.append("")

    section("结论", res["conclusions"], ["line", "speaker", "summary"])
    section("待办", res["todos"], ["line", "owner", "due", "summary", "need_human"])
    section("争议点 / 需人工确认", res["disputes"], ["line", "speaker", "summary"])
    out.append("需人工确认条数：%d" % res["need_human_count"])
    return "\n".join(out) + "\n"


def run(src, dst):
    lines = []
    with open(src, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                lines.append(json.loads(ln))
    res = analyze(lines)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    md = dst.rsplit(".", 1)[0] + ".md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(to_md(res))
    print("LINES=%d CONCLUSIONS=%d TODOS=%d DISPUTES=%d NEED_HUMAN=%d OUT=%s" % (
        len(lines), len(res["conclusions"]), len(res["todos"]),
        len(res["disputes"]), res["need_human_count"], dst))
    return res


def self_test():
    base = os.path.dirname(os.path.abspath(__file__))
    res = run(os.path.join(base, "sample.jsonl"), os.path.join(base, "_selftest.json"))
    assert len(res["conclusions"]) == 2, "two conclusions"
    assert len(res["todos"]) == 3, "three todos"
    assert len(res["disputes"]) == 1, "one dispute"
    assert res["todos"][0]["owner"] == "小李", "owner parsed"
    assert res["todos"][0]["due"] == "明天", "due parsed"
    assert res["todos"][2]["need_human"] == "YES", "missing owner/due flagged"
    assert res["need_human_count"] == 2, "two need_human"
    print("SELF-TEST PASS 7/7")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) >= 3:
        run(sys.argv[1], sys.argv[2])
    else:
        print("usage: python notes.py <input.jsonl> <output.json> | --self-test")
