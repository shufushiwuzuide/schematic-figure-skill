---
name: schematic-figure
description: Generate or source-preserving edit a scientific relationship schematic (mechanism, structure, or workflow diagram) from papers, tables, case text, or an existing SVG. Extracts entities, interactions, containment and order with verbatim evidence, maps them to activation/inhibition/binding/modification/transport and structure relations (contains, parallels, precedes) with explicit direction, lays out hierarchy and compartments, keeps legend/colour/label mappings consistent, renders an editable layered SVG plus vector PDF and 300-dpi PNG in one step, and reads the figure back to verify every element, marker and legend. Use when asked to draw or edit a scientific schematic, entity-relationship diagram, mechanism chain, structural hierarchy, or related source-bound figure; not for statistical chart computation, poster layout, or decorative illustration without a source.
---

# 科研示意图：证据抽取 → 语义模型 → 一次性渲染 → 回读核验 → 契约交付

把材料变成一张「每个实体、每条关系、每处包含/层级、每个数值都能回溯」的可编辑示意图。你的核心工作是
**读材料、填空大纲、写 model.json**；脚本负责校验、渲染、回读、导出、出结果。

先完整读 `/input/case.json`、`task.md` 和实际材料。**实际输入文件与来源是事实依据**；文件名、领域标签
不可信，必须打开看内容。

## 硬规则

1. **证据先于绘制**：每个实体/关系/组必须有逐字 `evidence.quote` + locator + source；没有引文的关系是
   error，拒画。论断只能弱于或等于原文强度。
2. **关系语义可区分**：激活（箭头）、抑制（端杠）、结合（无线头）、修饰/转运（带标签箭头）、时序（precedes
   箭头）、包含（contains 嵌套框）、并列（parallels 相邻，无连线）。`direct: false` 或方向未知 → 虚线。
3. **方向明确**：`direction` 用 `A_to_B` / `B_to_A` / `bidirectional` / `unknown`；unknown 画虚线+`?`，
   不凭常识补方向。
4. **包含画成嵌套框，不画边**：`contains` 关系与 `groups` 一致，目标必须在某个组内。
5. **图例与数据一致**：颜色/线宽只允许受控通道，domain/colors/range 唯一声明，渲染器与图例共用同一 scale。
6. **数值逐字**：进入编码的 `value` 需要独立 `data_evidence`；缺失值用 missing 色/默认宽，绝不按 0 画。
7. **可编辑源唯一**：SVG 文本保持 `<text>`（不路径化），元素带 id=模型 id；结构修改先改 model 再重渲染。
8. **诚实**：缺图、字体缺失、导出失败写进 `status`/`uncertainty`/`change_records`，不假装成功。

## 工作流

```bash
export SKILL=/skills/weekly-skill PYTHONUTF8=1
mkdir -p /app/work /app/output
```

### Step 0 — 发现输入并保底

```bash
find /input -maxdepth 3 -type f -print
python3 -c "import json;print(json.dumps(json.load(open('/input/case.json')),ensure_ascii=False)[:2000])"
python3 "$SKILL/scripts/init_result.py" --case /input/case.json -o /app/output/result.json
```

确认材料路径、`output_contract`、是新建还是编辑。`init_result.py` 先把所有契约字段置 null + 原因，
状态 running，任何后续失败也有诚实保底。

### Step 1 — 解析材料

```bash
python3 "$SKILL/scripts/parse_sources.py" --input <实际材料文件或目录> --out /app/work/materials_index.json
```

PDF 用 pdftotext；md/txt 直接读；扫描件 OCR。此后所有引文从 `materials_index.json` 逐字复制。

### Step 2 — 复制大纲并就地填写（你的核心工作）

```bash
cp "$SKILL/assets/outline-template.json" /app/work/model.json
python3 "$SKILL/scripts/extract_model.py" /app/work/materials_index.json --out /app/work/candidates.json
```

`extract_model.py` 给候选实体/关系及定位，你逐条判定后填进 `model.json`：每个实体 `id`/`label`/
`bio_class`（gene/protein/receptor/complex/family/small_molecule/cell/process/device/material）/
`evidence`；每条关系 `from`/`to`/`type`/`direction`/`direct`/`evidence`；每个组 `kind`（complex 或
胞外/膜/胞质/核等区室）/`members`/`evidence`。`contains` 的目标必须在组内；`parallels` 只表并列不画边。
`title` 与 `figure_label`（图号/子图编号，如 `Figure 3` 或 `图 3a`）按材料填入，渲染为图面标题与图号。

### Step 3 — 画前校验

```bash
python3 "$SKILL/scripts/model_check.py" /app/work/model.json --out /app/work/model-check.json
```

error 必须修复（缺证据、from/to 悬空、非法类型/方向、跨膜实体不在膜组）。warning（candidate 未消解、
方向未知、间接证据、值越域）是合法状态，保留进报告。

### Step 4 — 一条命令渲染 + 回读 + 出结果

```bash
python3 "$SKILL/scripts/make_figure.py" /app/work/model.json \
  -o /app/output/figure.svg --report /app/work/layout.json
python3 "$SKILL/scripts/verify_figure.py" /app/work/model.json /app/output/figure.svg \
  --pdf /app/output/figure.pdf --png /app/output/figure_300dpi.png --out /app/output/verification.json
python3 "$SKILL/scripts/write_result.py" --case /input/case.json --model /app/work/model.json \
  --layout /app/work/layout.json --verify /app/output/verification.json \
  --svg /app/output/figure.svg --pdf /app/output/figure.pdf --png /app/output/figure_300dpi.png \
  --status complete -o /app/output/result.json
python3 "$SKILL/scripts/check_result.py" --result /app/output/result.json --case /input/case.json --base /app/output
```

`make_figure.py` 单步出可编辑 SVG + 矢量 PDF + 300-dpi PNG；`verify_figure.py` 回读每个实体/关系 id、
标签、图例与导出件；`write_result.py` 回显 `output_contract`；`check_result.py` 校验基线字段
（case_id/status/sources/uncertainty）、契约字段与产物路径存在。fail 时看报告补缺口后重跑本步。

### Step 5 — 复核

```bash
python3 -c "import json;print(json.dumps(json.load(open('/app/output/result.json')),ensure_ascii=False)[:1500])"
```

抽查至少 3 个实体、3 条边、每个编码通道：SVG 引文命中材料、箭头/嵌套/并列与材料一致、图例与 scale 一致。

## 编辑已有 SVG（源保留）

局部编辑（改标签/标题/关系标签）写 `edits.json`，用 `edit_figure.py`，报告 `preserved_element_ids`；
结构编辑（增删实体/边、改方向、改数据色）必须改 model.json 后重渲染，脚本拒绝直接改。

```bash
python3 "$SKILL/scripts/edit_figure.py" /app/output/figure.svg /app/work/edits.json \
  -o /app/output/figure_edited.svg --change-log /app/work/change_log.jsonl
```

## 失败处理

| 情况 | 处置 |
|-|-|
| 材料不是 PDF | parse_sources 按 md/txt 读；仍不可读 OCR，读不到标 null |
| 方向缺失 | unknown + `?`；不凭常识补箭头 |
| 关系只有间接证据 | direct=false + 虚线 |
| 区室/包含冲突 | 保留有明确依据的位置，冲突写 uncertainty；仍冲突则 partial |
| 数值有值无 data_evidence | model_check error，先回源补证据 |
| 元素过密 | 增大画布或拆成有来源关系的子图，不缩小到不可读 |
| 导出/渲染失败 | 记 limitation，status=partial，仍交付 SVG + result.json |

## 三类不确定性（材料缺失 / 无法判断 / 运行失败分别说明）

`uncertainty` 每条必须带 `category`，按题面三类**分别**说明，不得混为一条笼统的「不确定」：

| category | 适用 |
|-|-|
| `material_missing` | 输入 case/材料/起始 SVG 缺失或不可读（`init_result.py` 已自动填 case 不可读与无 case_id） |
| `cannot_judge` | 方向未知、仅有间接证据、描述矛盾、字体缺失、数值缺 data_evidence、图例与数据不能完全核对等可降级但无法完全判定 |
| `run_failed` | 依赖缺失、脚本报错、SVG/PNG/PDF 导出失败、渲染后端缺失导致对应产物未产出 |

`init_result.py` 只负责 `material_missing` 的保底；`cannot_judge` 与 `run_failed` 由各步按真实
运行结果追加到 `result.json` 的 `uncertainty`：脚本报错/依赖缺失/导出失败写 `run_failed`；
方向未知/间接证据/描述矛盾/字体缺失等可降级问题写 `cannot_judge`。不因保守声明把失败写成
「已完成」。

## 适用边界与最小示例

本 Skill 不做统计图表的数值计算与统计方法选择，不做海报版式与艺术插画，也不做论文正文写作；只把材料陈述的
实体、关系、包含、时序与数值按源强度变成可编辑、可导出、可核验的示意图。

`examples/synthetic-rtk/` 是**明确标注的合成接口夹具**（非真实材料、非正式案例）。三命令复现：

```bash
python3 "$SKILL/scripts/model_check.py" "$SKILL/examples/synthetic-rtk/model.json"
python3 "$SKILL/scripts/make_figure.py" "$SKILL/examples/synthetic-rtk/model.json" -o /app/work/example.svg --report /app/work/example-layout.json
python3 "$SKILL/scripts/verify_figure.py" "$SKILL/examples/synthetic-rtk/model.json" /app/work/example.svg --pdf /app/work/example.pdf --png /app/work/example_300dpi.png --out /app/work/example-verify.json
```
