from datetime import date, datetime, timezone

from pymongo.errors import DuplicateKeyError

from src.controller.validacoes import exigir_colecoes, inteiro, proximo_id
from src.model.clube import Clube
from src.model.partida import Partida
from src.utils.database import MongoQueries


def validar_data(valor):
    if isinstance(valor, datetime):
        raise ValueError("Informe apenas a data, sem horário.")
    if isinstance(valor, str):
        valor = valor.strip()
        try:
            dia = date.fromisoformat(valor)
        except ValueError:
            raise ValueError("Data inválida. Use AAAA-MM-DD.") from None
        if dia.isoformat() != valor:
            raise ValueError("Data inválida. Use AAAA-MM-DD.")
    elif isinstance(valor, date):
        dia = valor
    else:
        raise ValueError("Data inválida. Use AAAA-MM-DD.")
    return datetime(dia.year, dia.month, dia.day, tzinfo=timezone.utc)


class PartidaController:
    def cadastrar_partida(self, id_mandante, id_visitante, rodada, data_partida):
        id_mandante = inteiro(id_mandante, "id_mandante")
        id_visitante = inteiro(id_visitante, "id_visitante")
        rodada = inteiro(rodada, "rodada")
        data_partida = validar_data(data_partida)
        if id_mandante == id_visitante:
            raise ValueError("Mandante e visitante devem ser diferentes.")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "PARTIDAS")
            mandante = banco["CLUBES"].find_one({"_id": id_mandante})
            visitante = banco["CLUBES"].find_one({"_id": id_visitante})
            if mandante is None or visitante is None:
                raise ValueError("Mandante e visitante devem ser clubes cadastrados.")
            colecao = banco["PARTIDAS"]
            confronto = colecao.find_one({
                "rodada": rodada,
                "$or": [
                    {"id_mandante": id_mandante, "id_visitante": id_visitante},
                    {"id_mandante": id_visitante, "id_visitante": id_mandante},
                ],
            })
            if confronto is not None:
                raise ValueError("Esses clubes já possuem uma partida nesta rodada.")
            partida = Partida(
                proximo_id(colecao),
                Clube(mandante["_id"], mandante["nome"], mandante["cidade"]),
                Clube(visitante["_id"], visitante["nome"], visitante["cidade"]),
                rodada, data_partida,
            )
            documento = {
                "_id": partida.get_id_partida(),
                "id_mandante": partida.get_id_mandante(),
                "id_visitante": partida.get_id_visitante(),
                "rodada": partida.get_rodada(),
                "data_partida": partida.get_data_partida(),
                "status": "ABERTA",
                "gols_mandante": None,
                "gols_visitante": None,
            }
            try:
                resultado = colecao.insert_one(documento)
            except DuplicateKeyError:
                raise ValueError("O ID da partida já foi cadastrado. Tente novamente.") from None
            return resultado.inserted_id
        finally:
            conexao.close()

    def excluir_partida(self, id_partida):
        id_partida = inteiro(id_partida, "id_partida")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "PARTIDAS", "GOLS")

            if banco["PARTIDAS"].find_one({"_id": id_partida}) is None:
                raise ValueError("Partida não encontrada.")

            gols = banco["GOLS"].count_documents({"id_partida": id_partida})

            if gols > 0:
                raise ValueError(
                    f"A partida não pode ser excluída: possui {gols} gol(s) registrado(s)."
                )

            banco["PARTIDAS"].delete_one({"_id": id_partida})
            return True
        finally:
            conexao.close()

    def buscar_partida(self, id_partida):
        id_partida = inteiro(id_partida, "id_partida")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "PARTIDAS")
            doc = banco["PARTIDAS"].find_one({"_id": id_partida})
            if doc is None:
                return None
            reg_mandante = banco["CLUBES"].find_one({"_id": doc["id_mandante"]})
            reg_visitante = banco["CLUBES"].find_one({"_id": doc["id_visitante"]})
            mandante = Clube(reg_mandante["_id"], reg_mandante["nome"], reg_mandante.get("cidade"))
            visitante = Clube(reg_visitante["_id"], reg_visitante["nome"], reg_visitante.get("cidade"))
            return Partida(doc["_id"], mandante, visitante, doc["rodada"], doc["data_partida"],
                           doc["status"], doc["gols_mandante"], doc["gols_visitante"])
        finally:
            conexao.close()


    def listar_partidas(self):
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "PARTIDAS")
            return list(
                banco["PARTIDAS"].find(
                    {}, {"_id": 1, "rodada": 1, "id_mandante": 1, "id_visitante": 1}
                ).sort("_id", 1)
            )
        finally:
            conexao.close()


    def atualizar_partida(self, id_partida, id_mandante, id_visitante, rodada,
                          data_partida, status):
        id_partida = inteiro(id_partida, "id_partida")
        id_mandante = inteiro(id_mandante, "id_mandante")
        id_visitante = inteiro(id_visitante, "id_visitante")
        rodada = inteiro(rodada, "rodada")
        data_partida = validar_data(data_partida)
        if id_mandante == id_visitante:
            raise ValueError("Mandante e visitante devem ser diferentes.")
        status = texto(status, "status", 10).upper()
        if status not in ("ABERTA", "FINALIZADA"):
            raise ValueError("Status deve ser ABERTA ou FINALIZADA.")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES", "PARTIDAS", "GOLS")
            colecao = banco["PARTIDAS"]

            atual = colecao.find_one({"_id": id_partida})
            if atual is None:
                raise ValueError("Partida não encontrada.")

            mandante = banco["CLUBES"].find_one({"_id": id_mandante})
            visitante = banco["CLUBES"].find_one({"_id": id_visitante})
            if mandante is None or visitante is None:
                raise ValueError("Mandante e visitante devem ser clubes cadastrados.")

            trocou_clubes = (atual["id_mandante"] != id_mandante
                             or atual["id_visitante"] != id_visitante)
            if trocou_clubes:
                gols = banco["GOLS"].count_documents({"id_partida": id_partida})
                if gols > 0:
                    raise ValueError(
                        f"A partida possui {gols} gol(s) e não pode trocar de clubes."
                    )

            confronto = colecao.find_one({
                "_id": {"$ne": id_partida},
                "rodada": rodada,
                "$or": [
                    {"id_mandante": id_mandante, "id_visitante": id_visitante},
                    {"id_mandante": id_visitante, "id_visitante": id_mandante},
                ],
            })
            if confronto is not None:
                raise ValueError("Esses clubes já possuem uma partida nesta rodada.")

            gols_mandante = None
            gols_visitante = None
            if status == "FINALIZADA":
                gols_mandante = 0
                gols_visitante = 0
                for gol in banco["GOLS"].find({"id_partida": id_partida}):
                    autor = banco["JOGADORES"].find_one({"_id": gol["id_jogador"]})
                    if autor["id_clube"] == id_mandante:
                        gols_mandante += 1
                    else:
                        gols_visitante += 1

            colecao.update_one(
                {"_id": id_partida},
                {"$set": {
                    "id_mandante": id_mandante,
                    "id_visitante": id_visitante,
                    "rodada": rodada,
                    "data_partida": data_partida,
                    "status": status,
                    "gols_mandante": gols_mandante,
                    "gols_visitante": gols_visitante,
                }}
            )
            return colecao.find_one({"_id": id_partida})
        finally:
            conexao.close()