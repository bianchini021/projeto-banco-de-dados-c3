from pymongo.errors import DuplicateKeyError

from src.controller.validacoes import exigir_colecoes, inteiro, proximo_id
from src.model.clube import Clube
from src.model.gol import Gol
from src.model.jogador import Jogador
from src.model.partida import Partida
from src.utils.database import MongoQueries


class GolController:
    def cadastrar_gol(self, id_partida, id_jogador, minuto):
        id_partida = inteiro(id_partida, "id_partida")
        id_jogador = inteiro(id_jogador, "id_jogador")
        minuto = inteiro(minuto, "minuto", maximo=130)
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES", "PARTIDAS", "GOLS")
            registro_partida = banco["PARTIDAS"].find_one({"_id": id_partida})
            if registro_partida is None:
                raise ValueError("A partida informada não existe.")
            if registro_partida["status"] != "ABERTA":
                raise ValueError("Gols só podem ser cadastrados em partidas ABERTAS.")
            if (registro_partida["gols_mandante"] is not None
                    or registro_partida["gols_visitante"] is not None):
                raise ValueError("A partida aberta possui placar inconsistente.")
            registro_jogador = banco["JOGADORES"].find_one({"_id": id_jogador})
            if registro_jogador is None:
                raise ValueError("O jogador informado não existe.")
            id_mandante = registro_partida["id_mandante"]
            id_visitante = registro_partida["id_visitante"]
            if id_mandante == id_visitante:
                raise ValueError("A partida possui clubes iguais e precisa ser corrigida.")
            if registro_jogador["id_clube"] not in (id_mandante, id_visitante):
                raise ValueError("O jogador não pertence a um dos clubes da partida.")
            mandante = banco["CLUBES"].find_one({"_id": id_mandante})
            visitante = banco["CLUBES"].find_one({"_id": id_visitante})
            if mandante is None or visitante is None:
                raise ValueError("Um dos clubes da partida não existe.")
            mandante = Clube(mandante["_id"], mandante["nome"], mandante["cidade"])
            visitante = Clube(visitante["_id"], visitante["nome"], visitante["cidade"])
            partida = Partida(id_partida, mandante, visitante,
                              registro_partida["rodada"], registro_partida["data_partida"])
            clube = mandante if registro_jogador["id_clube"] == id_mandante else visitante
            jogador = Jogador(id_jogador, registro_jogador["nome"], registro_jogador["posicao"], clube)
            colecao = banco["GOLS"]
            gol = Gol(proximo_id(colecao), partida, jogador, minuto)
            documento = {
                "_id": gol.get_id_gol(),
                "id_partida": gol.get_id_partida(),
                "id_jogador": gol.get_id_jogador(),
                "minuto": gol.get_minuto(),
            }
            try:
                resultado = colecao.insert_one(documento)
            except DuplicateKeyError:
                raise ValueError("O ID do gol já foi cadastrado. Tente novamente.") from None
            return resultado.inserted_id
        finally:
            conexao.close()

    def excluir_gol(self, id_gol):
        id_gol = inteiro(id_gol, "id_gol")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "PARTIDAS", "GOLS")

            gol = banco["GOLS"].find_one({"_id": id_gol})
            if gol is None:
                raise ValueError("Gol não encontrado.")

            partida = banco["PARTIDAS"].find_one({"_id": gol["id_partida"]})
            if partida is not None and partida["status"] != "ABERTA":
                raise ValueError(
                    "Não é possível excluir gol de partida FINALIZADA: "
                    "o placar ficaria errado. Reabra a partida antes."
                )

            banco["GOLS"].delete_one({"_id": id_gol})
            return True
        finally:
            conexao.close()

    def buscar_gol(self, id_gol):
        id_gol = inteiro(id_gol, "id_gol")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES", "PARTIDAS", "GOLS")
            doc = banco["GOLS"].find_one({"_id": id_gol})
            if doc is None:
                return None
            reg_partida = banco["PARTIDAS"].find_one({"_id": doc["id_partida"]})
            reg_mandante = banco["CLUBES"].find_one({"_id": reg_partida["id_mandante"]})
            reg_visitante = banco["CLUBES"].find_one({"_id": reg_partida["id_visitante"]})
            mandante = Clube(reg_mandante["_id"], reg_mandante["nome"], reg_mandante.get("cidade"))
            visitante = Clube(reg_visitante["_id"], reg_visitante["nome"], reg_visitante.get("cidade"))
            partida = Partida(reg_partida["_id"], mandante, visitante, reg_partida["rodada"],
                              reg_partida["data_partida"], reg_partida["status"],
                              reg_partida["gols_mandante"], reg_partida["gols_visitante"])
            reg_jogador = banco["JOGADORES"].find_one({"_id": doc["id_jogador"]})
            clube = mandante if reg_jogador["id_clube"] == mandante.get_id_clube() else visitante
            jogador = Jogador(reg_jogador["_id"], reg_jogador["nome"], reg_jogador["posicao"], clube)
            return Gol(doc["_id"], partida, jogador, doc["minuto"])
        finally:
            conexao.close()

    def listar_gols(self):
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "GOLS")
            return list(
                banco["GOLS"].find(
                    {}, {"_id": 1, "id_partida": 1, "id_jogador": 1, "minuto": 1}
                ).sort("_id", 1)
            )
        finally:
            conexao.close()

    def atualizar_gol(self, id_gol, id_partida, id_jogador, minuto):
        id_gol = inteiro(id_gol, "id_gol")
        id_partida = inteiro(id_partida, "id_partida")
        id_jogador = inteiro(id_jogador, "id_jogador")
        minuto = inteiro(minuto, "minuto", maximo=130)
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "JOGADORES", "PARTIDAS", "GOLS")

            gol_atual = banco["GOLS"].find_one({"_id": id_gol})
            if gol_atual is None:
                raise ValueError("Gol não encontrado.")

            partida_original = banco["PARTIDAS"].find_one({"_id": gol_atual["id_partida"]})
            if partida_original is not None and partida_original["status"] != "ABERTA":
                raise ValueError(
                    "Este gol pertence a uma partida FINALIZADA e não pode ser alterado."
                )

            partida = banco["PARTIDAS"].find_one({"_id": id_partida})
            if partida is None:
                raise ValueError("A partida informada não existe.")
            if partida["status"] != "ABERTA":
                raise ValueError("Gols só podem ser alterados em partidas ABERTAS.")

            jogador = banco["JOGADORES"].find_one({"_id": id_jogador})
            if jogador is None:
                raise ValueError("O jogador informado não existe.")

            if jogador["id_clube"] not in (partida["id_mandante"], partida["id_visitante"]):
                raise ValueError("O jogador não pertence a um dos clubes da partida.")

            banco["GOLS"].update_one(
                {"_id": id_gol},
                {"$set": {"id_partida": id_partida, "id_jogador": id_jogador, "minuto": minuto}}
            )

            return banco["GOLS"].find_one({"_id": id_gol})
        finally:
            conexao.close()