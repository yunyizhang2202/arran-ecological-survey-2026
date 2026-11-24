# Arran Bog／溪流首轮结果

实际分析日期：2026-11-15（Europe/London）。调查记录日期：2026-09-13至15。

## 本轮完成

读取源工作簿的 Sampling Events、Associated Occurrences 和模板 README。保留12个事件、15条观察及1条整表注释；原xlsx字节不变。空行不作为观察，只有空格的事件行不作为事件。4条空eventID按occurrenceID末尾观察编号恢复，均唯一关联现有事件，且日期和解析后坐标一致。所有新增字段与变更另列，不覆盖源值。

| 方法 | 源事件 | 观察行 | 有名称阳性行 | 原表计数加总 | 可作出的解释 |
| --- | ---: | ---: | ---: | ---: | --- |
| Pond dipping | 9 | 13 | 13 | 26 | 均为SS编码地点；7种报告名称标签，分类等级混合 |
| Kick sampling | 2 | 2 | 1 | 4 | 1条阳性与1条未命名零标记分开；零标记的NS/SS冲突未解 |
| Phase 1占位 | 1 | 0 | 0 | 不可得 | 不含实际植被、DAFOR或target notes |

计数仅为原表individualCount逐行加总，organismQuantity是同一数值，未重复相加。图中空白灰格只表示未有该名称条目，不能当成已证明未检出。分类名称和rank保留原录，不将7标签解释为7个物种，不将高阶和低阶名称当互斥物种，也不据此计算多样性指数或标准水质指数。原表名称 Emphermera 待核，未擅改拼写或鉴定。

## 决定解释范围的三个问题

1. **溪流事件键冲突：** Sampling Events第11行是NS-INV-KS-149-1；Associated Occurrences第16行是SS-INV-KS-149-1，名称N/A、absent、计数0。两者日期、方法和解析坐标相同，故列出唯一候选对应，但没有应用关联或修改任一源ID。该事件的汇总计数保留空值，不能写成“北坡0”。第12行NS-INV-KS-159-1关联第17行，原表阳性计数4。
2. **Pond努力口径：** 原表9点均写6×10 dips；方法总结v2第6.2节写两人各10次、每点6个合并子样，即120次动作（每人60次）。这可能涉及每人／合并口径，但本轮未取得逐次记录，保留两来源，不选择分母。stream的6×10 kicks与v2的60动作一致，但仍是报告努力，未独立核验实际执行。不以54个pond子样作为54个独立地点，也不以1m²直接计算密度。
3. **比较范围：** 9个pond点原表均SS编码；不能据此比较南北坡bog多样性。溪流只有两个事件且日期不同，一个键冲突。现阶段不作南北坡优劣或显著性推断。现场水深／流速未标准化的说明来自方法总结，未在工作簿逐点测量。

整表注释“all organisms (minus the beetles) were larvae”完整保留于source_sheet_notes.csv；逐行仅附来源上下文，不冒充独立鉴定。未新增／修改QGIS坐标，不因图上隐藏位置而删生物记录。

## 成果与字段

| 文件 | 内容和关键字段 |
| --- | --- |
| events_reviewed.csv | 全12事件和原字段；event_key去首尾空白，source_row为Excel行号；method分方法；site_for_comparison遇冲突为unresolved；effort_validated全false |
| occurrences_reviewed.csv | 全15观察和原字段；source_row_key为稳定行身份；event_key_reviewed为精确或唯一派生键；positive_named_record须有名称、present且正数；count_used_once只计individualCount一次；unnamed_zero_marker保留空计数候选 |
| source_sheet_notes.csv | 整表生活史注释及原行号 |
| event_inventory.csv | 每事件观察覆盖、报告计数、名称标签数和努力状态；无关联记录的计数/标签数留空，不补零 |
| event_taxon_records.csv | 每方法×事件×原名称的阳性记录及source_rows，可追溯至源行；rank为原表等级 |
| pond_event_label_matrix.csv | 9×7报告计数矩阵，空单元不是确认缺席 |
| method_summary.csv | 上述方法汇总；phase1生物计数留空 |
| candidate_marker_links_not_applied.csv | NS/SS零标记候选关联及依据，applied=false |
| changes.csv / issues.csv | 13项确定处理（9项protocol空白、4项event关联）与15行待核项：9努力、1占位、3键/零标记相关检查加2拼写检查 |
| pond_reported_records.png / .pdf | 南坡编码pond逐事件图；灰格含义、等级与努力限制已注明 |
| validation.json / input_sha256.json | 行数、源计数、关联、唯一性、控制总数及输入哈希 |
| reproduction_check.json | 独立干净目录复跑CSV/JSON字节对照；PNG/PDF视觉检查另记录 |

原工作簿保留原有countryCode=SCT；本轮未制作对外提交的DwC归档。rank、鉴定、源位置和有效努力均未升级为已核。

## 运行与验收

依赖Python 3、openpyxl（只读xlsx）、numpy、matplotlib。执行：

```bash
python analyse_bog.py
```

或指定目录：

```bash
python analyse_bog.py --input-dir input --output-dir results
```

脚本只读input，不改源表；含行数、唯一键、日期/坐标一致性、26/4控制总数、逐事件与分类标签单元加总对账。input/methods_summary_v2.txt为本轮连接器提取的正文快照，不是Word原件；保留链接供追溯，不以衍生总结替代原始测量。

## 来源及本轮范围

- [源工作簿 Excel Bog.xlsx](https://drive.google.com/file/d/1CxpLVbz_iPcMn7L3IyzcTN8iQcCoyHLY/view)，SHA256为2853421dfdb37d11089dd90f002c349ff2e9517109e322d9f7b35f98fd729559；本轮重新下载，与11月14日副本一致。
- [General Summary v2](https://drive.google.com/file/d/1vZsQsc933PdCFJmK20xbjBIoQTzHO0se/view)，第6.1–6.4节；是白板和转录的衍生方法总结。
- [Notion方法索引](https://app.notion.com/p/3f7eb78828a581738c64c5da0e5566b1)，本轮已读现有冲突记录。
- [Arran项目状态](https://app.notion.com/p/3f7eb78828a5817fb69ccc2c48f08ace)。

本轮核查Data五组上层目录，以及Bog与Vegetation内层目录。植物内层仍仅veg data.url；没有读取外链目标，不能据此认定原共享平台没有数据。未扫描全部Drive、未复核全部鉴定，未核相机照片、声学有效录音、桌面调查或提交正文。

## 唯一下一步

继续哺乳类：整理相机布设／日期事件、重复图像记录与站点身份，尝试取得源照片并核对表中的检出；在无准确起止时间和触发组定义时，不计算捕获率、独立个体或密度。收到植物实测资料后补地图。溪流NS/SS、pond努力口径及鉴定问题汇总留待与原始记录或clinic核实，不阻塞其余整理。本说明是分析记录与写作证据，非代写提交正文。
