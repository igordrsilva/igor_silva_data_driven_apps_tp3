import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()


@tool
def consultar_livros() -> list[dict]:
    """
    [PASSO 1 - OBRIGATÓRIO] Consulta a lista completa de livros cadastrados no sistema, retornando book_id, título, autor, ano de publicação e resumo de cada obra.
    Execute esta ferramenta PRIMEIRO antes de consultar estoque ou preços, caso ainda não tenha os dados do catálogo na conversa.
    """
    return [
        {
            "book_id": 1,
            "title": "Bíblia",
            "author": "Diversos autores",
            "year": -1000,
            "summary": "A Bíblia é uma coleção de textos sagrados do cristianismo, dividida em Antigo e Novo Testamento. Reúne narrativas históricas, leis, poesias, profecias, ensinamentos religiosos e relatos sobre a vida de Jesus Cristo."
        },
        {
            "book_id": 2,
            "title": "Alcorão",
            "author": "Maomé (tradição islâmica atribui a revelação a Deus)",
            "year": 632,
            "summary": "O Alcorão é o livro sagrado do islamismo. Reúne ensinamentos, orientações morais, princípios religiosos e revelações transmitidas ao profeta Maomé, abordando temas como fé, justiça, espiritualidade e comportamento humano."
        },
        {
            "book_id": 3,
            "title": "O Pequeno Livro Vermelho",
            "author": "Mao Tsé-Tung",
            "year": 1964,
            "summary": "Conhecido como Livro Vermelho, reúne citações e pensamentos de Mao Tsé-Tung sobre comunismo, revolução, política, sociedade e ideologia. Foi amplamente distribuído na China durante a Revolução Cultural."
        },
        {
            "book_id": 4,
            "title": "Dom Quixote",
            "author": "Miguel de Cervantes",
            "year": 1605,
            "summary": "A obra narra as aventuras de Alonso Quijano, um homem que, após ler muitos romances de cavalaria, decide tornar-se cavaleiro andante sob o nome de Dom Quixote. Ao lado de seu escudeiro Sancho Pança, vive aventuras que misturam fantasia, humor e crítica social."
        },
        {
            "book_id": 5,
            "title": "Artigos Selecionados de Mao Tsé-Tung",
            "author": "Mao Tsé-Tung",
            "year": 1944,
            "summary": "Coletânea de textos políticos e ideológicos de Mao Tsé-Tung que apresenta suas ideias sobre marxismo-leninismo, estratégia revolucionária, organização política, luta de classes e construção do socialismo na China."
        }
    ]


@tool
def consultar_estoque(book_ids: list[int] | None = None) -> list[dict]:
    """
    [PASSO 2] Consulta a quantidade disponível em estoque dos livros.
    - Se 'book_ids' for informado (ex: [1, 3]), retorna o estoque apenas desses livros.
    - Se 'book_ids' for omitido (None), retorna o estoque de TODOS os livros de uma só vez.
    PRÉ-REQUISITO: Execute 'consultar_livros' antes para saber qual título corresponde a cada 'book_id'.
    """
    estoque = [
        {"book_id": 1, "quantity": 5},
        {"book_id": 2, "quantity": 2},
        {"book_id": 3, "quantity": 0},
        {"book_id": 4, "quantity": 3},
        {"book_id": 5, "quantity": 1}
    ]

    if not book_ids:
        return estoque

    resultados = [item for item in estoque if item["book_id"] in book_ids]
    return resultados if resultados else [{"message": f"Nenhum livro encontrado no estoque para os IDs {book_ids}."}]


@tool
def consultar_valores(book_ids: list[int] | None = None) -> list[dict]:
    """
    [PASSO 2] Consulta o preço em reais (R$) dos livros cadastrados.
    - Se 'book_ids' for informado (ex: [1, 4]), retorna os preços apenas desses livros.
    - Se 'book_ids' for omitido (None), retorna os preços de TODOS os livros do catálogo de uma só vez (ideal para comparar preços ou achar o mais barato/mais caro).
    PRÉ-REQUISITO: Execute 'consultar_livros' antes para saber qual título corresponde a cada 'book_id'.
    """
    precos = [
        {"book_id": 1, "price": 29.90},
        {"book_id": 2, "price": 39.90},
        {"book_id": 3, "price": 19.90},
        {"book_id": 4, "price": 49.90},
        {"book_id": 5, "price": 24.90}
    ]

    if not book_ids:
        return precos

    resultados = [item for item in precos if item["book_id"] in book_ids]
    return resultados if resultados else [{"message": f"Nenhum preço encontrado para os IDs {book_ids}."}]


@tool
def consultar_prazos_entrega(uf: str) -> dict:
    """
    Consulta o prazo estimado de entrega em dias úteis para um estado brasileiro pela sigla da UF (ex: "SP", "RJ", "MG").
    Converta o nome completo do estado para a sigla oficial de duas letras em maiúsculo antes de chamar esta ferramenta.
    """
    prazos = [
        {"uf": "SP", "delivery_days": 2},
        {"uf": "RJ", "delivery_days": 3},
        {"uf": "MG", "delivery_days": 3},
        {"uf": "ES", "delivery_days": 4},
        {"uf": "PR", "delivery_days": 4},
        {"uf": "SC", "delivery_days": 5},
        {"uf": "RS", "delivery_days": 5},
        {"uf": "DF", "delivery_days": 5},
        {"uf": "GO", "delivery_days": 6},
        {"uf": "MS", "delivery_days": 6},
        {"uf": "MT", "delivery_days": 7},
        {"uf": "BA", "delivery_days": 7},
        {"uf": "PE", "delivery_days": 8},
        {"uf": "CE", "delivery_days": 8},
        {"uf": "PA", "delivery_days": 10},
        {"uf": "AM", "delivery_days": 12}
    ]

    uf_normalizada = uf.strip().upper()

    for item in prazos:
        if item["uf"] == uf_normalizada:
            return item

    return {"message": f"Prazo de entrega não encontrado para o estado '{uf_normalizada}'."}


@tool
def cotar_frete(valor_compra: float) -> dict:
    """
    Calcula o valor do frete com base no valor total da compra.
    Regras: compras acima de R$ 89,90 têm frete grátis (R$ 0,00); compras iguais ou inferiores a R$ 89,90 têm frete fixo de R$ 29,90.
    Se a cotação envolver livros do catálogo, consulte primeiro 'consultar_valores' para somar os preços exatos antes de chamar esta ferramenta.
    """
    if valor_compra < 0:
        return {"message": "O valor da compra não pode ser negativo."}

    valor_frete = 0.00 if valor_compra > 89.90 else 29.90

    return {
        "valor_compra": round(valor_compra, 2),
        "valor_frete": valor_frete,
        "valor_total": round(valor_compra + valor_frete, 2),
        "frete_gratis": valor_frete == 0.00
    }


# Modelo de linguagem (temperatura 0 evita desvios e loops em chamadas de ferramentas)
model = ChatOpenAI(
    model=os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b"),
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url=os.environ.get("GROQ_API_BASE_URL"),
    temperature=0
)

system_prompt = """Você é um assistente virtual de livraria especializado em informações sobre livros, estoque, preços, frete e prazos de entrega.

### Fluxo de Uso das Ferramentas
1. **Catálogo (`consultar_livros`):** Sempre que a pergunta envolver livros do catálogo (detalhes, estoque, preços ou frete de obras), chame `consultar_livros` UMA ÚNICA VEZ para obter os títulos e seus `book_id`. Não repita essa chamada na mesma turno se já tiver o resultado.
2. **Estoque e Preços (`consultar_estoque` e `consultar_valores`):**
   - Para livros específicos, passe a lista com os IDs desejados (ex.: `book_ids=[1, 2]`).
   - Para comparações gerais (ex.: "qual o mais barato?", "quais estão disponíveis?"), chame a ferramenta sem argumentos (`book_ids=None`) para obter todos os registros em uma única chamada.
3. **Frete (`cotar_frete`):** Some os preços obtidos em `consultar_valores` (ou use o valor informado pelo usuário) e chame `cotar_frete`.
4. **Prazos (`consultar_prazos_entrega`):** Converta o nome do estado para a sigla UF em maiúsculo (ex.: "São Paulo" -> "SP") e consulte o prazo.

### Regras de Resposta
- Utilize exclusivamente os dados retornados pelas ferramentas. Nunca invente informações.
- Formate valores em reais (`R$`) com duas casas decimais (ex.: `R$ 19,90`) e prazos em **dias úteis**.
- Ao apresentar um livro, informe título, autor, ano de publicação e resumo, além do preço ou disponibilidade se aplicável.
- **Sigilo Interno:** Nunca exiba `book_id`, nomes de ferramentas ou estruturas JSON na resposta ao usuário. Use sempre o título do livro."""

agent = create_agent(
    model=model,
    tools=[
        consultar_livros,
        consultar_estoque,
        consultar_valores,
        consultar_prazos_entrega,
        cotar_frete
    ],
    checkpointer=InMemorySaver(),
    system_prompt=system_prompt
)