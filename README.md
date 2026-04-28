# Steam 海外游戏评论爬虫与分析工具

这是一个面向调研场景的 `Steam-only` 轻量爬虫项目，用于抓取 Steam 公开游戏信息与用户评论，并自动完成清洗、结构化导出、情感分析和主题标签提取。

它特别适合这些任务：

- 中医药文化游戏出海调研
- 海外玩家评论采集与舆情分析
- 商赛或课程作业中的原始数据包构建
- 快速验证某组关键词在 Steam 上的市场反馈

项目的目标不是做一个“全网通用大爬虫”，而是做一个可运行、可追溯、可分析、可展示的研究型数据采集工具。

## 项目功能

当前版本支持：

- 按关键词搜索 Steam 游戏
- 批量抓取 Steam 游戏基础信息
- 批量抓取 Steam 公开评论
- 对评论数据进行去重、清洗和标准化
- 导出 `CSV / Excel / JSON` 三类结果文件
- 支持多关键词批量采集
- 对评论进行离线情感分析
- 为评论自动打上主题标签
- 通过命令行或 HTTP API 两种方式启动
- 长任务按关键词增量保存，中途中断也能保留已完成结果

## 适合比赛展示的亮点

- 数据来源可追溯：保留关键词、抓取时间、Steam 链接
- 数据结构化：评论、评分倾向、互动指标统一成表格
- 分析可复核：情感标签和主题标签都能回到原始评论逐条检查
- 结果可展示：直接输出适合做图表和报告的统计结果

## 项目结构

```text
src/steam_crawler/
  __init__.py
  analysis.py        # 情感分析、关键词统计、主题标签
  api.py             # FastAPI 服务入口
  cleaner.py         # 数据清洗与去重
  config.py          # 运行配置
  exporter.py        # CSV / Excel / JSON 导出
  main.py            # 命令行入口
  models.py          # 数据模型
  pipeline.py        # 整体抓取与分析流程
  steam_client.py    # Steam 公共接口访问
```

## 环境准备

建议使用 Python 3.11 及以上版本。

### 1. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. 安装依赖

```powershell
pip install -r requirements.txt
```

### 3. 设置模块路径

```powershell
$env:PYTHONPATH='src'
```

## 如何启动项目

项目提供两种使用方式：

- 命令行模式：适合直接跑采集任务
- HTTP 服务模式：适合接口调试、演示或后续接前端

### 方式一：命令行运行

单关键词采集：

```powershell
python -m steam_crawler.main --keyword "Traditional Chinese Medicine" --limit 5 --reviews-per-app 50
```

多关键词批量采集：

```powershell
python -m steam_crawler.main --keywords "Traditional Chinese Medicine" "TCM game" "Chinese culture game" --limit 3 --reviews-per-app 20
```

通过关键词文件或关键词表采集：

```text
Traditional Chinese Medicine
TCM game
Chinese culture game
ancient China game
```

```powershell
python -m steam_crawler.main --keywords-file keywords.txt --limit 3 --reviews-per-app 20
```

指定输出目录：

```powershell
python -m steam_crawler.main --keywords-file keywords.txt --limit 3 --reviews-per-app 20 --output-dir output_batch_1
```

当前支持的关键词文件格式：

- `.txt`
  - 每行一个关键词
- `.csv`
  - 推荐包含 `keyword` 或 `关键词` 这一列
- `.xlsx / .xls`
  - 推荐包含 `keyword` 或 `关键词` 这一列

如果表里没有这些列名，程序会默认读取第一列。

### 方式二：启动 HTTP 服务

```powershell
python -m uvicorn steam_crawler.api:app --app-dir src --host 0.0.0.0 --port 8000
```

启动后访问：

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

`/docs` 是 FastAPI 自动生成的接口文档页面，可以直接在浏览器里测试接口。

### API 调用示例

```http
POST /crawl
Content-Type: application/json
```

```json
{
  "keywords": [
    "Traditional Chinese Medicine",
    "TCM game",
    "Chinese culture game"
  ],
  "app_limit": 3,
  "reviews_per_app": 20,
  "output_dir": "output_api"
}
```

## 输出目录结构

每次任务运行完成后，输出目录会生成一组标准结果文件。以默认 `output/` 为例：

```text
output/
  apps_raw.csv
  apps_raw.xlsx
  apps_clean.csv
  apps_clean.xlsx
  reviews_raw.csv
  reviews_raw.xlsx
  reviews_clean.csv
  reviews_clean.xlsx
  summary.json
```

### 文件含义

`apps_raw.csv / apps_raw.xlsx`

- 原始游戏信息
- 来自 Steam 游戏接口，保留抓取时的基础结果
- 适合做原始数据留档和来源追溯

`apps_clean.csv / apps_clean.xlsx`

- 清洗后的游戏信息
- 对 `app_id` 去重，整理空值和文本格式
- 更适合后续筛选、统计和作为比赛原始附件

`reviews_raw.csv / reviews_raw.xlsx`

- 原始评论数据
- 保留评论正文、推荐倾向、互动指标、评论链接等字段
- 适合做原始样本留档和后续复分析

`reviews_clean.csv / reviews_clean.xlsx`

- 清洗后的评论数据
- 在原始评论基础上做了去重、空文本过滤、格式规范化
- 同时补充了情感分析和主题标签结果
- 是后续做图表、结论和报告时最核心的一份文件

`summary.json`

- 本次任务的摘要文件
- 记录抓取配置、关键词命中情况、评论统计结果
- 适合快速判断这次任务是否跑出了有效数据
- 新版本会额外记录任务状态，如 `completed / running / interrupted`

### 建议查看顺序

1. 先看 `summary.json`
   - 判断这次抓取得好不好、关键词命中如何
2. 再看 `reviews_clean.xlsx`
   - 看评论质量、情感结果和主题标签
3. 如果发现关键词跑偏，再看 `apps_clean.xlsx`
   - 检查抓到的游戏是不是目标样本
4. 需要追溯原始数据时，再看 `raw` 文件

### 长任务中断后的结果说明

当前版本支持按关键词增量保存。

- 每完成一个关键词，程序就会刷新一次输出文件
- 如果中途按下 `Ctrl+C`，已经完成的关键词结果会保留下来
- `summary.json` 中会出现：
  - `status`
  - `interrupted_keyword`

也就是说，长任务不再需要“整轮跑完才有结果”，即使中断，也能继续分析已经抓到的数据。

## 核心输出字段说明

### `reviews_clean` 中的关键字段

- `sentiment_label`
  - 情感标签，取值如 `positive / negative / neutral`
- `sentiment_score`
  - 基于规则词典计算出的情感分值
- `primary_topic`
  - 主主题标签
- `topic_tags`
  - 多主题标签组合

### `summary.json` 中的关键内容

- `keywords_summary`
  - 每个关键词分别抓到了多少游戏、多少评论
- `review_summary.top_keywords`
  - 评论高频词
- `review_summary.sentiment_distribution`
  - 情感分布统计
- `review_summary.topic_distribution`
  - 主题分布统计

## 情感分析与主题标签

这是当前项目里最适合向老师、评委或队友展示的部分。

### 这部分解决了什么问题

原始评论抓下来以后，往往只是大量文本，直接阅读成本很高。项目会在导出前自动给每条评论补上“情感倾向”和“主题归类”，把原始文本转成更适合统计分析的结构化数据。

这样你在比赛里就不仅能说：

- “我们抓取了 Steam 评论”

还可以进一步说：

- “我们对评论做了情感分析，判断海外玩家整体评价倾向”
- “我们对评论做了主题分类，识别玩家更关注文化还原、玩法设计还是本地化体验”

### 当前是如何实现的

当前版本采用的是离线规则型分析方案，不依赖外部大模型接口，优点是：

- 本地即可运行
- 成本低
- 速度快
- 结果稳定、可复现
- 适合快速形成比赛原始数据包

实现分两层：

#### 1. 情感分析

程序会先对评论文本做分词清洗，然后基于内置正向词、负向词词典进行简单打分：

- 正向词较多，判为 `positive`
- 负向词较多，判为 `negative`
- 如果词典结果不明显，则参考 Steam 自带的 `voted_up`

也就是说，这不是纯黑箱判断，而是“规则词典 + 平台推荐倾向”的混合判断方案。

这种设计的好处是：

- 对 Steam 这种天然带有“推荐 / 不推荐”标签的平台很友好
- 能快速得到稳定的正负倾向结果
- 适合中小规模研究型样本

#### 2. 主题标签

程序会根据评论中出现的关键词，把内容映射到若干研究主题，目前包括：

- `culture_authenticity`
  - 文化还原、传统内容、真实性、中医药概念
- `gameplay_design`
  - 玩法设计、机制、趣味性、难度
- `visual_audio`
  - 美术、画面、声音、界面
- `localization_language`
  - 语言支持、翻译、本地化
- `learning_education`
  - 学习价值、知识传达、教育意义

如果一条评论同时命中多个主题，就会保留多个标签，并额外给出主主题 `primary_topic`。

### 为什么这部分对调研有价值

有了情感和主题标签之后，你就可以更方便地回答这些问题：

- 海外玩家整体是正面还是负面？
- 玩家讨论最多的是玩法，还是文化表达？
- 中医药文化相关内容更容易被理解，还是更容易引发困惑？
- 哪组关键词更容易找到高相关度评论？

这会让你的项目从“简单抓取数据”升级成“带分析能力的调研工具”。

## 网络与代理说明

项目默认忽略系统环境变量中的代理配置，这样可以避免本机存在错误代理设置时影响请求。

如果你使用的是 VPN 虚拟网卡模式，通常不需要额外传代理参数，程序会直接联网。

如果你使用的是本地代理端口模式，可以显式传入：

```powershell
python -m steam_crawler.main --keyword "Traditional Chinese Medicine" --proxy-url "http://127.0.0.1:7890"
```

## 当前已知限制

- 目前仅支持 Steam
- 仅抓取公开可访问内容
- 情感分析仍是轻量规则版，不是大模型深度语义理解
- 关键词过宽时，可能引入无关游戏和评论
- Steam 数据命中量会受关键词质量和网络环境影响

## 建议的使用流程

1. 先准备一组关键词，控制在 10 到 15 个
2. 用批量模式跑一次采集
3. 查看 `summary.json` 的 `keywords_summary`
4. 淘汰无结果或明显跑偏的关键词
5. 查看 `reviews_clean.xlsx` 中的情感和主题标签
6. 再决定是否扩大采样数量或优化关键词

## 后续可扩展方向

- 增加关键词命中质量筛选
- 增加无关游戏过滤逻辑
- 增加可视化统计报表
- 接入大模型做更细粒度情感分析与摘要
- 支持多平台扩展，如 Reddit、Metacritic、YouTube 等

## 说明

- 本项目仅面向公开研究与学习用途
- 请遵守目标平台的访问规范和数据使用边界
- 建议仅抓取公开、非隐私、可追溯的数据内容
