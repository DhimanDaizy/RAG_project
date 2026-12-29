from langchain_groq import ChatGroq

from src.config import GROQ_API_KEY, LLM_MODEL


class LLM:
    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing. Add it to a local .env file as GROQ_API_KEY=your-key.")

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=LLM_MODEL,
            temperature=0.2,
        )

    def generate_answer(self, context, question):
        prompt = f"""You are a precise business-document assistant.

Rules:
- Answer only from the provided context.
- Start with a short heading for the answer topic.
- Use clear, concise paragraphs and short bullet points.
- Keep one consistent structure throughout: heading, key points, and conclusion if needed.
- Avoid long paragraphs, decorative symbols, tables, and repeated wording.
- Cite evidence using source and page references that appear in the context.
- If the answer is not supported by the context, say: "I couldn't find this information in the document."
- Do not invent facts, dates, names, policies, or conclusions.

Context:
{context}

Question:
{question}

Answer:
"""
        return self.llm.invoke(prompt).content

