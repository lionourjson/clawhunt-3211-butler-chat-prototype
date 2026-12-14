# 会员空间平台 · 管家对话原型（pages/butler/chat）

会员小程序管家对话页（`pages/butler/chat`）的可点击静态 HTML 原型与交互说明文档，用于验证快捷问题、知识卡片、运营推荐卡片、个性化复核队列、价格咨询转业务员、转人工及异常状态流转。

## 目录结构

- `index.html`：单文件可点击静态原型（零外部依赖与第三方 SDK，支持顶部工具栏与 `?state=` 参数切换状态）
- `docs/interaction_spec.md`：完整交互说明与业务流转规则文档
- `screenshots/`：6 个核心状态的高保真截图（`welcome_6_questions.png`、`review_queue.png`、`price_handoff.png`、`send_failed.png`、`handoff_done.png`、`network_error.png`）
- `tests/test_butler_chat.py`：验收标准自动化校验测试

## 运行方式

在仓库根目录启动任意静态文件服务器即可在浏览器体验：

```bash
python -m http.server 8080
```

打开 `index.html` 后可通过顶部工具栏或 URL 参数 `?state=` 切换状态：
- `?state=welcome`：首次空态（欢迎语 + 6 个快捷问题）
- `?state=sending`：消息发送中
- `?state=send_failed`：发送失败重发
- `?state=review`：复核中（个性化问题进入复核队列，无 AI 直接回复气泡）
- `?state=price_handoff`：价格/租金/费用问题转业务员（不含任何金额）
- `?state=handoff`：已转人工（含非工作时间预计回复时间）
- `?state=network_error`：网络异常

## 接口对接点（Mock / 接口桩）

- `POST /api/v1/butler/messages`：提交会员消息，返回标准知识卡片、推荐位、复核队列状态或转人工工单。
- `GET /api/v1/butler/quick-questions`：拉取当前租户配置的 6 个快捷问题。
- `POST /api/v1/butler/handoff`：发起转人工并记录工作时间外预计回复时间。

## 测试与结果

执行命令：

```bash
python -m pytest -v
```

测试输出：

```text
collected 8 items

tests/test_butler_chat.py::test_required_files_exist PASSED              [ 12%]
tests/test_butler_chat.py::test_header_and_core_components PASSED        [ 25%]
tests/test_butler_chat.py::test_acceptance_1_welcome_and_6_quick_questions PASSED [ 37%]
tests/test_butler_chat.py::test_acceptance_2_personalized_review_no_ai_reply PASSED [ 50%]
tests/test_butler_chat.py::test_acceptance_3_price_handoff_no_money_amount PASSED [ 62%]
tests/test_butler_chat.py::test_acceptance_4_all_required_states_present PASSED [ 75%]
tests/test_butler_chat.py::test_no_external_sdks_or_local_paths PASSED   [ 87%]
tests/test_butler_chat.py::test_screenshots_exist_valid_and_distinct PASSED [100%]

============================== 8 passed in 0.15s ==============================
```
