# Documentation Templates

Unless the user explicitly asks for another language, write all explanatory text in Chinese. Keep code identifiers, paths, route strings, SQL names, class names, and field names as-is.

Use these templates when generating stable knowledge-base files.

## Repository Overview

```md
# 仓库总览

## 摘要

用产品语言描述这个仓库看起来在做什么。

## 核心技术栈

- Runtime/framework
- Persistence
- Background jobs
- Deployment/runtime clues

## 入口文件

- App entrypoints
- Worker entrypoints
- Docs/spec entrypoints

## 主要业务域

- Domain name
- Responsibility
- Key folders/files

## 证据与依据

- Key files inspected
- Important caveats
```

## Backend Endpoint

```md
# <METHOD> <route>

## 作用

说明这个接口服务于什么用户能力或系统能力。

## 请求说明

- Method
- Route params
- Query params
- Body fields
- Validation/forms/schema

## 响应说明

- Success shape
- Error shape
- Status conventions

## 鉴权与限制

- Login/auth decorators
- Rate limits
- CSRF or exemptions

## 执行链路

- View/controller
- Services called
- Models touched
- External integrations
- Async side effects

## 相关文件

- views
- forms/schemas
- services
- tests

## 推断 / 待确认问题
```

## Database Model or Table

```md
# <Model or Table Name>

## 业务意义

说明这个实体在业务上的含义。

## 关键字段

| Field | Type | Meaning | Notes |
|---|---|---|---|

## 关联关系

- Parent/child
- Foreign keys
- Join tables

## 读写链路

- Modules or services that use it

## 迁移记录

- Creation migration
- Important later changes

## 风险与缺口
```

## Frontend Page

```md
# <Page Name>

## 页面目标

What the page lets the user do.

## 路由 / 文件位置

- URL / route file / template file

## 主要界面区域

- Hero / filters / form / list / modal / tabs

## 用户动作

- What users can trigger

## 数据依赖

- APIs used
- server props / loaders / stores

## 权限与角色

- login requirements
- admin vs user differences

## 产品观察

- likely friction
- instrumentation gaps
- optimization opportunities
```

## Optimization Opportunities

```md
# 优化机会

## 已确认

- issue
- evidence
- likely impact

## 推断

- issue
- why it seems likely
- what to verify

## 建议的后续动作

- engineering
- product
- analytics
```
