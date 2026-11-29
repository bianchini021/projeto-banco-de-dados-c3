from pymongo.errors import DuplicateKeyError

from src.controller.validacoes import exigir_colecoes, inteiro, proximo_id, texto
from src.model.clube import Clube
from src.utils.database import MongoQueries


class ClubeController:
    def cadastrar_clube(self, nome, cidade=None):
        nome = texto(nome, "nome", 100)
        cidade = texto(cidade, "cidade", 80, obrigatorio=False)
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES")
            colecao = banco["CLUBES"]
            try:
                colecao.create_index("nome", unique=True)
            except DuplicateKeyError:
                raise ValueError("Há nomes de clubes duplicados na base. "
                                 "O cadastro foi interrompido sem alterar documentos.") from None
            if colecao.find_one({"nome": nome}) is not None:
                raise ValueError("Já existe um clube com esse nome.")

            clube = Clube(proximo_id(colecao), nome, cidade)
            documento = {
                "_id": clube.get_id_clube(),
                "nome": clube.get_nome(),
                "cidade": clube.get_cidade(),
            }
            try:
                resultado = colecao.insert_one(documento)
            except DuplicateKeyError:
                raise ValueError("O ID ou nome do clube já foi cadastrado. "
                                 "Confira os dados e tente novamente.") from None
            return resultado.inserted_id
        finally:
            conexao.close()

    def excluir_clube(self, id_clube):
        id_clube = inteiro(id_clube, "id_clube")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES", "PARTIDAS")

            if banco["CLUBES"].find_one({"_id": id_clube}) is None:
                raise ValueError("Clube não encontrado.")

            jogadores = banco["JOGADORES"].count_documents({"id_clube": id_clube})
            partidas = banco["PARTIDAS"].count_documents(
                {"$or": [{"id_mandante": id_clube}, {"id_visitante": id_clube}]}
            )

            if jogadores > 0 or partidas > 0:
                raise ValueError(
                    f"O clube não pode ser excluído: possui {jogadores} "
                    f"jogador(es) e {partidas} partida(s) vinculados."
                )

            banco["CLUBES"].delete_one({"_id": id_clube})
            return True
        finally:
            conexao.close()

    def listar_clubes(self):
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES")
            return list(
                banco["CLUBES"].find({}, {"_id": 1, "nome": 1}).sort("_id", 1)
            )
        finally:
            conexao.close()

    def buscar_clube(self, id_clube):
        id_clube = inteiro(id_clube, "id_clube")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES")
            doc = banco["CLUBES"].find_one({"_id": id_clube})
            if doc is None:
                return None
            return Clube(doc["_id"], doc["nome"], doc.get("cidade"))
        finally:
            conexao.close()

    def atualizar_clube(self, id_clube, nome, cidade=None):
        id_clube = inteiro(id_clube, "id_clube")
        nome = texto(nome, "nome", 100)
        cidade = texto(cidade, "cidade", 80, obrigatorio=False)
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES")
            colecao = banco["CLUBES"]

            if colecao.find_one({"_id": id_clube}) is None:
                raise ValueError("Clube não encontrado.")

            if colecao.find_one({"nome": nome, "_id": {"$ne": id_clube}}) is not None:
                raise ValueError("Já existe outro clube com esse nome.")

            colecao.update_one(
                {"_id": id_clube},
                {"$set": {"nome": nome, "cidade": cidade}}
            )

            return colecao.find_one({"_id": id_clube})
        finally:
            conexao.close()