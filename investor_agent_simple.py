"""
Simple two-role NVDA investor agent using DeepSeek HTTP API directly.

No crewAI / LangChain dependency: just `requests` + `python-dotenv`.

Usage (from project root):

    py investor_agent_simple.py

Make sure .env contains:

    DEEPSEEK_API_KEY=sk-...
"""

import os
from textwrap import dedent

import requests

try:
    # Optional: available本地通过 .env 读取
    from dotenv import load_dotenv
except Exception:  # python-dotenv 未安装时兜底
    def load_dotenv(*args, **kwargs):  # type: ignore[override]
        return False


API_BASE = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


def _get_deepseek_api_key() -> str:
    """优先从环境变量 / Streamlit secrets 里拿 API Key。"""
    load_dotenv()
    api_key = os.getenv("DEEPSEEK_API_KEY") or ""
    if not api_key:
        # 在 Streamlit Cloud 上优先尝试 secrets
        try:
            import streamlit as st  # type: ignore

            api_key = st.secrets.get("DEEPSEEK_API_KEY", "")  # type: ignore[arg-type]
        except Exception:
            pass
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY not set. "
            "本地请在 .env 中配置，部署到 Streamlit Cloud 时请在 Secrets 中配置 DEEPSEEK_API_KEY。"
        )
    return api_key


def call_deepseek(system_prompt: str, user_prompt: str) -> str:
    api_key = _get_deepseek_api_key()
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY not set. Please add it to your .env file."
        )

    url = f"{API_BASE.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def run_nvda_agents() -> str:
    # 角色 1：调研员
    researcher_system = dedent(
        """
        你是一个专门盯半导体与 AI 硬件公司的 Sell-side 分析师，
        熟悉英伟达（NVDA）的业务结构、数据中心 GPU、游戏业务以及汽车与边缘业务。
        你偏向“列事实和数据”，不过度解读，只给出客观信息。
        """
    ).strip()

    researcher_user = dedent(
        """
        请你作为“调研员”，完成以下任务：

        1. 调研英伟达（NVDA）最近一份已公布的财报（最新季度或年度），
           关注：营收同比/环比、数据中心业务增速、游戏业务表现、毛利率、公司给出的下一季度/全年的指引。
        2. 调研最近 1–2 个月内与英伟达相关的重要技术进展或新闻：
           - 新 GPU / 平台发布（例如 Hopper / Blackwell / 推理相关产品）
           - 与大型云厂商或重要客户的新合作
           - 与 AI 生态（如 CUDA、软件栈）有关的重要变化
        3. 用要点列出 3–7 条“最关键”的信息，并尽量给出时间（大致月份）和大概数字区间（如果公开）。

        输出格式（请严格使用此结构）：
        - 财报要点：
          1. ...
          2. ...
        - 技术/新闻要点：
          1. ...
          2. ...
        """
    ).strip()

    research_summary = call_deepseek(researcher_system, researcher_user)

    # 角色 2：策略师
    strategist_system = dedent(
        """
        你是一个专门看 AI 赛道和半导体的 Buy-side 策略师，
        关注：数据中心增长趋势、毛利率/指引、CapEx 周期、生态护城河和潜在监管风险。
        你不复述大量细节，而是给出清晰的偏多/偏空判断和操作建议。
        """
    ).strip()

    strategist_user = dedent(
        f"""
        以下是调研员整理的关于英伟达（NVDA）的“财报要点 + 技术/新闻要点”：

        --- 调研员摘要开始 ---
        {research_summary}
        --- 调研员摘要结束 ---

        请你作为“策略师”，完成以下工作：

        1. 判断这些信息整体上对英伟达股价是【偏利好】、【偏利空】还是【中性】。
        2. 说明你做出该判断的 2–4 个关键理由。
        3. 给出一段给普通投资者看的简短建议（不超过 150 字），
           内容包括当前态度（如：逢回调布局 / 谨慎观望 / 减持）、大致持有周期假设，
           以及 1–2 个需要持续跟踪的风险点。

        输出格式（请严格使用此结构）：
        - 结论：利好 / 利空 / 中性（选一个，并可加 1 句简短解释）
        - 关键理由：
          1. ...
          2. ...
          3. ...
        - 建议（给普通投资者的一段话）：
          ...
        """
    ).strip()

    final = call_deepseek(strategist_system, strategist_user)
    return final


def main() -> None:
    print("=== AI Investor — NVDA 双角色协作（简化 HTTP 版） ===")
    try:
        result = run_nvda_agents()
    except Exception as e:
        print(f"调用 DeepSeek API 时出错: {e}")
        return

    print("\n=== 最终结论 ===\n")
    print(result)


if __name__ == "__main__":
    main()

