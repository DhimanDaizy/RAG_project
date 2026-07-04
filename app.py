import streamlit as st

from src.pdf_loader import PDFLoader
from src.text_splitter import TextSplitter
from src.embeddings import Embeddings
from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm import LLM

st.set_page_config(page_title="RAG Chatbot", layout="wide")

st.title("📚 RAG PDF Chatbot (Groq + FAISS)")

# Session state
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "retriever" not in st.session_state:
    st.session_state.retriever = None

if "llm" not in st.session_state:
    st.session_state.llm = LLM()

# -----------------------------
# 📄 Upload PDF
# -----------------------------
uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:

    # Save file
    file_path = f"uploaded_docs/{uploaded_file.name}"

    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success("PDF uploaded successfully!")

    if st.button("Process PDF"):

        with st.spinner("Processing PDF..."):

            # Step 1: Load PDF
            loader = PDFLoader()
            docs = loader.load_pdf(file_path)

            # Step 2: Split
            splitter = TextSplitter()
            chunks = splitter.split_documents(docs)

            # Step 3: Embeddings
            embedder = Embeddings()
            texts = [doc.page_content for doc in chunks]
            vectors = embedder.embed_documents(texts)

            # Step 4: Vector Store
            store = VectorStore()
            store.create_index(vectors)
            store.save(chunks)
            store.load()

            # Step 5: Retriever
            retriever = Retriever(store)

            # Save in session
            st.session_state.vector_store = store
            st.session_state.retriever = retriever

            st.success("PDF processed and indexed successfully!")

# -----------------------------
# 💬 Chat Section
# -----------------------------
st.divider()

query = st.text_input("Ask a question from the PDF")

if st.button("Get Answer"):

    if st.session_state.retriever is None:
        st.error("Please upload and process a PDF first!")
    else:
        with st.spinner("Thinking..."):

            retriever = st.session_state.retriever
            llm = st.session_state.llm

            docs = retriever.get_relevant_docs(query)
            context = retriever.build_context(docs)

            answer = llm.generate_answer(context, query)

            st.subheader("🤖 Answer")
            st.write(answer)

            st.subheader("📚 Sources")
            for d in docs:
                st.write(d.metadata)