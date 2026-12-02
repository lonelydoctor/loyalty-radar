# Loyalty Radar

简体中文 | [English](README.md)

**关注你使用的常旅客计划，查找相关新闻、促销与疑似错价，并查看与上次扫描相比发生了什么变化。**

`v0.2.0` 是以英语为默认语言的 Agent Skill 和 Python CLI。你选择关注的积分计划、酒店集团、航空公司或联盟，工具生成带来源链接的事件卡片，并在本机保存变化历史。兴趣雷达不依赖翻译 API，也不需要注册托管服务账户。

[快速开始](#30-秒快速开始) · [Agent 工作流](#与-agent-配合使用) · [经过审核的周报归档](https://lonelydoctor.github.io/loyalty-radar/en/) · [反馈问题](https://github.com/lonelydoctor/loyalty-radar/issues/new/choose)

![Loyalty Radar](plugins/loyalty-radar/skills/loyalty-radar/scripts/loyalty_radar/radar-icon.png)

## 可以关注什么

| 你想解决的问题 | 可关注的话题 |
| --- | --- |
| 下次入住有没有值得用的活动？ | 酒店促销、积分奖励、会籍匹配 |
| 能否更合适地预订行程？ | 奖励票库存线索、转点奖励、机票与酒店价格优惠 |
| 常用计划的规则变了吗？ | 兑换价格、保级条件、合作伙伴、休息室权益 |
| 某条优惠或玩家实测还值得核查吗？ | 疑似错价、故障、退款、未到账积分、权益追回 |

卡片保留发布日期、来源链接、命中的关注对象、建议核查的下一步，以及 `New`、`Updated`、`Withdrawn`、`Unchanged` 状态。重复扫描会复用 SQLite 历史，不把旧文章都当成新发现。来源从 RSS 消失，不代表活动已经结束。

这些内容是公开来源中的观察，不是实时库存或资格确认。疑似错价只是待核查线索，不保证能够出票或获得履约。

## 30 秒快速开始

需要 Python 3.11+ 和 [uv](https://docs.astral.sh/uv/)。从本版本的仓库副本安装：

```bash
git clone https://github.com/lonelydoctor/loyalty-radar.git
cd loyalty-radar
uv tool install .

loyalty-radar radar watch \
  --interest "World of Hyatt" \
  --interest "Flying Blue" \
  --interest "Star Alliance"

loyalty-radar radar scan --output-dir ./output/radar
```

打开输出中的 **HTML** 路径。扫描会采集数量受限的 Google News RSS 线索和英文媒体 RSS，再按兴趣筛选、聚类有日期的证据；不会自动阅读搜索发现的每个原始页面。

查看内置名称和话题，或缩小关注范围：

```bash
loyalty-radar radar catalog
loyalty-radar radar watch --interest "Hyatt" \
  --topic promotion --topic status_match --days 14
```

每份关注列表支持 1-8 个对象，证据窗口为 1-90 天。未识别名称作为自定义对象处理。关注某个联盟只搜索该联盟本身，不自动扩展为全部成员航空公司；要覆盖具体航司，请单独添加。工具不会由联盟名称推断会员资格或权益适用性。

可在 `watch`、`plan`、`scan` 中使用 `--watchlist ./output/hotels.json` 保存和使用独立列表。连续比较时复用同一关注列表和 SQLite 状态；`--state` 可指定数据库路径，默认保存在用户配置目录。

## 与 Agent 配合使用

兼容 Agent 可安装便携 Skill：

```bash
npx skills add lonelydoctor/loyalty-radar -g
```

然后提出任务：

> 关注 World of Hyatt 和 Flying Blue，查找过去两周的促销、奖励票线索和规则变化。分别搜索官网公告、玩家社区与其他网站，阅读原始页面并保留真实发布日期，最后告诉我哪些是新增或发生了变化的信息。

[SKILL.md](plugins/loyalty-radar/skills/loyalty-radar/SKILL.md) 规定了可复现流程：

1. 用 `radar plan` 为关注列表生成 `official`、`community`、`web` 三组查询。
2. 宿主 Agent 使用已有搜索与网页阅读工具，找到并阅读原创页面。软件包不内置通用搜索 API 或浏览器服务。
3. 按 `loyalty-radar.evidence/v1` 导入英文证据，保留真实来源 URL 和发布日期。搜索摘要仍属于发现线索。
4. 用 `radar scan --offline --evidence ...` 离线生成卡片并记录变化；去掉 `--offline` 可将导入证据与自动扫描合并。

```bash
loyalty-radar radar plan --output ./output/search-plan.json

# evidence.json 来自实际阅读过、且有真实发布日期的页面。
loyalty-radar radar scan --offline \
  --evidence ./output/evidence.json --output-dir ./output/radar
```

已知官方域名用于辅助标记来源，不代表软件逐条验证了官网全部条件。地区限制、报名要求、截止时间、实时价格和兑换库存仍需返回原始来源核查。

## 重新打开与持续比较

```bash
# 输出最近一次完整扫描保存的文件路径。
loyalty-radar radar latest --output-dir ./output/radar

# 使用上一步给出的 report 路径，不重新采集或调用翻译。
loyalty-radar radar render --input /path/to/saved/report.json

# 使用相同关注列表和状态数据库再次扫描。
loyalty-radar radar scan --output-dir ./output/radar
```

每次扫描保存一个独立目录：

| 文件 | 内容 |
| --- | --- |
| `index.html` | 可离线阅读的卡片，支持搜索、话题与变化状态筛选 |
| `report.md` | 文字卡片与来源链接 |
| `report.json` | `loyalty-radar.radar/v1` 报告、采集覆盖和被拒绝条目的原因 |
| `changes.json` | 本次运行新增的本地通知记录 |
| `notifications.atom` | 近期本地通知历史的 Atom 文件 |
| `search-plan.json` | 可继续研究的查询计划 |

输出根目录的 `latest.json` 指向最近一次完整运行。纯搜索线索不产生变化通知；采集失败会明确显示，历史保留条目也不会冒充本次新确认的信息。

**通知仅写入本地文件。** 不包含邮件、手机推送、托管订阅地址、后台定时器或自动预订；对外投递需要另行接入服务。

## 覆盖与证据边界

自动扫描默认最多执行 24 个查询、读取 8 个媒体订阅源，可用 `--max-queries` 和 `--max-feeds` 调整。Google News 是发现索引，不是完整的全网搜索，也不是官方来源。宿主 Agent 可以更广泛地搜索，但实际覆盖取决于其工具和可访问页面。

证据必须相关，并有处于窗口内的真实发布日期。不能用采集时间填补缺失日期，不能把新闻日期当成活动截止日，也不能用“文章很新”证明优惠仍有效。多个链接不自动等于独立交叉验证。

`radar` 命令支持英文证据和英文卡片，不自动翻译其他语言，也不连接会员账户、实时查询奖励票库存、买分、转点或下单。

更广泛的[来源目录](https://lonelydoctor.github.io/loyalty-radar/en/sources/)还供既有周报流程使用，列入目录不代表当下可访问。飞客来源已因持续 HTTP 403 被移除；The MileLion、Frequent Flyer Bonuses、Live From A Lounge 补充英文媒体覆盖，但不承诺长期可用性。

## 可选周报与翻译

既有 `run`、`render`、`audit` 与兴趣雷达并行保留。`public-weekly` 默认使用中立画像、过去 14 天窗口、英文来源和英文输出：

```bash
loyalty-radar run --preset public-weekly --no-image \
  --output-dir ./output/weekly

# 明确需要双语周报时，显式选择翻译 provider。
loyalty-radar run --preset public-weekly --locale en --locale zh-CN \
  --translation-provider openai-compatible --no-image \
  --output-dir ./output/weekly-bilingual
```

默认 provider 是 `none`。`openai-compatible` 使用 `LOYALTY_RADAR_OPENAI_BASE_URL`、`LOYALTY_RADAR_TRANSLATION_MODEL`，以及服务需要时的 `LOYALTY_RADAR_OPENAI_API_KEY`。`google-public` 是可显式选择的非官方接口，可能限流；翻译失败不会被记为成功。

周报可生成 HTML、Markdown、PNG 和私有审计 JSON。`audit --policy public --input-json /path/to/generated-report.json` 另行生成公开安全投影，不适用于 radar 报告。公开审计保留来源健康、日期、去重和隐私门禁，必须包含英文，并校验额外声明的语言。历史双语归档继续可读，公开发布仍需人工审核；本地 radar 文件不会自动上传到 GitHub Pages。

托管翻译与审核流程见 [Growth Operations](docs/growth-operations.md#hosted-translation)。

## 安装形态

Python 包、Agent Skill 和 Codex Plugin 共用同一实现。便携 Skill 位于 `plugins/loyalty-radar/skills/loyalty-radar`。可固定安装 `v0.2.0`：

```bash
uv tool install "git+https://github.com/lonelydoctor/loyalty-radar.git@v0.2.0"
codex plugin marketplace add lonelydoctor/loyalty-radar --ref v0.2.0
codex plugin add loyalty-radar@loyalty-radar
```

## 隐私与贡献

关注列表、证据导入文件、SQLite 状态、报告和通知历史保存在本机，不应提交到代码仓库。在线扫描会向对应服务发送查询关键词和公开订阅请求；项目无产品遥测，离线导入和重新打开不需要网络。详见 [Privacy](PRIVACY.md)。

只采集公开可访问内容，不使用账户 Cookie 登录，不绕过访问控制或限流，也不把受阻来源解释为“没有新闻”。

有价值的反馈包括来源 URL、预期命中的关注对象或话题，以及漏报、重复、误报变化的具体情况，不需要提供个人账户资料。参见 [贡献指南](CONTRIBUTING.md)、[来源贡献](docs/source-contribution.md)和[产品调研](docs/traveler-intelligence-research.md)。

如果它确实帮助了你的研究，可以给仓库 Star，或分享带日期、经过检查并保留来源链接的报告。阅读报告不要求点赞或转发。

## 许可

[MIT](LICENSE)。本项目独立于所引用的航空公司、酒店、银行、联盟、社区与媒体。参见 [Trademarks](TRADEMARKS.md) 和 [Security](SECURITY.md)。
