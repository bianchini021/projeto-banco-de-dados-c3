from pymongo.errors import DuplicateKeyError

from src.controller.validacoes import exigir_colecoes, inteiro, proximo_id, texto
from src.model.clube import Clube
from src.model.jogador import Jogador
from src.utils.database import MongoQueries


POSICOES = ("Goleiro", "Zagueiro", "Lateral", "Volante", "Meio-Campo", "Atacante")


class JogadorController:
    def cadastrar_jogador(self, nome, posicao, id_clube):
        nome = texto(nome, "nome", 100)
        posicao = texto(posicao, "posição", 20)
        if posicao not in POSICOES:
            raise ValueError("Posição inválida. Opções: " + ", ".join(POSICOES))
        id_clube = inteiro(id_clube, "id_clube")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES")
            registro = banco["CLUBES"].find_one({"_id": id_clube})
            if registro is None:
                raise ValueError("O clube informado não existe.")
            clube = Clube(registro["_id"], registro["nome"], registro["cidade"])
            colecao = banco["JOGADORES"]
            jogador = Jogador(proximo_id(colecao), nome, posicao, clube)
            documento = {
                "_id": jogador.get_id_jogador(),
                "nome": jogador.get_nome(),
                "posicao": jogador.get_posicao(),
                "id_clube": jogador.get_id_clube(),
            }
            try:
                resultado = colecao.insert_one(documento)
            except DuplicateKeyError:
                raise ValueError("O ID do jogador já foi cadastrado. Tente novamente.") from None
            return resultado.inserted_id
        finally:
            conexao.close()

    def excluir_jogador(self, id_jogador):
        id_jogador = inteiro(id_jogador, "id_jogador")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "JOGADORES", "GOLS")

            if banco["JOGADORES"].find_one({"_id": id_jogador}) is None:
                raise ValueError("Jogador não encontrado.")

            gols = banco["GOLS"].count_documents({"id_jogador": id_jogador})

            if gols > 0:
                raise ValueError(
                    f"O jogador não pode ser excluído: possui {gols} gol(s) registrado(s)."
                )

            banco["JOGADORES"].delete_one({"_id": id_jogador})
            return True
        finally:
            conexao.close()

    def listar_jogadores(self):
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "JOGADORES")
            return list(
                banco["JOGADORES"].find({}, {"_id": 1, "nome": 1}).sort("_id", 1)
            )
        finally:
            conexao.close()

    def buscar_jogador(self, id_jogador):
        id_jogador = inteiro(id_jogador, "id_jogador")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES")
            doc = banco["JOGADORES"].find_one({"_id": id_jogador})
            if doc is None:
                return None
            registro_clube = banco["CLUBES"].find_one({"_id": doc["id_clube"]})
            clube = Clube(registro_clube["_id"], registro_clube["nome"], registro_clube.get("cidade"))
            return Jogador(doc["_id"], doc["nome"], doc["posicao"], clube)
        finally:
            conexao.close()


    def atualizar_jogador(self, id_jogador, nome, posicao, id_clube):
        id_jogador = inteiro(id_jogador, "id_jogador")
        nome = texto(nome, "nome", 100)
        posicao = texto(posicao, "posição", 20)
        if posicao not in POSICOES:
            raise ValueError("Posição inválida. Opções: " + ", ".join(POSICOES))
        id_clube = inteiro(id_clube, "id_clube")
        conexao = MongoQueries()
        try:
            banco = conexao.connect()
            exigir_colecoes(banco, "CLUBES", "JOGADORES", "GOLS")

            atual = banco["JOGADORES"].find_one({"_id": id_jogador})
            if atual is None:
                raise ValueError("Jogador não encontrado.")

            if banco["CLUBES"].find_one({"_id": id_clube}) is None:
                raise ValueError("O clube informado não existe.")

            if atual["id_clube"] != id_clube:
                gols = banco["GOLS"].count_documents({"id_jogador": id_jogador})
                if gols > 0:
                    raise ValueError(
                        f"O jogador possui {gols} gol(s) registrado(s) e "
                        "não pode trocar de clube."
                    )

            banco["JOGADORES"].update_one(
                {"_id": id_jogador},
                {"$set": {"nome": nome, "posicao": posicao, "id_clube": id_clube}}
            )

            return banco["JOGADORES"].find_one({"_id": id_jogador})
        finally:
            conexao.close()