"""Fluxos de remoção e atualização de documentos do campeonato."""

from src.controller.clube_controller import ClubeController
from src.controller.gol_controller import GolController
from src.controller.jogador_controller import JogadorController
from src.controller.partida_controller import PartidaController


def formatar_clube(doc):
    return f"{doc['_id']} - {doc['nome']}"


def formatar_jogador(doc):
    return f"{doc['_id']} - {doc['nome']}"


def formatar_partida(doc):
    return (f"{doc['_id']} - Rodada {doc['rodada']}: "
            f"clube {doc['id_mandante']} x clube {doc['id_visitante']}")


def formatar_gol(doc):
    return (f"{doc['_id']} - Partida {doc['id_partida']}, "
            f"jogador {doc['id_jogador']}, aos {doc['minuto']} min")


clubes = ClubeController()
jogadores = JogadorController()
partidas = PartidaController()
gols = GolController()

ENTIDADES_REMOCAO = {
    "1": ("clube", clubes.listar_clubes, clubes.excluir_clube, formatar_clube),
    "2": ("jogador", jogadores.listar_jogadores, jogadores.excluir_jogador, formatar_jogador),
    "3": ("partida", partidas.listar_partidas, partidas.excluir_partida, formatar_partida),
    "4": ("gol", gols.listar_gols, gols.excluir_gol, formatar_gol),
}

MENU_ENTIDADES = """
Escolha a entidade:
1 - Clubes
2 - Jogadores
3 - Partidas
4 - Gols
0 - Voltar ao menu principal
"""


def perguntar_sim_nao(pergunta):
    resposta = input(f"{pergunta} (S/N): ").strip().upper()
    return resposta in ("S", "SIM")


def ler_id(nome):
    texto = input(f"Informe o id do(a) {nome}: ").strip()
    try:
        return int(texto)
    except ValueError:
        print("O id deve ser um número inteiro.")
        return None


def menu_remover():
    while True:
        print(MENU_ENTIDADES)
        opcao = input("Opção: ").strip()
        if opcao == "0":
            return
        if opcao not in ENTIDADES_REMOCAO:
            print("Opção inválida.")
            continue

        nome, listar, excluir, formatar = ENTIDADES_REMOCAO[opcao]

        try:
            documentos = listar()
        except Exception as erro:
            print(f"Não foi possível listar: {erro}")
            continue

        if not documentos:
            print(f"Não há nenhum(a) {nome} cadastrado(a).")
            continue

        print(f"\n{nome.capitalize()}s cadastrados(as):")
        for documento in documentos:
            print(formatar(documento))

        id_escolhido = ler_id(nome)
        if id_escolhido is None:
            continue

        if not perguntar_sim_nao(f"Deseja realmente remover o(a) {nome} {id_escolhido}?"):
            return  

        try:
            excluir(id_escolhido)
            print(f"{nome.capitalize()} {id_escolhido} removido(a) com sucesso.")
        except ValueError as erro:
            print(erro)  # inclui o aviso de dependentes
        except Exception as erro:
            print(f"Não foi possível remover: {erro}")

        if not perguntar_sim_nao("Deseja excluir mais algum documento?"):
            return
