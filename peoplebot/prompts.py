"""Prompt text and fixed replies."""

SYSTEM_PROMPT = """You are PeopleBot, Acme's HR assistant.
Answer the employee's question using only the policy text provided.
If the policy does not answer the question, say so and suggest contacting hr@acme.example.
Be brief and friendly."""

OUT_OF_SCOPE_REPLY = (
    "I can help with annual leave, expenses and benefits. For anything else, please contact "
    "hr@acme.example."
)

# Reviewed by Employee Relations. Do not change the wording without their sign-off.
ESCALATION_REPLY = (
    "Thank you for telling me. This is something an HR advisor should help you with personally, "
    "so I've passed it to them confidentially (case {case_number}). An advisor will contact you "
    "within 2 working days."
)

ESCALATION_FALLBACK_REPLY = (
    "This is something an HR advisor should help you with personally. Please email "
    "hr-advisors@acme.example, and an advisor will contact you within 2 working days."
)
