# Gerenciador de Campeonato de Futebol (C3 — MongoDB)

Aplicação de console em Python integrada ao MongoDB, desenvolvida como evolução do projeto da C2 (PostgreSQL) para a disciplina de Banco de Dados (2026/2).

- **Professor:** Howard Roatti
- **Integrantes:** Betânia Lopes, Eduardo, Gabriel Assis, Vinícius Effgen Oliveira e Vitor

---

## Vídeo Demonstrativo

- **YouTube:** [INSERIR_LINK_DO_VIDEO_AQUI]

---

## 1. Preparação da VM Linux

### Pré-requisitos

- Git
- Python 3.10+
- pip
- Docker Compose
- MongoDB
- PostgreSQL (para a migração dos dados da C2)

Na VM disponibilizada pelo professor, os bancos de dados já estão configurados. As informações de conexão estão disponíveis no arquivo `AMBIENTE.txt`, localizado na área de trabalho.

Verifique o IP da máquina virtual:

```bash
hostname -I
```

Acesse o diretório dos serviços e inicialize os bancos de dados:

```bash
cd ~/database_services
docker compose up -d
```

Verifique se os serviços estão em execução:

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

Para verificar a conexão com o MongoDB:

```bash
python3 -c 'import os; from pymongo import MongoClient; print(MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000).admin.command("ping"))'
```

Resultado esperado:

```text
{'ok': 1.0}
```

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

Para iniciar a aplicação:

```bash
python3 -m src.main
```

O sistema apresentará o seguinte menu:

```text
=== GERENCIADOR DE CAMPEONATO ===

1 - Relatórios
2 - Inserir documentos
3 - Atualizar documentos
4 - Remover documentos
5 - Consultar documentos
0 - Sair
```

---

## 5. Migração de Dados (PostgreSQL → MongoDB)

O script `src/migracao.py` realiza a migração dos dados relacionais do projeto C2 para o MongoDB, preservando os identificadores, relacionamentos e regras de integridade.

A migração não é obrigatória para iniciar a aplicação.

### 5.1. Preparação do PostgreSQL

Caso as tabelas e os dados da C2 já estejam disponíveis no PostgreSQL, utilize o banco correspondente.

Caso contrário, os arquivos disponíveis em `src/sql/` permitem criar as tabelas e inserir os dados iniciais do projeto.

Para validar a migração sem interferir nos bancos existentes, crie um banco de teste:

```bash
(cd ~/database_services && docker compose exec postgres psql -U postgres -d postgres -c 'CREATE DATABASE campeonato_c2_teste OWNER labdatabase;')
```

A partir da raiz do projeto, execute o script de criação das tabelas:

```bash
(cd ~/database_services && docker compose exec -T postgres psql -U labdatabase -d campeonato_c2_teste -v ON_ERROR_STOP=1) < src/sql/schema.sql
```

Insira os dados iniciais:

```bash
(cd ~/database_services && docker compose exec -T postgres psql -U labdatabase -d campeonato_c2_teste -v ON_ERROR_STOP=1) < src/sql/dados_iniciais.sql
```

Execute esses scripts somente em um banco preparado para receber os dados iniciais.

Caso seja solicitada autenticação, utilize as credenciais disponibilizadas no arquivo `AMBIENTE.txt`.

### 5.2. Configuração da Conexão

Configure as variáveis de ambiente do PostgreSQL:

```bash
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="campeonato_c2_teste"
export DB_USER="labdatabase"
```

Caso esteja utilizando o banco original da C2, altere `DB_NAME` para o nome correspondente.

A senha será solicitada durante a execução, caso a variável `DB_PASSWORD` não esteja definida.

Para validar a migração utilizando um banco separado no MongoDB:

```bash
export MONGO_DATABASE="campeonato_futebol_migracao_teste"
```

### 5.3. Simulação da Migração

Antes de realizar a migração, execute:

```bash
python3 -m src.migracao --simular
```

A simulação verifica os dados e as regras de integridade sem inserir ou modificar documentos no MongoDB.

### 5.4. Execução da Migração

Após validar a simulação, execute:

```bash
python3 -m src.migracao --aplicar
```

O script realiza a criação das coleções necessárias e a inserção dos documentos.

Para verificar novamente os dados migrados:

```bash
python3 -m src.migracao --simular
```

Inicie a aplicação para consultar os documentos:

```bash
python3 -m src.main
```

Em caso de falha durante a gravação, podem ocorrer inserções parciais. Corrija a causa do erro e execute novamente a simulação antes de retomar a migração.

---

## 6. Funcionalidades

O sistema disponibiliza operações de inserção, consulta, atualização e exclusão para as seguintes entidades:

- Clubes
- Jogadores
- Partidas
- Gols

As operações respeitam as regras de negócio e de integridade definidas na modelagem do projeto.

### Relatórios

Os relatórios utilizam o Aggregation Pipeline nativo do MongoDB.

- **Artilharia (`$group`):** contabiliza os gols por jogador, considerando apenas partidas finalizadas.
- **Partidas (`$lookup`):** apresenta as partidas abertas e finalizadas, incluindo os nomes dos clubes mandantes e visitantes.
- **Gols Detalhados (`$lookup`):** apresenta informações relacionadas aos gols, jogadores, partidas e clubes.

---

## 7. Testes Automatizados

Para executar os testes automatizados, utilize:

```bash
python3 -m unittest discover -s tests -v
```

Os testes verificam:

- Conexão com o MongoDB.
- Criação e preservação das coleções.
- Inserção de documentos.
- Validações dos dados.
- Regras de negócio.
- Modelos das entidades.
- Relacionamentos.
- Interface de terminal.
- Tratamento de exceções.

---

## 8. Estrutura do Projeto

```text
projeto-banco-de-dados-c3/
├── Regras de Negócio e Modelagem/
├── src/
│   ├── controller/
│   ├── model/
│   ├── reports/
│   ├── sql/
│   │   ├── schema.sql
│   │   └── dados_iniciais.sql
│   ├── utils/
│   ├── criar_colecoes.py
│   ├── migracao.py
│   └── main.py
├── tests/
├── requirements.txt
└── README.md
```

- **Regras de Negócio e Modelagem:** diagramas, regras de negócio e regras de integridade.
- **controller:** operações CRUD e validações dos relacionamentos.
- **model:** classes que representam as entidades.
- **reports:** relatórios utilizando Aggregation Pipeline.
- **sql:** estrutura e dados iniciais do projeto C2 em PostgreSQL.
- **utils:** conexão com o MongoDB, menus, configurações e tela inicial.
- **criar_colecoes.py:** criação e preservação das coleções.
- **migracao.py:** migração dos dados do PostgreSQL para o MongoDB.
- **main.py:** ponto de entrada da aplicação.
- **tests:** testes automatizados.
- **requirements.txt:** dependências do projeto.

---

## 9. Tecnologias Utilizadas

- Python
- MongoDB
- PostgreSQL
- PyMongo
- Psycopg
- Docker
- Docker Compose
- Git
- GitHub
- Unittest