from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
import os

load_dotenv()

#connexion à l'API Groq
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY"), 
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant sympa et concis qui répond en français."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

#  connexion du prompt + modèle
chain = prompt | llm

# memoire
history = []

print("Bonjour ! Comment puis-je t'aider aujourd'hui ?\n")

while True:
    user_input = input("Toi: ").strip()

    if not user_input:
        continue
    if user_input.lower() == "quitter":
        print("Bot: À bientôt ! 👋")
        break

    # Envoyer le message avec l'historique
    response = chain.invoke({
        "input": user_input,
        "history": history,
    })

    # Sauvegarder dans l'historique
    history.append(HumanMessage(content=user_input))
    history.append(AIMessage(content=response.content))

    print(f"Bot: {response.content}\n")