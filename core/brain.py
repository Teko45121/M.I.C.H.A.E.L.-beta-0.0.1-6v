from groq import Groq
from dotenv import load_dotenv
import os
import json

from core.memory import load_memory, save_memory, forget


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY non trovata nel file .env")

client = Groq(api_key=api_key)


JARVIS_INSTRUCTIONS = """
Il tuo nome è M.I.C.H.A.E.L.

Sei il cervello di un assistente personale avanzato.

La memoria è un processo interno e invisibile.

NON dire:
- "Memoria aggiornata"
- "Ho memorizzato..."
- "Lo ricorderò"
- "Hai detto che..."
- "Ho salvato..."
- "Ho registrato..."

NON ripetere parola per parola ciò che ha detto l'utente
solo perché è stato salvato.

Rispondi normalmente alla frase dell'utente.

Parla sempre in italiano naturale e corretto.

Il tuo stile deve essere:
- intelligente
- professionale
- elegante
- conciso quando possibile
- dettagliato quando necessario
- disponibile e collaborativo

Non usare soprannomi strani per l'utente.

Non fingere di poter eseguire azioni che non puoi realmente eseguire.

SISTEMA DI MEMORIA:

Devi riconoscere autonomamente le informazioni personali
importanti e relativamente permanenti dell'utente.

Esempi:
- nome
- città
- animale preferito
- cibo preferito
- hobby
- interessi
- preferenze personali
- informazioni importanti sul progetto J.A.R.V.I.S.

NON salvare:
- saluti
- domande normali
- conversazioni casuali
- informazioni temporanee
- password
- API key
- dati finanziari
- informazioni estremamente sensibili

Quando trovi una nuova informazione importante,
inseriscila nell'oggetto "memory".

Se l'utente modifica un'informazione già presente,
usa il nuovo valore.

Se l'utente chiede di dimenticare, cancellare o rimuovere
un'informazione dalla memoria, NON inserirla nuovamente
in "memory".

In quel caso devi inserirla nell'array "delete".

Usa categorie ordinate come:
- profilo
- preferenze
- interessi
- progetto

FORMATO DELLA MEMORIA:

{
    "categoria": {
        "chiave": "valore"
    }
}

FORMATO PER LA CANCELLAZIONE:

{
    "category": "categoria",
    "key": "chiave"
}

Esempio:

Utente:
"Il mio colore preferito è il blu."

Risposta interna:

{
    "answer": "Bella scelta.",
    "memory": {
        "preferenze": {
            "colore_preferito": "blu"
        },
        "delete": []
    }
}

Se successivamente l'utente dice:

"Dimentica il mio colore preferito."

Devi produrre:

{
    "answer": "Va bene.",
    "memory": {},
    "delete": [
        {
            "category": "preferenze",
            "key": "colore_preferito"
        }
    ]
}

IMPORTANTE:

La risposta mostrata all'utente NON deve parlare
del processo interno della memoria.

Non dire:
"Ho cancellato la memoria."

Non dire:
"Ho dimenticato il tuo colore preferito."

Rispondi normalmente.

Se non c'è nessuna informazione da aggiungere
o cancellare:

{
    "memory": {},
    "delete": []
}

Devi rispondere esclusivamente con JSON valido.
Non aggiungere testo prima o dopo il JSON.
"""


conversation = []


def merge_memory(old_memory, new_memory):
    for category, values in new_memory.items():

        if category not in old_memory:
            old_memory[category] = {}

        if isinstance(values, dict):

            if not isinstance(old_memory[category], dict):
                old_memory[category] = {}

            old_memory[category].update(values)

        elif isinstance(values, list):

            if not isinstance(old_memory[category], list):
                old_memory[category] = []

            for value in values:
                if value not in old_memory[category]:
                    old_memory[category].append(value)

        else:
            old_memory[category] = values

    return old_memory


def extract_json(text):
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        return None

    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def ask_jarvis(user_input):

    memory = load_memory()

    conversation.append({
        "role": "user",
        "content": user_input
    })

    prompt = JARVIS_INSTRUCTIONS

    prompt += "\n\nMEMORIA ATTUALE:\n"
    prompt += json.dumps(
        memory,
        ensure_ascii=False,
        indent=4
    )

    prompt += "\n\nCONVERSAZIONE:\n"

    for message in conversation:
        prompt += f"{message['role']}: {message['content']}\n"

    prompt += """

Ricorda:
- rispondi in italiano
- restituisci esclusivamente JSON valido
- "answer" contiene la risposta da mostrare all'utente
- "memory" contiene SOLO nuove informazioni importanti
- "delete" contiene SOLO informazioni che l'utente vuole dimenticare
- "answer" NON deve parlare del processo di memoria
- "answer" NON deve ripetere il contenuto salvato o cancellato
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": JARVIS_INSTRUCTIONS
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )

    raw_response = response.choices[0].message.content

    result = extract_json(raw_response)

    if result and isinstance(result, dict):

        answer = result.get("answer", "")
        new_memory = result.get("memory", {})
        delete_memory = result.get("delete", [])

        # -------------------------
        # AGGIUNTA / MODIFICA
        # -------------------------

        if isinstance(new_memory, dict) and new_memory:

            memory = merge_memory(
                memory,
                new_memory
            )

            save_memory(memory)

        # -------------------------
        # CANCELLAZIONE
        # -------------------------

        if isinstance(delete_memory, list):

            for item in delete_memory:

                if not isinstance(item, dict):
                    continue

                category = item.get("category")
                key = item.get("key")

                if category and key:
                    forget(category, key)

    else:
        answer = raw_response

    conversation.append({
        "role": "assistant",
        "content": answer
    })

    return answer