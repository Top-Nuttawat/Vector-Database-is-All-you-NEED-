## การใช้  SQLITE VEC #####
import sqlite3
import sqlite_vec
import numpy as np

conn = sqlite3.connect(":memory:")
# conn = sqlite3.connect("./data.sqlite3")
conn.enable_load_extension(True)
sqlite_vec.load(conn)

cursor = conn.cursor()
cursor.execute("drop table if exists documents")
cursor.execute("""
create virtual table documents using vec0(
    vector float[3]
)
""")

# DB sqlite  ตัวนี้ที่เป็น  sqvec มัน  support float 32 bit 
# ปกติ  float  จะมี  32  bit  ที่เป็น  float กับ  double  ที่เป็น  float 64 bit 
# เนื่องจาก มันเป็น  float 32  แต่  numpy  มัน default เป็น  float64 bit -->ต้องแปลง type  
# การเก็บลง DB  ตัวนี้ เราต้องแปลงเป็น  array of bytes ก่อน
####################################################################################
# vector = np.array([1.0 ,1.0 , 5.0] ,dtype=np.float32).tobytes()
# cursor.execute("insert into documents(vector) values(?)", (vector,))
####################################################################################

vectors = [
    (np.array([1.0 ,1.0 , 5.0] ,dtype=np.float32).tobytes(),),
    (np.array([2.0 ,2.0 , 10.0] ,dtype=np.float32).tobytes(),),
    (np.array([3.0 ,3.0 , 8.0] ,dtype=np.float32).tobytes(),),
    (np.array([4.0 ,1.0 , 7.0] ,dtype=np.float32).tobytes(),),
    (np.array([1.0 ,2.0 , 5.0] ,dtype=np.float32).tobytes(),),
]

cursor.executemany("insert into documents(vector) values(?)", vectors)


query_vector = (np.array([1.0 , 1.0 , 4.0] , dtype=np.float32).tobytes(),)

cursor.execute("""
select
    rowid,
    distance,
    vector
from documents
where vector match ? 
order by distance
limit 5 
""", query_vector)


rows = cursor.fetchall()
for id, distance, vector in rows:
    print(f"{id} - {np.frombuffer(vector, dtype=np.float32)} - {distance}")

