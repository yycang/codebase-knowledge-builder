# Codebase Knowledge Builder

[English README](./README.md)

Codebase Knowledge Builder 是一个 AI Agent Skill，用来把任意软件项目转成结构化、可沉淀、可复用的知识资产。

它不是一次性的“代码总结”。它是一套标准化分析流水线：先扫描项目，识别架构和证据，再把后端接口、数据库结构、前端页面、产品流程、优化机会等内容沉淀成稳定的 Markdown 知识库。

## 项目价值

很多团队最宝贵的知识其实都藏在代码里：路由、服务、模型、迁移脚本、前端页面、测试、历史业务逻辑、各种边界条件。但这些知识往往分散、隐性、难交接，也很难被产品、测试、新人或后续维护者快速理解。

这个 skill 的核心价值，就是把代码里的隐性知识转成显性的知识资产。

它可以同时服务这些场景：

- 建设团队或个人知识库。
- 快速接手陌生项目。
- 新人 onboarding。
- 产品功能梳理。
- 技术债盘点。
- 接口治理。
- 数据库治理。
- 页面、用户流程和产品体验优化。

一句话概括：让每一个代码项目，都能变成可理解、可治理、可复用、可持续更新的知识资产。

## 核心理念

Codebase Knowledge Builder 把代码文档化看成一条可重复执行的流水线：

1. 识别项目形态和证据来源。
2. 选择相关语言和框架适配器。
3. 把扫描结果归一化成通用知识对象。
4. 生成稳定的 Markdown 文档树。
5. 明确区分已确认事实、合理推断和待确认问题。

这样做可以避免泛泛而谈的 AI 总结。生成的知识库应该尽量建立在真实源码证据上，比如路由、模型、迁移、页面、API 客户端、测试和配置文件。

## 可以产出什么

根据项目类型不同，这个 skill 可以生成：

- 仓库总览和架构说明。
- 后端模块和业务域地图。
- API 接口文档。
- 数据库实体、表结构和迁移文档。
- 前端路由和页面文档。
- 前端状态管理、API 客户端、组件体系和用户流程文档。
- 产品观察和优化机会。
- 机器可读的仓库索引和证据索引。

Obsidian Vault 中的典型输出结构：

```text
<Obsidian Vault>/Code Knowledge/<project-name>/
  overview/
    repository-overview.md
    architecture.md
    business-domains.md
    entrypoints.md
  backend/
    README.md
    routes/
  database/
    schema-overview.md
    entities/
    migrations/
  frontend/
    routes.md
    entrypoints.md
    pages/
    stores/
    components.md
    state-management.md
  api-dependencies/
    frontend-api-map.md
    clients/
  product/
    user-flows.md
    optimization-opportunities.md
  indices/
    repository-index.json
    evidence-index.json
```

如果是纯前端项目，不会强行生成空的后端和数据库目录。如果是纯后端项目，也不会强行生成前端目录。最终结构会根据项目里的真实证据自适应。

如果你希望文档保存在代码仓库内部，也仍然可以使用 `docs/knowledge` 这样的相对路径。

## 支持的项目类型

这个 skill 的目标是做通用代码库分析，而不是只适配某一个框架。

目前包含这些方向的适配规则和启发式分析：

- Python 项目，比如 Flask、FastAPI、Django、SQLAlchemy、Alembic。
- Node.js、TypeScript、Express、NestJS、Next.js、Nuxt、Vue、React 和前端 SPA 项目。
- Java 和 Kotlin 项目，比如 Spring、JPA、MyBatis。
- Go 项目，比如 Gin、Echo、Fiber、Chi、Gorm。
- PHP、Ruby、.NET、Rust 项目的通用分析适配。
- 通用库、CLI 工具、worker、定时任务、monorepo、共享包等项目。

它遵循证据优先原则。代码里无法确认的内容，文档里应该明确标成“推断”或“待确认”，而不是假装知道。

## 安装方式

这个项目采用基于 `SKILL.md` 的结构，可以被支持自定义 skill 的 Agent Runtime 使用，包括 Codex 和 Claude Code。

仓库地址：

```text
https://github.com/yycang/codebase-knowledge-builder
```

### Codex

把这个仓库克隆到 Codex skills 目录：

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/yycang/codebase-knowledge-builder.git ~/.codex/skills/codebase-knowledge-builder
```

如果你先克隆到了别的地方，也可以把 skill 文件夹复制到：

```text
~/.codex/skills/codebase-knowledge-builder
```

### Claude Code

把这个仓库克隆到 Claude skills 目录：

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/yycang/codebase-knowledge-builder.git ~/.claude/skills/codebase-knowledge-builder
```

如果你先克隆到了别的地方，也可以把项目文件夹复制到：

```text
~/.claude/skills/codebase-knowledge-builder
```

在 Claude Code 里，通常可以通过目录名调用这个 skill，也可以通过自然语言描述“分析代码库并生成知识库文档”来触发。

### 其他 Agent Skill Runtime

如果是其他 AI Agent 工具，把这个目录安装或复制到该工具要求的自定义 skill / workflow instructions 目录即可。真正可跨工具复用的是：

```text
SKILL.md
config.json
scripts/
references/
```

其中 `agents/openai.yaml` 是 OpenAI/Codex 相关的展示元数据，其他工具可以忽略。

### 必要目录结构

安装后的 skill 目录应该包含：

```text
SKILL.md
config.json
agents/
scripts/
references/
```

### 从 GitHub 安装

如果你的 Agent 环境支持从 GitHub 仓库直接安装 skill，可以安装：

```text
https://github.com/yycang/codebase-knowledge-builder
```

并确保安装后的目录名是：

```text
codebase-knowledge-builder
```

### 更新已有安装

如果 skill 是通过 `git clone` 安装的，可以进入安装目录后拉取更新：

```bash
cd ~/.codex/skills/codebase-knowledge-builder
git pull
```

如果安装在 Claude Code 的 skills 目录，则使用：

```bash
cd ~/.claude/skills/codebase-knowledge-builder
git pull
```

## 首次使用配置

这个 agent skill 内置了 `config.json`。第一次使用时，AI 应该先问两个问题：

1. 知识库希望使用什么语言？
2. 知识库默认输出到哪个目录？

语言是自由输入，不做枚举限制。用户可以填写任意自然语言，例如：

- 中文
- English
- 日本語
- Français
- Español
- Deutsch
- 한국어

如果你的知识库放在 Obsidian，推荐填写 Obsidian Vault 内的绝对路径，并且通常按项目名分目录：

```text
/Users/you/Documents/Obsidian/Code Knowledge/<project-name>
```

如果你希望文档保存在被分析项目内部，可以填写相对路径：

```text
docs/knowledge
```

路径规则：

- 绝对路径会原样使用，适合 Obsidian Vault 或集中式知识库。
- 相对路径会基于目标项目根目录解析，适合希望把文档跟代码一起提交的场景。

首次配置完成后，skill 会把默认语言、默认输出目录和该语言下的文档骨架标签写入 `config.json`。之后再次使用，如果用户没有临时指定语言或目录，就会自动复用配置。

如果你要把这个项目公开上传 GitHub，建议保持 `config.json` 为干净模板，除非你明确想公开自己的默认配置。

## 使用方式

可以这样请求 AI Agent 使用这个 skill：

```text
Use $codebase-knowledge-builder to analyze this repository and generate knowledge-base docs.
```

如果是在 Claude Code 中，也可以尝试：

```text
/codebase-knowledge-builder
```

然后继续描述你希望它执行的代码库分析任务。

也可以在提示词里指定语言和输出目录：

```text
Use $codebase-knowledge-builder to analyze this repository.
Write the knowledge base in Chinese and output it to /Users/you/Documents/Obsidian/Code Knowledge/my-project.
```

或者：

```text
Use $codebase-knowledge-builder to analyze this frontend project.
Create page-level documentation and product-flow notes under docs/product-knowledge.
```

## 脚本使用方式

skill 内置了两个脚本，AI 在执行流程时可以调用它们。

扫描一个仓库：

```bash
python3 scripts/scan_codebase.py \
  --repo /path/to/repo \
  --out "/Users/you/Documents/Obsidian/Code Knowledge/my-project/indices/repository-index.json"
```

根据扫描索引生成初始文档树：

```bash
python3 scripts/materialize_docs.py \
  --index "/Users/you/Documents/Obsidian/Code Knowledge/my-project/indices/repository-index.json" \
  --docs-root "/Users/you/Documents/Obsidian/Code Knowledge/my-project" \
  --config /path/to/codebase-knowledge-builder/config.json
```

如果某次运行想临时覆盖配置里的语言：

```bash
python3 scripts/materialize_docs.py \
  --index "/Users/you/Documents/Obsidian/Code Knowledge/my-project/indices/repository-index.json" \
  --docs-root "/Users/you/Documents/Obsidian/Code Knowledge/my-project" \
  --config /path/to/codebase-knowledge-builder/config.json \
  --language "English"
```

## 推荐工作流

1. 先运行扫描脚本，生成 `repository-index.json`。
2. 阅读项目里的高信号文件，比如依赖清单、启动入口、路由注册、模型定义、迁移脚本和前端路由。
3. 根据技术栈选择 `references/adapters/` 下的适配参考。
4. 生成初始文档树。
5. 继续阅读真实源码证据，扩展每一份文档。
6. 明确区分已确认事实、合理推断和待确认问题。
7. 把产出的文档保存在项目仓库里，或者同步到团队知识库。

## 设计原则

- 证据优先：文档必须尽量基于文件、路由、模型、迁移、测试等真实证据。
- 结构稳定：生成的文档应该能长期维护和持续更新。
- 通用抽象：不同语言、不同框架，最终都映射到统一的知识对象。
- 产品视角：代码文档不只服务研发，也要帮助理解产品行为、用户流程和优化机会。
- 可配置：知识库语言和输出目录由用户决定。

## 项目结构

```text
codebase-knowledge-builder/
  SKILL.md
  config.json
  agents/
    openai.yaml
  scripts/
    scan_codebase.py
    materialize_docs.py
  references/
    object-model.md
    evidence-model.md
    frontend_playbook.md
    adapters/
      python.md
      java.md
      go.md
      node.md
      rust.md
      php-ruby-dotnet.md
```

## License

公开发布前，建议补充你希望采用的开源协议。
