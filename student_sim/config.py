# student_sim/config.py
import os

# API credentials should be provided through environment variables.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
API_BASE = os.getenv("OPENAI_API_BASE", "https://cloud.infini-ai.com/maas/v1")

# 默认模型
MODEL_NAME = os.getenv("STUDENT_SIM_MODEL", "deepseek-v3.2")
MODEL_NAME2 = os.getenv("STUDENT_SIM_MODEL2", "qwen3-8b")

TEMPERATURE = float(os.getenv("STUDENT_SIM_TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.getenv("STUDENT_SIM_MAX_TOKENS", "4096"))
