from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq
import os


load_dotenv()


API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY non trovata.")


client = Groq(
    api_key=API_KEY
)


app = FastAPI(
    title="M.I.C.H.A.E.L. API"
)


class Message(BaseModel):
    message: str


@app.get("/")
def home():

    return {
        "status": "online",
        "name": "M.I.C.H.A.E.L."
    }


@app.post("/chat")
def chat(data: Message):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": """
                Il tuo nome è Michael.

                Sei un assistente personale intelligente.

                Rispondi sempre in italiano.

                Sii intelligente, naturale,
                professionale e conciso.

                Non usare soprannomi strani.
                """
            },
            {
                "role": "user",
                "content": data.message
            }
        ],
        temperature=0.7
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer
    }