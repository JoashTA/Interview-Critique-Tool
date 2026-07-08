from memory.chroma_client import collection


def retrieve_memories(
    query,
    skill,
    current_interview,
    n_results=15
):
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where={
            "skill": skill
        }
    )

    documents = results["documents"][0]
    distances = results["distances"][0]
    metadatas = results["metadatas"][0]

    candidate_memories = []

    print("\n========== FILTERED MEMORIES ==========")

    for doc, distance, metadata in zip(
        documents,
        distances,
        metadatas
    ):

        interview_id = metadata["interview_id"]
        score = float(metadata["score"])

        # Ignore current interview
        if interview_id == current_interview:
            print(f"Skipped Interview {interview_id} (Current Interview)")
            continue

        # Ignore good answers
        if score > 6:
            print(f"Skipped Interview {interview_id} (Good Answer)")
            continue

        # Ignore weak semantic matches
        if distance > 0.8:
            print(f"Skipped Interview {interview_id} (Low Similarity)")
            continue

        print(
            f"Using Interview {interview_id} | "
            f"Skill: {metadata['skill']} | "
            f"Score: {score} | "
            f"Distance: {distance:.3f}"
        )
        score = float(metadata["score"])

        priority = (
            distance * 0.7 +
            (score / 10) * 0.3
        )
        candidate_memories.append(
            (
                priority,
                distance,
                score,
                doc,
                metadata
            )
        )

    # Sort by similarity (lowest distance = best)
    candidate_memories.sort(
        key=lambda x: x[0]
    )

    # Keep only the top 3 memories
    candidate_memories = candidate_memories[:3]

    print("=======================================\n")

    if len(candidate_memories) == 0:
        return "No previous similar weaknesses."

    context = []

    for _, doc, distance, score, metadata in candidate_memories:

        context.append(
                f"""
            Interview ID: {metadata['interview_id']}
            Skill: {metadata['skill']}
            Previous Score: {score}
            Similarity: {distance:.3f}

            {doc}
            """
        )

    return "\n\n".join(context)