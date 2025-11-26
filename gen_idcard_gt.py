import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# -----------------------------
# ตั้งค่า path ตรงนี้ตามเครื่องจริง
# -----------------------------

# ไฟล์ text ต้นทาง (บรรทัดละ 1 record)
INPUT_TEXT_FILE = os.path.expanduser("~/training_text/mock_id_card_data.txt")

# ฟอนต์ DilleniaUPC (แก้ path ถ้าเก็บไว้อีกที่นึง)
FONT_PATH = os.path.expanduser("~/fonts/DilleniaUPC.ttf")

# โฟลเดอร์ output (relative จากที่รันสคริปต์ = tesstrain/data/id_card-ground-truth)
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "data" / "id_card-ground-truth"

# ขนาดฟอนต์
FONT_SIZE = 40  # ปรับได้ตามความเหมาะสม


def main():
    # สร้างโฟลเดอร์ output ถ้ายังไม่มี
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # โหลดฟอนต์
    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except OSError as e:
        print("โหลดฟอนต์ไม่สำเร็จ ตรวจสอบ FONT_PATH ว่าถูกต้องหรือไม่")
        print("FONT_PATH =", FONT_PATH)
        raise e

    # อ่านไฟล์ mock_id_card_data.txt
    with open(INPUT_TEXT_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    line_index = 0

    for raw_line in lines:
        text = raw_line.strip()
        if not text:
            # ข้ามบรรทัดว่าง
            continue

        line_index += 1
        base_name = f"line_{line_index:04d}"
        img_path = OUTPUT_DIR / f"{base_name}.png"
        gt_path = OUTPUT_DIR / f"{base_name}.gt.txt"

        # -----------------------------
        # คำนวณขนาดรูปอิงจากขนาดตัวอักษร
        # -----------------------------
        # ใช้ภาพ dummy 1x1 เพื่อวัด text bbox ก่อน
        dummy_img = Image.new("L", (1, 1), color=255)
        dummy_draw = ImageDraw.Draw(dummy_img)

        # textbbox ให้ขอบเขตของตัวหนังสือ
        bbox = dummy_draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # เพิ่ม padding รอบ ๆ ข้อความ
        padding_x = 40
        padding_y = 20
        img_width = text_width + padding_x * 2
        img_height = text_height + padding_y * 2

        # -----------------------------
        # วาดข้อความลงรูป
        # -----------------------------
        img = Image.new("L", (img_width, img_height), color=255)  # L = grayscale, พื้นหลังขาว (255)
        draw = ImageDraw.Draw(img)

        # วาดข้อความเป็นสีดำ (0)
        draw.text((padding_x, padding_y), text, font=font, fill=0)

        # บันทึกรูป
        img.save(img_path)

        # บันทึก ground truth (1 บรรทัด)
        with open(gt_path, "w", encoding="utf-8") as gt_file:
            gt_file.write(text + "\n")

        print(f"สร้าง {img_path.name} + {gt_path.name}")

    print("เสร็จแล้ว จำนวนบรรทัดที่ใช้สร้าง =", line_index)


if __name__ == "__main__":
    main()
