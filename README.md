# 离线会议纪要 CLI（虚构样例 · 零依赖）

按 CLI-Anything 的思路：给「没有开放接口」的本地资料套一层结构化命令行，
输出 JSON 给 Agent 消费，同时输出 Markdown 给人看；数据只留本机，不联网、不上传。

- 仅含 6 行虚构会议转写样例，不读取任何真实会议内容
- 固定输出：结论 / 待办（责任人 + 时间）/ 争议点与需人工确认
- 责任人或时间缺失、或出现争议表述时，自动标 `need_human=YES` 转人工复核

## 自检（可在本机直接跑）

```
python notes.py --self-test
```

真实回显：

```
LINES=6 CONCLUSIONS=2 TODOS=3 DISPUTES=1 NEED_HUMAN=2
SELF-TEST PASS 7/7
```

## 自定义运行

```
python notes.py sample.jsonl out.json
```

同时生成 `out.json`（给 Agent）与 `out.md`（给人）。

## 边界

不登录、不联网、不接任何真实会议系统；只做离线结构化与人工复核门。
