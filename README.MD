# Apolo AI - Voice Pair Programmer

O Apolo e um assistente de voz projetado para rodar no terminal Linux. Diferente de assistentes comuns, ele foi configurado com uma persona de "Senior Developer": ele analisa o contexto do seu projeto, entende a arquitetura, mas nao gera blocos de codigo prontos.

O Apolo não é um modelo de IA generativa, ele é uma forma diferente de utilizar o modelo famoso do Gemini de uma forma diferente e que pode ser mais interessante

O objetivo e promover o Pair Programming Ativo: ele te guia pela logica, aponta erros e sugere caminhos, mantendo suas maos no teclado e sua mente focada na solucao.

## Funcionalidades

- Interacao 100% por Voz: Comandos de entrada e respostas faladas, permitindo codar sem trocar de janela.
- Contexto Dinamico: Capacidade de ler e analisar todos os arquivos do projeto atual para dar respostas precisas sobre sua arquitetura.
- Respostas em Streaming (Async): Arquitetura assincrona que comeca a falar a resposta enquanto o texto ainda esta sendo gerado pela IA, garantindo fluidez na conversa.
- No-Code Output: Instrucao de sistema rigorosa para explicar a logica ao inves de cuspir codigo pronto.

## Tecnologias Utilizadas

- Python 3.10+
- Google Gemini API (Modelo gemini-2.5-flash)
- SpeechRecognition (Google Speech API)
- Edge TTS (Sintese de voz neural gratuita)
- Pygame (Manipulacao de audio)
- Asyncio (Gerenciamento de concorrencia)

## Pre-requisitos (Linux)

Como o projeto lida com audio nativo no Linux, algumas dependencias do sistema sao necessarias antes de instalar as bibliotecas Python.

No Ubuntu/Debian, execute:

sudo apt-get update
sudo apt-get install python3-pyaudio portaudio19-dev ffmpeg

## Instalacao e Configuracao

1. Clone o repositorio:
   git clone https://github.com/GustavoSantos29/Apolo_Dev_Partner.git
   cd apolo-ai

2. Crie e ative o Ambiente Virtual (venv):
   python3 -m venv venv
   source venv/bin/activate

3. Instale as Dependencias:
   pip install -r requirements.txt


4. Configuracao da API Key:
   Abra o arquivo main.py e procure pela variavel API_KEY ( está no começo do script ).
   Substitua "SUA_CHAVE_AQUI" pela sua chave da API do Google Gemini AI Studio.

5. Rode o arquivo setup_audios.py:
    Ele serve para criar alguns recursos de audio que o apolo utiliza para não demorar tanto nas respostas
## Como Usar

Com o ambiente virtual ativado, execute o assistente:

python main.py

### O Fluxo de Inicializacao:

1. Carregamento de Contexto:
   O terminal perguntara: "Deseja ler os arquivos do projeto atual e enviar ao Apolo? (S/N)"
   - Se 'S' (Sim): O script pedira o caminho da pasta do projeto (ex: /home/user/meu-projeto). O Apolo lera o codigo (ignorando node_modules, .git, etc.) para entender onde voce esta trabalhando.
   - Se 'N' (Nao): Ele inicia no modo "Conversa Livre", sem conhecimento do seu codigo.

2. Interacao:
   Apos iniciar, voce vera a mensagem "Ouvindo...". Basta dizer uma das palavras de ativacao: ( Em testes que fiz ele funciona melhor com a palavra Apolo do que com as demais )
   "Apolo", "Mano", "O Mano", "Beleza Apolo"

   Exemplo: "Apolo, estou tomando um erro de NullPointer no arquivo de usuario, como eu resolvo?"

3. Encerrar:
   Diga "Tchau" ou "Sair" para fechar o programa. ( Ou simplesmente feche o terminal )

## Notas sobre Logs do Linux (ALSA)

Ao iniciar, voce pode ver mensagens de erro no terminal relacionadas ao ALSA ou Jack Server. Isso e normal no Linux quando bibliotecas de audio sondam os drivers de som. Se o script exibir "Ouvindo..." logo em seguida, significa que esta funcionando corretamente. Ignore os logs do sistema.



## Sugestões de alterações

Você pode ter que alterar IGNORE_DIRS ou IGNORE_FILES para o seu projeto ser lido corretamente a depender do projeto, essas variaveis existem para não lotar o contexto com conteudo desnecessário.

Você também pode querer alterar o prompt presente em SYSTEM_INSTRUCTION, ele define a personalidade do Apolo, sinta-se a livre para testar uma personalidade que te agrade mais.


## Licenca

Este projeto e de codigo aberto. Sinta-se livre para contribuir ou modificar para seu uso pessoal.
