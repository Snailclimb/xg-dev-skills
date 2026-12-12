"""从 inputs.md 组装一条评测输入。仅输出到本地，不调用模型或读取判分表。"""

import argparse
import re
from pathlib import Path


def load_prompts(path):
    materials = {}
    cases = {}
    for block in path.read_text(encoding="utf-8").split("\n## ")[1:]:
        title, _, body = block.partition("\n")
        key, *refs = (part.strip() for part in title.split("+"))
        if not body.strip() or key in materials or key in cases:
            raise ValueError(f"内容为空或编号重复：{title}")
        if re.fullmatch(r"E[1-9][0-9]*", key):
            cases[key] = (body.strip(), refs)
        elif re.fullmatch(r"[A-Z]", key) and not refs:
            materials[key] = body.strip()
        else:
            raise ValueError(f"无法识别的标题：{title}")

    prompts = {}
    for key, (question, refs) in cases.items():
        missing = set(refs) - materials.keys()
        if missing:
            raise ValueError(f"{key} 缺少材料：{sorted(missing)}")
        prompts[key] = "\n\n".join([question, *(materials[ref] for ref in refs)])
    return prompts


if __name__ == "__main__":
    prompts = load_prompts(Path(__file__).with_name("inputs.md"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=str.upper, choices=prompts, help="用例编号")
    print(prompts[parser.parse_args().case])
