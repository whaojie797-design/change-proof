# Node.js 补充规则 / Supplementary Rules

加载条件：项目以 Node.js 为运行时（Express / Koa / NestJS / Fastify / 纯 Node 脚本）。
Loaded when the project runs on Node.js (Express / Koa / NestJS / Fastify / plain Node scripts).

与 `default-rules.md` 冲突时默认规则优先。

## 1. 变更范围补充

- [ ] 路由变更：路径、方法、中间件链、请求/响应形状。
- [ ] 模块：CommonJS ↔ ESM 切换、导出变化（`require` / `import`）。
- [ ] 异步：`Promise` / `async` / 事件回调、未处理的 rejection。
- [ ] 进程/运行时：Node 版本要求、worker、child_process、流（stream）。
- [ ] 配置：`.env`、`config` 模块、特性开关。
- [ ] 依赖：`package.json` 依赖与 scripts、`package-lock.json` / `pnpm-lock.yaml` / `yarn.lock`。
- [ ] 构建产物：`dist/` / `build/` 是否提交、`tsconfig` 输出变化。

## 2. 风险分类补充

| 维度 | Node.js 专属关注点 |
|---|---|
| 兼容性 | ESM/CJS 互操作、Node 版本 API 差异、模块导出形状 |
| 安全 | 鉴权中间件顺序、`eval`/`Function`、原型链污染、`child_process` 注入、依赖 CVE |
| 性能 | 阻塞事件循环、未限流、内存泄漏（闭包/监听器未清理）、流背压 |
| 迁移 | 数据库迁移（Prisma / Knex / Sequelize）、运行时版本升级 |
| 回滚 | 进程重启、PM2/容器滚动回滚、已写数据兼容 |

## 3. 验证计划补充

优先尝试以下命令并记录真实输出：

```bash
npm run typecheck   # 或 npx tsc --noEmit
npm run lint
npm test            # jest / vitest / mocha
npm run build
```

- [ ] 涉及中间件顺序：手工验证鉴权仍在最前。
- [ ] 涉及 ESM/CJS：验证 `require`/`import` 双向可用（或声明只支持一种）。
- [ ] 涉及数据库：Prisma `migrate dev` / Knex `migrate:latest` 在样本库上验证 + 回滚。
- [ ] 涉及事件循环：长任务是否放到 worker 或队列。

## 4. 证据收集补充

- `npm test` 通过/失败数 + 关键失败断言。
- `npm run build` 是否成功 + 产物大小变化。
- 依赖审计：`npm audit --omit=dev` 摘要（有高危必须进风险等级）。

## 5. CHANGE_PROOF.md 额外字段

- 影响面：受影响路由 / 模块 / 迁移 / Node 版本要求。
- 风险等级：事件循环阻塞风险、依赖 CVE、鉴权中间件顺序风险单列。
- 回滚方案：进程/容器回滚 + 迁移回滚 + 数据兼容说明。

## 6. 红线补充

- 禁止用“lint 通过”等同于“安全”。
- 任何 `eval` / `new Function` / `child_process.exec(用户输入)`，安全维度标高。
- 未处理的 `Promise` rejection / 未清理的监听器，性能维度至少标中。
- 依赖存在高危 CVE 且未升级时，必须在风险等级与人工复核项同时出现。
