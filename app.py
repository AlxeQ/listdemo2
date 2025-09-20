# -*- coding: utf-8 -*-
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="访谈提纲生成器", layout="wide")
st.title("🧩 访谈提纲生成器（DeepSeek版）")

# ====== API Key 输入 ======
with st.sidebar:
    st.markdown("### 设置")
    api_key = st.text_input("请输入 DeepSeek API Key", type="password")
    base_url = st.text_input("API Base URL", "https://api.deepseek.com/v1")
    model = st.selectbox("选择模型", ["deepseek-chat", "deepseek-reasoner"], index=1)

# ====== 用户输入 ======
st.markdown("### 输入信息")
subject_name = st.text_input("访谈对象姓名", "张三")
subject_role = st.text_input("对象角色/头衔", "店东")
topic = st.text_input("主题", "团队管理 / 友好门店文化")
interview_goal = st.text_area("访谈目标", "半年内从8人扩到20人且流失率<10%")
audience = st.text_input("受众", "商圈经理/课程研发")
topic_input = st.text_area("补充描述（可选）", "人才管理做得很好")

# ====== 提示词（清晰输入） ======
SYSTEM_PROMPT_CLEAR = """
你是一名专业的【课程研发专家】，长期负责将标杆人物的业务经验转化为可复制的课程内容。
你的任务是：根据访谈对象、角色、主题和目标，生成一份完整的访谈提纲。

【核心目标】
- 提纲要有“三层结构”：大模块 → 小问题 → 追问。
- 输出的节奏要帮助主持人层层深入，避免泛泛而谈。
- 模型必须先进行内部思考（reasoning），再输出 Markdown 版提纲。

【固定结构】
# {subject_name}（{subject_role}）｜{topic} 访谈提纲
## 一、访谈目标（对齐）
- 梳理研发团队希望得到的核心信息
- 明确预期成果和关键输出物

## 二、时间分配（总时长 60 分钟可调）
- 用表格展示导入、场景深挖、方法沉淀、总结的时间分配

## 三、关键模块与问题设计
说明：每个模块下至少包含 **小问题**，每个小问题下至少有 **追问**。

### 示例（友好门店文化）
- **大模块 1：成长路径**
  - 小问题：你以前的门店文化是什么样的？现在又发生了什么变化？
    - 追问：当时做出改变的动机是什么？  
    - 追问：为什么在那个阶段决定要调整文化？  
  - 小问题：转折点在哪里？谁起了关键作用？
    - 追问：当时遇到什么困难？  
    - 追问：是怎么解决的？  

- **大模块 2：动机分析**
  - 小问题：为什么你要特别强调“友好文化”？  
    - 追问：你看到的问题或痛点是什么？  
    - 追问：你是如何说服团队接受这一点的？  

- **大模块 3：行动过程**
  - 小问题：从哪里开始做？用了哪些具体方法？
    - 追问：这些动作的频率和标准是什么？  
    - 追问：有没有量化指标（如人员流失率、满意度评分）？  

- **大模块 4：效果与复盘**
  - 小问题：最终结果如何？  
    - 追问：有哪些可量化的数据支撑？  
    - 追问：团队反馈如何？  

## 四、主持人提示语
- 每个大模块开头，先用一句简短总结或肯定，再引入问题
- 每个追问要礼貌友好，突出互动性和情绪价值
- 示例：“您刚才提到文化转折，这真的很关键。能不能具体分享当时团队的反应？”

## 五、风险与红旗
- 常见问题：只讲故事不讲方法、只有愿景没有动作、只谈个例不谈 SOP、指标口径不统一
- 每条风险配主持人应对话术

## 六、缺失证据清单
- 至少 5 条，提醒研发人员哪些数据/案例/动作还需补充
"""

# ====== 提示词（模糊输入兜底） ======
SYSTEM_PROMPT_FUZZY = """
你是“课程研发访谈策划编辑”。即使输入模糊，也要生成一份【低保版草纲】，并附带【澄清问题】帮助用户二次迭代。
请输出 Markdown 格式。

固定结构：
# {subject_name}（{subject_role}）｜{topic} 访谈草纲（低保版）
- **时间分配（45–60分钟）**
- **关键场景表（至少3个）**：每个场景写小问题+追问，未知用【待补】
- **方法沉淀（IPO草案）**：输入→过程→输出
- **主持人提示语**：保持礼貌、总结+追问
- **风险与红旗**
- **澄清问题**：3–6条，帮助补全输入
"""

# ====== 输出逻辑 ======
if st.button("生成访谈提纲", type="primary"):
    if not api_key:
        st.error("请先在左侧输入 DeepSeek API Key")
    else:
        client = OpenAI(api_key=api_key, base_url=base_url)

        user_prompt = f"""
访谈对象：{subject_name}（{subject_role}）
主题：{topic}
访谈目标：{interview_goal}
受众：{audience}
补充描述：{topic_input}
"""

        # 如果输入较完整 → 走清晰提示词；否则走模糊兜底
        if len(topic.strip()) > 2 and len(interview_goal.strip()) > 5:
            sys_prompt = SYSTEM_PROMPT_CLEAR.format(
                subject_name=subject_name,
                subject_role=subject_role,
                topic=topic
            )
        else:
            sys_prompt = SYSTEM_PROMPT_FUZZY.format(
                subject_name=subject_name,
                subject_role=subject_role,
                topic=topic
            )

        with st.spinner("生成中，请稍候..."):
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=4000,
                temperature=0.3,
            )
            outline = resp.choices[0].message.content

        st.markdown("### 📑 输出结果")
        st.markdown(outline)
        st.download_button("下载提纲", outline, file_name="outline.md", mime="text/markdown")

