from retrieve import retrieve
from dotenv import load_dotenv
import os
from groq import Groq

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])
model = "openai/gpt-oss-20b"

def ask(question, sentences=2):
    clean_list = []
    results_from_docs = retrieve(question)

    SYSTEM_PROMPT = f"""
    Your task is to summarise the Polars user guide attached as text

    Rules:
    Use only the text provided, Do not add dacts from your knowledge
    Write {sentences} setences at most
    Text provided might have multiple citations, use the relevant one for each line used and end it with [source: <file_name>]
    If text has no real content, reply exactly: Nothing to Summarise
    If the question assumes something the context doesn't state, say so instead of agreeing.
    """

    if results_from_docs == []:
        print("No results from docs")
    else:
        for result in results_from_docs:
            clean_list.append(f"[Source: {result["source"]}] {result["text"]}")

        clean_result = "\n".join(clean_list)

        chat_response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": f"{SYSTEM_PROMPT}"
                },
                {
                    "role": "user",
                    "content": f"{clean_result} use results to answer: {question}"
                }
            ],
            model=model,
            temperature=0
        )

        return(chat_response.choices[0].message.content)

if __name__ == "__main__":
    answer = ask("How to join two dataframes?")
    print(answer)
    print(type(answer))