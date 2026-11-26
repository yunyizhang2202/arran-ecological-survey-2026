# Arran 数据与制图交接｜2026-11-26

## 晚间：候选图与数字来源准备（不写正文）

接续9c1c1078／执行包第2版，按最新派单只制作两组核心候选图（两地生境证据、管理／通行）和一张可选Bracken描述图。实际宽170毫米，南北图框同为1:20000；提供3页实际尺寸预览、候选采用／附录分工表及20条数字—统计单位—分母—源路径／版本索引。预览和中文采用说明在 `mapping/report_candidates/`，不是正式正文或最终图号。

初始Times New Roman被环境替代，现已取得并核原版字体内部名称；新候选PDF实际嵌入TimesNewRomanPSMT／TimesNewRomanPS-BoldMT。原始字体文件不进仓库／交付包；原17布局历史样式及源图文字不作全面重排。新候选只修影响阅读的问题：少量源坡地筛选避免跨面板重复，统一比例尺，轻化并统一为已有2026-09-11背景以消除旧裁切留白，详细点号保留附录。

规范QGIS工程字节未改、仍17布局；派生候选工程 `mapping/report_candidates/Arran_Report_Candidates.qgz` 保留原17并新增2候选（19），源几何及生物结果不变。范围、字体／PDF嵌入、路径搬移、数字来源控制和不变性验收见 `mapping/report_candidates/readiness_checks.json`。这轮没有重跑未受影响分析、补0、挪点、提升七暂定单元置信度、决定最终恢复策略或写正文。Buffer图2继续归档。

图件和数字已可供另一端的简短提纲对应证据；最终是否展开与如何推荐由总协调和用户审阅主线。外部问题仍按原三条鸟蝠目标／未知努力的适用范围集中跟进，本轮不新增催问。远端同步、同一执行包版本及实际交付范围以本轮Notion回执和包manifest分别记录。

## 下午续单：植物现场覆盖／通行证据已接入

本节为维护键ARRAN-DISPATCH-FINAL-2026-11-26的**下午新增实际交付**；下方早轮结果和原始输入身份保留。从2544c0cc接续，保留开工时两处未提交GPKG原字节副本，未覆盖并发数据工作。

- **新输入：**总协调植物/Zoe包第1版中的九张原始PNG/JPG逐字节保留；另已从学校原目录成功下载一页Method map.pdf原件。原件带/GEO控制点和显式绘图路径，不再只用截图。来源清单、原始hash和派生对应见 `mapping/vegetation_field_evidence/source_manifest.json`。PDF列11月26日11:47、九图13:08；打印日期不作影像拍摄日期。
- **可追溯配准：**采用PDF内四个地理角点，在原Web Mercator拟合后转BNG；最大控制点拟合残差0.489源Mercator米。此数值仅验配准，不代表GPS或现场草图精度。现场误差未知留空。提取5段T1–T3示意线、6个溪流绘图片段、A1/A2两入口、1个可见不可达草图区，共14要素；示意线段不当独立样本，未估条带宽、河宽、面积或覆盖率。
- **点号实际核对：**51个嵌入编号图标对应50个现有南坡位置；图标中心与原坐标差0.16–2.82m。气泡尖端不是这些编号图标的坐标锚点，不能按尖端挪原点。逐个读图标号码并对照原featurePoint/事件/源行，保留两项号码冲突：PDF图像17的蓝19在S02位置（原表18）；图像46蓝2与47蓝1重叠于S39（原表1）。没有按颜色定生境、按最近点赋其他组生境或把重叠图当新调查。七张局部图只作同一组点的重叠视图核查。
- **地图更新：**原 `Survey locations / vegetation` 和 `Management / South` 两布局分别加入现场分工/可达性及入口/溪流背景；两图都保留原图插图和来源。A1/A2与官方core paths分层，不代表通行权或游客强度。正式KML、7暂定生境几何和全部17布局名称保留；其余地图、65鸟蝠事件/18位置及描述统计不回退。图2继续只归档，不新增正文图堆。
- **鸟蝠仅同步一次新证据：**本端读取总协调26日16:15直接在线核查回执，516/517仍NA，360仍Nyctalus leisleri/状态1且Sampling Events内查无完整ID。追加到三条目标记录表和独立metadata，不冒称本端重下载或全表diff。两鸟原结果仍未补，蝙蝠仍不强配事件/地址；protocol中的SA1故障不套给SA2，未知努力不补。
- **成果入口：**`mapping/management_and_coverage/exports/Survey_Locations_vegetation.pdf`、`South_Management_and_Access.pdf`及原9页/2页合订图集已更新；方法表和23项图表目录同步。可编辑工程仍为 `mapping/phase1_working/Arran_Phase1_Working.qgz`；新增可编辑库为 `mapping/vegetation_field_evidence/data/vegetation_field_evidence.gpkg`，含来源、配准、分类、精度和解释字段。
- **验收范围：**只核新来源、GeoPDF配准/点号、正式KML/七几何保留、新图层及图片相对路径、搬移工程和受影响PDF。原始工作簿、核心结果及鸟蝠连接文件按2544c0cc核不变，不重跑全套分析。验收详见 `results/verification/vegetation_afternoon_checks_2026-11-26.json`。代码/图件验收、远端提交和同一执行包新版本分别以实际回执和包manifest为准；仍沿用原分支和草稿PR，不合并main。

本轮没有必须再询问用户的制图资料。入口/溪流/不可达区精度限制已在图中表达，点号小冲突只作源资料核查记录，不妨碍现有图交付。重要外部缺口仍是原两场漏录与孤立蝙蝠归属；实际有效录音努力继续作为比较限制，由总协调集中跟进，不重复催问。鹿相关文献和行动表属于另一端，本端未新增鹿密度或样地现状结论。

## 早轮交付与来源记录（2544c0cc基线）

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
