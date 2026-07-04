import streamlit as st
from langchain_groq import ChatGroq


class LLM:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=st.secrets["GROQ_API_KEY"],
            model="llama-3.1-8b-instant",
            temperature=0.3
        )

    def generate_answer(self, context, question):
        prompt = f"""
Use only context:

{context}

Question:
{question}
"""
        return self.llm.invoke(prompt).content