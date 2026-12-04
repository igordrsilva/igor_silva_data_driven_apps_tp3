# 📚 Biblioteca Virtual — Assistente Inteligente com LangChain e ReAct

Assistente virtual conversacional desenvolvido em Python com **LangChain**, **LangGraph**, **Groq** e **Streamlit** para automatizar o atendimento, consulta de catálogo, verificação de estoque, precificação, cotação de frete e cálculo de prazos de entrega de uma livraria/biblioteca virtual.

---

## 🎯 Definição do Problema

### O Problema
Em operações de comércio eletrônico e atendimento de livrarias, clientes frequentemente realizam perguntas abertas e compostas em linguagem natural — como *"Qual é o livro mais barato e quanto fica o frete dele para São Paulo?"* ou *"Se eu levar dois livros específicos, ganho frete grátis?"*. 

Sistemas tradicionais baseados em menus estáticos, filtros manuais ou árvores de decisão rígidas (`if/else`) exigem que o usuário navegue por diversas telas, consulte tabelas separadas (catálogo, disponibilidade, preços e logística) e faça cálculos por conta própria, gerando atrito na jornada de compra e sobrecarga no atendimento humano.

### Objetivo da Aplicação
Desenvolver um agente inteligente baseado na arquitetura **ReAct (Reasoning + Acting)** capaz de interpretar solicitações em linguagem natural, consultar autonomamente múltiplas ferramentas externas, cruzar informações de negócio, manter o contexto da conversa e entregar respostas precisas, amigáveis e consolidadas.

### Público-Alvo
* **Clientes e leitores:** Pessoas interessadas em pesquisar obras literárias, verificar disponibilidade imediata, comparar valores e simular condições de envio antes da compra.
* **Equipes de atendimento e operação:** Livrarias e bibliotecas digitais que buscam automatizar dúvidas recorrentes de pré-venda e suporte logístico.

### Principais Funcionalidades Planejadas
* **Consulta de Catálogo (`consultar_livros`):** Busca de título, autor, ano de publicação e resumo das obras cadastradas.
* **Verificação de Estoque (`consultar_estoque`):** Consulta individual ou em lote da quantidade de exemplares disponíveis.
* **Consulta e Comparação de Preços (`consultar_valores`):** Retorno de preços unitários ou listagem completa para comparação (mais barato, mais caro, soma de carrinho).
* **Cotação Automática de Frete (`cotar_frete`):** Aplicação dinâmica da regra comercial (*frete grátis para compras acima de R$ 89,90; taxa fixa de R$ 29,90 para valores iguais ou inferiores*).
* **Previsão de Entrega por Estado (`consultar_prazos_entrega`):** Conversão automática de estados brasileiros para siglas UF e consulta do prazo em dias úteis.
* **Memória Conversacional (`InMemorySaver`):** Retenção do histórico da sessão para resolver referências implícitas entre turnos de conversa.
* **Blindagem de Dados Internos:** Garantia de que identificadores internos (`book_id`), estruturas JSON e nomes técnicos de ferramentas nunca sejam expostos ao usuário final.

---

## 🧠 Arquitetura da Solução

O sistema é dividido em dois módulos principais:

* **`llm_agent.py` (Núcleo Cognitivo e Ferramentas):** Implementa o agente utilizando `create_agent` (LangChain/LangGraph) com o padrão **ReAct**, conectando o modelo de linguagem (`ChatOpenAI` apontando para a API da Groq) às 5 ferramentas decoradas com `@tool` e ao gerenciador de memória em sessão (`InMemorySaver`).
* **`app.py` (Interface Web):** Interface interativa construída em **Streamlit**, responsável por gerenciar o `thread_id` de cada conversa, exibir o guia de uso na barra lateral, renderizar o histórico de mensagens e tratar exceções de execução (como limites de recursão e falhas de conexão/autenticação).

---

## 🧪 Casos de Uso Testados e Resultados Observados

Para validar o comportamento do agente, foram executados os seguintes cenários práticos:

### Caso de Uso 1: Consulta de Catálogo e Detalhes de Obra
* **Entrada do usuário:** *"Me fale sobre o livro Dom Quixote."*
* **Fluxo ReAct observado:**
  1. **Pensamento:** O usuário solicita informações descritivas de uma obra. Preciso consultar o catálogo.
  2. **Ação:** Executa `consultar_livros()`.
  3. **Observação:** Localiza o registro correspondente a *Dom Quixote* (autor: Miguel de Cervantes, ano: 1605).
* **Resultado obtido:** O agente apresentou título, autor, ano de publicação e resumo completo da obra em português claro, omitindo o `book_id: 4`.

### Caso de Uso 2: Comparação de Preços e Disponibilidade (Raciocínio Multi-step)
* **Entrada do usuário:** *"Qual é o livro mais barato do catálogo e ele está disponível em estoque?"*
* **Fluxo ReAct observado:**
  1. **Pensamento:** Preciso mapear os títulos no catálogo e obter os preços e estoques de todos os itens.
  2. **Ação:** Executa `consultar_livros()`, seguido de `consultar_valores(book_ids=None)` e `consultar_estoque(book_ids=None)`.
  3. **Observação:** Identifica que o menor valor é `R$ 19,90` (`book_id: 3` — *O Pequeno Livro Vermelho*), cuja quantidade em estoque é `0`.
* **Resultado obtido:** O agente respondeu corretamente que o livro mais barato é **O Pequeno Livro Vermelho (R$ 19,90)**, alertando que o item encontra-se **indisponível no estoque** no momento.

### Caso de Uso 3: Memória Conversacional e Logística por Estado
* **Entrada Turno 1:** *"Quanto custa o livro Alcorão?"* $\rightarrow$ **Resposta:** *R$ 39,90.*
* **Entrada Turno 2:** *"E quanto fica o frete dele para o Rio Grande do Sul e qual o prazo?"*
* **Fluxo ReAct observado:**
  1. **Pensamento:** Pela memória da conversa, "dele" refere-se ao *Alcorão* (R$ 39,90). Preciso calcular o frete para esse valor e buscar o prazo para "RS".
  2. **Ação:** Executa `cotar_frete(valor_compra=39.90)` e `consultar_prazos_entrega(uf="RS")`.
  3. **Observação:** Frete = `R$ 29,90` (total `R$ 69,80`) e prazo = `5` dias úteis.
* **Resultado obtido:** O agente manteve o contexto sem exigir que o usuário repetisse o nome do livro, converteu "Rio Grande do Sul" para "RS" e informou os valores e prazos exatos.

### Caso de Uso 4: Regra de Frete Grátis em Compra Combinada
* **Entrada do usuário:** *"Se eu comprar Dom Quixote, Bíblia e Alcorão juntos, ganho frete grátis?"*
* **Fluxo ReAct observado:**
  1. **Pensamento:** Preciso obter os preços dos três livros, somá-los e validar a regra de frete.
  2. **Ação:** Executa `consultar_livros()`, depois `consultar_valores(book_ids=[1, 2, 4])`, soma `29.90 + 39.90 + 49.90 = 119.70` e executa `cotar_frete(valor_compra=119.70)`.
  3. **Observação:** `frete_gratis: True`, `valor_frete: 0.00`.
* **Resultado obtido:** O agente detalhou os preços individuais, apresentou o subtotal de **R$ 119,70** e confirmou que a compra possui **frete grátis** por ultrapassar R$ 89,90.

---

## ⚙️ Instruções para Execução do Código

### 1. Pré-requisitos
* Python **3.10** ou superior instalado.
* Uma chave de API válida da **Groq** (`GROQ_API_KEY`).

### 2. Clonar o Repositório
```bash
git clone [https://github.com/igordrsilva/igor_silva_data_driven_apps_tp3](https://github.com/igordrsilva/igor_silva_data_driven_apps_tp3)
cd igor_silva_data_driven_apps_tp3
```

### 3. Criar e Ativar um Ambiente Virtual
**Linux / macOS**
python -m venv venv
source venv/bin/activate

**Windows**
python -m venv venv
venv\Scripts\activate

### 4. Instalar as Dependências
pip install -r requirements.txt

### 5. Configurar as Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto com as seguintes chaves:
```bash
GROQ_API_KEY="sua_chave_api_da_groq_aqui"
GROQ_API_BASE_URL="[https://api.groq.com/openai/v1](https://api.groq.com/openai/v1)"
GROQ_MODEL="openai/gpt-oss-20b"
```

### 6. Executar a Aplicação
Inicie a interface web com o comando:
```bash
streamlit run app_2.py
```