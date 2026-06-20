# PR 草稿：为仓库添加 CI lint/type/coverage 工作流

## 概要

本 PR 添加并配置了以下内容：

- GitHub Actions CI：运行 `ruff`（lint）、`mypy`（type check）、`pytest`（带 coverage 门禁，阈值 80%）。
- 项目依赖更新：在 `requirements.txt` 中加入 `ruff`, `mypy`, `pytest-cov`, `fastapi`, `uvicorn`, `httpx`。
- `pyproject.toml`：配置 `ruff` 与 `mypy`。
- 增加 PoC 服务 (`poC/server.py`) 与集成测试 (`poC/tests/test_api.py`)（已通过本地测试）。

## 变更点清单

- `.github/workflows/ci.yml`：CI 流程拓展
- `pyproject.toml`：工具配置
- `requirements.txt`：新增依赖
- `poC/`：PoC 服务、引擎与测试
- `DESIGN_FULL.md`：详细设计文档

## 测试

- 本地已通过：`pytest --cov=poC --cov-fail-under=80`（6 个测试通过，覆盖率 ~87%）
- 本地 lint: `ruff check .`（通过，配置警告可忽略）
- 本地 type check: `mypy .`（通过）

## 影响与回滚

- CI 配置为安全性非破坏式，若需回滚只需移除 `.github/workflows/ci.yml` 的相关步骤并恢复 `requirements.txt`。

## 评审要点

- 是否接受 coverage 阈值 `80%`？建议 PoC 阈值设低，线下再提升。
- `pyproject.toml` 中 `ruff` 的配置是否需要迁移到 `tool.ruff.lint.*`（当前只是警告）。

## 关联 Issue

- N/A

请审阅并建议是否合并到 `develop` 分支（或直接合并到 `main` 视团队流程而定）。
