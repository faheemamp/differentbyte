
import os
import uuid
import streamlit as st
import chromadb

from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# 1. Load environment variables
load_dotenv()

st.set_page_config(
    page_title="PDF Chatbot",
    page_icon="🤖"
)

st.title("🤖 PDF Question Answering Chatbot")
st.write("Upload a PDF and ask questions about it.")


# 2. Groq API configuration
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

model = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)


# 3. Load embedding model
@st.cache_resource
def load_embedding_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


# 4. Initialize ChromaDB
db = chromadb.Client()


# 5. Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "collection" not in st.session_state:
    st.session_state.collection = None


# 6. Upload PDF
uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)


# 7. Extract text from PDF
def extract_text(pdf):

    reader = PdfReader(pdf)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# 8. Split text into chunks
def split_text(text, chunk_size=500, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(text[start:end])

        start += chunk_size - overlap

    return chunks


# 9. Process PDF
if st.button("Process PDF"):

    if uploaded_file is None:

        st.warning("Please upload a PDF first.")

    else:

        try:

            with st.spinner("Processing PDF..."):

                # Load embedding model
                embedding_model = load_embedding_model()

                # Extract text
                text = extract_text(uploaded_file)

                if not text.strip():
                    raise ValueError(
                        "No readable text found in PDF."
                    )

                # Split into chunks
                chunks = split_text(text)

                # Generate embeddings
                embeddings = embedding_model.encode(chunks)

                # Create ChromaDB collection
                collection = db.create_collection(
                    name="pdf_" + uuid.uuid4().hex[:12]
                )

                # Store chunks and embeddings
                collection.add(
                    documents=chunks,
                    embeddings=embeddings.tolist(),
                    ids=[
                        str(i) for i in range(len(chunks))
                    ]
                )

                # Save collection
                st.session_state.collection = collection

                # Clear previous chat
                st.session_state.messages = []

            st.success(
                "PDF processed successfully! Ask your questions."
            )

        except Exception as e:

            st.error(f"PDF processing error: {e}")


# 10. Display chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# 11. Chat input
question = st.chat_input(
    "Ask something about your PDF..."
)


# 12. RAG question answering
if question:

    if st.session_state.collection is None:

        st.warning("Please upload and process a PDF first.")

    else:

        # Display user question
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        try:

            with st.chat_message("assistant"):

                with st.spinner("Searching PDF..."):

                    # Load embedding model
                    embedding_model = load_embedding_model()

                    # Convert question into embedding
                    question_embedding = embedding_model.encode(
                        question
                    )

                    # Retrieve relevant chunks
                    results = st.session_state.collection.query(
                        query_embeddings=[
                            question_embedding.tolist()
                        ],
                        n_results=4
                    )

                    # Combine retrieved context
                    context = "\n\n".join(
                        results["documents"][0]
                    )

                    # Prepare prompt
                    messages = [

                        {
                            "role": "system",
                            "content": (
                                "You are a PDF question answering assistant. "
                                "Answer using only the provided PDF context. "
                                "If the answer is not available in the PDF, "
                                "clearly say that the information was not found."
                            )
                        },

                        {
                            "role": "user",
                            "content": f"""
PDF Context:

{context}

Question:

{question}

Answer based on the PDF context.
"""
                        }

                    ]

                    # Send request to Groq
                    response = client.chat.completions.create(
                        model=model,
                        messages=messages
                    )

                    # Get answer
                    answer = response.choices[0].message.content

                    # Display answer
                    st.markdown(answer)

                    # Save assistant response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

        except Exception as e:

            st.error(f"Error: {e}")


# 13. Clear chat
if st.button("Clear Chat"):

    st.session_state.messages = []

    st.rerun()
