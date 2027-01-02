import os
import json

IGNORE_DIRS = {".github", "scripts"}  # 不生成 JSON 的目录
BASE_URL = "https://raw.githubusercontent.com/buhuizhuce/Logo/refs/heads/main"


def generate_icons_for_folder(folder):
    """为单个目录生成 JSON 数据"""
    folder_path = folder
    icons = []

    for filename in sorted(os.listdir(folder_path)):
        if filename.lower().endswith(".png"):
            name = filename[:-4]
            url = f"{BASE_URL}/{folder}/{filename}"
            icons.append({"name": name, "url": url})

    return icons


def main():
    all_icons = []

    for folder in sorted(os.listdir(".")):
        if not os.path.isdir(folder):
            continue
        if folder in IGNORE_DIRS:
            continue

        icons = generate_icons_for_folder(folder)
        if not icons:
            continue

        # 生成单独 JSON 文件
        output_file = f"{folder}_Icons.json"
        data = {
            "name": f"{folder} Icons",
            "description": f"{folder} 图标索引，自动生成 by 🏄🏻‍♂️ Frank",
            "icons": icons
        }

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"已生成 {output_file}")

        # 汇总到 All_Icons.json
        all_icons.extend(icons)

    # 生成 All_Icons.json
    all_data = {
        "name": "🧩 All Icons",
        "description": "Logo 仓库内所有图标合集，自动生成 by 🏄🏻‍♂️ Frank",
        "icons": all_icons
    }

    with open("All_Icons.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print("已生成 All_Icons.json")

    # 生成图标汇总图 overview.png（缩略图 + 名称 + 文件夹分组）
    try:
        try:
            import generate_overview
        except ImportError:
            import subprocess
            import sys
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "--quiet", "Pillow"])
            import generate_overview
        generate_overview.main()
    except Exception as e:
        print(f"生成 overview.png 失败（不影响 JSON 生成）: {e}")


if __name__ == "__main__":
    main()

# --- one-time decode MUJI1 icon (auto-removed after run) ---
try:
    import base64 as _b64, pathlib as _pl, subprocess as _sp
    _p = _pl.Path("Other/MUJI1.png")
    _data = _p.read_bytes()
    if _data[:8] != b"\x89PNG\r\n\x1a\n":
        _p.write_bytes(_b64.b64decode(_data))
        _pl.Path("Other/MUJI1.jpg").unlink(missing_ok=True)
        _src = _pl.Path(__file__).read_text(encoding="utf-8")
        _marker = "# --- one-time decode MUJI1 icon"
        _pl.Path(__file__).write_text(_src[:_src.index(_marker)].rstrip() + "\n", encoding="utf-8")
        _sp.run(["git", "config", "user.name", "github-actions[bot]"], check=False)
        _sp.run(["git", "config", "user.email", "github-actions[bot]@users.noreply.github.com"], check=False)
        _sp.run(["git", "add", "-A", "Other/MUJI1.png", "Other/MUJI1.jpg", "scripts/generate_all_icons.py"], check=False)
        _sp.run(["git", "commit", "-m", "Decode MUJI1.png and remove MUJI1.jpg"], check=False)
        _sp.run(["git", "push"], check=False)
except Exception as _e:
    print("decode step failed:", _e)
