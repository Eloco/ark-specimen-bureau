# 方舟标本局 · ARK SPECIMEN BUREAU

**语言 / Languages:** [中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Русский](README.ru.md)

用真实生物多样性数据做的**按国家抽卡**网页游戏。单文件 HTML，无后端、无账号，进度存在浏览器 localStorage。

**在线玩：** https://eloco.github.io/ark-specimen-bureau/

> 卡池不是编的：每个国家的池子是该国**原生物种**（iNaturalist 地点名录的 `native` 标记，底层为各地 checklist 的 establishment_means），照片是真实观察者拍的，稀有度是**真的 IUCN 红色名录等级**。

![采集页](docs/screenshot-collect.png)
![图鉴](docs/screenshot-codex.png)

## 从数据到卡池的事实链

| 环节 | 动作 | 可核对的落点 |
|---|---|---|
| 取数 | 33 个国家各查 iNaturalist `species_counts?native=true`（place_id 见 `tools/fetch_species.py` 的 `PLACES`） | `cache/` 下的原始响应 |
| 核名 | 每个学名送 GBIF `species/match`，判定接受名／异名 | `data/gbif-report.json` |
| 分级 | IUCN 等级取自 iNat 转录字段；未评估记 NE | `data/species.json` 第 6 列 |
| 成表 | 一行一物种，末列写原生国家码 | `data/species.json` 的 `rows` |
| 进池 | 前端内联 `DB_RAW`，按国家码把卡放进对应池 | `index.html` 里搜 `DB_RAW` |

链是单向的：某国池子里出现某卡，只因为它在该国原生，与观察热度、图片质量无关。

## 玩法

| 操作 | 对应的现实 | 规则 |
| --- | --- | --- |
| 按国家抽卡 | 各国原生物种 | 卡池 = 该国原生物种；抽卡在池内随机，若该国有已评估物种，30% 概率优先落在其中 |
| 图鉴浏览 | 名录 / 收藏 | 「我的收藏」看已采到的卡；「全部名录」可直接翻全部 3847 张（未采集变暗并标「未采集」），类群筛选可选 **动物 / 植物 / 真菌 / 化石**，分页每次 60 张、按「再加载 120 张」往下翻 |
| 稀有度 | IUCN 红色名录 | EX 6★ / CR 5★ / EN 4★ / VU 3★ / NT·DD 2★ / LC 1★ / 未评估 NE 1★ / 驯化 2★ |
| 插入新卡 | 新种发表 | 手填学名，实时调 GBIF 校验，给出「接受名 / 异名 / 疑似新种」判定 |
| 丢弃卡堆 | 灭绝（EX） | 移到墓园，退出抽卡池，退还 8 基因点 |
| 重新找回 | 拉撒路物种 | 6 基因点、45% 成功；回来后稀有度升一级 |
| 变异卡 | 品种 / 亚种 / 杂交 / 黑化 / 白化 / 岛屿化 | 3 基因点、65% 成功，独立计数；命中案例库的物种直接变成真实个体并换图 |
| 化石挖掘 | 古生物发掘 | 4 基因点从 PBDB 化石库抽一张（恐龙等 27 种），进墓园归档 |
| 探索地图 | 地理分布 | 等距圆柱投影世界图：圈大小＝该国卡池物种数，外环＝已归档比例，金点＝ PBDB 化石产出点；支持滚轮缩放与拖动 |

资源：**考察点**（上限 8，20 分钟回 1 点）、**基因点**（重复卡 +2、宣告灭绝 +8、分解重复卡 +2）。

## 数据现状（2026-12-18 实测）

- **3847 张卡**：3820 个现生／已灭绝物种（动物 2787 / 植物 857 / 真菌 176）＋ 27 张化石卡（霸王龙、三角龙、剑龙、始祖鸟……年代与出土地取自 PBDB）＋ 其中 48 张标记 IUCN `EX`。
- **33 个国家**，池子大小＝该国原生物种数：美国 919、中国 775、印度 660、日本 644、澳大利亚 606、印度尼西亚 547、越南 530、南非 460、巴西 388、泰国 386、马来西亚 377、俄罗斯 368、土耳其 354、西班牙 341、菲律宾 339、肯尼亚 333、加拿大 329、韩国 328、法国 327、德国 317、墨西哥 316、新西兰 300、英国 298、厄瓜多尔 296、哥斯达黎加 262、马达加斯加 249、埃及 248、秘鲁 245、哥伦比亚 243、坦桑尼亚 230、阿根廷 189、冰岛 176、智利 159。同一张卡可进多国池子，**2135 张卡的原产地跨多国**。
- **全部 3847 个学名逐条送两套独立名录核验**（2026-12-18 重跑，覆盖全部现有学名，不再沿用旧子集）：
  - GBIF Backbone：精确匹配 3768 / 仅词尾性别差异 22 / 落到属级（HIGHERRANK）42 / match 端点无结果 15。这 15 条里有 3 条（*Alionoctula abramus*、*Cephalophorus harveyi*、*Neocotylidia diaphana*）在 GBIF Backbone 里还没收录——它们是近十几年才从旧属拆出来的独立属，iNaturalist 有独立条目和上千条研究级观测；其余 12 条 `match` 端点不收、`species/search` 检索得到（如 *Chloris chloris*、*Coronella austriaca*）。
  - Catalogue of Life backbone（`datasetKey=7ddf754f-…`）独立再跑一遍，结论同量级（3768 / 22 / 42 / 15）。两库都不认的才允许在插卡时盖「疑似新种」章。
  - **84 条学名在 GBIF 里属异名**（如 `Bos bison` → `Bison bison`），按 iNaturalist 现行条目名展示，属正常分类学修订。
- IUCN 等级分布：NE 3246 / VU 202 / NT 151 / EN 132 / CR 55 / EX 48 / LC 10 / EW 1 / DD 1 / 驯化 1。**未评估占 84%**，这是 IUCN 的真实覆盖比例（全球已评估约 16.9 万种，其余几百万种都没评），不是本站缺数据。

### 图片本地化

- `img/` 下 2767 个物种各一份 AVIF(600px, q58) + JPEG(q82)，共 5534 个文件、157 MB；`index.html` 体积也因此维持在 1.1 MB 量级，**图片不在 HTML 里**。
- `species.json` 第 8 列是署名，第 14 列是 iNat 原始图 URL；页面上 `<picture>` 先试本地 AVIF／JPEG，`onerror` 再回退到原始 URL，再失败就隐藏图位（`.noimg`）。所以没有 `img/` 目录的镜像也能显示（本地图失败 → 回退远程），GitHub Pages 那份则直接命中本地图。
- 只对可再分发授权（CC0 / CC BY / CC BY-NC / BY-SA 等）转码自托管；`all rights reserved` 与 ND 授权的 1100 张保持原站热链，未复制。

## 灭绝卡与化石层

### 灭绝卡（48 张，只在化石挖掘或墓园里出现）

8 张最早的人工精选（其余灭绝卡年代与最后确认记录写在第 12 列）：白鲟（2022 宣布）、日本狼、袋狼、恐鸟、大海雀、象鸟、旅鸽、平塔岛象龟。
13 张本轮新增（年代 + 最后确认记录双写，图来自 Wikimedia Commons）：

| 物种 | 学名 | 地区 | 年代 |
| --- | --- | --- | --- |
| 渡渡鸟 | *Raphus cucullatus* | 毛里求斯 | 1681 年前后 |
| 斑驴 | *Equus quagga quagga* | 南非 | 1883 |
| 蓝马羚 | *Hippotragus leucophaeus* | 南非 | 1800 前后 |
| 斯特拉海牛 | *Hydrodamalis gigas* | 白令海 | 1768 |
| 巴厘虎 | *Panthera tigris balica* | 印尼 | 1937 |
| 爪哇虎 | *Panthera tigris sondaica* | 印尼 | 1976 最后确认 / 2008 宣布 |
| 里海虎 | *Panthera tigris virgata* | 中亚 | 1970 年代 |
| 日本海狮 | *Zalophus japonicus* | 日本 | 1951 最后确认 / 1970 年代宣布 |
| 镰嘴垂耳鸦 | *Heteralocha acutirostris* | 新西兰 | 1907 |
| 笑鸮 | *Sceloglaux albifacies* | 新西兰 | 1914 后 |
| 金蟾蜍 | *Incilius periglenes* | 哥斯达黎加 | 1989 后 |
| 加勒比僧海豹 | *Neomonachus tropicalis* | 加勒比 | 1952 最后目击 / 2008 宣布 |
| 台湾云豹 | *Neofelis nebulosa brachyura* | 中国台湾 | 1983 最后确认 / 2013 宣布 |

### 失踪与重现档案（9 个 LOST & FOUND）

游戏里「重新找回」不是虚构，墓园页列出 9 个被判灭绝后又被找到的真实案例（参照 [Re:wild](https://www.rewild.org/) 的 Search for Lost Species 与原始报道整理）：

百慕大海燕 1951 · 南秧鸡 1948 · 北象海豹 1892 · 老挝岩鼠 2005 · 瓦氏巨蜂 1981/2019 · 银背鼷鹿 2019 · 索马里象鼩 2020 · 阿滕伯勒长吻针鼹 2023 · 豪勋爵岛竹节虫 2001。

### 变异案例库（67 个真实个体）

变异不是滤镜换色。每个方向都能对上一条可查证的生物学事实，命中案例库时卡片会直接换成真实个体（图来自 Commons，含作者与许可）：

| 方向 | 真实案例 | 基线物种 |
| --- | --- | --- |
| 品种 BREED | 边境牧羊犬、威尔士柯基犬、金毛寻回犬、西伯利亚雪橇犬 | 灰狼 *Canis lupus* |
| 亚种 SUBSPECIES | 东北虎 *P. tigris altaica*、欧洲野牛 *Bison bonasus*、北极狐 | 孟加拉虎 / 美洲野牛 / 北极狐 |
| 杂交 HYBRID | 狮虎 *P. tigris × leo*、骡、斑马驴 | 狮·虎 / 亚洲野驴 / 平原斑马 |
| 黑化 MELANISM | 黑豹（豹的黑化型） | 豹 *Panthera pardus* |
| 白化 ALBINISM | 白虎 | 孟加拉虎 |
| 岛屿化 ISLAND RULE | 暂无实拍案例，按类别生成（侏儒象、巨型象龟为文字参照） | — |

案例库之外的组合不开放：实验室只做可查证的真实谱系分化，不做换色推演（上表为早期示例，完整 67 例见页面变异实验室）。

### 这套口径的代价（写在前面）

1. **`native=true` 依赖各地 checklist 的完整度。** 国家重点保护名录、许多无脊椎动物与植物的清单缺失，会让一些真·原生物种被滤掉；反过来也存在误标。
2. **EX 与部分旗舰卡来自人工精选层**，原产地按已知历史分布人工标注——它们没有研究级观测，进不了 `species_counts`。
3. **等级比官方名录滞后约一年**（iNaturalist 每年转录一次 IUCN）。要绝对权威请查 [IUCN Red List](https://www.iucnredlist.org/)。
4. **灭绝种的条数是馆藏记录**（博物馆标本 / 化石转录），不是活体观测，卡面单独标注。
5. 卡片图片版权归各观察者，按 **CC 授权逐张署名**（详情页可见）。

## 你可以做什么

- **玩**：打开在线页，选国家抽卡；进度在 localStorage，清缓存即归零。
- **核一张卡**：把学名贴进 GBIF 的 `/v1/species/match`，看是否 `ACCEPTED`；等级去 IUCN 红色名录对同一种。两者与卡片不一致就是数据错误。
- **加一个国家**：在 `tools/fetch_species.py` 的 `PLACES` 里补 place_id，跑 `--only XX`，再重新内联。
- **复现数据**：三条命令依次为抓取、核名、重新内联（见「本地运行」），全程限速 1.25 s/请求。
- **报误差**：`native=true` 漏标是主因，附物种学名与该国一条 iNat 观察链接提交 issue。

## 数据源优先级

| 优先级 | 数据源 | 用途 | 接口 |
| --- | --- | --- | --- |
| P0 主源 | **iNaturalist API** | 原生分布判定、图片、学名、观测热度、IUCN 等级（转录） | `api.inaturalist.org/v1/observations/species_counts?...&native=true`、`/v1/taxa` |
| P0 三方核验 | **Catalogue of Life** | 第二套独立学名核验（COL backbone），与 GBIF 结论并列展示 | `api.gbif.org/v1/species/match?datasetKey=7ddf754f-d193-4cc9-b351-99906754a03b`（COL backbone），免 Key |
| P0 核验 | **GBIF Backbone Taxonomy** | 学名接受性、异名识别、插卡时实时判定 | `api.gbif.org/v1/species/match`，免 Key |
| P1 权威 | **IUCN Red List** | 等级最终判定、灭绝（EX）口径（官方 API 需申请 token，本站未直连，经 Wikidata 镜像取 EX 名录后人工核对） | `query.wikidata.org/sparql`（EX=Q237350） |
| P1 重现 | **Re:wild · Search for Lost Species** | LOST & FOUND 案例、拉撒路物种叙事 | 人工整理，标注来源 |
| P1 古生物 | **PBDB · Paleobiology Database** | 化石卡的分类、年代（Ma）、出土地、化石产出坐标 | `paleobiodb.org/data1.2/taxa/single.json`、`/occs/list.json`，免 Key，CC BY 4.0 |
| P1 图像 | **Wikimedia Commons** | 化石骨架 / 复原图（多为 CC BY-SA，逐张署名） | `commons.wikimedia.org/w/api.php` |
| P2 补全 | POWO / FishBase / AmphibiaWeb | 分类修订时补名 | 暂未接入 |
| P3 叙事 | 维基百科 / 物种志 | 卡片短文（正文全部人工撰写，不做实时抓取） | — |

## 本地运行

```bash
open index.html          # 纯静态，双击即可
```

重新抓数据（Python 3 + `pip install zhconv`）：

```bash
python3 tools/fetch_species.py              # 全部 33 国（限速 1.25s/请求）
python3 tools/fetch_species.py --only CN     # 只补一个国家
python3 tools/validate_gbif.py              # 学名送 GBIF 核验，写 data/gbif-report.json
```

中间结果缓存在 `cache/`，中断可直接重跑。

### 数据结构

`data/species.json`：

```json
{"meta": {"exact":3768,"fuzzy":22,"higher":42,"none":15,"syn":84,"checked":3847,
          "col":{"exact":3768,"fuzzy":22,"higher":42,"none":15},"verified_on":"2026-12-18","land":"<Natural Earth path>"},
 "rows": [["中文名","学名","主国家码","主国家名","类别","IUCN等级","图片URL","署名",
           观测条数,"备注","CN,JP,IN","年代","化石元数据","原始图URL"]]}
```

固定 **14 列**，顺序不再变动：

| 列 | 内容 |
| --- | --- |
| 0–1 | 中文名、学名 |
| 2–3 | 主国家码、主国家名 |
| 4–5 | 类别（动物/植物/真菌/化石）、IUCN 等级 |
| 6 | 图片路径（`img/<slug>-<n>.jpg` 为自托管，`https://…` 为热链） |
| 7 | 署名（作者 + 许可 + 上传者） |
| 8–9 | iNat 观测条数、备注 |
| 10 | 逗号分隔的**原生国家码**，前端据此决定进哪些国家的池子 |
| 11 | 年代：化石为「纪名 · fea–lla Ma」（由 PBDB 首现/末现重算），灭绝种为最后确认／宣布年份 |
| 12 | 化石元数据（分类阶元、产出地层、坐标点数，仅化石卡） |
| 13 | iNat 原始图 URL，前端图片加载失败时的回退目标（自托管卡才有） |

`index.html` 把同一份数据内联成 `DB_RAW`，所以单文件能离线打开；改数据后要重新内联。

> 历史坑：早期版本的行有三种列数（11/12/13），第 11 列在某些行里被写成了图片 URL，导致「年代」显示成一串 https、21 张灭绝卡与 27 张化石卡的年代丢失。现在统一 14 列，缺值一律空字符串。

## 已知问题 / 欢迎 PR

- [ ] 33 国；加国家在 `tools/fetch_species.py` 的 `PLACES` 里加 place_id 即可。
- [ ] `native=true` 的漏标仍是主要误差来源；已用 GBIF occurrence 国别 facet 补标（`establishmentMeans=NATIVE` 字段太稀疏，不可用作过滤）。
- [ ] 化石层 27 种、灭绝层 48 种；墨西哥灰熊（1964 灭绝）因 Commons 无合适图片暂缺，可换图源补。
- [ ] NE 占 84%，可按「已评估优先」继续调权（当前 30%）。
- [ ] 中文名来自 iNat 翻译，已做简繁转换、去别名与异体字清洗，仍有个别怪名。
- [ ] 无后端，清 localStorage 即丢档。

## 许可

- **代码**（`index.html` 的 HTML/CSS/JS、`tools/`）：MIT，见 [LICENSE](LICENSE)。
- **整理后的物种名录**（`data/species.json`）：CC BY 4.0。
- **化石图**：Wikimedia Commons，逐张署名，遵循原始 CC 授权。
- **物种照片**：逐张归属各 iNaturalist 观察者，遵循其原始 CC 授权（BY / BY-NC / CC0 等），数据与详情页均带署名。
- **IUCN 等级**：属 IUCN，经由 iNaturalist 转录。

来源：iNaturalist（学名经 [GBIF](https://www.gbif.org/) 与 [Catalogue of Life](https://www.catalogueoflife.org/) 双重核验）、[IUCN Red List](https://www.iucnredlist.org/)、[PBDB](https://paleobiodb.org/)、[Re:wild](https://www.rewild.org/)、Wikimedia Commons。本项目与 iNaturalist、GBIF、COL、IUCN、PBDB、Re:wild 均无隶属关系。

陆地轮廓：Natural Earth 110m（world-atlas），等距圆柱投影。

## 2026-12-18 扩池与自托管
- 国家 15 → 33（新增墨西哥、加拿大、英国、德国、法国、西班牙、韩国、泰国、马来西亚、菲律宾、阿根廷、智利、哥伦比亚、哥斯达黎加、坦桑尼亚、土耳其、俄罗斯、埃及），卡池 1791 → 3847 张；类群配额上调昆虫/鱼类/两栖爬行/软体/蛛形/真菌。
- 图片自托管：2747 张可授权照片转码 AVIF(600px q58)+JPEG(q82) 存 `img/`（原图约 310MB → 双格式约 156MB），逐张保留作者署名与原图链接（species.json 第 12 列），注明已缩放转码。1097 张 all-rights-reserved / ND 许可不转码自托管，保留原站链接；7 张下载失败保留原链。
- 变异实验室重做：真实案例 12 → 67（品种12/亚种12/岛屿化12/白化白变12/黑化8/杂交11），无案例组合不开放（不再 CSS 换色冒充），杂交需双亲标本，类群限制变异方向，成本/成功率按稀有度，重复变异不刷取。白虎按白变（leucism）标注。
- 五语 UI 导航（中文/English/日本語/العربية/Русский，阿拉伯 RTL，缺译回退英语）。字体 CDN 改 Google Fonts。新增 validate CI（JSON/图片存在/字体源，真失败）。

## 2026-12-20 五语言补齐

- 界面五语言（中文/English/日本語/العربية/Русский）：全部 UI 文案、国家/地区/类群/保护等级/变异方向译名，阿拉伯语 RTL；缺译回退英语，非中文界面不泄漏中文。
- 物种名在非中文界面回退学名（中文名仍为数据层，不做机翻）；卡片短文无译文时显示占位说明，不泄漏中文原文。
- README 补 English / 日本語 / العربية / Русский 版，顶部互链。

## 2026-12-18 本轮修复

- **探索地图补全 33 国**：`COUNTRY` 有 33 个但经纬坐标表只有 15 条，阿根廷/加拿大/智利/哥伦比亚/哥斯达黎加/德国/埃及/西班牙/法国/英国/韩国/墨西哥/马来西亚/菲律宾/俄罗斯/泰国/土耳其/坦桑尼亚 18 国在地图上没有标记、点不进去。已补齐坐标；欧洲五国（冰岛/英国/法国/德国/西班牙）只显示旗帜不显示名字（否则标签糊成一团），所有标签加深色描边。
- **标记圈改小**：半径由 `5 + √n × 1.15`（中国 775 种 ≈ 37px，东南亚与欧洲互相压盖）改为 `min(26, 3.5 + √n × 0.62)`。
- **数据 schema 归一为 14 列**，恢复被图片 URL 顶掉的「年代」字段（48 条：27 化石 + 21 灭绝及新增），并新增「原始图 URL」回退列。
- **图片加载兜底**：`<picture>` 失败时 `onerror` 先回退 iNat 原始 URL，再失败隐藏图位，无 `img/` 目录的镜像不再出现裂图。
- **学名核验覆盖到全部 3847 个**（原先只核了 1791 个），GBIF 与 COL 双跑；3 条 GBIF 未收录的近缘新分离属已在 README 与页面上单独说明。
