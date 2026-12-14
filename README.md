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

## Como executar o projeto

### 1. Preparar o banco no PostgreSQL

Crie o banco de dados e aplique o esquema e a carga inicial:

```
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -c "CREATE DATABASE gestao_licencas;"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -d gestao_licencas -f "sql\schema.sql"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -d gestao_licencas -f "sql\seed.sql"
```

### 2. Configurar o ambiente Python e variaveis de ambiente

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ".env.example" ".env"
```

Edite o arquivo `.env` e preencha `PG_PASSWORD` com a senha do seu usuario `postgres`.

### 3. Rodar a aplicacao

```
python -m src.main
```