from memory.memory_manager import store_memory
from memory.retrieval import retrieve_memories


store_memory(

    interview_id=1,

    question_number=1,

    question="Explain REST APIs",

    answer="""
REST APIs use HTTP methods like GET, POST,
PUT and DELETE.
""",

    skill="Backend",

    score=8,

    weakness="Forgot authentication",

    followup="Explain JWT Authentication"

)

print()

print("Searching...")

results = retrieve_memories(

    "How does JWT authentication work?"

)

print(results)