# Controle de Licenças de Software (Python + PostgreSQL)

Sistema de linha de comando (CLI) desenvolvido em **Python** com **PostgreSQL** (`psycopg` 3) para controle de softwares, licenças disponíveis/em uso, datas de renovação e vencimento (`DD/MM/YYYY`), alocação e devolução de licenças, alertas de vencimento e histórico de movimentações.

- **Autor:** Diego Oliveira Ricardo
- **Curso:** Sistemas de Informação — IFPR Campus Palmas

## Funcionalidades e regras implementadas

- **Cadastro de softwares:** registra nome, fornecedor, total de licenças, data de compra/renovação e data de expiração (`DD/MM/YYYY`), com restrição de unicidade por `(nome, fornecedor)` e validação de datas.
- **Listagem e alertas de vencimento:** consulta a *view* `vw_status_licencas` exibindo licenças em uso, disponíveis, dias restantes e classificação (`OK`, `VENCE_EM_BREVE` até 30 dias ou `VENCIDA`).
- **Alocação e devolução transacional:** usa `SELECT ... FOR UPDATE` e transação atômica, impedindo alocar software vencido ou sem assentos disponíveis, bloqueando alocação ativa duplicada para o mesmo responsável no mesmo software e registrando `alocado_em` / `devolvido_em`.
- **Trigger no PostgreSQL:** `trg_sync_licencas_em_uso` sincroniza automaticamente `softwares.licencas_em_uso` a partir da tabela `alocacoes`.
- **Renovação e ajuste de capacidade:** permite atualizar por data de renovação + meses de vigência, nova data de expiração direta e/ou novo total de licenças (`>= licencas_em_uso`).
- **Histórico completo:** consulta alocações ativas e devolvidas com filtros opcionais por ID do software e responsável.

## Como executar o projeto (pgAdmin + VS Code)

### 1. Baixar o projeto
1. Clique no botão verde **Code** no topo deste repositório e selecione **Download ZIP** (ou clone via Git).
2. Extraia a pasta `gestao-licencas`.

### 2. Criar o banco de dados no pgAdmin (ou DBeaver)
1. Abra o **pgAdmin 4** e crie um banco de dados chamado `gestao_licencas`.
2. Abra a **Query Tool** nesse banco, carregue o arquivo `sql/schema.sql` e execute (**F5**).
3. Em seguida, carregue o arquivo `sql/seed.sql` e execute (**F5**) para inserir a lista inicial de softwares e alocações.

### 3. Configurar e rodar pelo VS Code
1. Abra a pasta `gestao-licencas` no **VS Code** (**Arquivo > Abrir Pasta**).
2. Crie uma cópia do arquivo `.env.example` renomeada para `.env` e informe a senha do seu PostgreSQL em `PG_PASSWORD`.
3. No terminal integrado do VS Code (**Terminal > Novo Terminal**), instale as dependências:
```bash
pip install -r requirements.txt ]
```
4. Abra o arquivo src/main.py e clique no botão Run Python File (Play) no canto superior direito (ou execute python -m src.main no terminal)
