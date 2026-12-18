from dotenv import load_dotenv
import os

load_dotenv()
if os.environ["GROQ_API_KEY"].startswith("gsk"):
    print(len(os.environ["GROQ_API_KEY"]))