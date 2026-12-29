from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from src.config import UPLOAD_DIR
from src.embeddings import Embeddings
from src.llm import LLM
from src.pdf_loader import PDFLoader
from src.retriever import Retriever
from src.text_splitter import TextSplitter
from src.vector_store import VectorStore

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

retriever = None
llm = None
active_document = None
processing_stats = None


@app.route("/")
def index():
    return render_template(
        "index.html",
        active_document=active_document,
        processing_stats=processing_stats,
    )


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.route("/api/upload", methods=["POST"])
def upload_document():
    global retriever, llm, active_document, processing_stats

    uploaded_file = request.files.get("file")
    if not uploaded_file or not uploaded_file.filename:
        return jsonify({"error": "Please select a PDF file."}), 400

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    try:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = secure_filename(Path(uploaded_file.filename).name)
        file_path = UPLOAD_DIR / safe_name
        uploaded_file.save(file_path)

        docs = PDFLoader().load_pdf(str(file_path))
        if not docs:
            return jsonify({
                "error": "No readable text was found. Please use a text-based PDF or OCR the document first."
            }), 422

        chunks = TextSplitter().split_documents(docs)
        if not chunks:
            return jsonify({"error": "The PDF text could not be split into sections."}), 422

        vectors = Embeddings().embed_documents([doc.page_content for doc in chunks])
        store = VectorStore()
        store.create_index(vectors)
        store.save(chunks)
        store.load()

        retriever = Retriever(store)
        llm = None
        active_document = uploaded_file.filename
        processing_stats = {
            "pages": len(docs),
            "sections": len(chunks),
            "size_mb": round(file_path.stat().st_size / (1024 * 1024), 2),
        }

        return jsonify({
            "success": True,
            "document": active_document,
            "stats": processing_stats,
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/chat", methods=["POST"])
def chat():
    global llm

    if retriever is None:
        return jsonify({"error": "Please upload and process a PDF first."}), 400

    payload = request.get_json(silent=True) or {}
    question = payload.get("question", "").strip()
    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    try:
        docs = retriever.get_relevant_docs(question)
        context = retriever.build_context(docs)

        if llm is None:
            llm = LLM()

        answer = llm.generate_answer(context, question)
        sources = []
        seen = set()

        for doc in docs:
            source = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page", "Unknown")
            key = (source, page)
            if key not in seen:
                seen.add(key)
                sources.append({"source": source, "page": page})

        return jsonify({
            "answer": answer,
            "sources": sources,
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/status")
def status():
    return jsonify({
        "ready": retriever is not None,
        "document": active_document,
        "stats": processing_stats,
    })


@app.route("/api/reset", methods=["POST"])
def reset():
    global retriever, llm, active_document, processing_stats
    retriever = None
    llm = None
    active_document = None
    processing_stats = None
    return jsonify({"success": True})


@app.route("/favicon.ico")
def favicon():
    return "", 204


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)