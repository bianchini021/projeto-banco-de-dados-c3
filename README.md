# Gerenciador de Campeonato de Futebol (C3 — MongoDB)

Aplicação de console em Python integrada ao banco de dados não relacional MongoDB para gerenciamento de um campeonato de futebol, desenvolvida como evolução do projeto da C2 para a disciplina de Banco de Dados (2026/2).

O projeto permite a migração de dados do PostgreSQL, utilizado originalmente na C2, e do Oracle, conforme solicitado no edital.

- **Professor:** Howard Roatti
- **Disciplina:** Banco de Dados
- **Semestre:** 2026/2
- **Turma:** 4SC1

## Integrantes

- Betania Almeida Lopes
- Eduardo Bianchini Borges
- Gabriel Santos Assis
- Vinicius Effgen de Oliveira
- Vitor de Oliveira Soares

---

## Vídeo Demonstrativo

Assista à demonstração completa do sistema (consultas, relatórios e operações CRUD no MongoDB Atlas):

- [Demonstração do Gerenciador de Campeonato — Banco de Dados C3](https://www.youtube.com/watch?v=vnWJMHJ3mtA)

---

## 1. Preparação da VM Linux

### Pré-requisitos

- Git
- Python 3.10+
- pip
- Docker Compose
- MongoDB
- PostgreSQL e Oracle (para migração dos dados)

Na máquina virtual disponibilizada pelo professor, os bancos de dados já estão configurados em contêineres Docker.

As informações de conexão estão disponíveis no arquivo `AMBIENTE.txt`, localizado na área de trabalho.

Verifique o IP da VM:

```bash
hostname -I
```

Acesse a pasta dos bancos de dados:

```bash
cd ~/database_services
```

Inicialize os serviços:

```bash
docker compose up -d
```

Verifique os serviços em execução:

```bash
docker compose ps
```

---

## 2. Instalação do Projeto

Clone o repositório:

```bash
cd ~
git clone https://github.com/bianchini021/projeto-banco-de-dados-c3.git
cd projeto-banco-de-dados-c3
```

Crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
python3 -m pip install -r requirements.txt
```

---

## 3. Configuração do MongoDB

Configure as variáveis de ambiente utilizando as credenciais disponibilizadas no arquivo `AMBIENTE.txt`.

```bash
export MONGO_URI="mongodb://mongoadmin:SENHA@localhost:27017/?authSource=admin"
export MONGO_DATABASE="campeonato_futebol"
```

Substitua `SENHA` pela senha correspondente. Caso a senha possua caracteres especiais, utilize a codificação apropriada para URI.

Para testar a conexão:

```bash
python3 -c 'import os; from pymongo import MongoClient; print(MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000).admin.command("ping"))'
```

Resultado esperado:

```text
{'ok': 1.0}
```

As variáveis de ambiente devem ser configuradas novamente caso seja aberto um novo terminal que não possua essas configurações.

---

## 4. Execução da Aplicação

Com o ambiente virtual ativo e o MongoDB em execução, crie as coleções:

```bash
python3 -m src.criar_colecoes
```

O script cria as seguintes coleções:

- CLUBES
- JOGADORES
- PARTIDAS
- GOLS

Caso as coleções já existam, elas serão preservadas.

Para iniciar o sistema:

```bash
python3 -m src.main
```

Ao iniciar, o programa apresenta o nome da aplicação, os integrantes do grupo e a quantidade de documentos cadastrados em cada coleção.

O menu principal disponibiliza as seguintes opções:

```text
=== GERENCIADOR DE CAMPEONATO ===

1 - Relatórios
2 - Inserir documentos
3 - Atualizar documentos
4 - Remover documentos
5 - Consultar documentos
0 - Sair
```

A migração dos dados não é obrigatória para executar a aplicação.

---

## 5. Migração de Dados

O script `src/migracao.py` permite migrar dados de bancos relacionais para o MongoDB.

São suportadas duas origens:

- PostgreSQL: banco de dados utilizado originalmente no projeto C2.
- Oracle: banco de dados relacional solicitado no edital da C3.

A migração preserva os identificadores, relacionamentos e regras de integridade dos documentos.

Para visualizar as opções disponíveis:

```bash
python3 -m src.migracao --help
```

O script disponibiliza os seguintes parâmetros:

- `--origem postgres`: utiliza PostgreSQL.
- `--origem oracle`: utiliza Oracle.
- `--simular`: verifica os dados sem realizar gravações.
- `--aplicar`: executa a migração.

O PostgreSQL é utilizado como origem padrão caso nenhuma origem seja informada.

### 5.1. Migração utilizando PostgreSQL

Caso as tabelas e os dados da C2 já estejam disponíveis no PostgreSQL, utilize o banco correspondente.

Caso contrário, os arquivos SQL disponibilizados no projeto permitem criar as tabelas e inserir dados iniciais.

#### Criação do banco de teste

```bash
(cd ~/database_services && docker compose exec postgres psql -U postgres -d postgres -c 'CREATE DATABASE campeonato_c2_teste OWNER labdatabase;')
```

Execute esse comando somente caso o banco ainda não exista.

#### Criação das tabelas

A partir da raiz do projeto, execute:

```bash
(cd ~/database_services && docker compose exec -T postgres psql -U labdatabase -d campeonato_c2_teste -v ON_ERROR_STOP=1) < src/sql/schema.sql
```

#### Inserção dos dados iniciais

```bash
(cd ~/database_services && docker compose exec -T postgres psql -U labdatabase -d campeonato_c2_teste -v ON_ERROR_STOP=1) < src/sql/dados_iniciais.sql
```

Execute a inserção dos dados iniciais somente em tabelas vazias.

#### Configuração da conexão

```bash
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="campeonato_c2_teste"
export DB_USER="labdatabase"
```

Caso esteja utilizando o banco original da C2, altere `DB_NAME` para o nome correspondente.

A senha será solicitada durante a execução caso a variável `DB_PASSWORD` não esteja definida.

Para realizar a migração em um banco MongoDB separado:

```bash
export MONGO_DATABASE="campeonato_futebol_migracao_teste"
```

Mantenha a variável `MONGO_URI` configurada conforme a seção 3.

#### Simulação da migração

```bash
python3 -m src.migracao --origem postgres --simular
```

#### Aplicação da migração

```bash
python3 -m src.migracao --origem postgres --aplicar
```

#### Verificação dos dados migrados

```bash
python3 -m src.migracao --origem postgres --simular
```

---

### 5.2. Migração utilizando Oracle

O projeto também permite realizar a migração utilizando o Oracle, conforme solicitado no edital.

#### Configuração da conexão

```bash
export ORACLE_USER="labdatabase"
export ORACLE_DSN="localhost:1521/XEPDB1"
```

A senha será solicitada durante a execução caso a variável `ORACLE_PASSWORD` não esteja definida.

Utilize as credenciais disponíveis no arquivo `AMBIENTE.txt`.

#### Verificação das tabelas existentes

```bash
python3 -c 'import oracledb, os, getpass; c = oracledb.connect(user=os.environ["ORACLE_USER"], password=getpass.getpass("Senha Oracle: "), dsn=os.environ["ORACLE_DSN"]); print(c.cursor().execute("SELECT table_name FROM user_tables ORDER BY table_name").fetchall()); c.close()'
```

#### Criação das tabelas

Caso as quatro tabelas do campeonato ainda não existam, execute o script abaixo na raiz do projeto:

```bash
python3 - <<'PY'
import oracledb
import getpass
import os

with oracledb.connect(
    user=os.environ["ORACLE_USER"],
    password=getpass.getpass("Senha Oracle: "),
    dsn=os.environ["ORACLE_DSN"]
) as conexao:
    with conexao.cursor() as cursor:
        with open("src/sql/schema_oracle.sql", encoding="utf-8") as arquivo:
            for comando in arquivo.read().split(";"):
                if comando.strip():
                    cursor.execute(comando.strip())
                    print("Tabela criada com sucesso.")
PY
```

Caso as tabelas já existam, não execute novamente o script de criação.

#### Inserção dos dados iniciais

Caso as quatro tabelas estejam vazias, execute:

```bash
python3 - <<'PY'
import oracledb
import getpass
import os

with oracledb.connect(
    user=os.environ["ORACLE_USER"],
    password=getpass.getpass("Senha Oracle: "),
    dsn=os.environ["ORACLE_DSN"]
) as conexao:
    with conexao.cursor() as cursor:
        tabelas = ("CLUBES", "JOGADORES", "PARTIDAS", "GOLS")

        for tabela in tabelas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela}")

            if cursor.fetchone()[0] != 0:
                raise RuntimeError("As tabelas precisam estar vazias.")

        with open("src/sql/dados_iniciais_oracle.sql", encoding="utf-8") as arquivo:
            cursor.execute(arquivo.read())

        conexao.commit()

        for tabela in tabelas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
            print(f"{tabela}: {cursor.fetchone()[0]}")
PY
```

#### Configuração do destino MongoDB

Utilize um banco separado para não interferir nos dados migrados pelo PostgreSQL.

```bash
export MONGO_DATABASE="campeonato_futebol_oracle_teste"
```

Mantenha a variável `MONGO_URI` configurada conforme a seção 3.

#### Simulação da migração

```bash
python3 -m src.migracao --origem oracle --simular
```

#### Aplicação da migração

```bash
python3 -m src.migracao --origem oracle --aplicar
```

#### Verificação dos dados migrados

```bash
python3 -m src.migracao --origem oracle --simular
```

---

### 5.3. Validação da Migração

As migrações utilizando PostgreSQL e Oracle foram testadas na máquina virtual da disciplina.

Os scripts de dados iniciais disponibilizam os seguintes registros:

| Entidade | Quantidade |
| --- | ---: |
| Clubes | 4 |
| Jogadores | 10 |
| Partidas | 3 |
| Gols | 3 |
| Total | 20 |

Após a migração, uma nova simulação deve reconhecer os documentos existentes como idênticos, sem prever novas inserções.

O script verifica os relacionamentos, identificadores, confrontos, placares e demais regras de integridade antes de realizar a gravação dos documentos.

Documentos existentes com identificadores iguais e dados divergentes impedem a migração.

Em caso de falha durante a gravação, podem ocorrer inserções parciais. Mantenha a aplicação parada, corrija a causa do erro e execute novamente a simulação antes de retomar a migração.

Para iniciar a aplicação utilizando o banco migrado:

```bash
python3 -m src.main
```

---

## 6. Funcionalidades

O sistema disponibiliza operações de inserção, consulta, atualização e exclusão para as seguintes entidades:

- Clubes
- Jogadores
- Partidas
- Gols

### Inserção de documentos

Permite cadastrar documentos nas quatro coleções, realizando validações dos atributos e relacionamentos.

### Consulta de documentos

Permite listar e consultar os documentos cadastrados nas coleções.

### Atualização de documentos

Permite selecionar documentos existentes e atualizar seus atributos, preservando seus identificadores e respeitando as regras de negócio.

### Remoção de documentos

Permite selecionar e remover documentos mediante confirmação do usuário.

As operações de exclusão verificam os relacionamentos entre as coleções, impedindo remoções que comprometam a integridade dos dados.

### Relatórios

Os relatórios utilizam o Aggregation Pipeline nativo do MongoDB.

- **Artilharia (`$group`):** contabiliza os gols por jogador, considerando apenas partidas finalizadas (RN31).
- **Partidas (`$lookup`):** apresenta as partidas abertas e finalizadas, incluindo os nomes dos clubes mandantes e visitantes (RN32).
- **Gols detalhados (`$lookup`):** apresenta informações relacionadas aos gols, jogadores, partidas e clubes.

---

## 7. Modelagem e Regras de Negócio

A documentação da modelagem está disponível no diretório `Regras de Negócio e Modelagem/`.

O diretório contém:

- Diagrama relacional em Mermaid e PNG.
- Regras de negócio (`REGRAS.md`).
- Regras de integridade (`INTEGRIDADE.md`).

O modelo relacional representa as entidades, atributos, chaves primárias, chaves estrangeiras e relacionamentos do campeonato.

No MongoDB, os relacionamentos são representados por referências entre os documentos, e sua integridade é verificada pela aplicação.

---

## 8. Testes Automatizados

Para executar os testes automatizados:

```bash
python3 -m unittest discover -s tests -v
```

Os testes verificam:

- Conexão com o MongoDB.
- Criação e preservação das coleções.
- Inserção de documentos.
- Validação dos atributos.
- Modelos das entidades.
- Relacionamentos.
- Regras de negócio.
- Interface de terminal.
- Tratamento de exceções.

Também é possível verificar a sintaxe dos arquivos Python:

```bash
python3 -m compileall -q src
```

Os 73 testes automatizados existentes foram executados com sucesso na VM durante a validação da versão PostgreSQL.

As migrações PostgreSQL e Oracle também foram testadas diretamente com os bancos de dados da VM, utilizando 20 registros em cada origem.

---

## 9. Estrutura do Projeto

```text
projeto-banco-de-dados-c3/
├── Regras de Negócio e Modelagem/
│   ├── diagrama_relacional.mmd
│   ├── diagrama_clubes_jogadores_partidas.png
│   ├── REGRAS.md
│   └── INTEGRIDADE.md
├── src/
│   ├── controller/
│   ├── model/
│   ├── reports/
│   ├── sql/
│   │   ├── schema.sql
│   │   ├── dados_iniciais.sql
│   │   ├── schema_oracle.sql
│   │   └── dados_iniciais_oracle.sql
│   ├── utils/
│   ├── criar_colecoes.py
│   ├── migracao.py
│   └── main.py
├── tests/
├── requirements.txt
├── PROMPTS.md
└── README.md
```

- **Regras de Negócio e Modelagem:** diagramas, regras de negócio e regras de integridade.
- **controller:** operações CRUD e validações dos relacionamentos.
- **model:** classes que representam as entidades.
- **reports:** relatórios utilizando Aggregation Pipeline.
- **sql:** estrutura e dados iniciais em PostgreSQL e Oracle.
- **utils:** conexão com o MongoDB, configurações, menus e tela inicial.
- **criar_colecoes.py:** criação e preservação das coleções.
- **migracao.py:** migração de dados do PostgreSQL ou Oracle para o MongoDB.
- **main.py:** ponto de entrada da aplicação.
- **tests:** testes automatizados.
- **requirements.txt:** dependências do projeto.
- **PROMPTS.md:** registro da utilização de ferramentas de inteligência artificial.

---

## 10. Tecnologias Utilizadas

- Python
- MongoDB
- PostgreSQL
- Oracle Database
- PyMongo
- Psycopg
- Python-oracledb
- Docker
- Docker Compose
- Git
- GitHub
- Unittest
- Mermaid