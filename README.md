```markdown
# การฝึก Tesseract OCR สำหรับอ่านบัตรประชาชนไทย (Thai ID Card OCR Training)

โปรเจกต์นี้ใช้ `tesstrain` (เครื่องมืออย่างเป็นทางการของ Tesseract) เพื่อฝึกโมเดลภาษาไทยให้อ่านข้อความในบัตรประชาชนไทยได้แม่นยำยิ่งขึ้น

## ข้อกำหนดเบื้องต้น
- ระบบปฏิบัติการ Linux / macOS / WSL2 (แนะนำ)
- Python 3.8+
- Tesseract OCR (เวอร์ชัน 5.x ขึ้นไป)
- มีโฟลเดอร์ `tessdata` ที่มีไฟล์ `tha.traineddata` (ดาวน์โหลดได้จาก https://github.com/tesseract-ocr/tessdata)

## ขั้นตอนการติดตั้งและฝึกโมเดล

```bash
# 1. Clone repository tesstrain
git clone https://github.com/tesseract-ocr/tesstrain.git

# 2. คัดลอกสคริปต์สร้างข้อมูลฝึกสำหรับบัตรประชาชน
cp gen_idcard_gt.py ./tesstrain

# 3. เข้าไปที่โฟลเดอร์ tesstrain
cd tesstrain

# 4. สร้าง virtual environment (แนะนำมาก)
python3 -m venv .venv
source .venv/bin/activate   # สำคัญมาก! ต้อง activate ก่อนทุกครั้งที่ใช้งาน

# 5. อัปเดต pip และติดตั้ง library ที่จำเป็น
pip install --upgrade pip
pip install pillow
```

### ปรับแต่งข้อมูลฝึก (ตามความต้องการ)

- **เพิ่ม/แก้ไขฟอนต์**: วางไฟล์ฟอนต์ `.ttf` หรือ `.otf` ที่ต้องการในโฟลเดอร์ `./fonts`
- **เพิ่ม/แก้ไขข้อความ**: แก้ไขหรือเพิ่มไฟล์ `.txt` ในโฟลเดอร์ `./training_text`  
  (แต่ละบรรทัดคือข้อความ 1 บรรทัดที่จะสร้างเป็นภาพฝึก)

```bash
# 6. สร้างชุดข้อมูลฝึก (ground truth) จากไฟล์ข้อความ
python3 gen_idcard_gt.py
```
> หลังรันคำสั่งนี้ จะได้ไฟล์ `.gt.txt` และภาพ `.png` จำนวนมากในโฟลเดอร์ `data/id_card-ground-truth`

### เริ่มฝึกโมเดล

```bash
# 7. เริ่มการฝึก (Training)
make training \
  MODEL_NAME=id_card \
  START_MODEL=tha \
  TESSDATA=../tessdata \
  MAX_ITERATIONS=5000 \
  PSM=6 
```

อธิบายพารามิเตอร์สำคัญ:
- `MODEL_NAME=id_card` → ชื่อโมเดลที่ต้องการ (จะสร้างโฟลเดอร์ `data/id_card`)
- `START_MODEL=tha` → ใช้โมเดลภาษาไทยเป็น base (ต้องมี `tha.traineddata` ในโฟลเดอร์ `../tessdata`)
- `MAX_ITERATIONS=5000` → จำนวนรอบฝึก (แนะนำ 5000–20000 ขึ้นกับปริมาณข้อมูล)
- `PSM=6` → ใช้ Page Segmentation Mode 6 (เหมาะกับข้อความบัตรประชาชนแบบบล็อกเดียว)

```bash
# 8. สร้างไฟล์ .traineddata เพื่อนำไปใช้งานจริง
make traineddata \
  MODEL_NAME=id_card \
  START_MODEL=tha \
  TESSDATA=../tessdata
```

เมื่อเสร็จสิ้น ไฟล์ `id_card.traineddata` จะอยู่ในโฟลเดอร์ปัจจุบัน

## วิธีใช้งานโมเดลที่ฝึกเสร็จแล้ว

```bash
# วาง id_card.traineddata ไปที่โฟลเดอร์ tessdata ของระบบ
# เช่น /usr/share/tessdata/ หรือที่ที่ Tesseract มองหา

# ทดสอบด้วย tesseract
tesseract image_idcard.jpg stdout -l id_card --psm 6
```

## เคล็ดลับเพิ่มความแม่นยำ
- เพิ่มฟอนต์ที่ใช้จริงในบัตรประชาชนให้ครบ (เช่น Angsana New, Cordia New, TH Sarabun New ฯลฯ)
- เพิ่มข้อความตัวอย่างใน `training_text/*.txt` ให้หลากหลายรูปแบบชื่อ-นามสกุล, ที่อยู่, วันเกิด ฯลฯ
- ฝึกด้วย `MAX_ITERATIONS` มากขึ้น (เช่น 10000–30000) ถ้ายังไม่แม่นพอ
- ใช้ `--psm 6` หรือ `--psm 7` ตอนทดสอบ OCR

## ผู้จัดทำ / แก้ไขเพิ่มเติม
หากต้องการปรับแต่งเพิ่มเติม สามารถแก้ไข `gen_idcard_gt.py` ได้ตามความต้องการ (ตำแหน่งข้อความ, ขนาดฟอนต์, สีพื้นหลัง ฯลฯ)