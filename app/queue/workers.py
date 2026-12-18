from ..db.collections.files import files_collection
from ..config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_EMBED_MODEL,
    QDRANT_URL,
    QDRANT_API_KEY,
)
from bson import ObjectId
from google import genai
from google.genai import types
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore

client = genai.Client(api_key=GEMINI_API_KEY)


async def process_file(id: str, file_path: str, question: str):
    # Step 0: Mark as processing
    await files_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"status": "processing"}}
    )

    try:
        # Step 1: Load and split the PDF
        loader = PyPDFLoader(file_path=file_path)
        docs = loader.load()

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )
        split_docs = text_splitter.split_documents(docs)

        # Step 2: Create embeddings and store in Qdrant
        embedder = GoogleGenerativeAIEmbeddings(
            model=GEMINI_EMBED_MODEL,
            api_key=GEMINI_API_KEY,
        )

        # Each upload gets its own collection, so the new Gemini vector size
        # never clashes with old OpenAI collections. force_recreate makes a
        # retried job start clean.
        vector_store = QdrantVectorStore.from_documents(
            documents=split_docs,
            embedding=embedder,
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            collection_name=f"pdf_rag_{id}",
            force_recreate=True,
        )

        # Step 3: Retrieve relevant chunks
        relevant_chunks = vector_store.similarity_search(query=question)

        context = "\n\n".join([doc.page_content for doc in relevant_chunks])

        SYSTEM_PROMPT = f"""
        You are a helpful AI assistant who responds based on the following context.

        Context:
        {context}
        """

        # Step 4: Generate answer using Gemini
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=question,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        output_text = response.text

        # Step 5: Update DB with result
        await files_collection.update_one(
            {"_id": ObjectId(id)},
            {
                "$set": {
                    "status": "processed",
                    "result": output_text
                }
            }
        )
    except Exception as e:
        await files_collection.update_one(
            {"_id": ObjectId(id)},
            {"$set": {"status": "failed", "result": f"Error: {e}"}}
        )
        raise
