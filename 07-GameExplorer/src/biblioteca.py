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

