# LaTeX 写作与编译 Skill

生成**可编译、可维护**的 `.tex` 源码，并在交付前把能查的都查一遍：转义、环境、引用、标签、表格列数、
非 ASCII、宏包重复；有 TeX 环境就真编译，没有就**如实标注"仅静态检查"**。

## 快速开始

```bash
# 1) 结构化组装（自动转义、章节/公式/三线表/label）
python3 scripts/build_tex.py --doc doc.json --out main.tex [--template templates/article.tex]

# 2) 探测 TeX 环境并拿到编译方案（引擎、宏包、轮次、缺失项）
python3 scripts/check_env.py --tex main.tex --bib refs.bib --out work/env.json

# 3) 静态检查（八项，带行号）
python3 scripts/lint_tex.py --tex main.tex --bib refs.bib --out work/lint.json

# 4) 有环境就真编译 + 出报告；没有则如实写"未编译"
python3 scripts/make_result.py --case-json case.json --tex main.tex --lint work/lint.json \
    --out output/result.json --compile
```

## 输入格式

`doc.json`

```json
{
  "title": "…",
  "authors": ["A", "B"],
  "abstract": "…",
  "sections": [
    {"heading": "Introduction", "label": "sec:intro", "text": "…"},
    {"heading": "Method", "label": "sec:method", "text": "…",
     "equations": ["L = 3\\sigma / S"],
     "table": {"caption": "…", "rows": [["Matrix", "Recovery (%)"], ["Tap water", "92"]]}}
  ],
  "bibliography": "refs",
  "bibstyle": "plain"
}
```

## 检查项

| 检查 | 级别 | 说明 |
|---|---|---|
| 花括号 / 环境配对 | error | 缺 `}`、`\begin`/`\end` 不匹配 |
| 文档结构 | error | 缺 `\documentclass`/`\begin{document}`/`\end{document}` |
| `\ref` 无 label | error | 交叉引用悬空 |
| `\cite` 不在 .bib | error | 文献键不存在 |
| 表格列数 | warning | `&` 数与列声明不符（跨行/合并需人工确认） |
| 非 ASCII | warning | 需 XeLaTeX + ctex |
| 宏包重复 | warning | 重复加载 |

## 适用与不适用

- ✅ 论文/报告正文、公式、三线表、参考文献、模板迁移的源码生成与检查
- ✅ 修编译错误：先定位第一个 `!` 与 `l.NN` 行，再按 `lint_tex.py` 的清单逐项消错
- ❌ 需要期刊专有 `.cls` 而环境中没有时：只能出源码 + 明确说明"未在目标模板下验证"
- ❌ 扫描件/图片型内容

## 限制（重要）

- **本技能不假装编译过**：无 TeX 引擎时 `build.available=false`，报告中写明需在目标环境实测
- 静态检查不能替代真实编译：未定义的宏、字体缺失、`biber` 版本冲突只有编译才暴露
- 表格合并单元格（`\multirow`/`\multicolumn`）不做自动判定，只给列数告警

## 维护

- 转义与结构规则在 `rules/latex_rules.md`
- 新增检查项：在 `lint_tex.py` 里追加一段 `issues.append(...)`，级别用 `error`/`warning`
- 版本：1.0.0
