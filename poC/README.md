# PoC：最小战斗引擎

说明：此目录包含一个非常小的、可测试的战斗结算 PoC，用以验证游戏规则与 CI 流程。

快速运行：

```powershell
cd poC
python -m pip install -r ..\requirements.txt
pytest -q

# 运行服务（本地调试）
python -m uvicorn poC.server:app --reload --port 8000
```
