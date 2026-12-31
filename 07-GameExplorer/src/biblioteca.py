import json
from pathlib import Path

ARQUIVO_BIBLIOTECA = Path(__file__).with_name("biblioteca.json")

jogos = []

def adicionar_jogo(jogo):
    jogos.append(jogo)
    salvar_biblioteca()
    return True

def listar_jogos():
    if not jogos:
        print("Nenhum jogo cadastrado.")
        return

    print("\n===== JOGOS CADASTRADOS =====")

    for indice, jogo in enumerate(jogos, start=1):
        print(f"{indice} - {jogo['nome']} | Status: {jogo['status']}")

def buscar_jogo(nome):
    resultados = []
    for jogo in jogos:
        if nome.casefold() in jogo["nome"].casefold():
            resultados.append(jogo)
    return resultados

def alterar_status(jogo, novo_status):
    jogo["status"] = novo_status
    salvar_biblioteca()
    return True

def obter_jogos():
    return jogos

def remover_jogo(jogo):
    jogos.remove(jogo)
    salvar_biblioteca()
    return True

def salvar_biblioteca():
    with open(ARQUIVO_BIBLIOTECA, "w", encoding="utf-8") as arquivo:
        json.dump(jogos, arquivo, ensure_ascii=False, indent=4)
    return True

def carregar_biblioteca():
    if not ARQUIVO_BIBLIOTECA.exists():
        return False

    try:
        with open(ARQUIVO_BIBLIOTECA, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

    except json.JSONDecodeError:
        print("Erro: arquivo da biblioteca contém dados inválidos.")
        return False

    if not isinstance(dados, list):
        print("Erro: formato da biblioteca inválido.")
        return False

    if not all(isinstance(jogo, dict) for jogo in dados):
        print("Erro: dados dos jogos em formato inválido.")
        return False

    if not all("nome" in jogo and "status" in jogo for jogo in dados):
        print("Erro: jogo sem campos obrigatórios.")
        return False

    if not all(isinstance(jogo["nome"], str) and isinstance(jogo["status"], str) for jogo in dados):
        print("Erro: nome e status devem ser textos.")
        return False

    jogos.clear()
    jogos.extend(dados)

    return True