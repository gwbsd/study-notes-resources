#!/usr/bin/env python3
"""Export paper notes from an .xlsx workbook to Markdown files.

The workbook currently comes from DingTalk/Excel and can contain a few invalid
Unicode noncharacters in shared strings, so this parser cleans XML input before
reading it.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import zipfile
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

CATEGORY_DIRS = {
    "具身智能": "embodied-intelligence",
    "无人机": "uav",
}


@dataclass
class Sheet:
    name: str
    path: str


def is_valid_xml_char(char: str) -> bool:
    codepoint = ord(char)
    return (
        char in "\t\n\r"
        or 0x20 <= codepoint <= 0xD7FF
        or 0xE000 <= codepoint <= 0xFFFD
        or 0x10000 <= codepoint <= 0x10FFFF
    ) and not (0xFDD0 <= codepoint <= 0xFDEF) and (codepoint & 0xFFFF) not in (
        0xFFFE,
        0xFFFF,
    )


def clean_xml_bytes(data: bytes) -> bytes:
    text = data.decode("utf-8", errors="replace")
    return "".join(char for char in text if is_valid_xml_char(char)).encode("utf-8")


def clean_text(value: str) -> str:
    value = "".join(char for char in value if is_valid_xml_char(char))
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"\n{3,}", "\n\n", value)
    value = re.sub(r"[ \t]+\n", "\n", value)
    return value.strip()


def inline_text(value: str) -> str:
    return re.sub(r"\s+", " ", clean_text(value)).strip()


def column_number(cell_ref: str) -> int:
    letters = "".join(re.findall(r"[A-Z]+", cell_ref))
    number = 0
    for char in letters:
        number = number * 26 + ord(char) - 64
    return number


def excel_date_to_year(serial: str) -> str:
    if not re.fullmatch(r"\d+(?:\.0+)?", serial):
        return serial
    value = float(serial)
    if not 30000 < value < 60000:
        return serial
    date = datetime(1899, 12, 30) + timedelta(days=value)
    return str(date.year)


def safe_slug(title: str, fallback: str) -> str:
    ascii_title = title.lower()
    ascii_title = re.sub(r"[^a-z0-9]+", "-", ascii_title)
    ascii_title = ascii_title.strip("-")
    if ascii_title:
        return ascii_title[:90].strip("-")
    digest = hashlib.sha1(title.encode("utf-8")).hexdigest()[:10]
    return f"{fallback}-{digest}"


def parse_shared_strings(zip_file: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zip_file.namelist():
        return []
    root = ET.fromstring(clean_xml_bytes(zip_file.read("xl/sharedStrings.xml")))
    shared_strings: list[str] = []
    for item in root.findall("m:si", NS):
        text = "".join(
            node.text or ""
            for node in item.iter(
                "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"
            )
        )
        shared_strings.append(clean_text(text))
    return shared_strings


def parse_sheets(zip_file: zipfile.ZipFile) -> list[Sheet]:
    workbook = ET.fromstring(clean_xml_bytes(zip_file.read("xl/workbook.xml")))
    rels = ET.fromstring(clean_xml_bytes(zip_file.read("xl/_rels/workbook.xml.rels")))
    targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}

    sheets: list[Sheet] = []
    for sheet in workbook.findall("m:sheets/m:sheet", NS):
        rel_id = sheet.attrib[
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        ]
        target = targets[rel_id]
        path = "xl/" + target.lstrip("/") if not target.startswith("xl/") else target
        sheets.append(Sheet(sheet.attrib["name"], path))
    return sheets


def cell_value(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    value_node = cell.find("m:v", NS)
    if cell_type == "inlineStr":
        return clean_text(
            "".join(
                node.text or ""
                for node in cell.iter(
                    "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"
                )
            )
        )
    if value_node is None:
        return ""
    raw = clean_text(value_node.text or "")
    if cell_type == "s" and raw.isdigit() and int(raw) < len(shared_strings):
        return shared_strings[int(raw)]
    return raw


def read_sheet_rows(
    zip_file: zipfile.ZipFile, sheet: Sheet, shared_strings: list[str]
) -> list[list[str]]:
    root = ET.fromstring(clean_xml_bytes(zip_file.read(sheet.path)))
    rows: list[list[str]] = []
    for row in root.findall("m:sheetData/m:row", NS):
        values: dict[int, str] = {}
        for cell in row.findall("m:c", NS):
            values[column_number(cell.attrib["r"])] = cell_value(cell, shared_strings)
        if values:
            rows.append([values.get(index, "") for index in range(1, max(values) + 1)])
    return rows


def normalize_header(header: str) -> str:
    return clean_text(header).replace(" ", "")


def row_to_mapping(headers: list[str], row: list[str]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for index, header in enumerate(headers):
        normalized = normalize_header(header)
        if not normalized:
            continue
        mapping[normalized] = clean_text(row[index]) if index < len(row) else ""
    return mapping


def section(title: str, body: str) -> str:
    body = clean_text(body)
    if not body:
        return ""
    return f"## {title}\n\n{body}\n\n"


def render_markdown(category: str, note: dict[str, str]) -> str:
    title = inline_text(note.get("标题", "未命名论文"))
    year = excel_date_to_year(note.get("年份", ""))
    venue = inline_text(note.get("期刊/会议", ""))
    link = inline_text(note.get("论文链接", ""))
    authors = inline_text(note.get("作者", ""))

    lines = [f"# {title}", "", "## 基本信息", ""]
    if authors:
        lines.append(f"- 作者：{authors}")
    if year:
        lines.append(f"- 年份：{year}")
    if venue:
        lines.append(f"- 期刊/会议：{venue}")
    if note.get("IF", ""):
        lines.append(f"- IF：{note['IF']}")
    if note.get("中科院分区", ""):
        lines.append(f"- 中科院分区：{note['中科院分区']}")
    if note.get("JCR", ""):
        lines.append(f"- JCR：{note['JCR']}")
    if link:
        lines.append(f"- 论文链接：{link}")
    lines.extend([f"- 分类：{category}", "", ""])

    markdown = "\n".join(lines)
    markdown += section("一句话总结", note.get("一句话总结", ""))
    markdown += section("研究内容", note.get("研究内容", ""))
    markdown += section("研究方法", note.get("研究方法", ""))
    markdown += section("Q&A", note.get("Q&A", ""))
    markdown += section("个人思考", note.get("个人思考", ""))
    markdown += section("备注", note.get("备注", ""))
    return markdown.rstrip() + "\n"


def write_category_index(output_dir: Path, category: str, files: list[tuple[str, str]]) -> None:
    lines = [f"# {category}", "", f"共 {len(files)} 篇论文。", ""]
    for title, filename in files:
        lines.append(f"- [{title}]({filename})")
    (output_dir / "README.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def index_embodied(folder: Path) -> int:
    vla = folder / "VLA"
    vla.mkdir(exist_ok=True)
    core, related = [], []
    for path in sorted(vla.glob("*.md")):
        if path.name == "README.md":
            continue
        title = path.read_text(encoding="utf-8").splitlines()[0].lstrip("# ")
        group = core if "vision-language-action" in title.lower() else related
        group.append(f"- [{title}]({path.name})")
    lines = ["# VLA（视觉语言动作模型）", "", "## VLA 模型、安全与纠错", "",
             *core, "", "## 相关研究：机器人操作、故障检测与恢复", "", *related]
    (vla / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    lines = ["# 具身智能", ""]
    total = 0
    for name, label in [("RUA", "Robot-Use Agent"), ("VLA", "视觉语言动作模型及相关研究"), ("WM", "世界模型")]:
        directory = folder / name
        directory.mkdir(exist_ok=True)
        if not (directory / "README.md").exists():
            (directory / "README.md").write_text(f"# {name}（{label}）\n", encoding="utf-8")
        count = sum(p.name != "README.md" for p in directory.glob("*.md"))
        count += sum(1 for _ in directory.glob("*/README.md"))
        total += count
        lines.append(f"- [{name}]({name}/) · {label}（{count} 篇）")
    (folder / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return total


def export_notes(workbook: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(workbook) as zip_file:
        shared_strings = parse_shared_strings(zip_file)
        sheets = parse_sheets(zip_file)

        root_index: list[tuple[str, str, int]] = []
        for sheet in sheets:
            rows = read_sheet_rows(zip_file, sheet, shared_strings)
            if not rows:
                continue
            headers = rows[0]
            category_dir_name = CATEGORY_DIRS.get(sheet.name, safe_slug(sheet.name, "category"))
            category_output = output / category_dir_name
            category_output.mkdir(parents=True, exist_ok=True)

            files: list[tuple[str, str]] = []
            for row_index, row in enumerate(rows[1:], start=1):
                note = row_to_mapping(headers, row)
                title = note.get("标题", "")
                if not title:
                    continue
                slug = safe_slug(title, f"paper-{row_index:03d}")
                filename = f"{row_index:02d}-{slug}.md"
                if sheet.name == "具身智能":
                    filename = f"VLA/{slug}.md"
                    (category_output / "VLA").mkdir(exist_ok=True)
                    if any(existing == filename for _, existing in files):
                        raise ValueError(f"重复文件名 {filename}")
                (category_output / filename).write_text(
                    render_markdown(sheet.name, note), encoding="utf-8"
                )
                files.append((title.replace("\n", " "), filename))

            if sheet.name == "具身智能":
                count = index_embodied(category_output)
            else:
                write_category_index(category_output, sheet.name, files)
                count = len(files)
            root_index.append((sheet.name, category_dir_name, count))

    index_lines = ["# 论文笔记", "", "收录表格导出的笔记和专题精读笔记。", ""]
    for category, directory, count in root_index:
        index_lines.append(f"- [{category}]({directory}/)（{count} 篇）")
    (output / "README.md").write_text("\n".join(index_lines).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path, default=Path("papers"))
    args = parser.parse_args()
    export_notes(args.workbook, args.output)


if __name__ == "__main__":
    main()
