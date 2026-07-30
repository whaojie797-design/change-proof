---
name: change-proof
description: 在 Agent 提交代码前把任意功能改动变成可审计的“变更证据包”，自动回答改了什么、为什么安全、怎么验证、哪里仍有风险。适用于新增功能、修复 bug、准备提交、准备发版、PR 自查、上线前检查。Turn any code change into an auditable change-proof package before commit — answers what changed, why it is safe, how to verify, and what risks remain. Use it for new features, bug fixes, pre-commit, pre-release, PR self-review, and pre-deploy checks.
---

# change-proof

把一次代码改动变成一份可审计的**变更证据包**，交付到 `CHANGE_PROOF.md`。

目标：让 Agent 在提交前主动回答四个问题——**改了什么、为什么安全、怎么验证、哪里仍有风险**。

## 何时触发

在以下任一场景中主动启用：

- 新增功能
- 修复 bug
- 准备提交（git commit 前）
- 准备发版（打 tag / 上线前）
- PR 自查（发起 PR 前自检）
- 上线前检查

## 强制执行阶段

按顺序完成五个阶段，缺一不可。任何阶段缺失信息时，必须在 `CHANGE_PROOF.md` 中显式标注“未执行 / 未验证”，**严禁伪造**。

### 1. 变更范围识别
列出本次改动涉及的全部内容：
- 文件清单（新增 / 修改 / 删除）
- 对外接口（API 端点、函数签名、事件、导出符号）
- 数据模型（表结构、字段、索引、迁移）
- 配置（环境变量、特性开关、默认值）
- 依赖（新增 / 升级 / 移除，含版本号）

### 2. 风险分类
对每一处变更按以下维度评级（高 / 中 / 低 / 无）：
- 兼容性：是否破坏既有调用方
- 安全：是否涉及鉴权、越权、注入、密钥泄漏
- 性能：是否引入 N+1、锁、大数据扫描、阻塞调用
- 迁移：是否需要数据迁移、是否可回滚
- 回滚：出问题时如何安全撤回

### 3. 验证计划
- 已有测试：列出能覆盖本次改动的测试，并标注**是否实际运行**
- 需要补的测试：本次改动应补但尚未补的测试
- 手工验证步骤：可复现的人工验证步骤（含前置数据、命令、预期结果）

### 4. 证据收集
- 实际执行的命令及其输出摘要
- 失败项（失败即报告失败，不许改写为通过）
- 未验证项（没跑过的测试 / 没覆盖的路径必须显式列出）

### 5. 输出 CHANGE_PROOF.md
在项目根目录生成 `CHANGE_PROOF.md`，必须包含以下章节：

1. **变更摘要**：一句话说明改了什么、为什么
2. **影响面**：受影响的模块、接口、数据、用户
3. **验证矩阵**：测试 / 手工验证项 × 状态（通过 / 失败 / 未执行）× 证据
4. **风险等级**：总体风险 + 各维度风险
5. **回滚方案**：回滚命令、数据回滚步骤、副作用
6. **人工复核项**：必须由人确认的检查清单

## 核心红线

- **禁止伪造测试通过**。没有实际运行过的测试状态写 `未执行`。
- **禁止隐瞒风险**。已识别的风险必须出现在风险等级与人工复核项中。
- **禁止把脚本当结论**。`scripts/diff-checklist.py` 只生成初始清单，不替代人工与测试。
- **保持轻量**。单个项目只新增一个 `CHANGE_PROOF.md` 与必要测试，不引入 CI 平台依赖。

## 参考规则

按项目技术栈加载对应规则（互斥时默认规则优先）：

- `references/default-rules.md` — 框架无关默认规则（始终加载）
- `references/react-nextjs-rules.md` — React / Next.js 补充规则
- `references/python-fastapi-rules.md` — Python / FastAPI 补充规则
- `references/nodejs-rules.md` — Node.js 补充规则

## 执行流程

1. 运行 `scripts/diff-checklist.py`（或 `.sh`）得到初始验证清单
2. 加载默认规则 + 对应技术栈补充规则
3. 依次完成五个阶段
4. 写入 `CHANGE_PROOF.md`
5. 把“人工复核项”作为最后一步提示用户确认
