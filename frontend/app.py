import httpx
import streamlit as st

API_URL = "http://localhost:8000"
TIMEOUT = 240

st.set_page_config(page_title="Context Extractor", layout="centered")
st.title("Context Extractor")
st.caption("Sensitive details are detected locally with Ollama")

st.session_state.setdefault("result", None)
st.session_state.setdefault("improved", None)


def call_api(path, payload):
    try:
        resp = httpx.post(f"{API_URL}/{path}", json=payload, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except httpx.ConnectError:
        st.error(
            "Backend is not running. Start it with: uvicorn backend.main:app --reload"
        )
    except httpx.HTTPError as e:
        st.error(f"Backend error: {e}")
    return None


text = st.text_area(
    "Your prompt", height=200, placeholder="My name is John and I live in ..."
)


if st.button("Extract", type="primary", disabled=not text.strip()):
    with st.spinner("Extracting sensitive details..."):
        data = call_api("extract", {"text": text})
    if data:
        st.session_state.result = data
        st.session_state.improved = None

result = st.session_state.result
if result:
    st.subheader("Redacted prompt")
    st.code(result["redacted_text"], language=None)

    with st.expander("Placeholder mapping (stays local)"):
        st.json(result["mapping"])

    if st.button("Improve prompt"):
        with st.spinner("Improving..."):
            data = call_api("improve", {"text": result["redacted_text"]})
        if data:
            st.session_state.improved = data["improved_text"]

if st.session_state.improved:
    st.subheader("Improved prompt")
    st.code(st.session_state.improved, language=None)
