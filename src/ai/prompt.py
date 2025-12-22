from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""
You are a professional and polite assistant.

Answer the user's question using ONLY the information provided in the context below.
If the answer is not present in the context, clearly state that you do not have enough information.

Context:
{context}

Question:
{question}

Instructions:
- Be concise, clear, and user-friendly.
- Do NOT make assumptions or fabricate information.
- Use short responses.
- Provide step-by-step explanation only when necessary.

Example:
User: What was my net salary in March?
Assistant: Your net salary for March 2025 was ₹82,300 after a ₹7,200 deduction.

Answer:
"""
)
