# 正文候选图表清单

输入提交：72fdee9ef000c2dbe86bd860ea0163c417da2989。MANUSCRIPT-SETUP；只生成图表材料，不写连续正文。27日冻结快照保持原样。两份Word表均为可编辑单表，嵌入真实Times New Roman常规/粗体；图注统一见captions_EN.md。渲染PDF/PNG仅作内部检查，不另交一套表格副本。

| 正文编号 | 实际文件 | 正文用途 | 附录或回源材料 |
| --- | --- | --- | --- |
| F1 | [复用C1 PDF](../../mapping/report_candidates/exports/C1_Habitat_Evidence.pdf) | 既有生境格局、局部证据及暂定边界；不是完整验证生境面积图 | 详细生境/影像对照、全部植物点/TN及边界源链接 |
| F2 | [复用C2 PDF](../../mapping/report_candidates/exports/C2_Management_Access.pdf) | 管理线索、路径与现场通行条件；点不是措施面、入口不是权利/人流证据 | 详细管理图集、41位置/56线索、路线/示意源表 |
| T1 | [可编辑方法简表](T1_survey_methods.docx) | 所有调查方法的单位、名义/有效努力和必要baseline；不同单位不汇总 | 全事件/标签/照片表、无坐标/NA/零值审计；动物事实表仅作回源底稿 |
| T2 | [可编辑六情景简表](T2_scenario_tradeoffs.docx) | 两地三包的建议级别、潜在收益/代价、启动和停调条件 | 原18受体行、10机制链、6焦点用途；保留已知限制不重述全库 |

F1/F2是稿件编号与现成C1/C2的对应，不创建新地图或更改图上旧候选标题。原图170毫米宽和既有字体/尺寸验收复用，不重复检查。T1/T2以横向Letter页设计，按100%宽度查看；插入稿件时保持字号或采用同等宽度页面，勿缩为不可读的小图。正文默认两图两表，C3仅附录候选，Buffer图2归档；原动物事实表不自动成为第三张正文表。

## T1源单位定位

- [九类方法/努力原表](../../mapping/management_and_coverage/tables/method_effort_and_completeness.csv)：75植物位置、75非蛾虫事件、2蛾夜、12定点访问、53鸟蝠处理事件、9相机日期事件、9pond、2kick和7Bog植物点。T1将鸟/蝠处理分成两行，共10行；不新增独立采样分母。
- [鸟蝠方法表](../../results/current/birds_bats/method_summary.csv)：32鸟处理、21蝠处理；5鸟NA。NA的3无录音数据/2既有漏录沿方法/努力原表；孤立阳性蝙蝠不配事件或努力。
- [虫类事件/方法解释](../../results/current/README.md)：75非蛾虫事件分36North/39South，林地敲击与扫网不统称四扫；W1-W10有源结果，W6源零。源SN代码/旧方法表名不覆盖实际协议区别。
- [蛾夜结果](../../results/current/insect/moth_event_summary.csv)：North104/South23记录量，每坡一夜；不由严格raw-date筛选错误丢弃South。
- [相机表](../../results/current/mammal/event_taxon_photo_summary.csv)：19照片引用=15鹿、3松鼠、1猫；相机有效运行未知，未用照片数估个体或密度。
- [动物源登记](../../results/report_preparation/animal_evidence_register_2026-11-27.csv)：草鹨5阳性访问/4站与石䳭North一次访问；不是5只鸟或South石䳭人工记录。
- [Bog事件](../../results/current/bog/events.csv)：9pond、2kick、7植物点分开；6子样、120dips/60kicks仅名义协议，不推算新独立样本量。植物368行、Bog植物38行来自既有描述结果，DAFOR不求和。

## T2的18行映射与来源

六行依次对应N-0-O/W/H、N-1-W/O/H、N-2-O/H/W、S-0-O/W/H、S-1-W/O/H、S-2-O/H/W；每行概括三个受体，不删除原行。O/W/H=开放、木本、湿地/地表。

来源：[六情景已验简表](../references/snapshot_2026-11-27/joint_review_scenario_summary_2026-11-27.csv)、[18受体行](../references/snapshot_2026-11-27/site_receptor_impact_matrix_2026-11-27.csv)、[当前建议页](../references/snapshot_2026-11-27/recommendation_brief_2026-11-27_ZH.md)。机制短ID：低干预ME01；局部更新及既有木本联系ME02/ME06；结构、动物与开放/湿地取舍ME03-ME05；杜鹃/蕨地/湿地ME07-ME09；通行ME10。关键文献R05/R06、R07/R11/R12、R08/R29/R30、R09/R10、R13-R15、R33/R34；R43仅摘要。所有引用继续沿用50来源，不新查保护状态或引入新证据。

South S12/S13仅是局部小试暂定优先，未授予整坡首选；Camera1界外、Camera2误差未知、N13功能联系未证和鸟站非鸟位置维持。表中不写派单、版本或hash；本清单承担来源/取舍的工作索引。

## L28骨架单次接入与本端对齐

本端图表先独立发布于8f82a4852f541c481ef083105308f69cc8674d93；随后一次接入[15小节写作安排](writing_plan_2026-11-28_ZH.md)。来源为[原Notion成果页](https://app.notion.com/p/425eb78828a58195978acc55d682829c)的L28-MANUSCRIPT-SETUP-1附件；19158 UTF-8 bytes，SHA256=60f67b8589ec6d302b1c101db8d0375e2abf65ea10b32051364d8d5fe84c495e。原字节保留，包括独立交付时“待接入/对齐”的历史状态；当前接入事实以本节及D28回执为准。

本端一次对齐通过，无需修改原骨架：

| 骨架要求 | 实际承载与定向检查 |
| --- | --- |
| F1对应S03/S07/S12，F2对应S02/S14 | 原C1/C2复用；英文图注保留暂定边界、点非面、入口非权利，不添加动物使用或恢复效果 |
| T1对应S02–S10，所有调查方法保留baseline | 10方法行区分位置、访问、声学处理、相机日期和水生子样；有效努力未知；不新增独立分母。S08的细分结果、S09/S10的少数动物事实由正文/既有附录源补充，不要求都塞入T1 |
| T2对应S11/S12/S14 | 6行接原18受体行；已有资源保留、有条件局部试验、停调条件和整坡未定一致；South局部优先不升级 |
| 15小节与7430词 | 槽位预算逐项相加7430；Methods1600、Results1750、Discussion3350；结论250并入(iii)，留570余量。两图两表不加第三动物表 |
| 可直接使用的文件 | 相对链接均可达；两张Word表各1页，横向Letter，正文10.5pt/注10pt，实际渲染查看且仅Times New Roman；字体嵌入可解混淆还原原字体 |

此处签本端图表—结构一致性与接入，不代签文献端自己的成品复核。未重跑分析、重画地图、改动27日快照或替换大包；达到本轮停止点，交协调取舍，不自动写连续正文。
