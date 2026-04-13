import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import textwrap
import time

st.set_page_config(page_title="BielIA", page_icon="🤖")

# 🔑 Codi premium
PREMIUM_CODE = "090313"

# 🧠 Estat inicial
if "messages" not in st.session_state:
    st.session_state.messages = []
if "premium" not in st.session_state:
    st.session_state.premium = False

st.title("🤖 BielIA")
st.write("Xat amb mode normal i mode **BielIA Premium** (tipus ChatGPT).")

# 🟣 Apartat Premium
with st.expander("🔐 BielIA Premium"):
    st.write("Introdueix el codi per activar el mode premium.")
    code_input = st.text_input("Codi premium:", type="password")
    if st.button("Activar premium"):
        if code_input == PREMIUM_CODE:
            st.session_state.premium = True

            # Missatge de benvinguda premium
            st.markdown("""
            <div style='padding: 15px; border-radius: 10px; background-color: #d4f8d4; border: 2px solid #4CAF50;'>
                <h2 style='color: #2e7d32; text-align: center;'>🎉 Benvingut al Mode BielIA Premium 🎉</h2>
                <p style='text-align: center; color: #2e7d32;'>Ara tens accés a funcions exclusives com crear imatges i llegir arxius.</p>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.error("❌ Codi incorrecte.")

if st.session_state.premium:
    st.markdown("**Estat:** 🟢 Premium actiu")
else:
    st.markdown("**Estat:** ⚪ Mode normal")

st.markdown("---")

# 🧠 IA “tipus ChatGPT” (sense API)
def generar_resposta(user_msg: str) -> str:
    msg = user_msg.lower().strip()
    historial = " | ".join([m[1] for m in st.session_state.messages if m[0] == "Usuari"])

    # 🔥 Resposta quan diu "hola"
    if msg == "hola":
        if st.session_state.premium:
            return "Hola! Sóc BielIA Premium, el teu assistent. Com et puc ajudar avui."
        else:
            return "Hola! Sóc BielIA en mode normal. Què vols preguntar."

    # Altres respostes intel·ligents
    if "com estàs" in msg or "que tal" in msg:
        if st.session_state.premium:
            return "Jo sempre estic preparat per ajudar-te. Explica'm què tens al cap."
        else:
            return "Estic bé, gràcies. Explica'm alguna cosa o fes-me una pregunta."

    if "qui ets" in msg or "quien eres" in msg:
        return "Sóc BielIA, una IA creada per tu. Puc parlar amb tu i ajudar-te en moltes coses."

    if "què pots fer" in msg or "que puedes hacer" in msg:
        if st.session_state.premium:
            return "Puc parlar amb tu, recordar el que hem dit abans, llegir arxius i generar imatges senzilles."
        else:
            return "Puc parlar amb tu i respondre preguntes simples. En premium puc fer més coses."

    # Mode premium: resposta més “llesta”
    if st.session_state.premium:
        base = "He tingut en compte el que hem parlat abans."
        if historial:
            base += f" Abans m'has dit: {historial}."
        return (
            f"{base} Ara em preguntes: «{user_msg}». "
            "Et puc donar idees, explicacions o ajudar-te a pensar millor sobre això."
        )

    # Mode normal: resposta simple i lenta
    time.sleep(2)
    return f"He rebut el teu missatge: «{user_msg}». Si vols respostes millors, activa el mode BielIA Premium."

# 🖼️ Crear imatge (només premium)
def crear_imatge_des_de_prompt(prompt: str):
    img = Image.new("RGB", (800, 400), color=(240, 240, 255))
    draw = ImageDraw.Draw(img)

    text = f"Imatge de: {prompt}"
    wrapped = textwrap.fill(text, width=30)

    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()

    draw.text((20, 20), wrapped, fill=(0, 0, 80), font=font)
    return img

# 📂 Llegir arxiu (només premium)
def llegir_arxiu(uploaded_file):
    if uploaded_file.type == "text/plain":
        return uploaded_file.read().decode("utf-8")

    elif uploaded_file.type == "application/json":
        return uploaded_file.read().decode("utf-8")

    elif uploaded_file.type == "text/csv":
        return uploaded_file.read().decode("utf-8")

    elif uploaded_file.type == "application/pdf":
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(uploaded_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except:
            return "No he pogut llegir el PDF."

    else:
        return "Format no suportat."

# 💬 Zona de xat
st.subheader("💬 Xat BielIA")

for role, msg in st.session_state.messages:
    if role == "Usuari":
        st.markdown(f"**Tu:** {msg}")
    else:
        st.markdown(f"**BielIA:** {msg}")

user_input = st.text_input("Escriu un missatge:")

col1, col2 = st.columns(2)

with col1:
    if st.button("Enviar al xat"):
        if user_input.strip():
            st.session_state.messages.append(("Usuari", user_input))
            resposta = generar_resposta(user_input)
            st.session_state.messages.append(("BielIA", resposta))

# 🟡 Creació d’imatges i lectura d’arxius (només premium)
with col2:
    if st.session_state.premium:
        img_prompt = st.text_input("Prompt per crear imatge (premium):")
        if st.button("Crear imatge"):
            if img_prompt.strip():
                img = crear_imatge_des_de_prompt(img_prompt)
                st.image(img, caption=f"Imatge generada per: {img_prompt}")

        st.markdown("### 📂 Pujar arxiu (premium)")
        uploaded_file = st.file_uploader("Puja un arxiu:", type=["txt", "pdf", "csv", "json"])
        if uploaded_file:
            contingut = llegir_arxiu(uploaded_file)
            st.markdown("### 📄 Contingut de l'arxiu:")
            st.write(contingut)
    else:
        st.info("Per crear imatges o llegir arxius, activa el mode BielIA Premium.")

# 🧹 Reiniciar xat
st.markdown("---")
if st.button("🧹 Netejar conversa"):
    st.session_state.messages = []
