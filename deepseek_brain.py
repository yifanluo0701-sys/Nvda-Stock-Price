import os
from textwrap import dedent

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI


def build_llm() -> ChatOpenAI:
    """Configure DeepSeek as the shared 'brain', using .env variables."""
    load_dotenv()

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY not found in environment. "
            "Create a .env file with:\nDEEPSEEK_API_KEY=your_key_here"
        )

    base_url = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    return ChatOpenAI(
        api_key=api_key,
        base_url=base_url,
        model=model,
        temperature=0.4,
    )


def build_crew() -> Crew:
    llm = build_llm()

    researcher = Agent(
        role="调研员",
        goal="获取关于英伟达（NVDA）最新的财报与关键技术进展信息，并给出清晰要点总结。",
        backstory=dedent(
            """
            你是一个专门盯半导体与 AI 硬件公司的 Sell-side 分析师，
            熟悉英伟达的业务结构、数据中心 GPU、游戏业务以及汽车与边缘业务。
            你偏向“列事实和数据”，不过度解读，只给出客观信息。
            """
        ).strip(),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    strategist = Agent(
        role="策略师",
        goal="根据调研员的信息，判断对英伟达股价是利好、利空还是中性，并给出简短可执行建议。",
        backstory=dedent(
            """
            你是一个专门看 AI 赛道和半导体的 Buy-side 策略师，
            关注：数据中心增长趋势、毛利率/指引、CapEx 周期、生态护城河和潜在监管风险。
            你不复述大量细节，而是给出清晰的偏多/偏空判断和操作建议。
            """
        ).strip(),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    research_task = Task(
        description=dedent(
            """
            1. 调研英伟达（NVDA）最近一份已公布的财报（最新季度或年度），
               关注：营收同比/环比、数据中心业务增速、游戏业务表现、毛利率、公司给出的下一季度/全年的指引。
            2. 调研最近 1–2 个月内与英伟达相关的重要技术进展或新闻：
               - 新 GPU / 平台发布（例如 Hopper / Blackwell / 推理相关产品）
               - 与大型云厂商或重要客户的新合作
               - 与 AI 生态（如 CUDA、软件栈）有关的重要变化
            3. 用要点列出 3–7 条“最关键”的信息，并尽量给出时间（大致月份）和大概数字区间（如果公开）。

            输出格式：
            - 财报要点（条目列表）
            - 技术/新闻要点（条目列表）
            """
        ).strip(),
        agent=researcher,
        expected_output="一段针对 NVDA 的最新财报与技术进展要点总结（中文，条目列表）。",
    )

    strategy_task = Task(
        description=dedent(
            """
            基于调研员刚才提供的“财报要点 + 技术/新闻要点”，
            完成以下工作：

            1. 判断这些信息整体上对英伟达股价是【偏利好】、【偏利空】还是【中性】。
            2. 说明你做出该判断的 2–4 个关键理由（例如：数据中心增速超预期、指引保守、估值消化节奏等）。
            3. 给出一段给普通投资者看的简短建议（不超过 150 字），
               内容包括当前态度（如：逢回调布局 / 谨慎观望 / 减持）、大致持有周期假设，
               以及 1–2 个需要持续跟踪的风险点。

            输出格式（严格按此结构输出）：

            - 结论：利好 / 利空 / 中性（选一个，并可加 1 句简短解释）
            - 关键理由：
              1. ...
              2. ...
              3. ...
            - 建议（给普通投资者的一段话）：
              ...
            """
        ).strip(),
        agent=strategist,
        context=[research_task],
        expected_output="清晰给出利好/利空/中性的结论，并附一段简短投资建议（中文）。",
    )

    crew = Crew(
        agents=[researcher, strategist],
        tasks=[research_task, strategy_task],
        process=Process.sequential,
        verbose=True,
    )
    return crew


def run_nvda_brain() -> str:
    crew = build_crew()
    result = crew.kickoff()
    return str(result)


def main() -> None:
    print("=== NVDA DeepSeek Brain: Researcher + Strategist ===")
    final = run_nvda_brain()
    print("\n=== 最终结论 ===\n")
    print(final)


if __name__ == "__main__":
    main()

