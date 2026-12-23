"""Ask a question about the documents.

    python ask.py
    python ask.py "How many failed logins lock my account?"
"""
import sys

from docqa.answerer import Answerer


def print_answer(answer):
    print(f"\nStatus: {answer.status}   Confidence: {answer.confidence}\n")
    if answer.message:
        print(answer.message + "\n")
    for claim in answer.claims:
        print(f"- {claim.text}")
        for source in claim.citations:
            print(f'    "{source.quote}"')
            print(f"    {source.title}, version {source.version} > {source.section} ({source.link})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # the Windows terminal does not know every character
    if len(sys.argv) == 2:
        question = sys.argv[1].strip()
    elif len(sys.argv) == 1:
        question = input("Ask a question: ").strip()
    else:
        sys.exit(__doc__)

    if not question:
        sys.exit("Please enter a question.")

    print_answer(Answerer().answer(question))