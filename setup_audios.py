import asyncio
import os
import edge_tts

# Configurações iguais às do Apolo
VOZ = "pt-BR-AntonioNeural"
VELOCIDADE = "+20%"  
PASTA_CACHE = "cache_espera"

FRASES_ESPERA = [
    "Peraí...",
    "Deixa eu ver...",
    "Calma aí...",
    "Hum, deixa eu pensar...",
    "Guenta um segundo..."
    "Segura aí...",
    "Pera aí mano...",
    "Relaxa que eu sei...",
    "Guenta aí um segundo...",

]

async def gerar_audios():
    if not os.path.exists(PASTA_CACHE):
        os.makedirs(PASTA_CACHE)
        print(f"Pasta '{PASTA_CACHE}' criada.")

    print(f"Gerando {len(FRASES_ESPERA)} frases de espera...")

    for i, frase in enumerate(FRASES_ESPERA):
        caminho_arquivo = os.path.join(PASTA_CACHE, f"espera_{i}.mp3")
        
        # Só gera se não existir (pra você poder rodar de novo sem perder tempo)
        if not os.path.exists(caminho_arquivo):
            communicate = edge_tts.Communicate(frase, VOZ, rate=VELOCIDADE)
            await communicate.save(caminho_arquivo)
            print(f"Gerado: {frase}")
        else:
            print(f"Pulado (já existe): {frase}")

    print("\nTudo pronto! Agora pode rodar o main.py")

if __name__ == "__main__":
    asyncio.run(gerar_audios())