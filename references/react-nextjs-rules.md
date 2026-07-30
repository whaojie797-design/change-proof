# React / Next.js 补充规则 / Supplementary Rules

加载条件：项目含 `react` / `next` / `remix` 依赖，或存在 `.tsx`/`.jsx` 且使用 React 生态。
Loaded when the project depends on React / Next.js / Remix, or uses `.tsx`/`.jsx` in a React stack.

与 `default-rules.md` 冲突时默认规则优先。

## 1. 变更范围补充

- [ ] 组件变更：props（新增/删除/改类型/改默认值）、children 契约、ref 暴露。
- [ ] Hooks 变更：自定义 Hook 签名、依赖数组、调用顺序（Hook 规则）。
- [ ] 状态管理：Context、store（Redux/Zustand/Jotai）的 action 与 selector。
- [ ] 路由：`app/` 或 `pages/` 路由新增/删除/重定向、动态参数、middleware。
- [ ] 样式：CSS Modules / Tailwind class / styled-components 的公共 token 变化。
- [ ] 数据获取：`getServerSideProps` / `getStaticProps` / RSC `fetch` / `loader` 行为变化。
- [ ] 元数据：`metadata` / `head` / SEO 字段。

## 2. 风险分类补充

| 维度 | React/Next 专属关注点 |
|---|---|
| 兼容性 | props 删除/改名、默认值变化、SSR vs CSR 行为差异、Hydration 不一致 |
| 安全 | `dangerouslySetInnerHTML`、用户输入渲染、CSP、Next middleware 鉴权绕过 |
| 性能 | 重渲染（缺 memo/selector）、bundle 体积、图片/字体加载、RSC 边界 |
| 迁移 | App Router ↔ Pages Router、数据获取方式切换 |
| 回滚 | 静态资源缓存（CDN/Service Worker）、ISR 重新生成 |

## 3. 验证计划补充

优先尝试以下命令并记录真实输出（不可运行则标 `未执行`）：

```bash
pnpm typecheck     # 或 npx tsc --noEmit
pnpm lint
pnpm build         # next build
pnpm test          # vitest / jest
```

- [ ] 涉及 SSR/CSR 的改动：手工验证 hydration 无 warning。
- [ ] 涉及路由：验证新旧路径都可达（301/302 行为符合预期）。
- [ ] 涉及 props 变化：确认所有调用点已更新（用类型检查兜底，但类型检查通过 ≠ 运行时正确）。
- [ ] 视觉改动：手工截图或 Storybook 对比（无法自动则标 `未执行`）。

## 4. 证据收集补充

- `next build` 输出里关注：路由大小、First Load JS、是否生成静态页。
- 类型检查 / lint 的退出码必须如实记录。
- Storybook / Playwright 若未配置，标 `未执行`，不要假装跑了。

## 5. CHANGE_PROOF.md 额外字段（写入对应章节）

- 影响面：受影响路由 / 组件 / 页面清单。
- 风险等级：Hydration 风险、Bundle 体积变化、SSR 行为变化单列。
- 回滚方案：CDN/Service Worker 缓存失效说明。

## 6. 红线补充

- 禁止用“TypeScript 通过”等同于“运行时安全”。类型只覆盖一部分风险。
- 禁止隐瞒 hydration warning / console error。
- `dangerouslySetInnerHTML` 或任何用户输入直渲染必须在安全维度标高。
