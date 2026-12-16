from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
passages = [
    "Medicine is one of the most saturated fields in the world right now",
    "Medicines are usually written in Latin",
    "We are all doctors",
    "medicines are derived from latin",
    "latin medicine is ancient and very nature-derived"
]

question = "What language are medicines usually derived from?"

question_vec = model.encode(question)
pass_vec = model.encode(passages)
print(question_vec.shape, pass_vec.shape)
print(model.max_seq_length)

scores = model.similarity(question_vec, pass_vec)
print(scores)