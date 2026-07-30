# Python / FastAPI 补充规则 / Supplementary Rules

加载条件：项目含 `fastapi` / `flask` / `django` 依赖，或以 Python 为后端主语言。
Loaded when the project uses FastAPI / Flask / Django, or Python is the primary backend language.

与 `default-rules.md` 冲突时默认规则优先。

## 1. 变更范围补充

- [ ] 路由变更：路径、HTTP 方法、路径参数、查询参数、请求/响应模型（Pydantic）。
- [ ] 依赖注入：`Depends` 链、`Security` 鉴权依赖变化。
- [ ] 数据模型：ORM 模型（SQLAlchemy / Tortoise / Django ORM）字段、迁移文件（Alembic / Django migrations）。
- [ ] 序列化：Pydantic v1/v2 模型、`response_model`、序列化别名。
- [ ] 异步：`async def` vs 同步、阻塞调用混入事件循环。
- [ ] 配置：`settings`（pydantic-settings / dynaconf）、环境变量。
- [ ] 依赖：`requirements.txt` / `pyproject.toml` / `poetry.lock` / `uv.lock`。

## 2. 风险分类补充

| 维度 | Python/FastAPI 专属关注点 |
|---|---|
| 兼容性 | Pydantic v1↔v2、API 契约（请求/响应字段）、ORM 查询行为 |
| 安全 | 鉴权依赖缺失、SQL 拼接、`eval`/`exec`、反序列化 pickle、CORS、依赖 CVE |
| 性能 | 同步阻塞调用在 async 路由、N+1 查询、缺索引、大对象序列化 |
| 迁移 | Alembic 迁移是否可回滚（`downgrade`）、数据回填 |
| 回滚 | 迁移回滚顺序、已上线数据兼容 |

## 3. 验证计划补充

优先尝试以下命令并记录真实输出：

```bash
ruff check .            # 或 flake8
mypy .                  # 或 pyright
pytest -q               # 针对改动模块优先
alembic upgrade head --sql   # 预览迁移 SQL（不执行）
```

- [ ] 涉及迁移：本地对一份样本库执行 `upgrade` + `downgrade`，验证可逆（无法执行则标 `未执行`）。
- [ ] 涉及鉴权：补一个“未授权 → 401/403”用例。
- [ ] 涉及 Pydantic 模型变化：验证旧请求体仍能被解析（兼容性）。
- [ ] 涉及 async：确认没有在 async 路径里调用阻塞 IO。

## 4. 证据收集补充

- `pytest` 输出摘要：通过/失败/跳过数量，失败用例的断言片段。
- `mypy` 报错行数；`ruff` 违规数。
- 迁移 SQL 预览贴关键行（不要全量）。

## 5. CHANGE_PROOF.md 额外字段

- 影响面：受影响路由 / 模型 / 迁移文件。
- 风险等级：数据迁移风险、鉴权风险单列。
- 回滚方案：`alembic downgrade -1` + 数据回填步骤 + 回滚后验证。

## 6. 红线补充

- 禁止把“mypy 通过”等同于“运行时安全”。
- 任何 SQL 拼接或用户输入进 `eval`/`exec`，安全维度必须标高。
- 迁移必须在“可逆性”上明确：能 `downgrade` 还是不可逆。
- 鉴权依赖从某路由移除时，必须显式确认该路由是否应公开。
