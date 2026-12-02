# Loyalty Radar

简体中文 | [English](README.md)

> 找到与你有关的积分里程机会、酒店权益和规则变化，生成带来源、日期与风险说明的中文或英文报告。

**公开测试版：** `v0.1.3`。支持 Agent Skill 和 Python 命令行，无需注册托管服务账户。

[查看报告](https://lonelydoctor.github.io/loyalty-radar/zh-CN/) · [安装使用](#30-秒快速开始) · [反馈问题](https://github.com/lonelydoctor/loyalty-radar/issues/new/choose) · [最新版本](https://github.com/lonelydoctor/loyalty-radar/releases/latest)

![Loyalty Radar 公开来源目录](docs/assets/overview-zh-CN.png)

上图为 v0.1.2 归档截图。已发布版本的配置以[当前来源目录](https://lonelydoctor.github.io/loyalty-radar/zh-CN/sources/)为准。

Loyalty Radar 抓取公开论坛、RSS、行业媒体、新闻索引和用户实测信息，将重复报道聚合为单一事件，再根据用户自己维护的画像排序，最终生成双语报告，并保留来源与抓取健康证据。

报告分为两条主线：

- **C 端雷达：** 促销、转点奖励、账单抵扣、会籍匹配、积分房、休息室、系统异常、追回和风控实测。
- **生态雷达：** 全球忠诚计划中的贬值、合作协议变化、成本补偿冲突、权益容量压力、监管、忠诚计划经济与消费者反弹。

Loyalty Radar 不会默认逐条前往官网核验。它整理公开来源中的说法、标注证据质量，并保留原始链接。[公开归档](https://lonelydoctor.github.io/loyalty-radar/zh-CN/)展示经过审核的历史快照，并非实时优惠库存；先看报告日期，需要当前信息时运行一次新报告。

## 从你要做的决定开始

- **出行前：** 告诉 Agent 目的地、日期、关注的计划和实际持有的会籍，整理相关酒店与休息室变化，并列出仍需确认的资格条件。
- **转点前：** 按你使用的积分计划筛选转点奖励与风险；先确认可兑换库存，再决定是否执行不可逆的转点。
- **每周复盘：** 给出与你有关的三项行动、各自的依据，以及值得继续观察的变化。来源提及的未来日期不自动等于活动截止日。

排序以你明确提供的画像为依据。英文来源可以整合为简体中文报告，也可以一次采集后分别生成中英两份文件。

## 30 秒快速开始

选择一种安装形态即可，所有方式共用同一个 Skill 和 Python 实现。

### Agent Skills 一条命令安装

兼容 Agent 的最短且已测试安装方式是：

```bash
npx skills add lonelydoctor/loyalty-radar -g
```

安装后，直接让 Agent 生成过去两周的常旅客情报报告。

### Codex Skill-only Plugin

安装已打标签的公开 Marketplace：

```bash
codex plugin marketplace add lonelydoctor/loyalty-radar --ref v0.1.3
codex plugin add loyalty-radar@loyalty-radar
```

然后在 Codex 中输入：

```text
生成过去两周的常旅客情报报告。
```

本地开发时，在当前检出目录先运行 `codex plugin marketplace add "$PWD"`，再执行同一条 `codex plugin add` 命令。

### Agent Skills / Claude 兼容 Skill 手动安装

可移植 Skill 位于：

```text
plugins/loyalty-radar/skills/loyalty-radar
```

将该目录复制到目标 Agent 使用的 Skills 目录。常见示例：

```bash
mkdir -p ~/.agents/skills
cp -R plugins/loyalty-radar/skills/loyalty-radar ~/.agents/skills/loyalty-radar
```

```bash
mkdir -p ~/.claude/skills
cp -R plugins/loyalty-radar/skills/loyalty-radar ~/.claude/skills/loyalty-radar
```

仓库发布后，支持直接 Skill URL 的 Agent 或安装器可使用：

```text
https://github.com/lonelydoctor/loyalty-radar/tree/main/plugins/loyalty-radar/skills/loyalty-radar
```

### Python CLI

使用 [uv](https://docs.astral.sh/uv/) 从当前检出安装：

```bash
git clone https://github.com/lonelydoctor/loyalty-radar.git
cd loyalty-radar
uv tool install .
loyalty-radar init
loyalty-radar run --mode daily --locale zh-CN
```

需要 Python 3.11 或更高版本。正式标签发布后，也可以直接从 Git 安装：

```bash
uv tool install "git+https://github.com/lonelydoctor/loyalty-radar.git@v0.1.3"
```

## 常用命令

```bash
# 只抓取一次，同时生成中英文两套可见报告
loyalty-radar run --mode daily --locale zh-CN --locale en

# 每周版式，默认仍覆盖同一段过去 14 天的证据窗口
loyalty-radar run --mode weekly --locale zh-CN

# 只查看某类 C 端信息
loyalty-radar run --focus credit-card --locale zh-CN
loyalty-radar run --focus hotel --locale zh-CN
loyalty-radar run --focus bug --locale zh-CN

# 查看与校验来源包
loyalty-radar sources list
loyalty-radar sources check
loyalty-radar sources validate path/to/source-pack.yaml

# 用已有审计 JSON 重新渲染，不再次抓取
loyalty-radar render --input-json path/to/report.json --locale zh-CN

# 运行无个人画像的双语公开周报预设（过去 14 天，关注未来 60 天）
loyalty-radar run --preset public-weekly --no-image --output-dir path/to/private-output

# 导出白名单公开投影，并生成不含身份信息的安装回执
loyalty-radar audit --input-json path/to/private-output/report.json --policy public --output path/to/report-public.json
loyalty-radar doctor --share
```

默认证据窗口为过去 14 天；如果这些内容明确提到未来日期，则继续跟踪后续 60 天内的节点。

## 输出契约

每种语言分别生成可见文件，所有语言共用一个 JSON 审计文件。

| 文件 | 用途 | 语言规则 |
| --- | --- | --- |
| `*.html` | 响应式、可筛选的完整报告 | 只显示目标语言；双语输出时提供语言切换入口 |
| `*.png` | 2400 x 1800 横向概览信息图 | 只显示目标语言 |
| `*.md` | 便于分享与归档的文字报告 | 只显示目标语言 |
| `*.json` | 结构化审计与集成接口 | 保存原文、`localized[locale]`、来源健康和翻译健康 |

可见报告不会在翻译失败时偷偷回退到错误语言，而是显示对应语言的占位提示；原始内容仍保留在 JSON 中。

## 功能矩阵

| 能力 | 公开测试版范围 |
| --- | --- |
| 证据采集 | 公开 RSS、HTML 论坛、博客评论、新闻索引查询，以及明确标记的浏览器辅助来源 |
| 事件模型 | 保守地把重复证据聚合为一个事件 |
| 优先级 | 综合用户画像相关性、时效、价值、风险、证据置信度、未来节点与生态影响 |
| C 端雷达 | 优惠、转点奖励、抵扣、会籍、积分房、休息室、异常、追回与风控实测 |
| 生态雷达 | 酒店、航司、信用卡和租车行业的结构性忠诚计划信号 |
| 国际化 | 简体中文（`zh-CN`）与英文（`en`）可见报告 |
| 翻译提供方 | `google-public`、`openai-compatible` 和 `none` |
| 渲染 | HTML、PNG、Markdown 与带版本的 JSON；无 Playwright 时使用 Pillow 降级 |
| 个性化 | 用户自有的地区、会籍、卡组、主题和来源包配置 |
| 面向个人用户的定时与推送 | v0.1.x 不包含；个人报告由 Agent 或用户手动触发 |
| 托管服务与遥测 | 不包含 |

## 来源目录

[在线目录](https://lonelydoctor.github.io/loyalty-radar/zh-CN/sources/)从软件包中的来源配置生成。每次运行记录成功、失败、跳过、浏览器辅助和各阶段条目数。飞客茶馆因持续返回 HTTP 403，已从 v0.1.3 的采集范围移除，不再宣称覆盖该站的中文论坛实测。新增订阅源补充现有覆盖，实际可用性仍以每次健康检查为准。

GitHub 上的每周健康工作流只探测有限样本，不会抓取完整目录。样本会在可由脚本探测的来源包之间均衡分配，并按 ISO 周轮换，避免行业源或较低优先级来源长期被 P0 前缀遮蔽。工作流只保存健康元数据，并在 P0 来源连续两次探测失败后创建去重 Issue。端点失败只表示当时的可访问性，不代表该来源没有发布新闻。

FlyerTalk 订阅源始终优先直连。直连失败且来源声明 `fallback_provider: feedly-public` 时，Loyalty Radar 可以读取 Feedly 的公开缓存流，同时保留原始帖子链接和发布时间。报告会单独统计这类回退成功；发送给 Feedly 的只有已经公开的 RSS URL。若不接受该第三方数据边界，可在自定义来源包中删除该字段。

| 来源包 | 默认状态 | 典型覆盖 | 说明 |
| --- | --- | --- | --- |
| `core` | 启用 | 高信号忠诚计划与旅行信用卡 RSS | 适合大多数用户的稳定起点 |
| `industry` | 启用 | 忠诚计划经济、监管、伙伴协议、贬值与权益履约 | 包含聚焦的新闻索引查询 |
| `forums-global` | 启用 | 全球航司、酒店、信用卡与积分社区 | 论坛可用性可能波动 |
| `forums-cn` | 按语言/画像选择 | 美卡论坛 | 仅浏览器辅助；不再采集飞客茶馆 |
| `experimental` | 默认关闭 | 噪声大、限流或不稳定的公开来源 | 健康检查中必须持续明确标记 |

该目录目标是广泛覆盖全球主要项目，而不是保证收录每一个本地忠诚计划或互联网中的每一条信息。阅读[新增来源指南](docs/source-contribution.md)，即可在不修改核心包的情况下贡献地区来源。

## 多语言

渲染器拥有的标题、筛选器、状态、错误信息和图片文字全部来自语言词典。来源品牌、账号、数字指标和 URL 保持原称。

| 语言 | CLI 参数 | README | 报告文件约定 |
| --- | --- | --- | --- |
| 英文 | `en` | `README.md` | 文件名包含 `-en` |
| 简体中文 | `zh-CN` | `README.zh-CN.md` | 文件名包含 `-zh-CN` |

翻译在排序完成后进行，因此只把最终选中的事件与证据文本发送给翻译提供方。缓存键包含提供方、模型、源语言、目标语言和原文哈希。

相同文本会合并翻译。超时、限流和临时服务故障进行有限重试；失败占位不会写入成功缓存，后续渲染可以重试。批次返回数量、文本类型和目标语言不合格时会明确记录失败，而不是悄悄接受未翻译结果。

默认 `google-public` 是无需密钥的非官方端点，不保证持续可用，而且会把选中文本传给第三方。使用 `none` 可以禁止远程翻译；也可以使用 `openai-compatible` 连接你控制的服务，包括兼容接口的本地 Ollama。

## 配置与个人数据

`loyalty-radar init` 使用各平台标准的应用配置目录，在仓库之外创建用户配置。个人会籍、持卡信息、翻译缓存和真实报告都不应提交到 Git。

仓库中的数据类内容仅包括：

- 空白或通用配置模板；
- 来源元数据与公开 URL；
- 根据这些已提交来源元数据生成的视觉素材；
- 经过批准并清洗为 `loyalty-radar-public-report/v1` 的公开报告 JSON；
- 仅位于 `tests/` 的明确非生产测试夹具，运行时代码和公开页面不会读取它们。

私有审计 JSON、来源正文、个人画像、持卡信息和翻译缓存始终留在本地。GitHub Pages 只能发布经过审核的公开投影，其中仅包含目标语言事件文本、来源名称、HTTP(S) 链接、发布时间、标签、数字锚点和汇总采集健康。站点构建会拒绝 `original`、原始内容、个人画像和完整健康明细字段，也不会把输入 JSON 复制到 `docs/site`。

完整的数据流与保留规则见[隐私说明](PRIVACY.md)。

## 负责任的抓取边界

Loyalty Radar 只采集公开可访问的内容。采集器不得：

- 登录论坛或使用用户 Cookie；
- 识别、破解或绕过验证码；
- 绕过反爬、访问控制或限速；
- 收集私信、账户页面或非公开权益；
- 教用户规避银行、项目、商户或论坛的控制措施。

采集器使用声明过的方法、按来源设置的限速、可识别的 User-Agent 和明确的健康状态。`403`、Cloudflare 挑战、robots 限制或解析失败，都会显示为失败、跳过或浏览器辅助，而不是被隐藏。

启用来源包前，用户应自行检查来源条款以及所在司法辖区的适用法律。

## 公开报告页面与来源目录

根页面、[`/en/`](https://lonelydoctor.github.io/loyalty-radar/en/) 与 [`/zh-CN/`](https://lonelydoctor.github.io/loyalty-radar/zh-CN/) 已改为报告优先的首页与归档。页面只渲染 `public-briefs/<ISO-WEEK>/report.json` 中使用 `loyalty-radar-public-report/v1` 契约且经过批准的文件；没有已批准报告时，会明确显示空状态，不会补造新闻。

双语来源目录位于 `/en/sources/` 与 `/zh-CN/sources/`，同时保留 `/sources/` 作为英文入口。目录从仓库来源包离线重建，数量随配置更新，展示名称、URL、来源包、优先级、语言、地区和采集方式。进入目录不代表来源当前可访问，也不代表它今天发布了新闻。

发布素材使用以下稳定路径：

- `docs/assets/overview-en.png`
- `docs/assets/overview-zh-CN.png`
- `docs/assets/report-desktop-zh-CN.png`
- `docs/assets/report-mobile-zh-CN.png`
- `docs/assets/catalog-en.gif`

使用以下命令重新生成事实型 1280 x 640 社交预览，并同步重建 Pages 中的副本：

```bash
uv run --frozen python .github/scripts/build_public_site.py \
  --render-social-preview docs/assets/social-preview.png
```

预览图使用产品元数据：当前配置来源数、14 天证据窗口、会员与生态两条主线，以及 Plugin / Agent Skill / Python CLI 三种形态；它不会读取任何报告事件。

公开可见页面只显示目标语言，绝不回退到原文。每份已发布报告都会完整展示生成时间、准确的过去 14 天证据窗口、未来 60 天观察期、采集健康、C 端与生态两条主线、完整事件标题、来源时间和链接，以及行动、风险和置信标签；来源正文不会进入页面。

## 架构

同一份实现保存在可移植 Skill 内，通过 Codex Plugin、Agent Skill 和 Python CLI 三种入口暴露。模块边界、数据流、JSON 兼容与信任边界见[架构说明](docs/architecture.md)。

```text
.agents/plugins/marketplace.json
plugins/loyalty-radar/
  .codex-plugin/plugin.json
  skills/loyalty-radar/
    SKILL.md
    agents/openai.yaml
    scripts/loyalty_radar/
    references/
docs/
tests/
pyproject.toml
```

## 参与贡献

公开测试期间欢迎提交 Issue 和 Pull Request。请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，特别是 PR 只能使用固定 fixture 测试的要求，以及[来源贡献指南](docs/source-contribution.md)。

- 安全问题请按 [SECURITY.md](SECURITY.md) 私下报告。
- 参与社区需遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
- 从旧版个人 Skill 迁移前，请阅读[迁移说明](docs/migration-from-loyalty-intel-digest.md)。

## 许可证与非关联声明

代码和原创文档采用 [MIT License](LICENSE)。

Loyalty Radar 是独立开源项目，与任何航司、酒店集团、银行、卡组织、租车公司、论坛、媒体、联盟或忠诚计划均无隶属、授权或背书关系。文中产品与公司名称仅用于识别所讨论的项目，其权利归各自权利人所有。详见 [TRADEMARKS.md](TRADEMARKS.md)。
