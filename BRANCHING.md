# 分支策略（建议）

主要分支：

- `main`：稳定发布分支，仅从 `release` 合并；必须通过所有 CI
- `develop`：集成分支，合并已通过 Review 的 feature

临时/功能分支命名：

- `feature/<ticket>-<短名>` 例如 `feature/123-poc-card`
- `hotfix/<ticket>-<短名>`
- `release/<version>`

初始化流程（本地）示例：

```powershell
git init
git add .
git commit -m "chore: initial repo files"
git branch -M main
git checkout -b develop
git checkout -b init
```

协作流程：

- Feature 在 `feature/*` 上开发，完成后发 PR 到 `develop`。
- PR 要求：至少 1 名同组开发者 + 1 名架构/系统工程师评审（视变更风险而定）。
- 定期（如 Sprint 结束）从 `develop` 切 `release/x.y.z`，通过回归测试后合并到 `main` 并打 tag。
