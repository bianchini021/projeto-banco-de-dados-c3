# Gerenciador de Campeonato de Futebol (C3 — MongoDB)

Aplicação de console em Python integrada ao banco de dados não relacional **MongoDB** para gerenciamento de um campeonato de futebol, desenvolvida como evolução do projeto da C2 para a disciplina de **Banco de Dados (2026/2)**.

- **Professor:** Howard Roatti
- **Integrantes:** Betânia Lopes, Eduardo, Gabriel Assis, Vinícius Effgen Oliveira e Vitor

---

## Vídeo Demonstrativo

Assista à demonstração completa do sistema (consultas, relatórios e operações CRUD no MongoDB Atlas):

- [Demonstração do Gerenciador de Campeonato — Banco de Dados C3](http://www.youtube.com/watch?v=vnWJMHJ3mtA)
---

## Pré-requisitos (Ambiente Linux / VM)

- **Python 3.10+** e `pip`
- **MongoDB** instalado e em execução (`mongod`)
- **Oracle Database** (apenas caso vá executar o script de migração da C2)

Para verificar se o serviço do MongoDB está ativo no Linux:
```bash
sudo systemctl status mongod
```

Caso esteja parado, inicie o serviço:
```bash
sudo systemctl start mongod
```

---

## Instalação no Linux

1. Clone o repositório e acesse a pasta do projeto:
```bash
git clone https://github.com/bianchini021/projeto-banco-de-dados-c3.git
cd projeto-banco-de-dados-c3
```

2. Crie e ative o ambiente virtual:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Instale as dependências do projeto (`pymongo` e `oracledb`):
```bash
python3 -m pip install -r requirements.txt
```

---

## Configuração e Migração de Dados (Oracle ➔ MongoDB)

O script `src/migracao.py` lê as tabelas `CLUBES`, `JOGADORES`, `PARTIDAS` e `GOLS` do Oracle, valida todas as regras de integridade e cria as coleções correspondentes no MongoDB.

1. Exporte as variáveis de ambiente no terminal:
```bash
export ORACLE_USER="seu_usuario_oracle"
export ORACLE_DSN="host:porta/servico"
export MONGO_URI="mongodb://localhost:27017"
export MONGO_DATABASE="campeonato_futebol"
```
*(Opcional: defina `ORACLE_PASSWORD`; caso contrário, a senha será solicitada no terminal).*

2. Simule a migração antes de gravar (não cria coleções nem altera dados):
```bash
python3 -m src.migracao --simular
```

3. Aplique a migração para criar as coleções e inserir os documentos:
```bash
python3 -m src.migracao --aplicar
```

---

## Execução da Aplicação

Com o ambiente virtual ativo e o MongoDB em execução, crie as coleções (caso ainda não existam) e inicie o menu principal a partir da raiz do projeto:

```bash
python3 -m src.criar_colecoes
python3 -m src.main
```

---

## Estrutura do Projeto

- `Regras de Negócio e Modelagem/`: Diagrama relacional (`.mmd` e `.png`), `REGRAS.md` e `INTEGRIDADE.md`.
- `src/model/`: Classes das entidades (`CLUBES`, `JOGADORES`, `PARTIDAS`, `GOLS`).
- `src/controller/`: Controladores responsáveis pelo CRUD (inserção, atualização e remoção com validação de vínculos).
- `src/reports/relatorios.py`: Relatórios em Aggregation Pipeline nativo do MongoDB:
  - **Artilharia (`$group`):** soma de gols por jogador considerando apenas partidas `FINALIZADA` (RN31).
  - **Partidas (`$lookup`):** listagem geral de partidas (`ABERTA` e `FINALIZADA` — RN32) com nomes de mandante e visitante. - **Gols Detalhados (`$lookup`):** cruzamento de gols, partidas, jogadores e clubes.
- `src/utils/`: Splash screen (contagem de documentos por coleção) e menus.
- `src/criar_colecoes.py`: Criação inicial das coleções no MongoDB.
- `src/migracao.py`: Script de migração Oracle ➔ MongoDB.
- `requirements.txt`: Dependências Python do projeto.