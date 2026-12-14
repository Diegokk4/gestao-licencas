# Controle de Licencas de Software (Python + PostgreSQL)

Sistema de linha de comando (CLI) desenvolvido em **Python** com **PostgreSQL** (`psycopg` 3) para controle de softwares, licencas disponiveis/em uso, datas de renovacao e vencimento (`DD/MM/YYYY`), alocacao e devolucao de licencas, alertas de vencimento e historico de movimentacoes.

- **Autor:** Diego Oliveira Ricardo
- **Curso:** Sistemas de Informacao - IFPR Campus Palmas

## Funcionalidades e regras implementadas

- **Cadastro de softwares:** registra nome, fornecedor, total de licencas, data de compra/renovacao e data de expiracao (`DD/MM/YYYY`), com restricao de unicidade por `(nome, fornecedor)` e validacao de datas.
- **Listagem e alertas de vencimento:** consulta a *view* `vw_status_licencas` exibindo licencas em uso, disponiveis, dias restantes e classificacao (`OK`, `VENCE_EM_BREVE` ate 30 dias ou `VENCIDA`).
- **Alocacao e devolucao transacional:** usa `SELECT ... FOR UPDATE` e transacao atomica, impedindo alocar software vencido ou sem assentos disponiveis, bloqueando alocacao ativa duplicada para o mesmo responsavel no mesmo software e registrando `alocado_em` / `devolvido_em`.
- **Trigger no PostgreSQL:** `trg_sync_licencas_em_uso` sincroniza automaticamente `softwares.licencas_em_uso` a partir da tabela `alocacoes`.
- **Renovacao e ajuste de capacidade:** permite atualizar por data de renovacao + meses de vigencia, nova data de expiracao direta e/ou novo total de licencas (`>= licencas_em_uso`).
- **Historico completo:** consulta alocacoes ativas e devolvidas com filtros opcionais por ID do software e responsavel.

## Como executar o projeto (pgAdmin + VS Code)

### 1. Baixar o projeto
1. Clique no botao verde **Code** no topo deste repositorio e selecione **Download ZIP** (ou clone via Git).
2. Extraia a pasta `gestao-licencas`.

### 2. Criar o banco de dados no pgAdmin (ou DBeaver)
1. Abra o **pgAdmin 4** e crie um banco de dados chamado `gestao_licencas`.
2. Abra a **Query Tool** nesse banco, carregue o arquivo `sql/schema.sql` e execute (**F5**).
3. Em seguida, carregue o arquivo `sql/seed.sql` e execute (**F5**) para inserir a lista inicial de softwares e alocacoes.

### 3. Configurar e rodar pelo VS Code
1. Abra a pasta `gestao-licencas` no **VS Code** (**Arquivo > Abrir Pasta**).
2. Crie uma copia do arquivo `.env.example` renomeada para `.env` e informe a senha do seu PostgreSQL em `PG_PASSWORD`.
3. No terminal integrado do VS Code (**Terminal > Novo Terminal**), instale as dependencias:
```
pip install -r requirements.txt
```
4. Abra o arquivo `src/main.py` e clique no botao **Run Python File (Play)** no canto superior direito (ou execute `python -m src.main` no terminal).