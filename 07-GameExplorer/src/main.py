import sys
from auth import obter_credenciais, obter_token
from biblioteca import adicionar_jogo, listar_jogos, buscar_jogo, alterar_status, obter_jogos, remover_jogo, carregar_biblioteca

from igdb_api import (
    buscar_jogos,
    obter_detalhes_jogo,
    preparar_jogo
)

def exibir_jogo(jogo):

    print(f"Nome: {jogo['nome']}")
    print(f"Data de lançamento: {jogo['data_lancamento']}")
    print(f"Gêneros: {jogo['generos']}")
    print(f"Plataformas: {jogo['plataformas']}")
    print("Resumo:")
    print(jogo["resumo"])
    print(f"Avaliação: {jogo['rating']}")

def selecionar_status():

    print("\nEscolha o status do jogo:")
    print("1 - Quero Jogar")
    print("2 - Jogando")
    print("3 - Finalizado")
    print("4 - Abandonado")

    status = input("Digite uma opção: ")

    if status == "1":
        return "Quero Jogar"
    elif status == "2":
        return "Jogando"
    elif status == "3":
        return "Finalizado"
    elif status == "4":
        return "Abandonado"
    else:
        print("Opção inválida.")
        return None

def exibir_menu():

    print("\n===== GAME EXPLORER =====")
    print("1 - Buscar jogo na IGDB")
    print("2 - Listar jogos da biblioteca")
    print("3 - Buscar jogo na biblioteca")
    print("4 - Alterar status de um jogo")
    print("5 - Remover jogo da biblioteca")
    print("6 - Sair")

    return input("Escolha uma opção: ")

def main():

    carregar_biblioteca()

    # Obtém as credenciais da aplicação
    client_id, _ = obter_credenciais()

    # Obtém o token necessário para acessar a API
    token = obter_token()

    if token is None:
        print("Não foi possível autenticar na Twitch.")
        sys.exit(1)

    while True:
        opcao = exibir_menu()

        if opcao == "1":
            nome_jogo = input("Digite o nome do jogo: ").strip()

            if not nome_jogo:
                print("O nome do jogo não pode estar vazio.")
                continue

            if len(nome_jogo) > 100:
                print("O nome do jogo não pode ultrapassar 100 caracteres.")
                continue

            resultados = buscar_jogos(token, client_id, nome_jogo)

            if resultados is None:
                print("Não foi possível realizar a busca.")
                continue

            if not resultados:
                print("Jogo não encontrado.")
                continue

            for indice, jogo in enumerate(resultados, start=1):
                print(indice, "-", jogo["name"])

            try:
                escolha = int(input("Escolha um jogo: "))
            except ValueError:
                print("Escolha inválida.")
                continue

            if escolha < 1 or escolha > len(resultados):
                print("Escolha inválida.")
                continue

            jogo_escolhido = resultados[escolha - 1]
            jogo_id = jogo_escolhido["id"]

            detalhes_jogo = obter_detalhes_jogo(
                token,
                client_id,
                jogo_id
            )

            if detalhes_jogo is None:
                print("Não foi possível obter os detalhes do jogo.")
                continue

            jogo_preparado = preparar_jogo(
                token,
                client_id,
                detalhes_jogo
            )

            if jogo_preparado is None:
                print("Não foi possível preparar os dados do jogo.")
                continue

            exibir_jogo(jogo_preparado)

            resposta = input(
                "\nDeseja adicionar este jogo à biblioteca? [S/N] "
            ).strip().upper()

            if resposta == "S":
                status = selecionar_status()

                if status is None:
                    continue

                jogo_preparado["status"] = status

                adicionar_jogo(jogo_preparado)
                print("Jogo adicionado à biblioteca com sucesso!")

            elif resposta == "N":
                print("Cadastro cancelado.")
            else:
                print("Opção inválida.")

        elif opcao == "2":
            listar_jogos()
            
        elif opcao == "3":
            nome = input("Digite o nome do jogo que deseja buscar: ").strip()

            if not nome:
                print("O nome do jogo não pode estar vazio.")
                continue

            resultados = buscar_jogo(nome)

            if not resultados:
                print("Nenhum jogo encontrado na biblioteca.")
                continue

            print("\n===== RESULTADOS DA BUSCA =====")

            for indice, jogo in enumerate(resultados, start=1):
                print(f"{indice} - {jogo['nome']} | Status: {jogo['status']}")

        elif opcao == "4":
            jogos_biblioteca = obter_jogos()

            if not jogos_biblioteca:
                print("Nenhum jogo cadastrado.")
                continue

            listar_jogos()

            try:
                escolha = int(input("Escolha o jogo: "))
            except ValueError:
                print("Escolha inválida.")
                continue

            if escolha < 1 or escolha > len(jogos_biblioteca):
                print("Escolha inválida.")
                continue

            jogo_escolhido = jogos_biblioteca[escolha - 1]

            novo_status = selecionar_status()

            if novo_status is None:
                continue

            alterar_status(jogo_escolhido, novo_status)

            print("Status do jogo atualizado com sucesso!")

        elif opcao == "5":
            jogos_biblioteca = obter_jogos()

            if not jogos_biblioteca:
                print("Nenhum jogo cadastrado.")
                continue

            listar_jogos()

            try:
                escolha = int(input("Escolha o jogo que deseja remover: "))
            except ValueError:
                print("Escolha inválida.")
                continue

            if escolha < 1 or escolha > len(jogos_biblioteca):
                print("Escolha inválida.")
                continue

            jogo_escolhido = jogos_biblioteca[escolha - 1]

            resposta = input(
                f"Deseja realmente remover {jogo_escolhido['nome']}? [S/N] "
            ).strip().upper()

            if resposta == "S":
                remover_jogo(jogo_escolhido)
                print("Jogo removido da biblioteca com sucesso!")

            elif resposta == "N":
                print("Remoção cancelada.")

            else:
                print("Opção inválida.")

        elif opcao == "6":
            print("Saindo do GameExplorer...")
            break

        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
