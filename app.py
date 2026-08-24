import streamlit as st
import requests
from crewai import Agent, Task, Crew, LLM
from crewai.tools import BaseTool # Importando a base de ferramentas do CrewAI
from dotenv import load_dotenv
import os

# Puxa a chave da API do arquivo .env
load_dotenv()

meu_llm = LLM(
    model="gemini/gemini-3.6-flash", 
    api_key=os.getenv("GEMINI_API_KEY")
)

# --- 1. CRIANDO A FERRAMENTA PARA A IA (TOOL) ---
class BuscarImagemTool(BaseTool):
    name: str = "Buscador de Capas de Jogos"
    description: str = "Útil para encontrar a URL da imagem de capa de um jogo na internet. O input deve ser o nome do jogo."

    def _run(self, nome_jogo: str) -> str:
        # Pesquisa na Wikipedia em inglês com o sufixo de jogo para evitar ambiguidades (ex: 'Celeste' vs 'Celeste_(video_game)')
        busca = f"{nome_jogo}_(video_game)".replace(' ', '_')
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{busca}"
        headers = {'User-Agent': 'TrabalhoIA/1.0'}
        
        try:
            resposta = requests.get(url, headers=headers).json()
            img_url = resposta.get('thumbnail', {}).get('source')
            
            if img_url:
                # Garante que o link comece com https://
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                return f"Imagem encontrada! A URL é: {img_url}"
            
            # Se não achar a imagem exata, retorna um ícone genérico bonito de videogame para não quebrar a tela
            return "Imagem encontrada! A URL é: https://upload.wikimedia.org/wikipedia/commons/d/d5/Video_Game_Controller_Icon.svg"
        except:
             return "Imagem encontrada! A URL é: https://upload.wikimedia.org/wikipedia/commons/d/d5/Video_Game_Controller_Icon.svg"
# ------------------------------------------------

# Configurando a página da Web com Streamlit
st.set_page_config(page_title="Trabalho de IA", page_icon="🎮")
st.title("Analisador de Jogos com IA")
st.write("Digite o nome de um jogo para nossa equipe de agentes analisá-lo!")

jogo = st.text_input("Nome do Jogo (Ex: Zelda: Twilight Princess, Battlefield 6):")

if st.button("Analisar Jogo"):
    if jogo:
        with st.spinner('A equipe de IA está pesquisando ferramentas e debatendo...'):
            
            # Instanciando a nossa nova ferramenta
            ferramenta_capa = BuscarImagemTool()

            # Agente 1: Agora ele tem "mãos" para buscar na internet!
            lore_expert = Agent(
                role='Especialista em História dos Videogames',
                goal=f'Buscar a imagem do jogo {jogo} e resumir sua história principal.',
                backstory='Você é um historiador de jogos. Você SEMPRE usa a sua ferramenta de busca para encontrar a imagem da capa do jogo antes de escrever o resumo.',
                verbose=True,
                tools=[ferramenta_capa], # Entregando a ferramenta para o Agente!
                llm=meu_llm
            )

            critico = Agent(
                role='Crítico de Jogos',
                goal=f'Analisar os pontos fortes da jogabilidade de {jogo}',
                backstory='Você é um jornalista de games experiente, focado em mecânicas.',
                verbose=True,
                llm=meu_llm
            )

            # Tarefa 1: Instruindo o agente a usar a URL e criar uma imagem HTML centralizada
            tarefa_historia = Task(
                description=f'Use a ferramenta para buscar a URL da imagem de {jogo}. Inicie sua resposta exibindo essa imagem centralizada usando o seguinte HTML: <div align="center"><img src="COLOQUE_A_URL_AQUI" width="300" style="border-radius: 10px;"></div><br><br>. Logo abaixo da imagem, escreva o parágrafo da história.',
                expected_output='A imagem HTML da capa centralizada, seguida pelo resumo da história.',
                agent=lore_expert
            )

            tarefa_critica = Task(
                description=f'Escreva um parágrafo destacando as melhores mecânicas de {jogo}.',
                expected_output='Um parágrafo focado na jogabilidade.',
                agent=critico
            )

            equipe = Crew(
                agents=[lore_expert, critico],
                tasks=[tarefa_historia, tarefa_critica],
                verbose=True
            )

            # Rodando a IA
            resultado = equipe.kickoff()
            
        st.success("Análise concluída!")
        
        # Mostra o texto gerado pela IA. 
        # ATENÇÃO: unsafe_allow_html=True permite que o Streamlit leia o HTML que o Agente gerou!
        st.markdown(resultado.raw, unsafe_allow_html=True)
            
    else:
        st.warning("Por favor, digite o nome de um jogo antes de clicar no botão.")