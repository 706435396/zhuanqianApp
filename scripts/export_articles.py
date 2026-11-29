#!/usr/bin/env python3
"""把站点全部文章导出为一份可读的 Markdown 合集。

- 数据源：data/articles.json（站点权威源）
- 自定义标记还原：[[appinfo]] / [[income]] / [[gallery]] / [[affiliate]]
- 输出：桌面「赚钱App大全_全部文章合集.md」
"""
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://money.72tool.com"
OUT = Path.home() / "Desktop" / "赚钱App大全_全部文章合集.md"

arts = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
cats = {c["slug"]: c for c in json.loads((ROOT / "data" / "categories.json").read_text(encoding="utf-8"))}
affs = {a["id"]: a for a in json.loads((ROOT / "data" / "affiliates.json").read_text(encoding="utf-8"))}
media = json.loads((ROOT / "data" / "app_media.json").read_text(encoding="utf-8"))
APP_INFO = media.get("info", {})
TRUSTED = set(media.get("trusted_screenshots", []))

WD_LABEL = {"秒到": "秒到", "当天": "当天", "1-3天": "1-3天"}


def app_info_block(aid):
    a = affs.get(aid)
    if not a:
        return ""
    info = APP_INFO.get(aid, {})
    c = cats.get(a.get("category"), {"name": a.get("category", "")})
    rows = []
    if info.get("company"):
        rows.append(f"- 运营主体：{info['company']}")
    if info.get("since"):
        rows.append(f"- 上线/背景：{info['since']}")
    rows.append(f"- 赚钱方式：{info.get('gameplay', a.get('type', ''))}")
    rows.append(f"- 提现规则：{info.get('withdraw', a.get('commission', ''))}")
    hook = info.get("hook", a.get("commission", ""))
    return (
        f"\n> **📱 {a.get('name', aid)} · 资料卡**\n>\n"
        f"> {c.get('icon', '')} {c.get('name', '')} · {a.get('type', '')}｜评分 {a.get('rating', '')}\n>\n"
        + "\n".join(f"> {r}" for r in rows)
        + f"\n>\n> {hook}\n>\n> 📌 运营信息经公开资料核实，具体以 App 内为准。\n"
    )


def income_block(aid):
    a = affs.get(aid)
    if not a:
        return ""
    level = a.get("price", {}).get("level", 2)
    today = {1: "6.5", 2: "15.0", 3: "32.0"}.get(level, "15.0")
    month = {1: "约 120", 2: "约 320", 3: "约 680"}.get(level, "约 320")
    tasks = {1: "8", 2: "14", 3: "22"}.get(level, "14")
    wd = a.get("withdraw", {})
    wd_label = WD_LABEL.get(wd.get("label"), wd.get("label", "当天"))
    return (
        f"\n> **💰 {a.get('name', aid)} · 收益界面示意**\n>\n"
        f"> 累计收益（元）：{month}｜今日收益：¥{today}｜今日任务：{tasks} 单\n>\n"
        f"> 提现状态：{wd_label}｜起提门槛：{a.get('commission', '')}\n>\n"
        f"> ⚠️ 数字按平台单价水平示例，非真实收款凭证，实际收益因人而异。\n"
    )


def gallery_block(aid):
    a = affs.get(aid)
    if not a:
        return ""
    folder = ROOT / "site" / "assets" / "apps" / aid
    shots = [f"web{i}" for i in range(1, 4) if (folder / f"web{i}.webp").exists()]
    if not shots and aid in TRUSTED:
        shots = [f"shot{i}" for i in range(1, 4) if (folder / f"shot{i}.webp").exists()]
    if not shots:
        return ""
    urls = "\n".join(f"> - {DOMAIN}/assets/apps/{aid}/{s}.webp" for s in shots)
    return f"\n> **📱 {a.get('name', aid)} 真实界面截图**\n>\n{urls}\n"


def affiliate_block(aid):
    a = affs.get(aid)
    if not a:
        return ""
    return (
        f"\n> **🎁 {a.get('name', aid)} 下载**\n>\n"
        f"> {a.get('emoji', '💡')} {a.get('tag', '')}｜{a.get('commission', '')}\n>\n"
        f"> 下载链接：{a.get('url', '')}\n>\n"
        f"> 广告 · 通过此链接注册我们可能获得佣金\n"
    )


def restore(content):
    content = re.sub(r"\[\[appinfo:([^\]]+)\]\]", lambda m: app_info_block(m.group(1)), content)
    content = re.sub(r"\[\[income:([^\]]+)\]\]", lambda m: income_block(m.group(1)), content)
    content = re.sub(r"\[\[gallery:([^\]]+)\]\]", lambda m: gallery_block(m.group(1)), content)
    content = re.sub(r"\[\[affiliate:([^\]]+)\]\]", lambda m: affiliate_block(m.group(1)), content)
    return content


# 按分类分组
groups = {}
for a in arts:
    groups.setdefault(a.get("category", "other"), []).append(a)

total_words = sum(len(str(a.get("content", ""))) for a in arts)
lines = [
    f"# 赚钱App大全 · 全部文章合集",
    "",
    f"> 导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"> 来源站点：{DOMAIN}",
    f"> 文章总数：{len(arts)} 篇｜正文字数约 {total_words:,} 字",
    "",
    "---",
    "",
    "## 目录",
    "",
    "| # | 标题 | 分类 | 日期 | 线上地址 |",
    "|---|------|------|------|----------|",
]
idx = 0
for cat_slug, items in groups.items():
    cname = cats.get(cat_slug, {}).get("name", cat_slug)
    for a in items:
        idx += 1
        lines.append(
            f"| {idx} | {a['title']} | {cname} | {a.get('date', '')} | "
            f"{DOMAIN}/posts/{a['slug']}/ |"
        )

lines += ["", "---", ""]
for cat_slug, items in groups.items():
    c = cats.get(cat_slug, {"name": cat_slug, "icon": ""})
    lines += [f"# {c.get('icon', '')} {c['name']}（{len(items)} 篇）", ""]
    for a in items:
        tags = "、".join(a.get("tags", []))
        lines += [
            f"## {a['title']}",
            "",
            f"- 分类：{c['name']}｜日期：{a.get('date', '')}｜更新：{a.get('updated', '')}",
            f"- 作者：{a.get('author', '')}｜阅读时长：{a.get('read_time', '')} 分钟｜浏览量：{a.get('views', '')}",
            f"- 标签：{tags}",
            f"- 线上原文：{DOMAIN}/posts/{a['slug']}/",
            "",
            f"**摘要**：{a.get('excerpt', '')}",
            "",
            restore(a.get("content", "")).strip(),
            "",
            "---",
            "",
        ]

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"✅ 已导出 {len(arts)} 篇到：{OUT}")
print(f"   文件大小：{OUT.stat().st_size:,} 字节")
