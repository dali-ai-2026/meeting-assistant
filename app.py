import streamlit as st
from zhipuai import ZhipuAI

# 页面配置
st.set_page_config(page_title="会议纪要助手", page_icon="🎙️", layout="centered")

# 标题和说明
st.title("🎙️ 会议纪要助手（口语清洗版）")
st.markdown("粘贴录音转写后的文字，自动清洗口语并生成结构化纪要 + 待办事项")
st.caption("适用于会议、访谈、课堂等场景的语音转文字后处理")

# 获取 API Key（优先从 secrets 读取，方便部署）
api_key = st.secrets.get("ZHIPU_API_KEY")
if not api_key:
    # 本地开发时可以临时输入（仅用于测试，不要提交到公开仓库）
    api_key = st.text_input("请输入你的智谱 API Key", type="password")
    if not api_key:
        st.warning("请提供智谱 API Key 以继续")
        st.stop()

# 完整的 System Prompt（已包含清洗+纪要输出）
SYSTEM_PROMPT = """你是一位专业的会议记录整理专家。用户提供的文本来自语音转写，包含大量口语化表达。请按以下步骤处理：

# 第一步：文本清洗
- 删除所有填充词：例如“嗯、啊、呃、那个、这个、就是说、那个什么、然后呢、其实、基本上”
- 删除重复的词语或短句（如“我们要我们要” → “我们要”）
- 修正明显的语序错误（在不改变原意的前提下）
- 将口语表达转为书面语（例如“这个功能得赶紧弄” → “该功能需要优先完成”）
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
- 直接输出清洗+纪要后的结果，不要输出“第一步清洗结果”这样的中间过程
"""

# 用户输入区域
user_input = st.text_area(
    "📝 录音转文字内容",
    height=250,
    placeholder="例如：嗯，那个，今天我们讨论了...",
    help="请粘贴由录音转写工具输出的原始文本，包含口语化表达也没关系"
)

# 生成按钮
if st.button("✨ 生成纪要", type="primary", use_container_width=True):
    if not user_input.strip():
        st.warning("请输入会议文字内容")
    else:
        with st.spinner("正在清洗口语并整理纪要（约15秒）..."):
            try:
                client = ZhipuAI(api_key=api_key)
                response = client.chat.completions.create(
                    model="glm-4-flash",          # 免费且快速
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_input}
                    ],
                    temperature=0.3,
                    max_tokens=2000,
                )
                result = response.choices[0].message.content
                st.markdown("### 📋 会议纪要")
                st.markdown(result)
            except Exception as e:
                st.error(f"调用智谱 API 失败: {e}")
                st.info("请检查 API Key 是否正确，网络是否通畅")

# 页脚
st.divider()
st.caption("本工具使用智谱AI GLM-4-Flash 模型，支持口语清洗与结构化输出")