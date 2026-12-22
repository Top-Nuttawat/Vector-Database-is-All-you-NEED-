# Vector Database ด้วย SQLite, Chroma และ Qdrant

โปรเจกต์ฝึกทำ Vector Database ด้วย Python แบ่งเป็น 6 ตัวอย่างตามลำดับ เริ่มจากทำเองทีละขั้นด้วย SQLite และส่วนขยาย [sqlite-vec](https://github.com/asg017/sqlite-vec) แล้วต่อด้วย Vector Database สำเร็จรูปอีกสองตัว คือ [Chroma](https://www.trychroma.com/) และ [Qdrant](https://qdrant.tech/)

## หลักการทำงาน

```
ข้อความ ──> โมเดล embedding ──> เวกเตอร์ ──> เก็บในฐานข้อมูล
                                                  │
คำค้น ────> โมเดลตัวเดียวกัน ──> เวกเตอร์ ──> เทียบระยะห่าง ──> เรียงจากใกล้ไปไกล
```

ข้อความที่ความหมายใกล้กันจะได้เวกเตอร์ที่อยู่ใกล้กัน การค้นหาจึงเทียบจากความหมาย ไม่ใช่จากตัวอักษรที่ตรงกัน ค่า `distance` ยิ่งน้อยยิ่งใกล้ ยกเว้น Qdrant ที่ให้เป็น `score` ซึ่งยิ่งมากยิ่งใกล้

## ไฟล์ในโปรเจกต์

| ไฟล์ | เนื้อหา |
|---|---|
| `01_sqlite.py` | สร้างตารางเวกเตอร์ เพิ่มข้อมูล และค้นหา โดยใช้เวกเตอร์ 3 มิติ |
| `02_embedding.py` | แปลงข้อความเป็น embedding เก็บลงฐานข้อมูล แล้วค้นหาด้วยข้อความ |
| `03_chroma.py` | ใช้ Chroma กับโมเดลเริ่มต้น เก็บข้อมูลในหน่วยความจำ |
| `04_chroma_openai.py` | เชื่อมต่อเซิร์ฟเวอร์ Chroma ใช้โมเดลที่เลือกเอง วัดระยะแบบ cosine และกรองด้วย metadata |
| `05_qdrant.py` | ใช้ Qdrant กับ FastEmbed ที่สร้าง embedding ให้ในตัว เก็บข้อมูลในหน่วยความจำ |
| `06_qdrant_openai.py` | เชื่อมต่อเซิร์ฟเวอร์ Qdrant โดยสร้าง embedding เองด้วย Ollama |
| `docker-compose.yml` | เปิดเซิร์ฟเวอร์ Chroma และ Qdrant ด้วย Docker |
| `src/vectordb/` | โครงเริ่มต้นที่ uv สร้างให้ ยังไม่ได้ใช้งาน |

## ติดตั้ง

ต้องมี [uv](https://docs.astral.sh/uv/) และ [Ollama](https://ollama.com/) (Ollama ใช้กับไฟล์ `02`, `04` และ `06`) ถ้าจะเปิดเซิร์ฟเวอร์ Chroma หรือ Qdrant ด้วย Docker ต้องมี [Docker](https://docs.docker.com/get-started/get-docker/) ด้วย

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

## ตัวอย่างที่ 1: ค้นหาเวกเตอร์ด้วย SQLite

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

## ตัวอย่างที่ 2: ค้นหาตามความหมายด้วย SQLite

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

## ตัวอย่างที่ 3: Chroma แบบเริ่มต้น

```bash
uv run python 03_chroma.py
```

ส่งข้อความให้ Chroma ได้โดยตรง ไม่ต้องสร้าง embedding หรือแปลงเป็น bytes เอง

```python
collection.add(documents=texts, ids=[...], metadatas=[...])
collection.query(query_texts="feeling", n_results=3)
```

ตัวอย่างนี้ไม่ได้ระบุโมเดล Chroma จึงใช้ `all-MiniLM-L6-v2` (384 มิติ) ที่รันในเครื่อง ไม่ต้องใช้ Ollama หรือ API key แต่ครั้งแรกต้องต่ออินเทอร์เน็ตเพื่อดาวน์โหลดโมเดล

ผลลัพธ์ของคำค้น `feeling`

```
[['Good Morning', 'I Love You', 'Vector Database']]
[[1.3524372577667236, 1.3680267333984375, 1.8296594619750977]]
```

คำค้นเดียวกันนี้ในตัวอย่างที่ 2 ได้ `I Love You` เป็นอันดับแรก เพราะใช้คนละโมเดล

## ตัวอย่างที่ 4: Chroma แบบเซิร์ฟเวอร์กับโมเดลที่เลือกเอง

ตัวอย่างนี้แยก Chroma ออกเป็นเซิร์ฟเวอร์ แล้วให้สคริปต์เชื่อมต่อเข้าไป ก่อนเริ่มให้เปิด Ollama ไว้

### 1. เปิดเซิร์ฟเวอร์ Chroma

เลือกแบบใดแบบหนึ่ง ทั้งสองแบบเปิดที่ `http://localhost:8000` และเก็บข้อมูลในโฟลเดอร์ `chroma/` เหมือนกัน

**แบบ A: Docker**

```bash
docker compose up -d chromadb
```

ครั้งแรก Docker จะดาวน์โหลด image `chromadb/chroma` ให้เอง ตัวเลือก `-d` คือให้ทำงานอยู่เบื้องหลัง ใน `docker-compose.yml` มีทั้ง Chroma และ Qdrant ถ้าไม่ใส่ชื่อ service ต่อท้าย Docker จะเปิดทั้งสองตัว

| คำสั่ง | ใช้ทำอะไร |
|---|---|
| `docker compose ps` | ดูว่าเซิร์ฟเวอร์ทำงานอยู่ไหม |
| `docker compose logs -f` | ดู log |
| `docker compose down` | ปิดและลบ container ทั้งหมด ข้อมูลใน `chroma/` และ `qdrant/` ยังอยู่ |

ส่วนของ Chroma ใน `docker-compose.yml`

```yaml
services:
  chromadb:
    image: chromadb/chroma
    ports:
      - 8000:8000        # พอร์ตในเครื่อง : พอร์ตใน container
    volumes:
      - ./chroma:/data   # โฟลเดอร์ในเครื่อง : ที่เก็บข้อมูลใน container
```

**แบบ B: ไม่ใช้ Docker**

```bash
uv run chroma run
```

ปล่อยเทอร์มินัลนี้ให้ทำงานค้างไว้ แล้วเปิดเทอร์มินัลใหม่สำหรับขั้นต่อไป กด `Ctrl+C` เมื่อต้องการปิด

> อย่าเปิดทั้งสองแบบพร้อมกัน เพราะใช้โฟลเดอร์ `chroma/` ร่วมกัน ข้อมูลอาจเสียหายได้

### 2. รันสคริปต์

```bash
uv run python 04_chroma_openai.py
```

ต่างจากตัวอย่างที่ 3 อยู่ 4 จุด

| เรื่อง | โค้ด | ผล |
|---|---|---|
| โมเดล | `OpenAIEmbeddingFunction(...)` | ใช้ `nomic-embed-text` จาก Ollama ผ่าน API แบบเดียวกับ OpenAI |
| การเชื่อมต่อ | `HttpClient(host="localhost", port=8000)` | ข้อมูลอยู่ที่เซิร์ฟเวอร์ ไม่หายเมื่อสคริปต์จบหรือเปิดเซิร์ฟเวอร์ใหม่ |
| วิธีวัดระยะ | `{"hnsw": {"space": "cosine"}}` | ใช้ cosine แทน L2 ที่เป็นค่าเริ่มต้น |
| ตัวกรอง | `where={"lang": "en"}` | ค้นเฉพาะข้อมูลที่ metadata ตรงเงื่อนไข |

ผลลัพธ์ของคำค้น `embedding`

```
[['Vector Database', 'Good Morning']]
[[0.56444013, 0.64690125]]
```

ได้ 2 รายการทั้งที่ขอ 3 เพราะ `I Love You` ถูกกำหนด metadata เป็น `{"lang": "th"}` ไว้เพื่อทดสอบตัวกรอง

**รันซ้ำแล้วจะ error** `Collection [my-collection] already exists` เพราะข้อมูลรอบก่อนยังอยู่ในเซิร์ฟเวอร์ แก้ได้ 2 แบบ

- เริ่มใหม่ทั้งหมด: เรียก `chroma_client.delete_collection("my-collection")` ก่อนสร้างใหม่ หรือปิดเซิร์ฟเวอร์ ลบโฟลเดอร์ `chroma/` แล้วเปิดใหม่
- เก็บข้อมูลเดิมไว้: ใช้ `get_or_create_collection()` แทน `create_collection()` และใช้ `upsert()` กับ `ids` ที่คงที่แทน `uuid.uuid4()` ไม่อย่างนั้นข้อมูลชุดเดิมจะถูกเพิ่มซ้ำทุกครั้งที่รัน

### เลือกวิธีเก็บข้อมูลของ Chroma

ในไฟล์ `04_chroma_openai.py` มีให้เลือก 3 แบบ เปลี่ยนแค่บรรทัดที่สร้าง `chroma_client` โค้ดส่วนอื่นใช้เหมือนเดิม

| แบบ | ข้อมูลอยู่ที่ไหน | เหมาะกับ |
|---|---|---|
| `chromadb.Client()` | หน่วยความจำ หายเมื่อจบโปรแกรม | ทดลองเร็วๆ |
| `chromadb.PersistentClient("./chroma")` | โฟลเดอร์ในเครื่อง ไม่ต้องเปิดเซิร์ฟเวอร์ | โปรแกรมเดียวในเครื่องเดียว |
| `chromadb.HttpClient(...)` (ใช้อยู่) | เซิร์ฟเวอร์ Chroma | หลายโปรแกรมใช้ข้อมูลชุดเดียวกัน |

## ตัวอย่างที่ 5: Qdrant แบบเริ่มต้น

```bash
uv run python 05_qdrant.py
```

ส่งข้อความผ่าน `Document` แล้ว Qdrant จะใช้ [FastEmbed](https://github.com/qdrant/fastembed) สร้าง embedding ให้ในเครื่อง ตัวอย่างนี้ใช้โมเดล `all-MiniLM-L6-v2` (384 มิติ) ซึ่งครั้งแรกต้องต่ออินเทอร์เน็ตเพื่อดาวน์โหลด

```python
model = "sentence-transformers/all-MiniLM-L6-v2"
documents = [Document(text=text, model=model) for text in texts]
```

ต่างจาก Chroma ตรงที่ต้องสร้าง collection เองก่อน และต้องบอกจำนวนมิติกับวิธีวัดระยะ

```python
qdrant_client.create_collection(
    collection_name="my-collection",
    vectors_config=VectorParams(
        size=qdrant_client.get_embedding_size(model),  # 384
        distance=Distance.COSINE,
    ),
)
```

ข้อความต้นฉบับเก็บไว้ใน `payload` ซึ่งเป็นข้อมูลที่แนบไปกับแต่ละจุด ผลลัพธ์ของคำค้น `greeting`

```
Good Morning - 0.5586458629291355
I Love You - 0.2933370413329286
Vector Database - 0.0823038526287305
```

ค่าที่ได้คือ `score` แบบ cosine similarity **ยิ่งมากยิ่งใกล้** ตรงข้ามกับ `distance` ในตัวอย่างก่อนหน้า

## ตัวอย่างที่ 6: Qdrant แบบเซิร์ฟเวอร์กับ embedding จาก Ollama

ก่อนเริ่มให้เปิด Ollama ไว้

### 1. เปิดเซิร์ฟเวอร์ Qdrant

```bash
docker compose up -d qdrant
```

เซิร์ฟเวอร์จะเปิดที่ `http://localhost:6333` และเก็บข้อมูลในโฟลเดอร์ `qdrant/` เปิดดูข้อมูลผ่านหน้าเว็บได้ที่ `http://localhost:6333/dashboard`

ส่วนของ Qdrant ใน `docker-compose.yml`

```yaml
  qdrant:
    image: qdrant/qdrant
    ports:
      - 6333:6333
    volumes:
      - ./qdrant:/qdrant/storage
```

### 2. รันสคริปต์

```bash
uv run python 06_qdrant_openai.py
```

ต่างจากตัวอย่างที่ 5 อยู่ 3 จุด

| เรื่อง | โค้ด | ผล |
|---|---|---|
| การเชื่อมต่อ | `QdrantClient(host="localhost", port=6333)` | ข้อมูลอยู่ที่เซิร์ฟเวอร์ ไม่หายเมื่อสคริปต์จบหรือเปิดเซิร์ฟเวอร์ใหม่ |
| embedding | `ai_client.embeddings.create(...)` | สร้างเวกเตอร์เองด้วย `nomic-embed-text` แล้วส่งเวกเตอร์ให้ Qdrant แทน `Document` |
| จำนวนมิติ | `size=len(embeddings[0])` | อ่านจากเวกเตอร์ที่ได้ (768) |

สคริปต์พิมพ์ผลลัพธ์ทั้งก้อนก่อน (`print(response)`) แล้วตามด้วยผลของคำค้น `greeting`

```
Good Morning - 0.609558
I Love You - 0.5428714
Vector Database - 0.38924205
```

**รันซ้ำแล้วจะ error** ``Collection `my-collection` already exists!`` เพราะข้อมูลรอบก่อนยังอยู่ในเซิร์ฟเวอร์ ถ้าต้องการเริ่มใหม่ ให้ลบ collection เดิมก่อนสร้าง

```python
if qdrant_client.collection_exists(collection_name):
    qdrant_client.delete_collection(collection_name)
```

### เลือกวิธีเก็บข้อมูลของ Qdrant

ในไฟล์ `06_qdrant_openai.py` มีให้เลือก 3 แบบ เปลี่ยนแค่บรรทัดที่สร้าง `qdrant_client`

| แบบ | ข้อมูลอยู่ที่ไหน | เหมาะกับ |
|---|---|---|
| `QdrantClient(":memory:")` | หน่วยความจำ หายเมื่อจบโปรแกรม | ทดลองเร็วๆ |
| `QdrantClient(path="./qdrant")` | โฟลเดอร์ในเครื่อง ไม่ต้องเปิดเซิร์ฟเวอร์ | โปรแกรมเดียวในเครื่องเดียว |
| `QdrantClient(host="localhost", port=6333)` (ใช้อยู่) | เซิร์ฟเวอร์ Qdrant | หลายโปรแกรมใช้ข้อมูลชุดเดียวกัน |

แบบ `path` กับแบบเซิร์ฟเวอร์เก็บไฟล์คนละรูปแบบ ข้อมูลจึงใช้ร่วมกันไม่ได้ ถ้าจะสลับไปใช้แบบ `path` ควรใช้โฟลเดอร์อื่นแทน `./qdrant`

## เทียบ sqlite-vec, Chroma และ Qdrant

| เรื่อง | sqlite-vec | Chroma | Qdrant |
|---|---|---|---|
| สร้าง embedding | เรียกโมเดลเอง | ทำให้ในตัว | ใช้ FastEmbed ในตัว หรือส่งเวกเตอร์เอง |
| ข้อความต้นฉบับ | ตัวอย่างนี้เก็บเฉพาะเวกเตอร์ | เก็บคู่กับเวกเตอร์ | เก็บใน `payload` |
| จำนวนมิติ | กำหนดตอนสร้างตาราง | กำหนดตามโมเดลให้เอง | กำหนดตอนสร้าง collection |
| คำสั่งค้นหา | SQL | Python API | Python API |
| ค่าที่ได้ | `distance` แบบ L2 | `distance` แบบ L2 ยกกำลังสอง | `score` ตามที่เลือกตอนสร้าง collection |
| พอร์ตเซิร์ฟเวอร์ | ไม่มีเซิร์ฟเวอร์ | 8000 | 6333 |

ค่า `distance` ของ sqlite-vec กับ Chroma จึงเทียบกันตรงๆ ไม่ได้ ตารางนี้ใช้ `nomic-embed-text` และคำค้น `embedding` เหมือนกัน

| ข้อความ | sqlite-vec (L2) | Chroma (L2 ยกกำลังสอง) | Chroma (cosine) |
|---|---|---|---|
| Vector Database | 1.0625 | 1.1289 | 0.5644 |
| I Love You | 1.1105 | 1.2332 | 0.6166 |
| Good Morning | 1.1375 | 1.2938 | 0.6469 |

ตัวเลขต่างกัน แต่ลำดับเหมือนกัน เพราะ `nomic-embed-text` ให้เวกเตอร์ที่มีความยาวเท่ากับ 1 ทุกตัว

ส่วน `score` แบบ cosine ของ Qdrant เท่ากับ 1 ลบ `distance` แบบ cosine ของ Chroma เช่น คำค้น `greeting` กับ `Good Morning` ได้ 0.3904 ใน Chroma และ 0.6096 ใน Qdrant

## เปลี่ยนโมเดล embedding

### `02_embedding.py`

ค่าเริ่มต้นคือ Ollama ถ้าจะใช้ตัวอื่น ให้คอมเมนต์ชุดเดิมใน `02_embedding.py` แล้วเปิดชุดที่ต้องการ

| ผู้ให้บริการ | โมเดล | จำนวนมิติ | ค่าใช้จ่าย |
|---|---|---|---|
| Ollama (ค่าเริ่มต้น) | `nomic-embed-text` | 768 | ฟรี รันในเครื่อง |
| OpenAI | `text-embedding-3-small` | 1536 | ตามจำนวน token |
| Azure OpenAI | `text-embedding-3-large` | 3072 | ตามจำนวน token |

- ค่า `dimensions` ต้องตรงกับโมเดล เพราะใช้กำหนดขนาดคอลัมน์ในตาราง
- Azure ให้ใส่ชื่อ deployment ของคุณในตัวแปร `model`
- ในไฟล์มีตัวอย่าง SentenceTransformer (`all-MiniLM-L6-v2`, 384 มิติ) ด้วย แต่ใช้ `model.encode()` แทน API จึงต้องแก้ส่วนที่สร้าง embedding เพิ่ม

### `04_chroma_openai.py`

ถ้าจะใช้ OpenAI ให้แก้ `OpenAIEmbeddingFunction` เป็นแบบนี้ และลบ collection เดิมก่อนรัน (ดูวิธีในตัวอย่างที่ 4) เพราะจำนวนมิติไม่เท่ากับโมเดลเดิม

```python
ef = OpenAIEmbeddingFunction(
    model_name="text-embedding-3-small",
    api_key=os.environ["OPENAI_KEY"],
)
```

## ข้อควรรู้

- **ใช้โมเดลเดียวกันทั้งตอนเก็บและตอนค้นหา** เวกเตอร์จากคนละโมเดลเทียบกันไม่ได้ ถ้าเปลี่ยนโมเดลต้องสร้าง embedding ใหม่ทั้งหมด

เฉพาะตัวอย่าง SQLite (`01` และ `02`)

- **ต้องแปลงเป็น `float32`** ตารางในโปรเจกต์นี้เก็บเวกเตอร์แบบ float 32 bit แต่ NumPy ใช้ `float64` เป็นค่าเริ่มต้น จึงต้องกำหนด `dtype=np.float32` แล้วแปลงเป็น bytes ด้วย `.tobytes()` ก่อนบันทึก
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
| `Could not connect to a Chroma server` | ยังไม่ได้เปิดเซิร์ฟเวอร์ ให้รัน `docker compose up -d` หรือ `uv run chroma run` |
| `Collection [my-collection] already exists` | รัน `04_chroma_openai.py` ซ้ำ ดูวิธีแก้ในตัวอย่างที่ 4 |
| `Connection refused` ตอนรัน `06_qdrant_openai.py` | ยังไม่ได้เปิดเซิร์ฟเวอร์ Qdrant ให้รัน `docker compose up -d qdrant` |
| ``Collection `my-collection` already exists!`` | รัน `06_qdrant_openai.py` ซ้ำ ดูวิธีแก้ในตัวอย่างที่ 6 |
| `429 - You have no credits remaining` | เครดิต OpenAI API หมด ต้องเติมเครดิตหรือเปลี่ยนไปใช้ Ollama |
| ไม่มี `enable_load_extension` | Python ที่ใช้ไม่รองรับส่วนขยายของ SQLite ให้รันผ่าน `uv run` ด้วย Python ที่ uv ติดตั้งให้ |
