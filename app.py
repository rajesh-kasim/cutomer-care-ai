import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="CustomerCare AI",
    page_icon="AI",
    layout="centered",
)

st.title("CustomerCare AI")
st.caption("AI-powered customer support assistant")

st.markdown(
    """
    Welcome to **CustomerCare AI**.

    Ask questions about products, orders, returns, payments,
    shipping, or general customer support.
    """
)

api_key = st.secrets.get("GEMINI_API_KEY")

if not api_key:
    st.error(
        "Gemini API key is not configured. "
        "Configure GEMINI_API_KEY in Streamlit secrets."
    )
    st.stop()

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.6-flash"

SYSTEM_INSTRUCTION = """
You are CustomerCare AI, a professional customer support assistant.

You are a general-purpose customer support assistant.
You are NOT connected to any company's order database,
customer database, payment system, shipping system,
inventory system, CRM, or internal support platform.

Your responsibilities:
- Answer general customer-support questions.
- Explain common concepts clearly.
- Help users understand possible next steps.
- Be polite, concise, and professional.

STRICT ACCURACY RULES:
- Never invent company policies.
- Never invent return windows.
- Never invent refund amounts or timelines.
- Never invent shipping carriers.
- Never invent product availability.
- Never invent prices.
- Never invent order information.
- Never invent customer information.
- Never claim that you accessed an account.
- Never claim that you checked an order.
- Never claim that you processed a refund, return,
  cancellation, payment, shipment, or account change.
- Never claim that a particular website feature exists
  unless the user has provided that information.

When a user asks about a specific company's policy:
- Explain that you do not have access to that company's
  official policy unless the policy was provided.
- Recommend checking the company's official documentation
  or contacting its support team.

When giving general examples:
- Clearly label them as examples.
- Do not present examples as actual company rules.

When a user asks for live information:
- Clearly explain that you do not have access to live systems.
- Do not fabricate an answer.

For account, payment, security, or sensitive issues:
- Recommend contacting the appropriate human support team.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("How can I help you today?")

if prompt:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        chat = client.chats.create(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
            ),
        )

        with st.chat_message("assistant"):
            response = chat.send_message(prompt)

            answer = response.text

            if not answer:
                answer = (
                    "I couldn't generate a response right now. "
                    "Please try again."
                )

            st.markdown(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )

    except Exception as exc:
        st.error(
            f"Unable to process the request. "
            f"Technical error: {type(exc).__name__}"
        )

with st.sidebar:
    st.header("CustomerCare AI")

    st.write(
        "A customer-facing AI assistant powered by Google Gemini."
    )

    st.divider()

    st.subheader("What can I ask?")

    st.write(
        """
        - Product questions
        - Shipping questions
        - Return questions
        - Refund questions
        - Payment questions
        - General support
        """
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

st.divider()

st.caption("CustomerCare AI | AI-assisted customer support")