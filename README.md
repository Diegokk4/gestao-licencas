# Controle de Licenças de Software (Python + PostgreSQL)

Sistema de linha de comando (CLI) desenvolvido em **Python** com **PostgreSQL** (psycopg 3) para controle de softwares, licenças disponíveis/em uso, datas de renovação e vencimento (DD/MM/YYYY), alocação e devolução de licenças, alertas de vencimento e histórico de movimentações.

- **Autor:** Diego Oliveira Ricardo
- **Curso:** Sistemas de Informação — IFPR Campus Palmas

## Funcionalidades e regras implementadas

- **Cadastro de softwares:** registra nome, fornecedor, total de licenças, data de compra/renovação e data de expiração (DD/MM/YYYY), com restrição de unicidade por (nome, fornecedor) e validação de datas.
- **Listagem e alertas de vencimento:** consulta a *view* w_status_licencas exibindo licenças em uso, disponíveis, dias restantes e classificação (OK, VENCE_EM_BREVE até 30 dias ou VENCIDA).
- **Alocação e devolução transacional:** usa SELECT ... FOR UPDATE e transação atômica, impedindo alocar software vencido ou sem assentos disponíveis, bloqueando alocação ativa duplicada para o mesmo responsável no mesmo software e registrando locado_em / devolvido_em.
- **Trigger no PostgreSQL:** 	rg_sync_licencas_em_uso sincroniza automaticamente softwares.licencas_em_uso a partir da tabela locacoes.
- **Renovação e ajuste de capacidade:** permite atualizar por data de renovação + meses de vigência, nova data de expiração direta e/ou novo total de licenças (>= licencas_em_uso).
- **Histórico completo:** consulta alocações ativas e devolvidas com filtros opcionais por ID do software e responsável.

## Como executar o projeto

### 1. Preparar o banco no PostgreSQL

Crie o banco de dados e aplique o esquema e a carga inicial:

```
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -c "CREATE DATABASE gestao_licencas;"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -d gestao_licencas -f "sql\schema.sql"
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -d gestao_licencas -f "sql\seed.sql"
```

### 2. Configurar o ambiente Python e variáveis de ambiente

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ".env.example" ".env"
```

Edite o arquivo .env e preencha PG_PASSWORD com a senha do seu usuário postgres.

### 3. Rodar a aplicação

```
python -m src.main
```