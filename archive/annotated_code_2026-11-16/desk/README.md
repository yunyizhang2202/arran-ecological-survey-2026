# Arran 四组结果整合与第一轮桌面调查

完成日期：2026-11-15。调查数据仍为2026年9月；桌面数据下载和检索日期为2026-11-15。

## 这轮新增成果

1. 四组方法清单与报告证据索引已经整合。893条源观察全部对账：849条可归入现有方法／事件清单，另44条昆虫记录保留在事件关联待核行。893只是原表控制总数，不作为合并样本量或物种数。
2. 完成5 km范围内SSSI、SAC、SPA、NSA四类官方边界筛查，生成可加入QGIS的GeoPackage、GeoJSON、关系表和双面板地图。
3. 将历史区域记录、实际调查证据和恢复策略待回答的问题分开，给各章节标明目前可用的材料。
4. 找到蝙蝠名单中会影响保护价值判断的异常：16个阳性的事件×名称单元需要优先回查分布和原始声学证据。

## 保护地叠加结果

| 关系 | 北坡 | 南坡 |
| --- | ---: | ---: |
| 提议地块面积 | 约75.0 ha | 约69.7 ha |
| 与Arran Northern Mountains SSSI重叠 | 0 ha | 约63.9 ha，约91.8% |
| 到上述SSSI边界的最近距离 | 约212 m | 重叠 |
| North Arran National Scenic Area | 全部位于其中 | 全部位于其中 |
| 到Arran Moors SPA最近距离 | 约3.84 km | 约3.84 km |
| 5 km内SAC | 未找到 | 未找到 |

另有North Newton Shore SSSI和Laggan SSSI进入5 km筛查，均不与地块重叠。North Newton Shore是地质保护地，不能把它当成山坡物种丰富度证据。详细关系共12行，见designation_plot_relationships.csv。

面积与距离是在British National Grid（EPSG:27700）下，由课程KML和官方保护地数据计算。5 km是本轮桌面搜索范围，不是生态影响边界；区外联系仍可能重要。该结果也不自动决定哪一地块更适合恢复，需与实际生境、恢复目标和潜在收益／损失共同判断。

官方数据采用本轮可下载的完整全国文件；national_download_manifest.json记录URL、字节、SHA256和CRC。保护地属性中的UPDATED字段保留原来的日期；不把下载日说成边界修订日。SSSI、SPA、SAC三个文件原含15877、2477、2593个几何部分，NSA有40个区域；本地按保护地代码合并相应部分后分析。共筛出4个SSSI、1个SPA、1个NSA；没有SAC。

## 蝙蝠鉴定优先核查

| 源名称 | 阳性事件×名称单元 | 核查依据 |
| --- | ---: | --- |
| Barbastella barbastellus | 1 | JNCC分布说明排除Scotland |
| Myotis bechsteinii | 2 | JNCC的英国记录集中于英格兰南部和威尔士 |
| Eptesicus serotinus | 6 | BCT NBMP 2024报告（2025出版）说明不见于Scotland |
| Plecotus austriacus | 6 | BCT说明英国分布局限于英格兰南部 |
| Plectous austriacus（原拼写） | 1 | 作为疑似同类标签及拼写问题一并回查，未自动合并 |

具体事件键、原表行号、来源ID和后续动作见bat_geography_review.csv。这16个单元不是16只蝙蝠，也不是已判定错误的16条录音。它们是根据已知分布发现的高优先级异常；原表与上一轮全部数据保留，需找到WAV、识别置信度／模型输出并检查声谱，才能决定物种如何报告。未被本表点名的其他自动标签也不因此自动获得鉴定确认。

时间核查沿用本对话约定：接受合理秒级误差，以表格为准；明显异常继续查，不为小差异堆修正值。

## 四组结果如何使用

- Bracken：北／南15／14事件，原计数145／85，去蜱后40／20；分别在9月14／15日调查。描述现有调查差异，不把日期、天气和坡地混杂当作已控制的实验。
- 鸟类：定点12访问／6站，共120分钟记录时段；鸟声学与蝙蝠声学分列。事件内名称检出和数量含义不同，不能混合加总。鸟声学有40个观察键，但只有33个有源事件定义；列中明确区分键数和源事件数。
- 水生：南坡9 pond点的记录计数26；溪流一条阳性计数4和未命名零标记分别保存。两溪流键有一处NS／SS冲突，pond每点60／120动作口径待核。
- 相机：9个日期事件、19张表内引用照片；完整185张照片已取得，表内19张放大核过。声明6.5 camera-days不代替实际有效运行时间。
- 植被：本轮内层目录仍仅见veg data.url，外链目标未读，真正植物表、生境图和target notes待组员完成。

## 桌面资料能支持什么

source_registry.csv提供14项来源；regional_evidence_notes.csv明确区域范围和原事实日期。Arran Northern Mountains的citation列出高地生境、桦树林、植物、繁殖鸟类与水生无脊椎保护要素，但不能据此把每项都写成两个地块的实测要素。2011年的管理说明用于理解历史问题，不作为2026年生境状况结论。Arran Moors SPA表单的旧种群值没有当作本次数量。

第一轮桌面调查仍需继续补充官方林地／泥炭地生境清单、有空间和时间范围的历史物种记录，以及最新可用的现场／管理证据。生态上重要的区域记录与本次实测记录不直接合并。

report_evidence_index.csv按正式Brief映射摘要、引言、方法、三块结果、三部分讨论与GitHub；restoration_questions.csv是四类策略的证据问题清单，未预选方案。它们供规划和本人写作使用；本包不提供可直接提交的评估正文。

## 文件与复现

| 文件 | 作用 |
| --- | --- |
| results/cross_method_inventory.csv | 各方法／分层事件键、源事件定义、观察行、努力和结果；44未关联昆虫行单列 |
| results/designation_plot_relationships.csv | 两地块×6保护地关系，距离、重叠面积和来源 |
| results/Arran_Desk_Study_Layers.gpkg | QGIS图层：proposed_plots、protected_sites_5km、screening_5km；EPSG:27700 |
| results/protected_sites_5km.geojson / proposed_plots.geojson | 标准WGS84可编辑图层 |
| results/Arran_Protected_Area_Context.png / .pdf | 保护地关系地图，本轮已检查PNG及PDF渲染 |
| results/source_registry.csv | 外部来源、原日期和本轮访问日 |
| results/regional_evidence_notes.csv | 区域证据的范围、用途和界限 |
| results/report_evidence_index.csv | 各章节的证据与下一步 |
| results/restoration_questions.csv | 策略问题清单，待结合生境回答 |
| results/bat_geography_review.csv | 16个需优先核实的蝙蝠单元及原行追溯 |
| results/priority_actions.csv | 按影响解释程度排列的具体接续任务 |
| results/*validation.json / *sha256.json / reproduction_check.json | 对账、空间检查、输入身份和复跑证据 |

常规离线复跑：

```bash
/usr/bin/python3 build_designation_layers.py
python integrate_results.py
```

第一条需要GDAL Python的ogr/osr；本环境位于系统Python。第二条需要numpy、matplotlib；本环境使用主Python运行时。默认采用input/protected_selection.geojson冻结的6个完整保护地几何，重算所有面积、距离和图层；不会联网。input/survey保留四轮分析所需输入和验证JSON，源行与上一轮包相连。

完整全国筛查可重跑：先用download_national_inputs.py取得清单中的全国ZIP，再执行build_designation_layers.py --refresh-national。下载工具报告哈希是否与本轮相同；上游更新时先记录新版本并复核，不用新数据冒充本轮原样复现。全国400余MB解压数据不装进交付包。

本轮验收：四组893行与135个源事件行控制数对账；5 km类别结果、SSSI面积、NSA覆盖通过；独立干净目录复跑CSV／JSON／GeoJSON相同，GeoPackage按几何／属性验收，不按含写入时间的二进制文件字节验收。地图PDF已渲染检查。检查范围和具体文件见reproduction_check.json。

## 来源包与地图署名

- [昆虫](https://drive.google.com/file/d/1H1JsE2Ukz0G54WYAmE007okTpNxkhvwc/view)
- [鸟／蝙蝠](https://drive.google.com/file/d/1_r3A-cSAkAZERk4SUYwerwFPvBSBoS71/view)
- [Bog／溪流](https://drive.google.com/file/d/1c7v1bXdR3KpV1c6-9vuA7Of-3-sK2Sx9/view)
- [哺乳类](https://drive.google.com/file/d/1x2lUAmnR6UAOoVUEQFf5VXu8dqN4wTr6/view)
- [Arran项目页](https://app.notion.com/p/3f7eb78828a5817fb69ccc2c48f08ace)

NatureScot/SNH边界按Open Government Licence使用；SSSI元数据要求：Copyright Scottish Natural Heritage. Contains Ordnance Survey data © Crown copyright and database right (2023)。SPA元数据为© Scottish Natural Heritage, contains OS data © Crown copyright and database right (2022)。SAC见对应元数据和下载清单。NSA署名：© Scottish Government, contains Ordnance Survey data © Crown copyright and database right (2026)。课件海岸线沿用既有地图来源，只作背景，不用于保护地距离计算。

海岸线引用：GB National Outlines [SHAPE geospatial data], 1:250000, Ordnance Survey (GB), updated 8 June 2005, EDINA Digimap Ordnance Survey Service, https://digimap.edina.ac.uk, downloaded 14 October 2026。该概化海岸线只作背景；任何仓库公开前仍需按数据来源检查相应许可。

既有QGIS总图、原工作簿及原照片包未改；本包新增独立桌面图层。下一步优先回查声学鉴定，同时补官方生境／历史记录；植物资料到齐后接入实测生境图。
