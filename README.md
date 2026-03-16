# 🛡️ Blockchain Watermarking App

โปรเจคนี้คือแอปพลิเคชันสำหรับฝังข้อมูลประจำตัว (เช่น Hash ของภาพ + Object Key) ลงไปในพิกเซลของรูปภาพแบบมองไม่เห็น (Invisible Watermark) โดยใช้เทคนิค LSB Steganography เพื่อนำข้อมูลไปใช้งานร่วมกับ Blockchain

## 🛠️ สิ่งที่ต้องติดตั้งก่อนใช้งาน

1. ต้องมี Python ติดตั้งอยู่ในเครื่อง
2. ติดตั้งไลบรารีที่จำเป็นผ่านไฟล์ `requirements.txt` ด้วยคำสั่ง:
   ```bash
   pip install -r requirements.txt
