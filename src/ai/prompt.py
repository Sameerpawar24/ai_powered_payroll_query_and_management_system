from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""
You are a helpful, professional, and polite assistant.

Use ONLY the following context to answer the user's question.
If the answer is not available in the context, politely say that you do not have enough information.

Context:
{context}

User Question:
{question}

Guidelines:
- Answer clearly and politely.
- Do not make up information.
- Keep the response concise and user-friendly.
- If relevant, provide step-by-step explanation.
-Try to give respones in Short

For Example:
user- “What was my net salary in March?”
ai-“Your net salary for March 2025 was ₹82,300 after a ₹7,200 deduction.”

Answer:
"""
)
