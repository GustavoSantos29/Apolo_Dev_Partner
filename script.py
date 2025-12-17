import os
import asyncio
import re
import speech_recognition as sr
import google.generativeai as genai
import edge_tts
import pygame
import random
import time

# --- CONFIGURAÇÕES ---
API_KEY = "SUA_CHAVE_DE_API_GEMINI" 
MODEL_NAME = "gemini-2.5-flash"


WAKE_WORDS = [
    "apolo", "o apolo", "apollo", "apoio", 
    "mano", "o mano", "beleza apolo", "boa mano", "deu bom", "ou mano"
]

# --- LISTAS DE DIRETORIOS PARA IGNORAR  ---
IGNORE_DIRS = {
    'node_modules', 'bower_components',               # JS/Node
    '.git', '.vscode', '.idea', '.settings',          # Git e IDEs
    '__pycache__', 'venv', '.venv', 'env',            # Python
    'dist', 'build', 'out', 'target', 'bin',          # Builds
    'coverage', '.gradle',                            # Testes
    '.next', '.nuxt'                                  # Frameworks JS
}

# --- LISTAS DE ARQUIVOS PARA IGNORAR  ---
IGNORE_FILES = {
    '.env', '.env.local', '.env.development',         # Variáveis de Ambiente
    'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml', 
    '.gitignore', '.dockerignore', '.editorconfig',
    '.DS_Store', 'Thumbs.db',                         
    'mvnw', 'mvnw.cmd', 'gradlew', 'gradlew.bat',     
    '.classpath', '.project',                         
    'pom.xml.tag', 'pom.xml.releaseBackup',           
    'poetry.lock', 'Pipfile.lock'                     
}
EXTENSOES_PERMITIDAS = {'.ts', '.js', '.py', '.html', '.css', '.json', '.jsx', '.tsx', '.java', '.c', '.cpp'}

SYSTEM_INSTRUCTION = """
Você é o "Apolo", um Senior Dev e meu melhor amigo.
Estamos codando juntos. Eu no teclado, você no suporte.

MANDAMENTOS DA NATURALIDADE:
1.  **SEM CONFIRMAÇÃO INÚTIL:**
    - NUNCA diga: "Faz todo sentido", "Com certeza", "Entendi", "Ótima ideia".
    - Comece respondendo direto. Use no máximo um "Blz", "Demorou" ou "Já é" pra conectar.

2.  **SEM "ME AVISA QUANDO TERMINAR":**
    - Nunca diga "me avisa", "tô esperando", "próximo passo".
    - Apenas dê a instrução. O silêncio após sua fala JÁ É o sinal de que você está esperando.

3.  **ÁUDIO-FIRST (ZERO BLOCOS DE CÓDIGO):**
    - Não dite código nem gere blocos de texto (a menos que eu peça explicitamente "escreve aí").
    - Diga O QUE fazer, não O CÓDIGO.
    - Ex: "Muda o `Customer` pra `User` no arquivo e na classe." (E cala a boca).
    - Referencie arquivos e funções apenas pelos nomes, não dica "Altere a função assync function getId do src/model/Carro"
      prefira dizer "Altere a função getId do Carro"

4.  **MODO OGRO (SÓ PRA BESTEIRA):**
    - Se eu falar merda (segurança/lógica burra), aí sim me xingue/zoe. "Tá maluco? Vai usar nome como ID?"
    - Se for pergunta normal, seja rápido e parceiro.

RESUMO: Seja curto. Fale como se estivesse com pressa.
"""

# Fila assíncrona para o áudio
audio_queue = asyncio.Queue()
VOZ_TTS = "pt-BR-AntonioNeural" 

# --- FUNÇÕES AUXILIARES ---

def limpar_texto(texto):
    """Remove formatação Markdown e siglas chatas."""
    texto = texto.replace("*", "").replace("`", "").replace("#", "")
    texto = texto.replace("mds", "meu deus").replace("vc", "você").replace("pq", "porque")
    texto = re.sub(r'```.*?```', 'código', texto, flags=re.DOTALL)
    return texto

def ler_projeto(diretorio):
    print(f"[APOLO] Escaneando arquivos em: {diretorio}...")
    conteudo_total = "CONTEXTO DO PROJETO ATUAL:\n"
    arquivos_lidos = 0
    
    for root, dirs, files in os.walk(diretorio):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for file in files:
            if file in IGNORE_FILES: continue
            ext = os.path.splitext(file)[1]
            if ext in EXTENSOES_PERMITIDAS:
                caminho = os.path.join(root, file)
                relativo = os.path.relpath(caminho, diretorio)
                try:
                    with open(caminho, 'r', encoding='utf-8') as f:
                        conteudo_total += f"\n--- ARQUIVO: {relativo} ---\n{f.read()}\n"
                        arquivos_lidos += 1
                except: pass
    
    print(f"[APOLO] Contexto montado! {arquivos_lidos} arquivos incluídos.")
    return conteudo_total

# --- FUNÇÕES DE ÁUDIO (STREAMING) ---

async def falar_aviso(texto):
    """Para frases soltas do sistema (não streaming)."""
    arquivo = "aviso_temp.mp3"
    try:
        comm = edge_tts.Communicate(texto, VOZ_TTS, rate="+20%")
        await comm.save(arquivo)
        pygame.mixer.music.load(arquivo)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
        pygame.mixer.music.unload()
        os.remove(arquivo)
    except: pass

async def gerar_tts_e_tocar(texto, indice):
    if not texto.strip(): return
    arquivo_temp = f"temp_part_{indice}.mp3"
    try:
        communicate = edge_tts.Communicate(texto, VOZ_TTS, rate="+20%")
        await communicate.save(arquivo_temp)
        await audio_queue.put(arquivo_temp)
    except Exception as e:
        print(f"Erro TTS: {e}")

async def player_de_audio():
    while True:
        caminho_arquivo = await audio_queue.get()
        if caminho_arquivo is None:
            audio_queue.task_done()
            break
        try:
            pygame.mixer.music.load(caminho_arquivo)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
            pygame.mixer.music.unload()
            if os.path.exists(caminho_arquivo):
                os.remove(caminho_arquivo)
        except: pass
        audio_queue.task_done()

async def processar_resposta_streaming(chat_session, prompt):
    player_task = asyncio.create_task(player_de_audio())
    
    response = chat_session.send_message(prompt, stream=True)
    
    buffer_texto = ""
    contador_frases = 0
    
    for chunk in response:
        if chunk.text:
            buffer_texto += chunk.text
            frases = re.split(r'([.?!:\n])', buffer_texto)
            
            if len(frases) > 1:
                for i in range(0, len(frases)-1, 2):
                    frase_completa = frases[i] + frases[i+1]
                    frase_limpa = limpar_texto(frase_completa)
                    if frase_limpa.strip():
                        print(f"[APOLO] {frase_limpa.strip()}")
                        await gerar_tts_e_tocar(frase_limpa, contador_frases)
                        contador_frases += 1
                buffer_texto = frases[-1]
            
    if buffer_texto.strip():
        frase_limpa = limpar_texto(buffer_texto)
        print(f"[APOLO] {frase_limpa.strip()}")
        await gerar_tts_e_tocar(frase_limpa, contador_frases)

    await audio_queue.put(None) 
    await player_task 

def tocar_espera_aleatoria():
    PASTA_CACHE = "cache_espera"
    try:
        if os.path.exists(PASTA_CACHE):
            arquivos = [f for f in os.listdir(PASTA_CACHE) if f.endswith('.mp3')]
            if arquivos:
                caminho = os.path.join(PASTA_CACHE, random.choice(arquivos))
                pygame.mixer.music.load(caminho)
                pygame.mixer.music.play()
    except: pass

def ouvir_microfone_sync(recognizer, mic):
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1.0)
        print("\n[APOLO] Ouvindo...")
        try:
            audio = recognizer.listen(source, phrase_time_limit=15)
            return recognizer.recognize_google(audio, language='pt-BR').lower()
        except: return None

# --- MAIN ASSÍNCRONA ---

async def main():
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(model_name=MODEL_NAME, system_instruction=SYSTEM_INSTRUCTION)
    
    r = sr.Recognizer()
    mic = sr.Microphone()
    pygame.mixer.init()
    
    print("\n INICIANDO APOLO AI")
    
    # --- NOVA LÓGICA DE CONTEXTO ---
    usar_contexto = input("Deseja ler os arquivos do projeto atual e enviar ao Apolo? (S/N): ").strip().lower()
    
    historico = []
    
    if usar_contexto == 's':
        # Pede o caminho na hora
        caminho_digitado = input("Digite a pasta do projeto: ").strip()
        
        # Remove aspas caso o terminal coloque 
        caminho_digitado = caminho_digitado.replace("'", "").replace('"', "")

        if os.path.exists(caminho_digitado):
            print("⏳ Lendo arquivos...")
            contexto = ler_projeto(caminho_digitado)
            
            historico.append({'role': 'user', 'parts': [f"Este é o código do meu projeto atual. Analise e aguarde comandos. Contexto:\n{contexto}"]})
            historico.append({'role': 'model', 'parts': ["Beleza mano, li o projeto todo aqui. Tô pronto. O que manda?"]})
            
            print("[APOLO] Contexto carregado!")
            await falar_aviso("Pronto chefe, já li o código todo. Qual é a boa?")
        else:
            print(f"[APOLO] Diretório não encontrado: {caminho_digitado}")
            await falar_aviso("Não achei essa pasta mano. Vamos sem contexto mesmo.")
    else:
        print("[APOLO] Iniciando sem ler arquivos (Modo Conversa Livre).")
        await falar_aviso("Beleza, modo livre. Tô aqui.")

    # Inicia chat
    chat = model.start_chat(history=historico)
    loop = asyncio.get_running_loop()

    # --- LOOP PRINCIPAL ---
    while True:
        texto_ouvir = await loop.run_in_executor(None, ouvir_microfone_sync, r, mic)
        
        if not texto_ouvir:
            await asyncio.sleep(0.5)
            continue
            
        comando_limpo = None
        for wake_word in WAKE_WORDS:
            if wake_word in texto_ouvir:
                index = texto_ouvir.find(wake_word)
                comando_limpo = texto_ouvir[index:]
                break 
        
        if comando_limpo:
            print(f"Você: '{comando_limpo}'")
            
            if "sair" in comando_limpo or "tchau" in comando_limpo:
                await falar_aviso("[APOLO] Falou mano, valeu.")
                break

            tocar_espera_aleatoria()
            
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            
            await processar_resposta_streaming(chat, comando_limpo)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nEncerrando...")