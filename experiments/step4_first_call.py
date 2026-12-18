from dotenv import load_dotenv
from groq import Groq
import os

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])

chatcomp = client.chat.completions.create(
    messages=[
        {
            "role": "system",
            "content": "Answer in one line only"
        },
        {
            "role": "user",
            "content": "How do i join two Dataframes in Polars?",
        }
    ],
    model = "openai/gpt-oss-20b"
)

print(chatcomp.choices[0].message.content)