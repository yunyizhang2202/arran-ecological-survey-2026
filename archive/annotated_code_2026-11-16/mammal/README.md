# Arran 哺乳类相机记录与照片核验

分析完成于2026-11-15；调查记录为2026-09-13至16。

## 已完成的结果

9个相机日期事件、19条图像记录全部保留。完整照片ZIP已取得并通过CRC检查，含185张JPEG：Camera1北坡70张、Camera2北坡93张、Camera3南坡22张。185张均经过缩略图初筛；表内19张按相机编号和ImageID全部唯一匹配，并放大核对主体。表内物种鉴定沿用小组记录，照片支持鹿、松鼠和猫的相应主体；本轮未做专家级重新鉴定。

| 表内记录 | Camera1北坡 | Camera2北坡 | Camera3南坡 | 合计 |
| --- | ---: | ---: | ---: | ---: |
| Red deer / Cervus elaphus | 10 | 4 | 1 | 15 |
| Red squirrel / Sciurus vulgaris | 3 | 0 | 0 | 3 |
| Domestic cat / Felis catus | 0 | 0 | 1 | 1 |
| 照片记录合计 | 13 | 4 | 2 | 19 |

表中0是已提交表里没有该类记录，不是证明当地没有动物。19张照片不等于19次独立遭遇，更不等于19只动物。照片中最大同框数量为2只鹿；不将跨照片数量相加当作独立个体。现阶段这组结果支持出现证据，不能据南北照片数量判断哪坡动物更多。

## 清洗与关键核查

- **重复ID：** 3组occurrenceID重复，但对应不同照片，全部保留；唯一照片键使用CameraID + ImageID。不同相机也会重用同一文件名，不能仅用IMAG编号跨相机关联。
- **坐标：** Sampling Events的经纬度表头倒置已在附加列交换，关联观察表提供佐证。Camera3交换后仍是正经度，原值保留，未猜负号。南坡照片视角多次改变、地点说明也改变，故Camera3不能直接等同于一个固定站点；需布设／调整日志确认是否搬迁或转向。
- **努力：** 原表声明Camera1为17/6天、Camera2为4/3天、Camera3为7/3天，共6.5 camera-days。这里只汇总原表声明，没有准确开关机／故障／搬迁时间，不用它计算捕获率。照片最早／最晚时间也没有被当成有效布设时间。
- **时间：** 按用户澄清，保留核对，接受合理的几秒误差，结果统一采用表格时间。仅一条约两分钟的疑似抄录差异作为低优先级备注，因不改变日期、事件或本轮检出汇总，保留表值；没有建立时间修正列。无需为了本轮描述性分析逐秒追查。
- **表内覆盖：** 7个日期事件有表内记录；Camera1的9月14日和Camera3的9月16日没有表内记录，汇总保留“无表内条目”，未填成确认未检出。
- **照片初筛：** 166张未直接引用于表格，其中包括同一动物的连拍、画面不清／未见明确主体的图，以及一条值得补核的鸟类画面（Camera1/IMAG0166）。初筛标签只作回查线索，不直接新增独立哺乳类事件或物种。

## 分析包内容

原工作簿字节不变。input/images包含表内19张原始照片，按CameraID添加文件名前缀，字节与源ZIP哈希一致；未包含全部309MB原ZIP或其余166张图片。源ZIP仍在原Drive位置，完整文件与每张照片的SHA256保留于输入清单。内部拼图、亮度预览和裁剪仅用于检查，未作为原照片保存或对外发布。

| 文件 | 用途 |
| --- | --- |
| analyse_mammals.py | 重建全部CSV／JSON和结果图，保留源表值 |
| input/mammal.xlsx | 重新下载的原表，与11月14日副本哈希相同 |
| input/images/ | 表内19张原始JPEG，按相机+文件名关联 |
| input/archive_image_inventory.csv | 全185张原照片的相机、源成员路径、尺寸、EXIF日期和哈希；EXIF不自动覆盖表内时间 |
| input/listed_photo_visual_review.csv | 19张大图人工核查记录；图像主体、同框数量和时间检查结论 |
| input/thumbnail_screening_decisions.json | 185张缩略图的保守初筛标签；其余维持未决，不写成没有动物 |
| input/source_manifest.json | 原ZIP来源、大小、哈希、CRC及实际核查范围 |
| input/methods_summary_v2.txt | 已读方法总结v2的提取正文，供查布设与连拍设置 |
| results/events_reviewed.csv | 9个事件、声明努力、观察覆盖和候选坐标；有效努力为空 |
| results/occurrences_reviewed.csv | 原19条记录及稳定行键、照片关联、去空白名称、原表时间 |
| results/referenced_photo_matches.csv | 19个照片键、原ZIP成员、照片哈希和核查结论 |
| results/event_taxon_detections.csv | 9个事件×名称阳性单元，保留源行和照片数 |
| results/camera_summary.csv | 分相机的原表覆盖、185张照片分配及声明努力 |
| results/archive_screening_inventory.csv | 185张照片初筛、是否直接入表和源行关系 |
| results/additional_image_review_queue.csv | 166张未直接入表照片回查清单；不全是漏记动物 |
| results/image_names_reused_across_cameras.csv | 跨相机重用文件名清单 |
| results/changes.csv / issues.csv | 仅明确列交换／名称空白处理与会影响解释的待核问题 |
| results/camera_table_records.png / .pdf | 表内19张照片逐相机日期汇总图 |
| results/validation.json / input_sha256.json | 行数、照片匹配、计数与输入完整性对账 |
| results/reproduction_check.json | 独立干净目录复跑结果和图像检查记录 |

source_row始终为Excel原行号。declared_camera_days为原表分数的数值表达，effective_camera_days空值表示未核有效努力。表内ScientificName只在附加列去尾空格，不重写原件。地理字段按原地点报告；QGIS没有随本轮更新。

## 复现

依赖Python 3、openpyxl（只读xlsx）、numpy和matplotlib。

```bash
python analyse_mammals.py
```

默认读input，写results；可用--input-dir和--output-dir指定目录。脚本核对9事件、19原行、19照片唯一键与每张JPEG哈希、日期和坐标关联、3组重复观察ID、15/3/1名称计数和9个检出单元。物种视觉判读输入是本轮核查记录，复跑计算不等于再次独立鉴定。

## 来源

- [原工作簿](https://drive.google.com/file/d/1jtUfJoz1eLETpx2VicNesCMit20Q65gR/view)，SHA256：7184a4d5044e8e8ef8c39d6cae498a3324d539705b2f3a363b06acd450adb3d4。
- [原始照片ZIP](https://drive.google.com/file/d/1m_ClM9QSchFkWZGbE6HFfqvG3VshR5Y1/view)，309050028字节；已完整取得。
- [方法总结v2](https://drive.google.com/file/d/1vZsQsc933PdCFJmK20xbjBIoQTzHO0se/view)，第4节：一台相机一开始即故障，3台有效设备；每次触发3张、触发间隔15秒。这些设置不自动构成已验证的独立遭遇规则。
- [Arran项目进度](https://app.notion.com/p/3f7eb78828a5817fb69ccc2c48f08ace)。

本轮重新查看Mammal Group、Vegetation Group及相关项目页；植物目录仍只见veg data.url，外链目标未读。没有完成桌面调查、更新生境图或生成提交正文。

## 接下来

四个非植物组均已有首轮表图。下一步整合各方法的采样覆盖与结果清单，制作跨组证据表，并开展与正式地块相关的桌面调查。相机待补的是准确位置／调整日志和有效运行时间；少量低优先级时间备注不阻塞整合。植被、生境和target notes到齐后补图。
