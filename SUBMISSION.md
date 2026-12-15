# schematic-figure · 科研关系示意图 Skill

## 用途

从论文、数据表、案例文字或已有 SVG 生成/编辑「可被复核、可继续编辑」的科研关系示意图，
覆盖机制图、结构关系图、层级图与流程图，不负责统计图表的数值计算、海报版式或艺术插画。

## 方法

一次运行走通 **证据抽取 → 语义模型 → 画前校验 → 单步渲染 → 回读核验 → 契约交付**：

1. `parse_sources.py` 把材料索引化，供逐字引证；
2. Agent 复制 `assets/outline-template.json` 并就地填写实体/关系/组（每条带 verbatim evidence）；
3. `model_check.py` 画前校验：缺证据、端点悬空、非法类型/方向是 error 拒画；
4. `make_figure.py` 单命令出**可编辑分层 SVG + 矢量 PDF + 300-dpi PNG**，箭头/端杠/嵌套框/
   并列与方向统一由 `symbols/symbols.json` 驱动，图例与编码共用同一 scale；
5. `verify_figure.py` 回读实体 id、关系 id、标签、图例与导出件；
6. `write_result.py` 回显 `output_contract` 全部字段；`check_result.py` 校验基线字段、契约覆盖率与产物路径。

关系语义：激活(箭头)/抑制(端杠)/结合(无头)/修饰与转运(带标签箭头)/时序 precedes(箭头)/
包含 contains(嵌套框)/并列 parallels(相邻不连线)；`direct:false` 或方向未知画虚线，方向
`A_to_B`/`B_to_A`/`bidirectional`/`unknown` 显式声明、不凭常识补。

## 调用

```bash
python3 "$SKILL/scripts/model_check.py" /app/work/model.json
python3 "$SKILL/scripts/make_figure.py" /app/work/model.json -o /app/output/figure.svg --report /app/work/layout.json
python3 "$SKILL/scripts/verify_figure.py" /app/work/model.json /app/output/figure.svg --pdf /app/output/figure.pdf --png /app/output/figure_300dpi.png --out /app/output/verification.json
python3 "$SKILL/scripts/write_result.py" --case /input/case.json --model /app/work/model.json --layout /app/work/layout.json --verify /app/output/verification.json --svg /app/output/figure.svg --pdf /app/output/figure.pdf --png /app/output/figure_300dpi.png --status complete -o /app/output/result.json
python3 "$SKILL/scripts/check_result.py" --result /app/output/result.json --case /input/case.json --base /app/output
```

## 依赖

Python 3 + `matplotlib`（svg/pdf/png 导出；本 Skill 配套合成样例在 `matplotlib 3.11.2` 验证，
其他 3.x 兼容）。无需外部渲染器；PNG 300 dpi、PDF 内嵌字体、SVG 保留 `<text>`。平台未预装且允许时
`python -m pip install matplotlib`；缺失依赖记 `run_failed`，不伪造成功。

## 边界与失败处理

来源缺失/描述矛盾/字体缺失/导出失败会写入 status、uncertainty、change_records；部分成果诚实标注
partial，绝不以合成数据补齐。

## 示例

`examples/synthetic-rtk/` 是**明确标注的合成接口夹具**（非真实材料），仅演示模型与出图链路。

## 创新边界（相对已有方案）

- **通用 LLM 直接画图**：把机制图当配图生成，实体易画错（抑制画成激活、上下游颠倒、包含画成并列）、
  出现来源中不存在的基因名/浓度/时间点，且只有位图、文字不可选。本 Skill 每个实体/关系/组逐条绑定
  verbatim quote/locator/source，激活/抑制/结合/修饰/时序/包含/并列各自有独立图形语法与显式方向。
- **裸 matplotlib / Graphviz 脚本**：能画节点与边，但实体关系靠人工抽取、图例与数据映射靠手改、
  无画前校验与回读核验。本 Skill 以 model.json 为语义主控，`model_check.py` 画前拒绝缺证据/悬空端点/
  非法方向，`verify_figure.py` 回读每个实体/关系 id、标签、图例与导出件。
- **BioRender / PPT / Illustrator 等交互工具**：易用但多为位图或私有工程，文字易被路径化、图层不可拆、
  批量一致性靠人工逐图核对，且不提供「来源材料→金标准→图稿」的可复跑证据链。本 Skill 输出可编辑分层
  SVG（`<text>` 不路径化、id 对应模型 id）+ 矢量 PDF + 300-dpi PNG，并附带 entity_relation_table
  证据表与导出检查记录。
- **相邻课题**：本课题只负责科研流程、结构关系和概念示意图的生成/修改/编辑；统计图表的数值计算与统计
  方法选择、海报封面版式、艺术插画、论文正文写作由相邻课题承担，本 Skill 不做这些，也不重写论文。
