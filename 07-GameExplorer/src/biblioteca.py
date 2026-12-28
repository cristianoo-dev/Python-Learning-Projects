jogos = []

def adicionar_jogo(jogo):
    jogos.append(jogo)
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

    return True

def obter_jogos():
    return jogos

def remover_jogo(jogo):
    jogos.remove(jogo)
    return True
