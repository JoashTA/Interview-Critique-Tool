from memory.chroma_client import collection
from memory.embedding import build_document


def store_memory(

        interview_id,

        question_number,

        question,

        answer,

        skill,

        score,

        weakness,

        followup

):

    document = build_document(

        question,

        answer,

        skill,

        score,

        weakness,

        followup

    )

    collection.add(

        ids=[

            f"{interview_id}_{question_number}"

        ],

        documents=[document],

        metadatas=[
            {
                "interview_id": interview_id,
                "question_number": question_number,
                "skill": skill,
                "score": float(score),
                "weakness": weakness
            }
        ]
    )

    print("Memory stored.")