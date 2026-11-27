#!/usr/bin/env python3
"""Register a standalone web page as a new tool entry in this static site.

Usage examples:

    ./add_tool.py path/to/my-tool.html \
        --name "我的工具" --description "工具简介" \
        --category "行情可视化" --tags "K线,图表" --icon chart

    ./add_tool.py https://example.com/tool.html --name "在线工具" --description "简介"

    ./add_tool.py --link-only tools/already-copied.html \
        --name "已有工具" --description "页面已经在 tools/ 中"

Run ./add_tool.py --help for all options.
"""

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS_DIR = os.path.join(ROOT, "tools")
MANIFEST = os.path.join(ROOT, "tools.json")
ALLOWED_ICONS = ("chart", "bars", "tool")


def fail(message):
    print("错误：" + message, file=sys.stderr)
    sys.exit(1)


def load_manifest():
    try:
        with open(MANIFEST, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return []
    except (ValueError, OSError) as exc:
        fail("无法读取 tools.json：%s" % exc)
    if not isinstance(data, list):
        fail("tools.json 顶层必须是数组")
    return data


def save_manifest(tools):
    fd, tmp = tempfile.mkstemp(prefix="tools.", suffix=".json", dir=ROOT)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(tools, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, MANIFEST)
    except OSError as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        fail("写入 tools.json 失败：%s" % exc)


def slugify(text):
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", text)
    return text.strip("-") or "tool"


def parse_tags(raw):
    if not raw:
        return []
    parts = re.split(r"[,，]", raw)
    tags, seen = [], set()
    for part in parts:
        tag = part.strip()
        if tag and tag not in seen:
            seen.add(tag)
            tags.append(tag)
    return tags


def check_conflicts(tools, tool_id, name, url):
    for t in tools:
        if (t.get("name") or "").strip().lower() == name.strip().lower():
            fail("名称冲突：%s 已存在（id=%s）" % (name, t.get("id", "?")))
    for t in tools:
        if t.get("id") == tool_id:
            fail("id 冲突：%s 已被 %s 使用（可用 --id 指定新的 id）" % (tool_id, t.get("name", "?")))
        if (t.get("url") or "").strip().lstrip("/") == url.strip().lstrip("/"):
            fail("链接冲突：%s 已注册给 %s" % (url, t.get("name", "?")))


def copy_source(source, target_name, force):
    target = os.path.join(TOOLS_DIR, target_name)
    os.makedirs(TOOLS_DIR, exist_ok=True)

    is_url = re.match(r"^https?://", source, re.I)
    if os.path.exists(target) and not force:
        fail("目标文件已存在：tools/%s（如确需覆盖请加 --force）" % target_name)

    if is_url:
        try:
            with urllib.request.urlopen(source, timeout=30) as resp:
                payload = resp.read()
        except Exception as exc:
            fail("下载失败：%s" % exc)
        with open(target, "wb") as fh:
            fh.write(payload)
    else:
        src = os.path.abspath(source)
        if not os.path.isfile(src):
            fail("找不到源文件：%s" % source)
        if os.path.abspath(target) == src:
            if force:
                return target_name
            fail("源文件已经是 tools/%s，请改用 --link-only 注册，或加 --force" % target_name)
        shutil.copy2(src, target)
    return target_name


def main():
    parser = argparse.ArgumentParser(
        description="把一个独立网页注册为本站的新工具入口（自动复制文件并更新 tools.json）。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("Usage examples:")[1].strip(),
    )
    parser.add_argument(
        "source",
        nargs="?",
        help="网页文件路径或 http(s):// URL；使用 --link-only 时传 tools/ 下的已有相对路径",
    )
    parser.add_argument("--name", required=True, help="工具显示名称（必填，不可与其他工具重名）")
    parser.add_argument("--description", required=True, help="简介，会显示在卡片上并参与搜索（必填）")
    parser.add_argument("--category", default="", help="分类名称，例如：行情可视化")
    parser.add_argument("--tags", default="", help="标签，多个用英文或中文逗号分隔，例如：K线,图表")
    parser.add_argument("--id", dest="tool_id", default="", help="唯一 id；省略时由名称自动生成")
    parser.add_argument("--icon", default="tool", choices=ALLOWED_ICONS, help="卡片图标（默认 tool）")
    parser.add_argument("--badge", default="", help="标题旁的小角标，例如：常用 / 新")
    parser.add_argument("--target-name", default="", help="复制到 tools/ 时使用的文件名；默认取源文件名")
    parser.add_argument(
        "--link-only",
        action="store_true",
        help="只注册不复制：source 必须是已有的 tools/ 下相对路径",
    )
    parser.add_argument("--force", action="store_true", help="允许覆盖 tools/ 下已存在的同名文件")
    args = parser.parse_args()

    if not args.source:
        fail("必须提供 source（网页文件路径或 URL），详见 --help")

    tools = load_manifest()
    tool_id = args.tool_id.strip() or slugify(args.name)
    tags = parse_tags(args.tags)
    name = args.name.strip()
    description = args.description.strip()
    if not name:
        fail("--name 不能为空")
    if not description:
        fail("--description 不能为空")

    if args.link_only:
        url = args.source.strip().lstrip("/")
        if url.startswith("tools/"):
            url = url[len("tools/"):]
        url = "tools/" + url
        target_path = os.path.join(ROOT, url)
        if not os.path.isfile(target_path):
            fail("--link-only 指定的文件不存在：%s" % url)
        base_name = None
    else:
        base_name = args.target_name.strip() or os.path.basename(args.source.split("?")[0]) or "index.html"
        if not base_name.lower().endswith((".html", ".htm")):
            base_name += ".html"
        url = "tools/" + base_name

    check_conflicts(tools, tool_id, name, url)

    if base_name is not None:
        copy_source(args.source, base_name, args.force)

    entry = {"id": tool_id, "name": name, "description": description}
    if args.category:
        entry["category"] = args.category.strip()
    if tags:
        entry["tags"] = tags
    entry["url"] = url
    entry["icon"] = args.icon
    if args.badge:
        entry["badge"] = args.badge.strip()
    tools.append(entry)
    save_manifest(tools)

    print("已添加工具：%s" % name)
    print("  id:   %s" % tool_id)
    print("  url:  %s" % url)
    print("  分类: %s" % (entry.get("category") or "（未设置）"))
    print("  标签: %s" % ("、".join(tags) if tags else "（无）"))
    print("tools.json 已更新，共 %d 个工具。" % len(tools))


if __name__ == "__main__":
    main()
