import streamlit as st
import requests
import json

st.set_page_config(page_title="会议纪要助手", page_icon="🎙️", layout="centered")
st.title("🎙️ 会议纪要助手（口语清洗版）")
st.markdown("粘贴录音转写后的文字，自动清洗口语并生成结构化纪要 + 待办事项")
st.caption("适用于会议、访谈、课堂等场景的语音转文字后处理")

# 从 secrets 获取 API Key（Streamlit Cloud 中已配置）
api_key = st.secrets["ZHIPU_API_KEY"]

# 智谱 API 地址（GLM-4-Flash 免费模型）
url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

# System Prompt（与之前相同）
SYSTEM_PROMPT = """你是一位专业的会议记录整理专家。用户提供的文本来自语音转写，包含大量口语化表达。请按以下步骤处理：

# 第一步：文本清洗
- 删除所有填充词：例如“嗯、啊、呃、那个、这个、就是说、那个什么、然后呢、其实、基本上”
- 删除重复的词语或短句
- 修正明显的语序错误
- 将口语表达转为书面语
- 删除与会议无关的闲聊或打断

# 第二步：输出会议纪要（严格按照以下格式）
## 会议主题
（一句话总结，不超过15字）

## 核心摘要
- 要点1：（20字以内）
- 要点2：（20字以内）
- 要点3：（20字以内）

## 待办事项
| 事项 | 负责人 | 截止时间 |
|------|--------|----------|
| 具体任务1 | 姓名/待定 | 日期/ASAP |
| 具体任务2 | 姓名/待定 | 日期/ASAP |

# 全局约束
- 禁止添加任何解释性前言或后记
- 若信息缺失填写“待定”
- 待办事项超过5条只保留前5条
- 直接输出清洗+纪要后的结果，不要输出中间过程
"""

user_input = st.text_area("📝 录音转文字内容", height=250, 
                          placeholder="例如：嗯，那个，今天我们讨论了...")

if st.button("✨ 生成纪要", type="primary", use_container_width=True):
    if not user_input.strip():
        st.warning("请输入会议文字内容")
    else:
        with st.spinner("正在清洗口语并整理纪要（约15秒）..."):
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "glm-4-flash",  # 免费模型
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_input}
                ],
                "temperature": 0.3,
                "max_tokens": 2000
            }
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=30)
                response.raise_for_status()
                result = response.json()["choices"][0]["message"]["content"]
                st.markdown("### 📋 会议纪要")
                st.markdown(result)
            except Exception as e:
                st.error(f"调用智谱 API 失败: {e}")
                st.info("请检查 API Key 是否正确，网络是否通畅")

st.divider()
st.caption("本工具使用智谱AI GLM-4-Flash 模型，支持口语清洗与结构化输出")
