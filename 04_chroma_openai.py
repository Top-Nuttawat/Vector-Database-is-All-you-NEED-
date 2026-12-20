import chromadb
import uuid
from chromadb.utils.embedding_functions.openai_embedding_function import OpenAIEmbeddingFunction
import dotenv
import os 

dotenv.load_dotenv()

texts = [
    "Vector Database",
    "I Love You",
    "Good Morning",
]


# chroma_client = chromadb.Client() # in memory db
# chroma_client = chromadb.PersistentClient("./chroma")
chroma_client = chromadb.HttpClient(host="localhost" , port=8000)

ef = OpenAIEmbeddingFunction(
     model_name="nomic-embed-text",
     api_base=os.environ["OLLAMA_ENDPOINT"],
     api_key="ollama",
)



collection = chroma_client.create_collection(
    name="my-collection",
    embedding_function= ef ,#ตัวนี้จะเป็นตัวบอกว่า  model  ไหน  embedd ให้เรา
    configuration={"hnsw" : {"space":"cosine"}} # l2 default
)

collection.add(
    documents=texts,
    ids=[str(uuid.uuid4()) for _ in texts],
    # metadatas=[{"lang": "en"} for _ in texts],
    metadatas=[{"lang": "en"} ,{"lang": "th"},{"lang": "en"} ]

)

# result = collection.peek()
# print(result)

result = collection.query(
    # query_texts="greeting",
    # query_texts="feeling",
    query_texts="embedding",
    n_results=3,
    where={"lang": "en"},
)

print(result["documents"])
print(result["distances"])