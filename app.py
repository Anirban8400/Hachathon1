"""The web page: ask a question, read the answer and look at its sources.

    streamlit run app.py
"""
import streamlit as st

from docqa import config
from docqa.answerer import Answerer
from docqa.source_view import find_file, passage_html, pdf_page

STATUS = {  # status: (label, color, icon)
    "answered": ("Answered", "green", ":material/check_circle:"),
    "conflict": ("The sources disagree", "orange", ":material/warning:"),
    "needs_clarification": ("Please be more specific", "blue", ":material/help:"),
    "not_found": ("Not in the documents", "gray", ":material/search_off:"),
}


@st.cache_resource
def get_answerer():
    """Connect once, and use the same connection for every question."""
    return Answerer()


def plain(text):
    """Show signs like $ and * as they are, instead of as formulas or bold text."""
    for sign in "\\$*_`~[]<#":
        text = text.replace(sign, "\\" + sign)
    return text


def show_answer(answer):
    """Show the answer. Every source gets a number, like [1]."""
    if answer.status in STATUS:
        label, color, icon = STATUS[answer.status]
        st.badge(label, color=color, icon=icon)

    number = 0
    for claim in answer.claims:
        numbers = ""
        for _ in claim.citations:
            number += 1
            numbers += f" :blue-badge[{number}]"
        st.markdown(("- " if len(answer.claims) > 1 else "") + plain(claim.text) + numbers)

    if answer.message:
        st.info(plain(answer.message))
    if answer.confidence == "low":
        st.warning("The evidence is weak. Please check the sources.", icon=":material/error:")


def show_sources(answer):
    citations = [citation for claim in answer.claims for citation in claim.citations]
    if citations:
        st.subheader("Sources")
    for number, citation in enumerate(citations, start=1):
        show_source(number, citation)


def show_source(number, citation):
    """The document, the section, the quote, and the document itself."""
    with st.container(border=True):
        version = "" if citation.version == "unknown" else f" (version {citation.version})"
        st.markdown(f":blue-badge[{number}] **{plain(citation.title + version)}**")
        page = f", page {citation.page}" if citation.page else ""
        st.caption(plain(f"{citation.section}{page}  |  {citation.link}"))
        st.markdown(f"> {plain(' '.join(citation.quote.split()))}")

        with st.expander("Show in the document"):
            path = find_file(config.DOCUMENTS_FOLDER, citation.file_name)
            if path and citation.page:
                st.image(pdf_page(path, citation.page, citation.quote))
            else:
                st.html(f'<div style="white-space: pre-wrap">{passage_html(citation.passage, citation.quote)}</div>')
            if path:
                st.download_button("Download the document", path.read_bytes(), citation.file_name,
                                   key=f"download-{number}", icon=":material/download:", on_click="ignore")


def main():
    st.set_page_config(page_title="Documentation Assistant", page_icon=":material/menu_book:")
    st.title("Documentation Assistant")
    st.caption("Answers come only from the documents, with a source for every statement.")

    with st.form("ask", border=False):
        question = st.text_input("Your question", placeholder="How many failed logins lock my account?")
        asked = st.form_submit_button("Ask", type="primary")

    if asked and question.strip():
        st.session_state["answer"] = stream_answer(question.strip())
    elif st.session_state.get("answer"):  # the page is drawn again, for example after a click
        show_answer(st.session_state["answer"])

    if st.session_state.get("answer"):
        show_sources(st.session_state["answer"])


def stream_answer(question):
    """Show the answer while it is written. Returns the checked answer, or None after an error."""
    place = st.empty()  # every new draft replaces the one before
    try:
        with st.spinner("Searching and reading the documents..."):
            for answer in get_answerer().stream(question):
                with place.container():
                    show_answer(answer)
        return answer
    except Exception as error:
        place.empty()
        st.error(f"Something went wrong, please try again. ({plain(str(error)[:300])})")
        return None


main()
