#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探测 TeX 环境并生成编译方案（含缺失项与预期轮次）。

用法:
    python3 check_env.py --tex main.tex [--bib refs.bib] --out work/env.json
"""
import argparse
import json
import os
import re
import shutil
import sys

USEPKG = re.compile(r"\\usepackage(?:\[[^\]]*\])?\{([^}]+)\}")
CLASS = re.compile(r"\\documentclass(?:\[[^\]]*\])?\{([^}]+)\}")
NEEDS_MULTI = re.compile(r"\\(?:cite|ref|eqref|autoref|cref)\{")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", required=True)
    ap.add_argument("--bib", default=None)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    text = open(args.tex, encoding="utf-8", errors="ignore").read()
    cls = CLASS.findall(text)
    pkgs = sorted({p.strip() for m in USEPKG.finditer(text) for p in m.group(1).split(",") if p.strip()})

    engines = {}
    for name in ("latexmk", "pdflatex", "xelatex", "lualatex", "biber", "bibtex"):
        engines[name] = shutil.which(name)

    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", text))
    multi = bool(NEEDS_MULTI.search(text)) or bool(args.bib)
    plan = []
    if engines["latexmk"]:
        plan.append("latexmk -pdf -interaction=nonstopmode %s" % os.path.basename(args.tex))
        plan.append("latexmk -c   # 清理中间文件；如需干净重建用 -C")
    elif engines["xelatex"] and (has_cjk or "ctex" in text):
        plan += ["xelatex -interaction=nonstopmode %s" % os.path.basename(args.tex)] * (3 if multi else 2)
    elif engines["pdflatex"]:
        plan += ["pdflatex -interaction=nonstopmode %s" % os.path.basename(args.tex)] * (2 if not multi else 3)
        if args.bib:
            plan.insert(1, "bibtex %s" % os.path.splitext(os.path.basename(args.tex))[0])
    else:
        plan.append("# 未检测到 TeX 引擎：只能做静态检查，交付前必须在目标环境实测编译")

    missing = [k for k, v in engines.items() if not v and k in ("latexmk", "pdflatex", "xelatex")]
    out = {
        "engines": {k: (v or None) for k, v in engines.items()},
        "documentclass": cls,
        "packages": pkgs,
        "has_cjk": has_cjk,
        "needs_multiple_passes": multi,
        "plan": plan,
        "missing_engines": missing,
        "available": any(engines[k] for k in ("latexmk", "pdflatex", "xelatex", "lualatex")),
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"status": "ok", "available": out["available"], "packages": len(pkgs),
                      "has_cjk": has_cjk, "plan": plan[:2]}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
