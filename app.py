"""Streamlit web interface for the CodeAlpha Language Translation Tool."""

import html
import json

import streamlit as st

from translator_service import (
    MAX_CHARACTERS,
    SOURCE_LANGUAGES,
    SUPPORTED_LANGUAGES,
    TranslationError,
    translate_text,
)

st.set_page_config(
    page_title="Language Translation Tool",
    page_icon="🌐",
    layout="centered",
)

CUSTOM_CSS = """
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        padding: 1.5rem 1.75rem;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.18);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        color: #ffffff;
    }
    .main-header p {
        margin: 0.35rem 0 0;
        font-size: 0.95rem;
        color: #dbeafe;
    }
    .output-card {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #2563eb;
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        margin-top: 0.5rem;
        margin-bottom: 0.75rem;
        color: #0f172a;
        font-size: 1.05rem;
        line-height: 1.6;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    .lang-badge {
        display: inline-block;
        background-color: #e0e7ff;
        color: #1e40af;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.35rem;
    }
</style>
"""


def init_session_state() -> None:
    """Initialize Streamlit session state variables with sensible defaults."""
    defaults = {
        "source_text": "",
        "translated_text": "",
        "source_lang": "English",
        "target_lang": "Tamil",
        "last_pair": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def swap_languages() -> None:
    """Swap source and target languages when source is not Auto Detect."""
    current_source = st.session_state.source_lang
    current_target = st.session_state.target_lang
    if current_source == "Auto Detect":
        st.toast("Cannot swap when Source Language is set to Auto Detect.", icon="ℹ️")
        return
    st.session_state.source_lang = current_target
    st.session_state.target_lang = current_source
    if st.session_state.translated_text:
        st.session_state.source_text = st.session_state.translated_text
        st.session_state.translated_text = ""


def clear_all() -> None:
    """Reset the input and output text areas."""
    st.session_state.source_text = ""
    st.session_state.translated_text = ""
    st.session_state.last_pair = ""


def render_copy_button(text_to_copy: str) -> None:
    """Render an interactive Copy Translation button using browser clipboard API."""
    safe_json_text = json.dumps(text_to_copy).replace("</", "<\\/")
    copy_component = f"""
    <div style="display:flex; align-items:center; gap:10px; font-family: sans-serif;">
        <button id="copy-btn" onclick="copyTranslation()" style="
            background-color: #10b981;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 18px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s ease;
            box-shadow: 0 2px 6px rgba(16, 185, 129, 0.25);
        ">
            📋 Copy Translation
        </button>
        <span id="copy-status" style="font-size: 13px; color: #059669; font-weight: 500;"></span>
    </div>
    <script>
        const textToCopy = {safe_json_text};

        function showFeedback(message, isError = false) {{
            const btn = document.getElementById("copy-btn");
            const status = document.getElementById("copy-status");
            status.style.color = isError ? "#dc2626" : "#059669";
            status.textContent = message;
            if (!isError) {{
                btn.textContent = "✅ Copied!";
                btn.style.backgroundColor = "#059669";
                setTimeout(() => {{
                    btn.textContent = "📋 Copy Translation";
                    btn.style.backgroundColor = "#10b981";
                    status.textContent = "";
                }}, 2200);
            }}
        }}

        function fallbackCopy(text) {{
            const textarea = document.createElement("textarea");
            textarea.value = text;
            textarea.style.position = "fixed";
            textarea.style.opacity = "0";
            document.body.appendChild(textarea);
            textarea.focus();
            textarea.select();
            try {{
                const ok = document.execCommand("copy");
                showFeedback(ok ? "Copied to clipboard!" : "Copy failed.", !ok);
            }} catch (err) {{
                showFeedback("Copy failed in this browser.", true);
            }} finally {{
                document.body.removeChild(textarea);
            }}
        }}

        async function copyTranslation() {{
            if (navigator.clipboard && window.isSecureContext) {{
                try {{
                    await navigator.clipboard.writeText(textToCopy);
                    showFeedback("Copied to clipboard!");
                    return;
                }} catch (err) {{
                    fallbackCopy(textToCopy);
                    return;
                }}
            }}
            fallbackCopy(textToCopy);
        }}
    </script>
    """
    if hasattr(st, "iframe"):
        st.iframe(copy_component, height=54)
    else:
        import streamlit.components.v1 as components

        components.html(copy_component, height=54)


def main() -> None:
    """Render the Streamlit Language Translation Tool UI."""
    init_session_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="main-header">
            <h1>🌐 Language Translation Tool</h1>
            <p>CodeAlpha Artificial Intelligence Internship — Task 1</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_src, col_swap, col_tgt = st.columns([5, 1, 5], vertical_alignment="bottom")
    with col_src:
        source_lang = st.selectbox(
            "Source Language",
            options=list(SOURCE_LANGUAGES.keys()),
            key="source_lang",
        )
    with col_swap:
        st.button(
            "⇄",
            on_click=swap_languages,
            help="Swap source and target languages",
            use_container_width=True,
        )
    with col_tgt:
        target_lang = st.selectbox(
            "Target Language",
            options=list(SUPPORTED_LANGUAGES.keys()),
            key="target_lang",
        )

    source_text = st.text_area(
        "Enter Text to Translate",
        key="source_text",
        height=160,
        max_chars=MAX_CHARACTERS,
        placeholder="Type or paste text here (e.g., Hello, how are you today?)...",
    )
    st.caption(f"{len(source_text)} / {MAX_CHARACTERS} characters")

    col_translate, col_clear = st.columns([3, 1])
    with col_translate:
        translate_clicked = st.button(
            "Translate",
            type="primary",
            use_container_width=True,
        )
    with col_clear:
        st.button(
            "Clear",
            on_click=clear_all,
            use_container_width=True,
        )

    if translate_clicked:
        if not source_text.strip():
            st.warning("Please enter some text before clicking Translate.")
        else:
            if (
                SOURCE_LANGUAGES[source_lang] != "auto"
                and SOURCE_LANGUAGES[source_lang] == SUPPORTED_LANGUAGES[target_lang]
            ):
                st.info("Source and target languages are identical. Showing original text.")

            try:
                with st.spinner(f"Translating from {source_lang} to {target_lang}..."):
                    result = translate_text(source_text, source_lang, target_lang)
                st.session_state.translated_text = result
                st.session_state.last_pair = f"{source_lang} → {target_lang}"
            except TranslationError as exc:
                st.session_state.translated_text = ""
                st.error(str(exc))

    if st.session_state.translated_text:
        st.subheader("Translated Output")
        if st.session_state.last_pair:
            st.markdown(
                f'<span class="lang-badge">{html.escape(st.session_state.last_pair)}</span>',
                unsafe_allow_html=True,
            )
        escaped_output = html.escape(st.session_state.translated_text)
        st.markdown(
            f'<div class="output-card">{escaped_output}</div>',
            unsafe_allow_html=True,
        )
        render_copy_button(st.session_state.translated_text)

    st.divider()
    st.caption(
        "Powered by Python, Streamlit, and deep-translator (Google Translator) | "
        "Supports English, Tamil, Hindi, French, German, Spanish, and more."
    )


if __name__ == "__main__":
    main()
