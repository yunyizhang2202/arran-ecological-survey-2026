# Arran 数据与制图交接｜2026-11-26

本轮已按 **ARRAN-DISPATCH-FINAL-2026-11-26** 替代旧待办，接续已验收提交 `0d80ac77`。本文件更新的是坐标与NA解释接入；此前管理图、昆虫补齐及描述统计的成果继续沿用。文献与正文由另一个对话负责。

## 输入版本

- 六份完整XLSX仍是11月24日快照，原字节未改，来源/hash见 `metadata/sources.csv`。昆虫、鸟蝠使用11月26日实际读取的在线单元格值，分别对应列表修改时间11月25日15:23、20:04；不是新版完整XLSX下载。
- 接入总协调已完成的鸟蝠坐标包**第1版**，18处现行地址、65事件；八个原文件逐字节复制到 `mapping/management_and_coverage/source/bird_bat_coordinates_2026-11-26/`。包内四项源文件hash与本仓库一致，没有重新提交地址转换。
- 坐标来源为GeocachingToolbox可见结果链接参数，转换日11月26日、WGS84。三词地址三米网格不等于现场GPS精度；`coordinateUncertaintyInMeters`保持空值。
- 实际读取11月24日原件 `birds_bats.xlsx` README B31，确认NA通用含义为录音失败或未产生WAV文件、该时段无数据。来源行、原文及特例规则见 `metadata/bird_bat_NA_evidence_2026-11-26.json`。
- 植物仍仅用确认最终南坡和原始北坡；bog九水生点、两溪流点、七Phase 1点分开。影像、外边界、七暂定内部单元和56条管理重点沿用既有验收，没有新增影像搜索或Buffer试验。

## 完成与主要结果

1. **65事件全部精确连接18位置。** 12次鸟定点访问对应6站；53个鸟/蝠声学处理事件对应12个地址位置，不当成53台设备、独立动物或53设备夜。事件与位置分别保留为可编辑图层/CSV；地图按源声明的坡地分面，重复事件不重复画成独立站点。
2. **保留两处源地址更正及边界外位置。** 事件表63/65行使用 `requiring.speared.cyber`（55.697135,-5.273464）；旧 `requiring.spread.cyber` 的中国坐标仅在审计文件中保留。3个地址位于声明地块外，涉及13个事件：penny.prone.topics 7.73m、gosh.sweetly.toads 5.13m、sharpened.shapes.ruling 23.66m。地图加星号，原位保留，未吸附边界。
3. **NA有明确分类，不再把其余三场记成原因未知。** `SS-BBS-AUBI-E139-2`、`SS-BBS-AUBI-M159-1`、`SS-BBS-AUBI-A159-1`依README记为录音数据不可用；`SS-BBS-AUBI-E159-2`、`SS-BBS-AUBI-M169-1`仍保留此前明确的录入遗漏历史。五场均保持原NA，不补0、不计成功录音未检出。
4. **仅针对既有三条问题记录核查。** 两场漏录没有可对应的原始输出；孤立蝙蝠行360 `SS-BBS-AUBA-E139-1`、Nyctalus leisleri、状态1仍无事件定义。保留这条观察，不猜测事件、位置或努力。选定仓库及交接包没有可核实际运行秒数的录音/部署日志；名义录音窗口不转成有效努力。
5. **更新两张鸟蝠地图、九方法地图集、方法/缺口表、五页描述证据和23项图表目录。** 接续原QGIS工程，17布局和7暂定生境几何保留。Buffer图2仅归档备用，不进入当前报告图表目录。没有重跑未变的全套分析或增加模型。
6. **昆虫原缺录仍已解决。** 77定义事件均有观察行，南坡W1–W10有19行、数量24，W6明确absent/0。Bracken145/85、去蜱40/20、蛾灯104/23不变；这不是整坡优劣或物种丰富度比较。本轮未再次向组员追补。

## 成果路径

- 可编辑工程：`mapping/phase1_working/Arran_Phase1_Working.qgz`；继续保持整个mapping目录结构。
- 鸟定点地图：`mapping/management_and_coverage/exports/Survey_Locations_bird_point_count.pdf`。
- 鸟蝠声学地图：`mapping/management_and_coverage/exports/Survey_Locations_acoustic.pdf`。
- 九方法地图集：`mapping/management_and_coverage/exports/Arran_Survey_Locations.pdf`（9页）；方法与监测缺口：`Arran_Survey_Methods_and_Gaps.pdf`（2页）。
- 原南北生境图：`mapping/phase1_working/exports/North_Phase1_Habitat_Map.pdf`、`South_Phase1_Habitat_Map.pdf`。暂定状态不变；未判定地面保留。
- 原管理/访问图：`mapping/management_and_coverage/exports/Arran_Management_and_Access.pdf`（2页）。
- 描述证据：`results/report_evidence/Arran_Descriptive_Evidence_2026-11-26.pdf`（5页）；图表目录：`figure_inventory_2026-11-26.csv`（23项）。
- 派生坐标/NA/三条问题记录：`results/bird_bat_integration/`；可编辑图层和完整调查位置表：`mapping/management_and_coverage/data/`、`tables/`。

## 验收与同步

`results/verification/dispatch_final_integration_2026-11-26.json`记录定向验收通过：65连接、18唯一地址、3边界外/13事件、NA三加二、孤立记录不分配、来源路径及两处地址更正保留。53份未变核心结果和源文件与父提交逐字节相同；原生境及植物GPKG全部逻辑表值不变。工程复制到新目录后图层均有效、17布局完整；两张更新地图、方法表和描述证据页已实际渲染检查。

开工时已有两处未提交GPKG先逐文件保存原字节；管理库原有65条来源路径及两处地址更正已保留进新版本，其他179条调查要素不变。生境库及植物库只有SQLite缓存/头部层面的字节变动、逻辑行未改；它们不被恢复覆盖，也不混入本轮提交。

远端更新仍限于 `codex/arran-data-maps-20261125` 与既有Draft PR #1，不合并main。本轮最终提交号和同一执行包的新版本在Notion本轮回执及包内 `PACKAGE_MANIFEST.json`记录；代码验收、远端同步与执行包保存分别确认。

## 真正未解决的外部缺口及影响

- **两场既有录入遗漏：** 若总协调后续取得Zoe回复或对应原输出，可补这两场；目前不能作为未检出，也不能宣称鸟结果完整。
- **孤立蝙蝠记录的事件归属：** 需要原记录键或部署证据；目前仅可保留总体观察，不能进入地点/努力分析。
- **实际有效录音努力：** 只有未来取得原始WAV或有效运行日志才能核验；这不是新增追问任务，也不阻塞本轮。现不计算每小时检出率、密度或occupancy。

八个昆虫位置、Camera3和植物原有缺坐标继续留在内部缺口表；不因一般方法已解释而猜填。无需用户再次传达已答的NA通用含义、录音窗口、阈值、0/1规则、地址转换或昆虫林地问题。
