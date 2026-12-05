# L29交付与D29接入说明

版本：L29-METHODS-RESULTS-DRAFT-2026-12-05-1（英文v0.1）。实际写作日期：2026-12-05，Europe/London。沿用29日派单编号，不把文件日期伪装成29日已经完成。

## 已交内容

连续英文Methods／Results共3001词：Methods 1507、Results 1494；按空白分词，排除各级标题、卷首工作说明和参考文献。四个方法子节、五个结果子节，共40段，对应原S02–S10。不是工作页、提纲或待填模板。AI辅助工作稿，待作者审阅，未提交。

- methods_results_2026-12-05_EN.md：英文主稿，末附这两章实际引用的15项完整书目。26209 UTF-8 bytes；SHA256 fd2fc89b0f0f51bec34ee427faee6fd4ddc1ba9d515f93667dda40243376194e。
- methods_results_source_crosswalk_2026-12-05.csv：40段来源附表，含段首、原路径/URL、源行或selector、既有事实/引用键和适用边界；短码不进入正文。
- methods_results_references_2026-12-05.bib：从既有50项BibTeX逐条抽出实际15项，未重造条目；5540 UTF-8 bytes；SHA256 750ec9248bb5cff382290dbf9053a16385877590fc2673a5d60c6324d789318d。
- 本文件：中文接入/核对记录。正文、附件放在既有成果页，不另开当前页。

Notion附件接口不接受.bib扩展名；实际引用库以methods_results_references_2026-12-05.bib.txt上传，内容仍是原BibTeX字节（5540 bytes，以上SHA256不变）。D29接入时去掉末尾.txt即可，无需重新生成书目。

## 输入与版本

冻结数值基线为main c4f712b5e3de6baaff560a1e8031ab67d61e4ca2。本轮实查HEAD仍为此版；读取66事实CSV、README/results/current/README及phase1工作README、图表清单/图注、现有生境与水生汇总/动物登记和声学method/cell表。方法沿24Nov v4和已验L28C九节页。引用沿27日登记的实际已读范围，并与既有BibTeX作者、年份、题名核对；本轮未重查学校、重读50篇或新增来源。R17/R43未用于正文。

植物数值证据沿协调28Nov20:42八表显示值核同记录；不宣称5日取得新版XLSX。鸟蝠缺项采用主派单ARRAN-SOURCE-GAPS-2026-12-05协调源核查，不冒称本端直接复查源表。当前源行与旧冻结源行分开：两鸟519/520（旧516/517）；孤立蝙蝠363（旧360）。

## 唯一声学替换范围（非等待项）

| 材料实际到达 | 受影响正文/附表 | 仍不能自动获得 |
| --- | --- | --- |
| SS-BBS-AUBI-E159-2、SS-BBS-AUBI-M169-1的可追溯结果 | Results“Birds and automatic acoustic records”第3、4段（R5.3/R5.4）及对应crosswalk；数字改变时定向更新T1注 | 不能先假设检出、零或各自故障原因；不改人工鸟与其他类群 |
| SS-BBS-AUBA-E139-1真实事件定义/键及位置日期 | R5.5和对应crosswalk；Methods缺项解释如需同步 | 不能凭SS前缀归South；孤立的一条N.leisleri不等于全库该物种均孤立 |
| 可核WAV/设备日志、部分失败及真实起止 | M4.2/M4.4、R5.3–R5.5、T1努力注及crosswalk | 仅有物种补录不产生有效小时或公平坡地比较；非随机/短季节限制仍在 |
| 重要或异常自动检出有原声段核验 | 对应R5事实措辞，后续Discussion由协调决定影响 | 当前文本中的P.pipistrellus/P.auritus仍是自动标签，不当已确认当地物种 |

两鸟表述为“结果缺失，逐条具体原因未确认”，三场其他NA按既有说明为录音失败/无WAV；共五场未知，不称仅缺两场/其余30场成功。不填0、不补值、不按名义时窗换算小时率。既有27有taxon鸟事件与195阳性组合、21蝙蝠定义事件及110已连接/1孤立阳性组合保留在正文。人工、自动、偶见、照片分开。

## L29本端内容核对（不代签D29）

| 检查 | 实际结果 |
| --- | --- |
| 范围 | 连续两章，40段/九子节；未写Intro/Discussion/摘要、全文中译或新建议 |
| 数值与分母 | 本端对照66项索引/工作页，关键植物、蕨地含/去蜱、灯夜非蛾标签、水生嵌套子样、相机日期/照片、鸟访问/自动cell及NA口径一致；未新算生态统计 |
| 空间 | F1七暂定单元无最终面积；F2点非措施面；Camera1界外、Camera2误差未知、Camera3未定位；观察站非鸟位置 |
| 物种 | Rhododendron不升级R.ponticum；照片为源标签非原图复鉴；金雕两来源不当两只；石䳭人工North一次；自动蝠名不升级确认 |
| 引用 | 15实际引用与既有BibTeX键对应；R17/R43不使用，既有全文/章节阅读范围未升级 |
| 图表结构 | 正文正常引Figure1/Figure2/Table1；Table2留Discussion；不加C3或buffer图，不重画 |
| 文件检查 | UTF-8 MD/CSV/BIB，40条段落键唯一、来源入口非空；正文无内部R/F/A27/TN定位短码；真正Word/PDF由D29单独发布，尚未签收 |

## D29直接接入

唯一仓库写入/格式发布者仍为D29。本端不并发提交，也未替换27日快照或文献/执行大包。建议将以上四文件原字节接入report/draft/，工作页L28C原45549-byte附件另入report/writing_support/，不要把本稿覆盖旧工作页。

D29只核本稿实际出现的数值/分母/引用、物种与地点日期和F1/F2/T1，一次列出实质问题即可；有唯一来源的笔误可修，改变解释请明确回到L29。按本稿生成TNR可编辑DOCX/PDF；正文与附表分开，引用清单附后，保留原图表编号/合格字号。旧T1如仍把两场统一写成待录入，按5日口径改为“results missing; individual causes unconfirmed”，不改历史源表。这里只交英文文字与内容核对，不代签D29独立QA、接入或排版完成。

## 作者需作的具体取舍（均不阻塞交稿）

1. 目前两章用3001词，低于3350预算；后续可结合Introduction/Discussion决定是否保留全部名义录音参数和源记录数量，不为填满字数加句。
2. 现主稿聚焦草鹨、石䳭、金雕、杓鹬及鹿/松鼠的可靠来源事实；其管理意义留Discussion，之后由作者决定分量，不预先确立整坡胜者。
3. 若作者已掌握现场软件版本或原图/原声核验，可提供确切记录定向替换；当前未记录的参数不追填，不作为新等待或继续催组员的要求。

## 本稿实际引用与原阅读范围

下列键仅供核对，完整书目已在英文主稿末；沿既有登记阅读，不声称本轮重新全文核验。

| 既有BibTeX键 | 已读范围 |
| --- | --- |
| ArranR02 | Notified natural features；Description；Notification history。 |
| ArranR03 | Part 1 §§1.2–1.4、2.2、3.9–3.11、6；Part 2 A–E。 |
| ArranR16 | §2.4 Evaluation；§3 Results；§4 Discussion；Figures 3–4。 |
| ArranR18 | Run on folder；Warning；Reference；访问2026-11-25。 |
| ArranR19 | Survey effort；Survey timings；Planning survey dates；Recording conditions。 |
| ArranR20 | Materials and Methods；Results；Discussion。DOI已以PDF首页与Crossref双核。 |
| ArranR21 | Materials and methods；Table 1；Results；Discussion。 |
| ArranR22 | Methods；Results；Discussion；Table 3。 |
| ArranR23 | Study area；Paired design；Results；Discussion。 |
| ArranR24 | Sampling requirements；Model assumptions；Simulation；Discussion。 |
| ArranR25 | Survey region/period；Selecting mesohabitats；Sampling procedure。 |
| ArranR26 | Introduction；When/where to sample；3-minute pond-net；Manual search；Sampling sheet。 |
| ArranR35 | 3页PDF文字；物理页2路线表图像视读；FeatureServer图层名称/字段及总协调source.json和relationship.csv。 |
| ArranR38 | Home全部相关段落；尤其Lochranza resident population一句。 |
| ArranR50 | 原文Site description、Qualifying interest、日期；全部短文文字已读。 |

停止点：L29连续英文稿与来源/实际引用已交；接下来仅响应D29对同一稿件的一次实质问题清单或作者实际修改，不扩研究准备。不等缺项，不自动写后续章节。
