import uuid
import streamlit as st
from langgraph.errors import GraphRecursionError
from llm_agent import agent

# Configuração da página
st.set_page_config(
    page_title="Biblioteca Virtual",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Biblioteca Virtual")
st.caption("Assistente virtual para consulta de livros, estoque, preços, frete e prazos de entrega.")

# Sidebar com resumo das funcionalidades e controles
with st.sidebar:
    st.markdown("### 💡 O que você pode perguntar?")
    st.markdown(
        """
        * **📖 Catálogo:** Título, autor, ano de publicação e resumo das obras.
        * **📦 Estoque:** Quantidade de exemplares disponíveis para compra.
        * **💲 Preços:** Valores individuais ou comparação entre livros.
        * **🚚 Cotação de Frete:** Cálculo de envio *(frete grátis acima de R$ 89,90)*.
        * **⏱️ Prazo de Entrega:** Estimativa em dias úteis por estado (UF).
        """
    )

    st.markdown("---")

    if st.button("🗑️ Limpar conversa"):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.markdown("---")
    st.markdown("### Sobre")
    st.write("Chatbot desenvolvido com Streamlit, LangChain e Groq.")

# Inicializa o histórico e o identificador da sessão
if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

# Exibe o histórico de mensagens
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Campo para enviar mensagens
if prompt := st.chat_input("Digite sua pergunta..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Consultando a biblioteca..."):
            try:
                # Envia apenas a pergunta limpa para o agente decidir as tools necessárias
                response = agent.invoke(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config={
                        "configurable": {"thread_id": st.session_state.thread_id},
                        "recursion_limit": 12  # Trava de segurança contra loops
                    }
                )

                answer = response["messages"][-1].content
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except GraphRecursionError:
                st.error(
                    "Não foi possível concluir a consulta dentro do limite de etapas. "
                    "Tente reformular sua pergunta de forma mais específica."
                )
            except Exception as e:
                st.error(f"Erro ao consultar o agente: {e}")