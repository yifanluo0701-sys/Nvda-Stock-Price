"""
Entry point script for the NVDA investor agents.

Usage (in your virtual environment):

    python investor_agent.py

This will:
- Load DeepSeek API settings from .env
- Run the two-agent crew:
  - 调研员: 调研英伟达最新财报与技术/新闻进展
  - 策略师: 判断利好/利空/中性，并给出简短建议
- Print the final conclusion to the console.
"""

from deepseek_brain import run_nvda_brain


def main() -> None:
    print("=== AI Investor — NVDA 双角色协作 ===")
    result = run_nvda_brain()
    print("\n=== 最终结论 ===\n")
    print(result)


if __name__ == "__main__":
    main()

