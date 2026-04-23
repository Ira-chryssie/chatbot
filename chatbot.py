from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langdetect import detect
import gradio as gr
from dotenv import load_dotenv
import os

load_dotenv()

# Connexion à l'API Groq
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY"),
)

prompt = ChatPromptTemplate.from_messages([
    ("system", """Tu es un assistant sympa et concis.
        Tu détectes automatiquement la langue de chaque message de l'utilisateur et tu réponds TOUJOURS dans cette même langue.
        Si l'utilisateur change de langue, tu changes aussi automatiquement.
        Ne mentionne jamais que tu changes de langue, fais-le naturellement."""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

# Connexion du prompt + modèle
chain = prompt | llm


def chat(user_input, history):
    langchain_history = []
    last_lang = "fr"

    for msg in history:
        if msg["role"] == "user":
            langchain_history.append(HumanMessage(content=msg["content"]))
            try:
                last_lang = detect(msg["content"])
            except:
                pass
        else:
            langchain_history.append(AIMessage(content=msg["content"]))

    # Si message court, on garde la langue précédente
    try:
        lang = detect(user_input) if len(user_input.split()) > 2 else last_lang
    except:
        lang = last_lang

    message_with_lang = f"[Réponds UNIQUEMENT en '{lang}'] {user_input}"

    response = chain.invoke({
        "input": message_with_lang,
        "history": langchain_history,
    })

    return response.content


# Interface Gradio
demo = gr.ChatInterface(
    fn=chat,
    title="Jeanny🌍",
    description="Parle-moi dans n'importe quelle langue et je te réponds dans la même langue !",
    examples=[
        "Bonjour, comment vas-tu ?",
        "Hello, how are you?",
        "Muraho, amakuru?",
        "Habari yako?",
    ],
)

if __name__ == "__main__":
    demo.launch()