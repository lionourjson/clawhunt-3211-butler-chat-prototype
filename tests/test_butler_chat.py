import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
SPEC_MD = ROOT / "docs" / "interaction_spec.md"
SCREENSHOTS_DIR = ROOT / "screenshots"

EXPECTED_SCREENSHOTS = [
    "welcome_6_questions.png",
    "review_queue.png",
    "price_handoff.png",
    "send_failed.png",
    "handoff_done.png",
    "network_error.png",
]


def test_required_files_exist():
    assert INDEX_HTML.is_file(), "index.html 不存在"
    assert SPEC_MD.is_file(), "docs/interaction_spec.md 不存在"


def test_header_and_core_components():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "pages/butler/chat" in html
    assert "AI 生成内容仅供参考" in html
    assert "转人工" in html
    assert "语音输入" in html
    assert "查看详情" in html
    # 三种气泡样式类
    assert "msg-bubble butler" in html
    assert "msg-bubble member" in html
    assert "msg-system" in html
    # 知识卡片与推荐卡片（不展示自动打分）
    assert "knowledge-card" in html
    assert "recommend-card" in html
    assert "自动打分" not in html or "不展示" in html


def test_acceptance_1_welcome_and_6_quick_questions():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "会议室怎么订" in html
    assert "本周有什么活动" in html
    assert "我想找做跨境电商的企业" in html
    assert "工位与打印服务怎么用" in html
    assert "访客如何预约入园" in html
    assert "VIP 会员有哪些专属权益" in html
    # 恰好 6 个快捷问题条目
    q_ids = re.findall(r'id:\s*"q\d+"', html)
    assert len(q_ids) == 6, f"快捷问题数量应为 6，实际为 {len(q_ids)}"


def test_acceptance_2_personalized_review_no_ai_reply():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "管家正在确认，员工审核后回复你" in html
    # 提取 review 分支代码块，确认其后没有调用 createButlerRow
    match = re.search(
        r'else if \(state === "review"\)\s*\{(?P<body>.*?)\}\s*else if \(state === "price_handoff"\)',
        html,
        re.S,
    )
    assert match is not None, "未找到 review 状态分支"
    body = match.group("body")
    assert "管家正在确认，员工审核后回复你" in body
    # 确认通知之后没有 AI 管家回复气泡
    after_notice = body.split("管家正在确认，员工审核后回复你", 1)[1]
    assert "createButlerRow" not in after_notice, "复核提示之后不得出现 AI 生成的管家回复气泡"


def test_acceptance_3_price_handoff_no_money_amount():
    html = INDEX_HTML.read_text(encoding="utf-8")
    match = re.search(
        r'else if \(state === "price_handoff"\)\s*\{(?P<body>.*?)\}\s*else if \(state === "handoff"\)',
        html,
        re.S,
    )
    assert match is not None, "未找到 price_handoff 状态分支"
    body = match.group("body")
    assert "已为你转给专属业务员" in body
    # 确认价格问题回复中不含任何金额符号或数字金额
    reply_match = re.search(r'createButlerRow\(\s*"([^"]+)"', body)
    assert reply_match is not None
    reply_text = reply_match.group(1)
    assert not re.search(r"[\d¥￥$]|元|块|万", reply_text), f"价格回复中不得包含金额: {reply_text}"


def test_acceptance_4_all_required_states_present():
    html = INDEX_HTML.read_text(encoding="utf-8")
    for state in ["welcome", "sending", "send_failed", "review", "price_handoff", "handoff", "network_error"]:
        assert f'data-state="{state}"' in html, f"缺少状态切换按钮: {state}"
    assert "发送失败，点击重发" in html
    assert "网络连接异常" in html
    assert "非工作时间" in html


def test_no_external_sdks_or_local_paths():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "http://" not in html and "https://" not in html, "不得引入外部链接或境外第三方 SDK"
    assert "D:\\" not in html and "C:\\" not in html


def test_screenshots_exist_valid_and_distinct():
    md5s = set()
    for name in EXPECTED_SCREENSHOTS:
        path = SCREENSHOTS_DIR / name
        assert path.is_file(), f"缺少截图文件: {name}"
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", f"非有效 PNG 文件: {name}"
        assert len(data) > 10_000, f"截图文件过小: {name}"
        md5s.add(hashlib.md5(data).hexdigest())
    assert len(md5s) == len(EXPECTED_SCREENSHOTS), "存在重复内容的截图"
