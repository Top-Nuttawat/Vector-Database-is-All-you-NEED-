# Vector Database ด้วย SQLite

โปรเจกต์ฝึกทำ Vector Database ด้วย Python และ SQLite โดยใช้ส่วนขยาย [sqlite-vec](https://github.com/asg017/sqlite-vec) เริ่มจากค้นหาเวกเตอร์ 3 มิติที่พิมพ์ค่าเอง แล้วต่อด้วยการแปลงข้อความเป็น embedding เพื่อค้นหาตามความหมาย (semantic search)

## หลักการทำงาน

```
ข้อความ ──> โมเดล embedding ──> เวกเตอร์ ──> เก็บใน SQLite
                                                  │
คำค้น ────> โมเดลตัวเดียวกัน ──> เวกเตอร์ ──> เทียบระยะห่าง ──> เรียงจากใกล้ไปไกล
```

ข้อความที่ความหมายใกล้กันจะได้เวกเตอร์ที่อยู่ใกล้กัน การค้นหาจึงเทียบจากความหมาย ไม่ใช่จากตัวอักษรที่ตรงกัน ค่า `distance` ยิ่งน้อยยิ่งใกล้ (ค่าเริ่มต้นของ sqlite-vec คือระยะแบบ Euclidean หรือ L2)

## ไฟล์ในโปรเจกต์

| ไฟล์ | เนื้อหา |
|---|---|
| `01_sqlite.py` | สร้างตารางเวกเตอร์ เพิ่มข้อมูล และค้นหา โดยใช้เวกเตอร์ 3 มิติ |
| `02_embedding.py` | แปลงข้อความเป็น embedding เก็บลงฐานข้อมูล แล้วค้นหาด้วยข้อความ |
| `src/vectordb/` | โครงเริ่มต้นที่ uv สร้างให้ ยังไม่ได้ใช้งาน |

## ติดตั้ง

ต้องมี [uv](https://docs.astral.sh/uv/) และ [Ollama](https://ollama.com/) (Ollama ใช้เฉพาะ `02_embedding.py`)

1. ติดตั้งไลบรารี

   ```bash
   uv sync
   ```

2. ดาวน์โหลดโมเดล embedding

   ```bash
   ollama pull nomic-embed-text
   ```

3. สร้างไฟล์ `.env` ที่โฟลเดอร์หลักของโปรเจกต์

   ```env
   OLLAMA_ENDPOINT=http://localhost:11434/v1

   # ใส่เฉพาะเมื่อจะใช้ OpenAI หรือ Azure OpenAI
   OPENAI_KEY=
   AZURE_OPENAI_ENDPOINT=https://<resource-name>.openai.azure.com
   AZURE_OPENAI_KEY=
   ```

ไฟล์ `.env` มี API key จึงอยู่ใน `.gitignore` และห้าม commit

## ตัวอย่างที่ 1: ค้นหาเวกเตอร์

```bash
uv run python 01_sqlite.py
```

เก็บเวกเตอร์ 5 ตัว แล้วค้นหาตัวที่ใกล้ `[1, 1, 4]` ที่สุด ผลลัพธ์คือ `rowid - เวกเตอร์ - distance`

```
1 - [1. 1. 5.] - 1.0
5 - [1. 2. 5.] - 1.4142135381698608
4 - [4. 1. 7.] - 4.242640495300293
3 - [3. 3. 8.] - 4.898979663848877
2 - [ 2.  2. 10.] - 6.164413928985596
```

คำสั่ง SQL หลักมีสองส่วน

```sql
-- ตารางเวกเตอร์ ต้องระบุจำนวนมิติ
create virtual table documents using vec0(
    vector float[3]
);

-- ค้นหา 5 ตัวที่ใกล้ที่สุด
select rowid, distance, vector
from documents
where vector match ?
order by distance
limit 5;
```

## ตัวอย่างที่ 2: ค้นหาตามความหมาย

เปิด Ollama ไว้ แล้วรัน

```bash
uv run python 02_embedding.py
```

สคริปต์เก็บข้อความ 3 ประโยค คือ `Vector Database`, `I Love You` และ `Good Morning` แล้วค้นด้วยคำว่า `embedding` ผลลัพธ์คือ `rowid - distance` โดย `rowid` เรียงตามลำดับข้อความในตัวแปร `texts`

```
1 -  1.0624878406524658
2 -  1.1104730367660522
3 -  1.1374543905258179
```

ในโค้ดมีคำค้นอื่นคอมเมนต์ไว้ให้ลองเปลี่ยน ตารางนี้คือค่า distance ของแต่ละคำค้นเมื่อใช้ `nomic-embed-text` (ตัวหนาคือใกล้ที่สุด)

| คำค้น | Vector Database | I Love You | Good Morning |
|---|---|---|---|
| `embedding` | **1.0625** | 1.1105 | 1.1375 |
| `greeting` | 1.1052 | 0.9562 | **0.8837** |
| `feeling` | 1.0928 | **1.0287** | 1.0376 |

คำว่า `greeting` ได้ `Good Morning` เป็นอันดับแรก ทั้งที่ไม่มีคำไหนซ้ำกันเลย

## เปลี่ยนโมเดล embedding

ค่าเริ่มต้นคือ Ollama ถ้าจะใช้ตัวอื่น ให้คอมเมนต์ชุดเดิมใน `02_embedding.py` แล้วเปิดชุดที่ต้องการ

| ผู้ให้บริการ | โมเดล | จำนวนมิติ | ค่าใช้จ่าย |
|---|---|---|---|
| Ollama (ค่าเริ่มต้น) | `nomic-embed-text` | 768 | ฟรี รันในเครื่อง |
| OpenAI | `text-embedding-3-small` | 1536 | ตามจำนวน token |
| Azure OpenAI | `text-embedding-3-large` | 3072 | ตามจำนวน token |

- ค่า `dimensions` ต้องตรงกับโมเดล เพราะใช้กำหนดขนาดคอลัมน์ในตาราง
- Azure ให้ใส่ชื่อ deployment ของคุณในตัวแปร `model`
- ในไฟล์มีตัวอย่าง SentenceTransformer (`all-MiniLM-L6-v2`, 384 มิติ) ด้วย แต่ใช้ `model.encode()` แทน API จึงต้องแก้ส่วนที่สร้าง embedding เพิ่ม

## ข้อควรรู้

- **ต้องแปลงเป็น `float32`** ตารางในโปรเจกต์นี้เก็บเวกเตอร์แบบ float 32 bit แต่ NumPy ใช้ `float64` เป็นค่าเริ่มต้น จึงต้องกำหนด `dtype=np.float32` แล้วแปลงเป็น bytes ด้วย `.tobytes()` ก่อนบันทึก
- **ใช้โมเดลเดียวกันทั้งตอนเก็บและตอนค้นหา** เวกเตอร์จากคนละโมเดลเทียบกันไม่ได้ ถ้าเปลี่ยนโมเดลต้องสร้าง embedding ใหม่ทั้งหมด
- **ข้อมูลหายเมื่อจบโปรแกรม** เพราะใช้ฐานข้อมูลในหน่วยความจำ (`:memory:`) ถ้าต้องการเก็บลงไฟล์ ต้องแก้ 3 จุด
  1. เปลี่ยนไปใช้ `sqlite3.connect("./data.sqlite3")` ที่คอมเมนต์ไว้
  2. เรียก `conn.commit()` หลังเพิ่มข้อมูล ไม่อย่างนั้นข้อมูลจะไม่ถูกบันทึก
  3. เอาบรรทัด `drop table` ออก และใช้ `create virtual table if not exists` แทน ไม่อย่างนั้นตารางจะถูกสร้างใหม่ทุกครั้งที่รัน
- **ตารางเก็บเฉพาะเวกเตอร์** ยังไม่ได้เก็บข้อความต้นฉบับ ต้องใช้ `rowid` เทียบกลับไปที่ `texts` เอง

## แก้ปัญหา

| อาการ | สาเหตุและวิธีแก้ |
|---|---|
| `Connection error` | Ollama ยังไม่เปิด หรือ `OLLAMA_ENDPOINT` ไม่ถูกต้อง |
| `KeyError: 'OLLAMA_ENDPOINT'` | ยังไม่มีไฟล์ `.env` หรือไม่มีตัวแปรนี้ในไฟล์ |
| `429 - You have no credits remaining` | เครดิต OpenAI API หมด ต้องเติมเครดิตหรือเปลี่ยนไปใช้ Ollama |
| ไม่มี `enable_load_extension` | Python ที่ใช้ไม่รองรับส่วนขยายของ SQLite ให้รันผ่าน `uv run` ด้วย Python ที่ uv ติดตั้งให้ |
