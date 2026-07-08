"""from pypdf import PdfReader

def parse_resume(pdf_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text()

    return text
    """
from pypdf import PdfReader


def parse_resume(path):

    if path.endswith(".txt"):

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as f:

            return f.read()

    elif path.endswith(".pdf"):

        reader = PdfReader(path)

        text = ""

        for page in reader.pages:

            text += (
                page.extract_text()
                + "\n"
            )

        return text

    else:

        raise Exception(
            "Unsupported file type"
        )