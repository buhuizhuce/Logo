"""生成包含所有图标缩略图、名称和所在文件夹的汇总图 overview.png。

按一级文件夹分组（与 generate_all_icons.py 相同的忽略规则），
每个图标显示缩略图 + 名称，分组标题即文件夹名。
在 GitHub Actions 中运行时，若 overview.png 有变化会自动提交推送
（现有 workflow 的提交步骤只提交 JSON，且 workflow 文件无法通过
连接器修改，因此由本脚本在 CI 内自行提交；本地运行只生成图片）。
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

IGNORE_DIRS = {".github", "scripts"}
IMAGE_EXTS = (".png", ".jpg", ".jpeg")
OUTPUT = "overview.png"

COLS = 12
CELL_W = 150
CELL_H = 168
THUMB = 116
PADDING = 36
HEADER_H = 72
TITLE_H = 110

BG = (26, 26, 28)
TITLE_COLOR = (240, 240, 240)
SECTION_COLOR = (200, 200, 200)
ACCENT = (255, 210, 0)
NAME_COLOR = (150, 150, 150)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def collect():
    """返回 [(文件夹, [(名称, 路径), ...]), ...]，按文件夹名和文件名排序。"""
    groups = []
    for folder in sorted(os.listdir(".")):
        if not os.path.isdir(folder) or folder in IGNORE_DIRS:
            continue
        icons = [
            (os.path.splitext(fn)[0], os.path.join(folder, fn))
            for fn in sorted(os.listdir(folder))
            if fn.lower().endswith(IMAGE_EXTS)
        ]
        if icons:
            groups.append((folder, icons))
    return groups


def wrap_name(draw, name, font, max_width, max_lines=2):
    lines, line = [], ""
    for ch in name:
        if draw.textlength(line + ch, font=font) <= max_width or not line:
            line += ch
        else:
            lines.append(line)
            line = ch
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and line:
        lines.append(line)
    if len(lines) == max_lines:
        while draw.textlength(lines[-1] + "…", font=font) > max_width and lines[-1]:
            lines[-1] = lines[-1][:-1]
        if "".join(lines) != name:
            lines[-1] += "…"
    return lines


def render(groups):
    total = sum(len(icons) for _, icons in groups)
    width = PADDING * 2 + COLS * CELL_W
    height = TITLE_H + PADDING
    for _, icons in groups:
        rows = (len(icons) + COLS - 1) // COLS
        height += HEADER_H + rows * CELL_H + 16

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    title_font = load_font(FONT_BOLD_CANDIDATES, 40)
    section_font = load_font(FONT_BOLD_CANDIDATES, 30)
    name_font = load_font(FONT_CANDIDATES, 16)

    draw.text((PADDING, 34), "Logo Icons", font=title_font, fill=TITLE_COLOR)
    draw.text(
        (PADDING + draw.textlength("Logo Icons  ", font=title_font), 48),
        f"{total} icons · {len(groups)} folders · by Frank",
        font=load_font(FONT_CANDIDATES, 20),
        fill=NAME_COLOR,
    )

    y = TITLE_H
    for folder, icons in groups:
        draw.rounded_rectangle([PADDING, y + 14, PADDING + 8, y + 44], 4, fill=ACCENT)
        draw.text((PADDING + 22, y + 12), folder, font=section_font, fill=SECTION_COLOR)
        count_x = PADDING + 22 + draw.textlength(folder + "  ", font=section_font)
        draw.text((count_x, y + 22), f"({len(icons)})",
                  font=load_font(FONT_CANDIDATES, 18), fill=NAME_COLOR)
        y += HEADER_H

        for idx, (name, path) in enumerate(icons):
            cx = PADDING + (idx % COLS) * CELL_W
            cy = y + (idx // COLS) * CELL_H
            try:
                with Image.open(path) as icon:
                    icon = icon.convert("RGBA")
                    icon.thumbnail((THUMB, THUMB), Image.LANCZOS)
                    img.paste(icon, (cx + (CELL_W - icon.width) // 2, cy + (THUMB - icon.height) // 2), icon)
            except Exception as e:
                print(f"跳过无法读取的图标 {path}: {e}")
            lines = wrap_name(draw, name, name_font, CELL_W - 8)
            for i, line in enumerate(lines):
                tw = draw.textlength(line, font=name_font)
                draw.text((cx + (CELL_W - tw) / 2, cy + THUMB + 8 + i * 20),
                          line, font=name_font, fill=NAME_COLOR)
        y += ((len(icons) + COLS - 1) // COLS) * CELL_H + 16

    return img


def commit_if_changed_in_ci():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    status = subprocess.run(["git", "status", "--porcelain", OUTPUT],
                            capture_output=True, text=True)
    if not status.stdout.strip():
        print("overview.png 无变化，不提交")
        return
    subprocess.run(["git", "config", "user.name", "github-actions[bot]"], check=False)
    subprocess.run(["git", "config", "user.email",
                    "github-actions[bot]@users.noreply.github.com"], check=False)
    subprocess.run(["git", "add", OUTPUT], check=False)
    subprocess.run(["git", "commit", "-m", "Auto-generate icons overview image"], check=False)
    subprocess.run(["git", "push"], check=False)
    print("overview.png 已提交推送")


def main():
    groups = collect()
    img = render(groups)
    img.save(OUTPUT, optimize=True)
    print(f"已生成 {OUTPUT}（{img.width}x{img.height}，"
          f"{sum(len(i) for _, i in groups)} 个图标，{len(groups)} 个文件夹）")
    commit_if_changed_in_ci()


if __name__ == "__main__":
    main()
