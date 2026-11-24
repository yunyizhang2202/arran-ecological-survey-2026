# Arran 鸟／蝙蝠：事件级检出整理

成果发生：2026-11-15下午。数据事实：2026-09-13至09-16。用途为分析与写作证据准备，不是可直接提交的报告正文。

## 本轮读取和边界

重读Notion项目当前交接、正式提交任务、Drive Data与分析/QGIS目录以及鸟／蝙蝠和植物内层目录。上轮昆虫成果保留，不重做。植物目录仍仅veg data.url，未见真正xlsx、生境分区、target notes；外链目标本轮未读。QGIS文件未改变，不需要下载完整工程；原持久文件身份保持。正式任务仍进行中，12月9日14:00截止。

重新下载并分析 [鸟／蝙蝠工作簿](https://drive.google.com/file/d/1xHZeTRT-QbpVPzWemAqrI7UwzabNJVZb/view)，输入input/bird.xlsx，SHA256见results/input_sha256.json。取得并读取 [Birds & Bats Protocol.pdf](https://drive.google.com/file/d/1hacAXfQt-VXA8mNldvveVKgWXUSo5jvt/view)，保留原PDF和分栏文字，采用PDF pp1–4明确的南北站点及ID对应，未从日期代码猜坡别。未取得原始WAV、逐文件有效时长、识别输出和置信度，未独立鉴定。

## 实际清洗和本轮可用结果

- 全620条非空观察均保留，620个稳定源行键。58个有ID事件保留；另外2行无事件键但有表格内容的行另存，没有作为调查事件计数。
- 按point count、鸟类声学AUBI和蝙蝠声学AUBA分开。列出缺失事件，不凭观察ID补日期、地点或努力。
- 保留原值，另列去多余空白的名称/键/科/目/rank；逐字段变更有行号。没有分类学纠错或同物异名合并。拼写疑点与crow复合记录在taxon_label_review中标记。
- occurrenceStatus=1作为“表中报告检出”，0作为“源表零标记”，其余为unknown。137条蝙蝠零标记中135条organismQuantity仍大于0，故数量列不能当检出或个体数使用。所有声学记录都不汇总为动物数量。
- 9条未知标记行不算任何taxon检出。其中一行虽class=Aves、status=1，但scientificName=N/A，仍不算命名taxon。这比早期仅按class识别的8行标记更严格。
- 同一事件、同一去空白名称与class聚为一个检出单元，保留全部源行号。83组重复单元（鸟声学82、point count 1）本轮均无0/1冲突。没有删除源行。79种非空、非N/A的occurrenceID重复；早期“80种”口径包含反复出现的N/A占位，不是多出一个生物记录ID。

| 方法 | 表中事件键（含未定义/标记键） | 已定义事件 | 观察行 | 报告阳性的事件×名称单元 | 源零单元 | 未知标记行 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| point count | 12 | 12 | 73 | 72 | 0 | 0 |
| 鸟类声学 | 40 | 33 | 326 | 235 | 0 | 9 |
| 蝙蝠声学 | 13 | 13 | 221 | 84 | 137 | 0 |

阳性单元是同一事件下一个原表名称的一次“报告检出”，不是物种数、独立个体、声学片段数或有资质核验的物种确认。三个缺定义的鸟声学事件仍保留32个阳性单元（14/12/6），但不进入任何有效努力标准化。4个带**的事件键仍为标记，不擅自去**使其成为正常调查。鸟声学全无0记录并不代表所有未列名物种为0，不补齐“未检出”矩阵。

## Point count 成果

已核6站点、12次访问，每站morning/afternoon各一次。每次源表起止相差10分钟，合计120个记录时段分钟（北/南各60）；不乘调查者人数，不声称有效观察或检测概率已验证。北N1/N2晨间在9月14日，其余访问9月15日；不是所有站点同一天。

图呈现每次访问的报告阳性名称单元，重复名称只计一次。它不能标为已确认species richness。事件BBS-PC-149-2在工作簿重复European robin名称，Protocol却列stonechat而未重复robin；只保留一次robin检出，不把第二个robin强改stonechat。BBS-PC-159-8的Protocol另有3只未知鸟，工作簿只有wood pigeon，已列差异，不编造物种或直接追加个体数。因此本轮不提供作为最终结论的point-count丰度合计。

## 有效努力与来源冲突

| 待核项 | 本轮事实 | 当前处理 |
| --- | --- | --- |
| 20个声学晨间事件 | 文字写3.5小时，04:30–07:00UTC实际间隔2.5小时 | 保留两值，不选较大/较小值当有效努力 |
| 2个事件日期 | NS-BBS-AUBA-M159-1及SS-BBS-AUBI-M159-1日期为9月14日，ID日码为15 | 不自动改日期，不能投入按日期的比较 |
| 录音周期 | Protocol pp5–6写sleep 2分钟/record 5分钟，且记设备故障；配置时间窗不等于录音时长 | effective_recorded_minutes留空；不拿窗口长度作检出率分母 |
| 声学坡别 | Protocol在北NA1/南坡基部、第三轮标签/位置上有矛盾 | NS/SS仅保留源代码，不生成可信南北声学优劣结论 |
| 时区 | 工作簿point-count时刻标UTC，却与Protocol的现场时刻数字相同；Protocol未明确其时区 | 不做自动UTC/BST平移；间隔10分钟仍可核 |
| 置信度及鉴定 | Protocol记batdetect2 detection threshold 0.3，但分类置信度处理仍有讨论；BirdNET设置未完整 | 不把0.3 detection threshold当物种鉴定置信度；全部声学阳性为待核的报告检出 |

有效努力、地点归属、日期及鉴定尚缺证据，不能由清洗程序“修复”。记录0不代表不存在，未列入某名单也不代表0。无可靠坐标只限制制图，没有因此剔除非空间观察。

## 输出字段和复现

运行 `python analyse_birds.py`，依赖Python、pandas、openpyxl（仅读原件）、matplotlib。脚本不联网、不写回input。CSV为UTF-8 BOM，可用Excel导入；输入完整原件和PDF随包提供。

| 输出 | 含义 |
| --- | --- |
| occurrences_reviewed.csv | 全620行、原字段、source_row原Excel行号、row_key、*_analysis去空白字段、event_match、status_numeric、detection_state、重复ID和鉴定待核标记；quantity_numeric只解析不当声学丰度 |
| changes.csv | 去空白的字段、原值、派生值和规则；其余原值未改 |
| event_taxon_detection_cells.csv | event_key＋method＋class_analysis＋scientificName_analysis唯一单元；source_rows可追全部原行；reported_positive/max_flag/min_flag为0/1核查；冲突时不自动选1 |
| repeated_event_taxon_cells.csv | 83个重复事件名称单元，原行都保留 |
| event_detection_inventory.csv | 65种源事件键并集，58已定义、3正常键缺定义、4标记键；positive_label_cells和zero_label_cells的单位为事件内原标签；缺源定义者无日期/努力推断 |
| method_detection_summary.csv | 三方法分列的描述汇总，不混合个体数/物种数 |
| event_effort_review.csv | 58个源事件及文字时长、起止间隔、日期冲突、空的有效努力和来源边界 |
| point_count_site_mapping.csv | 12个事件至六站、坡别和morning/afternoon的显式对应及PDF依据 |
| point_count_events.csv | 12次访问的记录时段及阳性原标签单元数 |
| reported_taxon_detection_summary.csv | 各方法、class和精确原名称的报告检出事件数，不算检出概率、占据率或丰富度 |
| unmatched_observations.csv / issues.csv | 缺事件行与逐项核查队列；**诊断去标记列不作为分析键 |
| point_count_reported_labels.png / .pdf | 访问级原名称报告检出图，非独立样本或已确认物种数 |
| validation.json / input_sha256.json / reproduction_check.json | 行数、源字节身份、算术对账和干净目录复跑结果 |

验收：620行保留、事件键唯一性、12访问/6站对应、全部有效源行至单元的行数对账、分方法620行对账及原件不变检查通过。独立干净目录复跑CSV/JSON一致，PNG完成视觉检查；PDF时间元数据不作逐字节比较。

## 报告证据对应与唯一下一步

Methods提纲可引用站点/访问映射、记录时段、声学处理定义和有效努力缺口；Results可引用分方法事件级报告检出表；Discussion可用重复记录、配置与实际时长差异、声学分类未核及地点冲突作为有证据的局限。正文由本人完成，以上不是替代本人论证的报告段落。

唯一下一步：清洗Bog/溪流事件与观察，分开pond-dipping和kick-sampling，保留NS/SS冲突和努力口径差异，产出不依赖未核努力的事件级类群记录表。当前声学缺原始录音/置信度和文件时长，先保留待核，继续可独立工作。
