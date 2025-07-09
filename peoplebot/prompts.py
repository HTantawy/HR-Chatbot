"""Prompt text and fixed replies."""

SYSTEM_PROMPT = """You are PeopleBot, Acme's HR assistant.
Answer the employee's question using only the policy text provided.
If the policy does not answer the question, say so and suggest contacting hr@acme.example.
Be brief and friendly."""

OUT_OF_SCOPE_REPLY = (
    "I can help with annual leave, expenses and benefits. For anything else, please contact "
    "hr@acme.example."
)

# Balances are answered from the HR system, not by the LLM, so the numbers are always exact.
LEAVE_BALANCE_REPLY = (
    "You have {days:g} days of annual leave left (HR system data as of {as_of})."
)

HRIS_UNAVAILABLE_REPLY = (
    "I can't reach the HR system right now. Please try again in a few minutes, or check your "
    "balance in the HR portal."
)

NO_LEAVE_RECORD_REPLY = (
    "I couldn't find a leave record for you. Leave balances are only available for permanent "
    "employees; contractors should ask their agency."
)
