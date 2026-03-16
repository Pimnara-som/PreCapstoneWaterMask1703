import streamlit as st
import hashlib
import io
from stegano import lsb
from PIL import Image

# ==========================================
# 1. ตั้งค่าหน้าเว็บ
# ==========================================
st.set_page_config(
    page_title="Blockchain Watermark App",
    page_icon="🛡️",
    layout="centered"
)

st.title("🛡️ ระบบฝังและตรวจสอบลายน้ำภาพ")
st.markdown("แอปพลิเคชันฝังข้อมูล Hash แบบมองไม่เห็นด้วยเทคนิค **LSB Steganography**")
st.divider()

# ==========================================
# 2. สร้างเมนู 2 แท็บ
# ==========================================
tab1, tab2 = st.tabs(["🔒 1. ฝังลายน้ำ (Embed)", "🔍 2. ตรวจสอบลายน้ำ (Verify)"])

# ==========================================
# 3. ส่วนการฝังลายน้ำ (Embed)
# ==========================================
with tab1:
    st.header("🔒 สร้างและฝังข้อมูลลงในภาพ")
    
    # --- เปลี่ยนมารับ Input เป็นไฟล์ภาพทั้งคู่ ---
    uploaded_file = st.file_uploader("📂 1. อัปโหลดรูปภาพต้นฉบับที่จะฝังลายน้ำ (PNG, JPG)", type=["png", "jpg", "jpeg"], key="embed_main")
    key_file = st.file_uploader("🔑 2. อัปโหลดรูปภาพที่จะใช้เป็น Key", type=["png", "jpg", "jpeg"], key="embed_key")

    if st.button("🚀 เริ่มการฝังลายน้ำ", type="primary"):
        if uploaded_file is not None and key_file is not None:
            with st.spinner("กำลังประมวลผล..."):
                try:
                    # --- กระบวนการสร้าง Hash ---
                    # 1. Hash ภาพหลัก
                    image_bytes = uploaded_file.getvalue()
                    image_hash = hashlib.sha256(image_bytes).hexdigest()
                    
                    # 2. Hash ภาพ Key
                    key_bytes = key_file.getvalue()
                    key_hash = hashlib.sha256(key_bytes).hexdigest()
                    
                    # 3. รวม Hash เข้าด้วยกันแล้ว Hash ซ้ำอีกรอบ
                    combined_string = f"{image_hash}:{key_hash}"
                    final_watermark_hash = hashlib.sha256(combined_string.encode('utf-8')).hexdigest()

                    # --- กระบวนการซ่อนข้อมูล (Steganography) ---
                    img = Image.open(uploaded_file)
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # ฝัง final_watermark_hash ลงในพิกเซลของภาพ
                    secret_image = lsb.hide(img, final_watermark_hash)
                    
                    # เตรียมไฟล์ให้พร้อมดาวน์โหลด
                    buf = io.BytesIO()
                    secret_image.save(buf, format="PNG") 
                    byte_im = buf.getvalue()

                    # --- แสดงผลลัพธ์บนหน้าเว็บ ---
                    st.success("✅ ฝังลายน้ำเสร็จสมบูรณ์!")
                    
                    # แสดงรายละเอียด Hash ทั้งหมดให้ผู้ใช้เห็น
                    st.info(f"**🖼️ Image Hash (จากภาพต้นฉบับ):**\n`{image_hash}`\n\n"
                            f"**🔑 Key Hash (จากภาพคีย์):**\n`{key_hash}`\n\n"
                            f"**✨ Final Hash (ข้อมูลที่ฝังลงไป & นำไปเก็บบน Blockchain):**\n`{final_watermark_hash}`")
                    
                    st.download_button(
                        label="📥 ดาวน์โหลดภาพที่ฝังลายน้ำ (.png)",
                        data=byte_im,
                        file_name="watermarked_image.png",
                        mime="image/png"
                    )
                except Exception as e:
                    st.error(f"เกิดข้อผิดพลาด: {e}")
        else:
            st.warning("⚠️ โปรดอัปโหลดทั้ง 'รูปภาพต้นฉบับ' และ 'รูปภาพ Key' ให้ครบถ้วน")

# ==========================================
# 4. ส่วนการตรวจสอบลายน้ำ (Verify)
# ==========================================
with tab2:
    st.header("🔍 ดึงข้อมูลลายน้ำออกจากภาพ")
    st.markdown("อัปโหลดภาพที่ผ่านการฝังลายน้ำมาแล้ว (.png) เพื่อดึงรหัส Hash ออกมาตรวจสอบ")
    
    verify_file = st.file_uploader("📂 อัปโหลดภาพที่ต้องการตรวจสอบ (ต้องเป็น PNG)", type=["png"], key="verify")
    
    if st.button("🔎 ตรวจสอบภาพ", type="primary"):
        if verify_file is not None:
            with st.spinner("กำลังค้นหาข้อมูลในพิกเซลภาพ..."):
                try:
                    # ดึงข้อมูลที่ซ่อนอยู่ออกมา
                    extracted_data = lsb.reveal(verify_file)
                    
                    if extracted_data:
                        st.success("✅ พบข้อมูลลายน้ำที่ซ่อนอยู่ในภาพนี้!")
                        st.code(extracted_data, language="text")
                        st.markdown("*(นำ Hash นี้ไปตรวจสอบกับระบบ Blockchain ของคุณได้เลย)*")
                    else:
                        st.warning("⚠️ ไม่พบข้อมูลลายน้ำในภาพนี้")
                        
                except IndexError:
                    st.error("❌ ภาพนี้ไม่มีการฝังลายน้ำ หรือไฟล์ถูกดัดแปลง/บีบอัดจนข้อมูลหายไปแล้ว")
                except Exception as e:
                    st.error(f"เกิดข้อผิดพลาดในการตรวจสอบ: {e}")
        else:
            st.warning("⚠️ โปรดอัปโหลดรูปภาพที่ต้องการตรวจสอบก่อน")