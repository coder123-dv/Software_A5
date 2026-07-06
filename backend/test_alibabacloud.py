from openai import OpenAI
import traceback

# 直接填你的配置
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
API_KEY = "sk-aadd464edd5048a0a0e82c75f7f99135"
MODEL = "qwen-turbo"

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=30
)

try:
    print("正在调用模型...")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": "你好，介绍一下灵山胜境"}]
    )
    print("✅ 调用成功！模型返回：")
    print(response.choices[0].message.content)
except Exception as e:
    print("❌ 调用失败：")
    print(f"错误类型: {type(e).__name__}")
    print(f"错误信息: {e}")
    traceback.print_exc()