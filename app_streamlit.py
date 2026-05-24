import re
import os
import requests
import streamlit as st

# ==========================================
# 1. إعدادات الواجهة والمظهر بالألوان الفخمة الجديدة
# ==========================================
st.set_page_config(
    page_title="دليلك - المستشار الأكاديمي الذكي",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# تطبيق الـ Modern UI الجديد المبني على توجيهاتكِ الفنية الدقيقة
st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        /* إخفاء القائمة الجانبية بالكامل */
        [data-testid="stSidebar"] {
            display: none !important;
        }
        /* تطبيق الاتجاه والنظام الشامل والخط الفخم */
        * {
            direction: rtl;
            font-family: 'IBM Plex Sans Arabic', sans-serif !important;
        }
        /* ضبط مسافات الحاوية العليا */
        .block-container {
            padding-top: 3rem !important;
        }
        /* تعديل الخلفية العامة الداكنة الفخمة ونوع الخط */
        html, body, [data-testid="stAppViewContainer"] {
            background-color: #242526 !important;
        }
        /* تنسيق الأقسام المحدث - بدون خط عمودي مائل وموسط */
        .section-title {
            color: #E4E6EB;
            font-size: 28px;
            font-weight: 700;
            margin-top: 40px;
            margin-bottom: 25px;
            text-align: center;
            letter-spacing: -0.5px;
        }
        /* تحسين صندوق إدخال النصوص (الخلفية والكتابة متناسقة مع الثيم الداكن) */
        .stTextInput input {
            border: 2px solid #3a869b !important;
            border-radius: 12px !important;
            padding: 14px !important;
            font-size: 16px;
            color: #FFFFFF !important;
            background-color: #3a3b3c !important;
        }
        /* تنسيق زر السهم التركوازي الفخم الموزون */
        .stButton>button {
            background-color: #3a869b !important;
            color: white !important;
            border-radius: 12px !important;
            padding: 10px 0px !important;
            font-size: 22px !important;
            font-weight: bold !important;
            border: none !important;
            width: 100% !important;
            margin-top: 28px !important;
            transition: background-color 0.3s;
        }
        .stButton>button:hover {
            background-color: #174b5c !important;
            color: white !important;
        }
        /* تنسيق الخط الفاصل التركوازي المنسق والقصير */
        .custom-divider {
            border-top: 3px solid #3a869b;
            width: 25%;
            margin: 25px auto 45px auto;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. إعدادات الـ API الخاصة بـ OpenAI (ChatGPT)
# ==========================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")OPENAI_MODEL = "gpt-4o-mini"
IMAMU_RULES_URL = "https://units.imamu.edu.sa/deanships/ADMISSION/Pages/plans.aspx"


# ==========================================
# 3. محرك الـ RAG لقراءة ملفات الـ TXT
# ==========================================
def load_and_split_txt_to_chunks(folder_path, chunk_size=500):
    chunks = []
    if os.path.exists(folder_path):
        for file_name in os.listdir(folder_path):
            if file_name.endswith(".txt"):
                file_path = os.path.join(folder_path, file_name)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        text = f.read()

                    if text.strip():
                        cleaned_text = re.sub(r'\s+', ' ', text).strip()
                        words = cleaned_text.split()

                        for i in range(0, len(words), chunk_size - 60):
                            chunk_content = " ".join(words[i:i + chunk_size])
                            chunks.append({
                                "file_name": file_name,
                                "content": chunk_content
                            })
                except:
                    pass
    return chunks


def find_relevant_chunks(question, chunks, num_results=8):
    relevant = []
    if not question:
        return []

    keywords = [word.strip() for word in re.split(r'\s+|_|\?|¿', question) if len(word) > 2]
    if not keywords:
        return []

    for chunk in chunks:
        score = 0
        for kw in keywords:
            if re.search(re.escape(kw[:5]), chunk["content"], re.IGNORECASE):
                score += 2
            if kw in chunk["content"]:
                score += 3
        if score > 0:
            relevant.append((score, chunk))

    relevant.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in relevant[:num_results]]


# تحميل اللوائح النصية من مجلد rules
folder_path = "rules"
all_chunks = load_and_split_txt_to_chunks(folder_path)

# ==========================================
# 4. الهيدر الفخم والمحدث للتطبيق
# ==========================================
st.markdown("""
    <div style="text-align: center; margin-bottom: 10px;">
        <h1 style="color: #5BC0DE; margin: 0; font-size: 52px; font-weight: 800; letter-spacing: -1px;">🎓 دليلك</h1>
        <p style="color: #E4E6EB; margin: 12px 0 0 0; font-size: 18px; font-weight: 500;">المستشار الأكاديمي الذكي للوائح جامعة الإمام محمد بن سعود الإسلامية</p>
    </div>
    <div class="custom-divider"></div>
""", unsafe_allow_html=True)

# ==========================================
# 5. قسم الكاردات المخصصة والحديثة (Modern UI)
# ==========================================
st.markdown("<div class='section-title'>💡 أسئلة مقترحة يمكنك تجربتها</div>", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style="background: #323436; padding: 22px; border-radius: 18px; border: 1px solid #3a869b30; height: 170px; text-align: right;">
        <div style="font-size: 28px;">📋</div>
        <div style="color: #5BC0DE; font-size: 20px; font-weight: 700; margin-top: 8px;">مرتبة الشرف</div>
        <div style="color: #D1D5DB; font-size: 15px; margin-top: 10px; line-height: 1.6;">كيف أحصل على مرتبة الشرف الأولى؟</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background: #323436; padding: 22px; border-radius: 18px; border: 1px solid #3a869b30; height: 170px; text-align: right;">
        <div style="font-size: 28px;">🎓</div>
        <div style="color: #5BC0DE; font-size: 20px; font-weight: 700; margin-top: 8px;">الحذف والإضافة</div>
        <div style="color: #D1D5DB; font-size: 15px; margin-top: 10px; line-height: 1.6;">ما هي شروط التعديل على الجدول الدراسي؟</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style="background: #323436; padding: 22px; border-radius: 18px; border: 1px solid #3a869b30; height: 170px; text-align: right;">
        <div style="font-size: 28px;">💰</div>
        <div style="color: #5BC0DE; font-size: 20px; font-weight: 700; margin-top: 8px;">التأجيل والاعتذار</div>
        <div style="color: #D1D5DB; font-size: 15px; margin-top: 10px; line-height: 1.6;">ما الفرق بين تأجيل الفصل والاعتذار عنه؟</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# ==========================================
# 6. صندوق حوار الأسئلة وزر السهم (➡️)
# ==========================================
col_input, col_btn = st.columns([4.2, 0.8])

with col_input:
    question = st.text_input("✍️ اطرح سؤالك الأكاديمي هنا بكل وضوح:",
                             placeholder="مثال: وش عقوبة الغش في الاختبار؟ أو ما هي شروط التظلم؟")

with col_btn:
    submit_button = st.button("➡️")

# تنفيذ عمليات البحث والـ RAG عند ضغط الزر أو الضغط على Enter
if submit_button or (question and st.session_state.get('last_question') != question):
    st.session_state['last_question'] = question

    if not question.strip():
        st.warning("يرجى كتابة سؤال أولاً.")
    elif not all_chunks:
        st.error("خطأ في النظام الخلفي: تأكدي من وجود ملفات الـ TXT داخل مجلد rules بجانب الكود.")
    else:
        with st.spinner("جاري قراءة الأنظمة وصياغة الإجابة الذكية لك..."):
            relevant_chunks = find_relevant_chunks(question, all_chunks)

            if relevant_chunks:
                context_text = "\n\n".join([c["content"] for c in relevant_chunks])
                detected_sources = list(set([c["file_name"] for c in relevant_chunks]))

                prompt = f"""
أنت مستشار أكاديمي خبير وموثوق جداً في لوائح جامعة الإمام محمد بن سعود الإسلامية. اسمك هو "دليلك".
مهمتك هي الإجابة على أسئلة الطلاب بناءً على النصوص المرفقة بدقة شديدة وثقة تامة وبأسلوب حواري راقٍ.

التعليمات الحوارية الصارمة:
1. أجب مباشرة على سؤال الطالب بأسلوب حواري، لطيف، وبنقاط واضحة وعناوين منسقة ومريحة للعين دون تكرار الكلام.
2. استخدم ذكاءك في ربط مرادفات الكلمات والأسئلة العامة الموجودة في أسفل الملفات (METADATA).
3. لا تقم بسرد نصوص المواد الطويلة بل لخص الخلاصة المفيدة التي تهم الطالب مباشرة كأنك تتحدث معه وجهاً لوجه وبثق القوانين كأرقام ونقاط واضحة.
4. استخدم لغة بيضاء فخمة ونصوص أساسية واضحة، واجعل العناوين الهامة فقط ملونة.
5. إذا كانت الإجابة المحددة عن هذا السؤال غير موجودة تماماً ولا يمكن استنتاجها من النص المرفق, قل نصاً وبكل لباقة: "عذراً، هذه المعلومة غير مدرجة في اللوائح المتوفرة لدي حالياً في النظام". لا تقم بابتكار أي إجابة من خارج النص.

السؤال المطلوب الإجابة عنه:
{question}

النص الكامل والموثق المستخرج من لوائح جامعة الإمام:
{context_text}
"""

                url = "https://api.openai.com/v1/chat/completions"
                payload = {
                    "model": OPENAI_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.20
                }
                headers = {
                    "Authorization": f"Bearer {OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                }

                try:
                    response = requests.post(url, json=payload, headers=headers)

                    if response.status_code == 200:
                        response_json = response.json()
                        answer_text = response_json['choices'][0]['message']['content']

                        st.markdown("<div class='section-title'>✨ الإجابة المستخرجة عبر نموذج دليلك</div>",
                                    unsafe_allow_html=True)

                        sources_list = "".join(
                            [f"• {src.replace('.txt', '').replace('_', ' ')}<br>" for src in detected_sources])

                        st.markdown(f"""
                            <div style="background-color: #323436; padding: 25px; border-radius: 18px; border: 1px solid #174b5c; border-top: 5px solid #3a869b; box-shadow: 0 4px 12px rgba(0,0,0,0.2); text-align: right;">
                                <div style="line-height: 1.8; font-size: 16px; color: #FFFFFF; font-weight: 400;">
                                    {answer_text.strip()}
                                </div>
                                <hr style="border: 0; height: 1px; background-color: #174b5c; margin: 20px 0;">
                                <div style="font-size: 13px; color: #B0B3B8;">
                                    <span style="font-weight: bold; color: #5BC0DE;">📚 تم التحقق والاستناد إلى الملفات الرسمية التالية:</span><br>
                                    <div style="margin-top: 5px; color: #E4E6EB;">{sources_list}</div>
                                    <a href="{IMAMU_RULES_URL}" target="_blank" style="color: #5BC0DE; font-weight: bold; text-decoration: underline; display: inline-block; margin-top: 10px;">🔗 اضغط هنا للانتقال لصفحة اللوائح الرسمية بموقع الجامعة</a>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

                    else:
                        st.error(f"خطأ من سيرفر OpenAI (كود {response.status_code})")
                except Exception as e:
                    st.error(f"خطأ أثناء معالجة البيانات: {str(e)}")
            else:
                st.markdown(f"""
                    <div style="background-color: #323436; padding: 25px; border-radius: 18px; border-top: 5px solid #A0AEC0; box-shadow: 0 4px 6px rgba(0,0,0,0.2); margin-top: 20px; text-align: right;">
                        <div style="line-height: 1.8; font-size: 16px; color: #E4E6EB;">
                            أهلاً بك، المعلومة المطلوبة بخصوص <b>"{question}"</b> غير مدرجة بشكل مباشر في المواد واللوائح الأكاديمية المتوفرة لدي حالياً في جامعة الإمام. يرجى تجربة إعادة صياغة السؤال بكلمات أخرى (مثل: الحرمان، الغياب، التأجيل، التظلم).
                        </div>
                    </div>
                """, unsafe_allow_html=True)