from app.config import settings

print("=== 当前读取到的配置 ===")
print(f"LLM_BASE_URL: {settings.LLM_BASE_URL}")
print(f"LLM_API_KEY: {settings.LLM_API_KEY[:10]}****")
print(f"LLM_MODEL: {settings.LLM_MODEL}")