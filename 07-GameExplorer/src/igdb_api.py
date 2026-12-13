import requests
from datetime import datetime, timezone

URL_JOGOS = "https://api.igdb.com/v4/games"
URL_GENEROS = "https://api.igdb.com/v4/genres"
URL_PLATAFORMAS = "https://api.igdb.com/v4/platforms"

def criar_headers(token, client_id):

    if (
        not isinstance(token, str)
        or not token.strip()
        or not isinstance(client_id, str)
        or not client_id.strip()
    ):
        print("As credenciais de autenticação estão em um formato inválido.")
        return None

    token = token.strip()
    client_id = client_id.strip()

    return {
        "Client-ID": client_id,
        "Authorization": f"Bearer {token}"
    }

def fazer_requisicao(url, headers, body):

    try: 
        response = requests.post(
            url,
            headers=headers,
            data=body,
            timeout=10
        )

        response.raise_for_status()

    except requests.exceptions.Timeout:
        print("A comunicação com a IGDB excedeu o tempo limite.")
        return None

    except requests.exceptions.HTTPError:
        print(f"Erro na comunicação com a IGDB. Código: {response.status_code}")
        return None

    except requests.exceptions.ConnectionError:
        print("Não foi possível estabelecer conexão com a IGDB.")
        return None

    except requests.exceptions.RequestException:
        print("Ocorreu um erro durante a requisição à IGDB.")
        return None

    return response

def obter_json(response):

    try:
        return response.json()

    except ValueError:
        print("A resposta da IGDB não está em um formato válido.")
        return None

def buscar_jogos(token, client_id, nome_jogo):
        
    if not isinstance(nome_jogo, str) or not nome_jogo.strip():
        print("O nome do jogo está em um formato inválido.")
        return None

    nome_jogo = nome_jogo.strip()

    if len(nome_jogo) > 100:
        print("O nome do jogo não pode ultrapassar 100 caracteres.")
        return None

    headers = criar_headers(token, client_id)

    if headers is None:
        return None

    body = f'''
        search "{nome_jogo}";
        fields id, name;
    '''

    response = fazer_requisicao(
        URL_JOGOS,
        headers,
        body
    )

    if response is None:
        return None

    dados = obter_json(response)

    if dados is None:
        return None

    if not isinstance(dados, list):
        print("A resposta da IGDB não está no formato esperado.")
        return None

    ids_encontrados = set()

    for jogo in dados:
        if (
            not isinstance(jogo, dict)
            or not isinstance(jogo.get("name"), str)
            or not jogo.get("name").strip()
            or isinstance(jogo.get("id"), bool)
            or not isinstance(jogo.get("id"), int)
            or jogo.get("id") <= 0
        ):
            print("Os resultados da busca não estão no formato esperado.")
            return None

        if jogo["id"] in ids_encontrados:
            print("A IGDB retornou jogos com IDs duplicados.")
            return None

        ids_encontrados.add(jogo["id"])

        jogo["name"] = jogo["name"].strip()

    return dados

def buscar_detalhes_jogo(token, client_id, jogo_id):

    if (
        isinstance(jogo_id, bool)
        or not isinstance(jogo_id, int)
        or jogo_id <= 0
    ):
        print("O ID do jogo está em um formato inválido.")
        return None

    headers = criar_headers(token, client_id)

    if headers is None:
        return None

    body = f'''
        where id = {jogo_id};
        fields id, name, summary, first_release_date, rating, genres, platforms;
    '''

    response = fazer_requisicao(
        URL_JOGOS,
        headers,
        body
    )

    if response is None:
        return None

    dados = obter_json(response)

    if dados is None:
        return None

    if not isinstance(dados, list) or len(dados) != 1:
        print("A resposta da IGDB não contém exatamente um jogo.")
        return None

    if not isinstance(dados[0], dict):
        print("Os detalhes do jogo não estão no formato esperado.")
        return None

    if (
        isinstance(dados[0].get("id"), bool)
        or not isinstance(dados[0].get("id"), int)
        or dados[0].get("id") != jogo_id
):
        print("O ID do jogo retornado pela IGDB não corresponde ao solicitado.")
        return None
    
    return dados[0]

def buscar_nomes(token, client_id, url, ids):

    if url not in (URL_GENEROS, URL_PLATAFORMAS):
        print("A URL informada está em um formato inválido.")
        return None
    
    if not isinstance(ids, list) or not ids or any(
        isinstance(id_jogo, bool)
        or not isinstance(id_jogo, int)
        or id_jogo <= 0
        for id_jogo in ids
    ):
        print("Os IDs recebidos estão em um formato inválido.")
        return None

    if len(ids) != len(set(ids)):
        print("A lista de IDs contém valores duplicados.")
        return None

    headers = criar_headers(token, client_id)

    if headers is None:
        return None

    ids_formatados = ",".join(map(str, ids))

    body = f'''
        where id = ({ids_formatados});
        fields id, name;
    '''

    response = fazer_requisicao(
        url,
        headers,
        body
    )

    if response is None:
        return None

    dados = obter_json(response)

    if dados is None:
        return None

    if not isinstance(dados, list):
        print("A resposta da IGDB não está no formato esperado.")
        return None

    if not dados:
        print("A IGDB não retornou nenhum registro para os IDs solicitados.")
        return None

    if len(dados) > len(ids):
        print("A IGDB retornou mais registros do que o solicitado.")
        return None

    if len(dados) < len(ids):
        print("A IGDB retornou menos registros do que o solicitado.")
        return None

    nomes = {}
    ids_retornados = []

    for item in dados:
        if (
            not isinstance(item, dict)
            or isinstance(item.get("id"), bool)
            or not isinstance(item.get("id"), int)
            or item.get("id") <= 0
            or not isinstance(item.get("name"), str)
            or not item.get("name").strip()
        ):
            print("A resposta da IGDB não está no formato esperado.")
            return None

        ids_retornados.append(item["id"])
        nomes[item["id"]] = item["name"].strip()

    if len(set(ids_retornados)) != len(ids_retornados):
        print("A IGDB retornou IDs duplicados.")
        return None

    if not set(ids_retornados).issubset(set(ids)):
        print("A IGDB retornou IDs que não foram solicitados.")
        return None

    return [nomes[id_item] for id_item in ids]

def buscar_generos(token, client_id, ids_generos):

    return buscar_nomes(
        token,
        client_id,
        URL_GENEROS,
        ids_generos
    )
def buscar_plataformas(token, client_id, ids_plataformas):

    return buscar_nomes(
        token,
        client_id,
        URL_PLATAFORMAS,
        ids_plataformas
    )

def formatar_data(timestamp):

    if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
        print("O timestamp está em um formato inválido.")
        return None

    try:
        data = datetime.fromtimestamp(timestamp, timezone.utc)

        return data.strftime("%d/%m/%Y")

    except (OverflowError, OSError, ValueError):
        print("Não foi possível converter a data de lançamento.")
        return None
    
def preparar_jogo(token, client_id, jogo):

    if not isinstance(jogo, dict):
        print("Os dados do jogo estão em um formato inválido.")
        return None

    nome = jogo.get("name")

    if not isinstance(nome, str) or not nome.strip():
        print("Os dados do jogo não contêm um nome válido.")
        return None

    nome = nome.strip()

    resumo = jogo.get("summary")

    if resumo is None:
        resumo = "Não disponível."
    elif not isinstance(resumo, str) or not resumo.strip():
        print("O resumo do jogo está em um formato inválido.")
        return None
    else:
        resumo = resumo.strip()

    timestamp = jogo.get("first_release_date")

    if timestamp is None:
        data_lancamento = "Não disponível."

    elif isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
        print("A data de lançamento está em um formato inválido.")
        return None

    else:
        data_lancamento = formatar_data(timestamp)

        if data_lancamento is None:
            return None

    ids_generos = jogo.get("genres", [])

    if not validar_ids(ids_generos):
        print("Os IDs dos gêneros estão em um formato inválido.")
        return None

    if ids_generos:
        nomes_generos = buscar_generos(
            token,
            client_id,
            ids_generos
        )

        if nomes_generos is None:
            return None

        if nomes_generos:
            generos = ", ".join(nomes_generos)
        else:
            generos = "Não disponível."
    else:
        generos = "Não disponível."

    ids_plataformas = jogo.get("platforms", [])

    if not validar_ids(ids_plataformas):
        print("Os IDs das plataformas estão em um formato inválido.")
        return None

    if ids_plataformas:
        nomes_plataformas = buscar_plataformas(
            token,
            client_id,
            ids_plataformas
        )

        if nomes_plataformas is None:
            return None

        if nomes_plataformas:
            plataformas = ", ".join(nomes_plataformas)
        else:
            plataformas = "Não disponível."
    else:
        plataformas = "Não disponível."

    rating = jogo.get("rating")

    if rating is None:
        rating = "Não disponível."
    elif isinstance(rating, bool) or not isinstance(rating, (int, float)):
        print("A avaliação do jogo está em um formato inválido.")
        return None

    elif not 0 <= rating <= 100:
        print("A avaliação do jogo está fora do intervalo permitido.")
        return None

    else:
        rating = round(rating, 2)

    return {
        "nome": nome,
        "data_lancamento": data_lancamento,
        "generos": generos,
        "plataformas": plataformas,
        "resumo": resumo,
        "rating": rating
    }

def obter_detalhes_jogo(token, client_id, jogo_id):

    dados = buscar_detalhes_jogo(
        token,
        client_id,
        jogo_id
    )

    if dados is None:
        return None

    nome = dados.get("name")

    if not isinstance(nome, str) or not nome.strip():
        print("Os detalhes do jogo não contêm um nome válido.")
        return None

    return dados

def validar_ids(ids):
    if not isinstance(ids, list):
        return False

    if any(
        isinstance(id_item, bool)
        or not isinstance(id_item, int)
        or id_item <= 0
        for id_item in ids
    ):
        return False

    return True
