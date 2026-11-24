# Arran：陆生无脊椎第一轮清洗与 Bracken 描述结果

成果日期：2026-11-15。调查事实日期：2026-09-14（北坡）和09-15（南坡）；不能把成果日期当作采样日期。本文件是分析技术说明，不是代写提交正文。

## 本轮范围与来源

读取 Notion 项目主页面及正式任务，核查课程 Data 五组目录、分析目录与 QGIS 目录。四份工作簿重新从 Drive 下载，SHA256 与11月14日整理包所存原件逐一一致。本轮仅对陆生无脊椎开展新清洗与结果分析，其余三表保留作为本轮核验输入，不表示已完成其清洗。植物目录含 veg data.url，未发现 xlsx、生境分区或 target notes；未访问外部共享表内容，不能断言其外部目标尚无更新。QGIS未修改，完整工程最新身份保持 libfile_1cbd052161c48191a1cc30bff38b8e66。

输入文件与 Drive 身份：

| 本包输入 | Drive ID | 来源 |
| --- | --- | --- |
| input/insect.xlsx | 1WLvGvy4c1rEDbhVtISHCucI3LfoD4PTo | [COMBINED INSECT DATA COPY.xlsx](https://drive.google.com/file/d/1WLvGvy4c1rEDbhVtISHCucI3LfoD4PTo/view) |
| input/bird.xlsx | 1xHZeTRT-QbpVPzWemAqrI7UwzabNJVZb | [鸟／蝙蝠工作簿](https://drive.google.com/file/d/1xHZeTRT-QbpVPzWemAqrI7UwzabNJVZb/view) |
| input/bog.xlsx | 1CxpLVbz_iPcMn7L3IyzcTN8iQcCoyHLY | [Excel Bog.xlsx](https://drive.google.com/file/d/1CxpLVbz_iPcMn7L3IyzcTN8iQcCoyHLY/view) |
| input/mammal.xlsx | 1jtUfJoz1eLETpx2VicNesCMit20Q65gR | [相机工作簿](https://drive.google.com/file/d/1jtUfJoz1eLETpx2VicNesCMit20Q65gR/view) |

原件保持不变。历史基线为 [11月14日QC包](https://drive.google.com/file/d/1MaGpUJglYFQ0bdFrH4-BZMhI60dlIfD0/view)。本轮不复用暂存文件作为唯一来源。

## 清洗规则与验收

- 保留239条观察，建立239个源行键。重复 occurrenceID 不删除、不重编号冒充源编号。
- 172条空 eventID 另列由 occurrenceID 去掉末尾数字序号所得的键。只有在事件表唯一匹配时才取得分析关联；44条关联待核中，43条缺事件定义、1条 BG1/Bog1 键冲突。与旧QC所说44条无定义范围略有细分，未擅自合并BG/Bog/BO。
- 11条南坡蛾灯观察日期与事件日期冲突，保留两值，不自动修正。2条南坡S2重复编号观察均隔离待核，即使类群不同也不擅自判定编号笔误。
- 182条为结构上可作描述汇总的候选行；这不是全部鉴定、努力或生态独立性已验证。44＋11＋2＝57条在本轮保守候选集外，239条仍完整保留在主清洗表。
- 去首尾空格、名称内部多余空白、rank小写均有源行和变更记录。未做分类学同物异名合并、拼写纠正或独立物种鉴定。
- 不依据坐标异常删除非空间生物记录。采样量为事件表声明值，有效努力尚未经现场记录独立验证。

验收：Bracken 79条观察全部唯一关联29事件，北15、南14；总数145/85与历史QC控制总数一致。逐事件、逐分类标签加总与汇总表一致。全表源行数、唯一键及问题分类保存在 validation.json。另从独立干净目录复跑，CSV和JSON逐字节一致（见 reproduction_check.json）。PNG已视觉检查。

## 第一轮结果（描述性）

| 指标 | 北坡 | 南坡 |
| --- | ---: | ---: |
| Bracken事件 | 15 | 14 |
| 声明sweeps | 60 | 56 |
| 全部记录计数 | 145 | 85 |
| Ixodida记录计数 | 105 | 65 |
| 去除Ixodida后的计数 | 40 | 20 |
| 每事件计数均值 | 9.67 | 6.07 |
| 每事件去蜱计数均值 | 2.67 | 1.43 |

两坡蜱占比分别72.4%与76.5%。图同时呈现全部记录与去蜱敏感性比较。n为事件数，不代表独立坡地重复；点为一个事件的汇总，箱体为四分位范围、中线为中位数、须按1.5 IQR，离群值仍以散点展示。散点横向位移仅避免重叠，没有改变纵向观测值。

两坡不同日期调查，天气、位置、采样者及有效努力可能不同，空间独立性未证实。不作显著性检验，不据此评价整坡多样性或选择恢复地点。分类等级混合，不将不同标签数当物种丰富度；表中的0只代表已记录计数在所选子集内为0，不宣称类群不存在。蛾灯与扫网分列，没有合并成统一丰度。

## 输出和字段

| 文件 | 内容与关键字段 |
| --- | --- |
| insect_occurrences_reviewed.csv | 全239行；source_row为Excel原行号；row_key为本包键；原eventID保留；eventID_analysis为另列关联键；scientificName_analysis仅格式标准化；quantity_analysis为数值解析；nonspatial_status决定本轮候选范围；issue_codes保留并发问题；event_date_analysis是事件表日期，不覆盖观察日期 |
| changes.csv | 原表/行/字段/原值/派生值/依据；未变字段不重复记录 |
| insect_review_queue.csv | 57行保守隔离清单；没有删除源数据 |
| insect_event_inventory.csv | 56行源事件，含54扫网、2蛾灯；source_observation_rows与eligible_observation_rows区分源记录和本轮候选记录；无观察行不能据此断言空样 |
| insect_sampling_inventory.csv | 按坡、方法和原ID层代码汇总声明努力；B为已知Bracken；其他代码未在本轮擅自扩写为生境；不包含未定义事件，不能当所有实际采样的完整盘点 |
| bracken_events.csv | 29事件及源事件字段；total_count、tick_count、other_count为关联观察的计数和；per_declared_sweep列以声明努力作分母 |
| bracken_summary.csv | 坡别总数、均值、中位数、声明努力与蜱占比；非推断统计 |
| bracken_recorded_taxa.csv | 原rank的记录标签、计数、事件数及Excel来源行；不是经验证物种清单 |
| bracken_counts.png / .pdf | 同一张双面板图，含／不含Ixodida |
| input_sha256.json / validation.json | 来源字节身份与结构控制结果 |

## 复现与报告证据对应

解压后从包根目录运行 `python analyse_insects.py`，依赖 Python、openpyxl（仅读取）、pandas、matplotlib。脚本仅重建 results，不写回 input；不依赖QGIS或联网。CSV为UTF-8 BOM，可在Excel中导入。PDF导出元数据包含生成时间，不纳入逐字节复跑比较。

| 报告部分 | 可用分析证据 | 尚缺 |
| --- | --- | --- |
| Methods提纲 | 事件清单、声明4 sweeps、来源行和关联规则 | 实际有效努力、天气等核实 |
| Results图表 | Bracken逐事件计数和去蜱比较 | 生境实测面积及其他类群分方法结果 |
| Discussion提纲 | 日期与坡地混杂、混合rank、蜱主导、非随机空间覆盖 | 保护地／历史记录桌面调查及恢复策略证据 |
| GitHub准备 | 原件身份、脚本、CSV字段表和复跑控制 | 用户仓库、数据许可及最终提交内容 |

唯一下一步：处理鸟／蝙蝠表，将point count与声学分开，区分0/1/N/A并建立事件级检出和有效努力待核表。植物输入到齐后再补实测层。本轮未生成作业正文、联系他人、发布或提交。
