CREATE TABLE IF NOT EXISTS softwares (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    fornecedor VARCHAR(120) NOT NULL,
    total_licencas INTEGER NOT NULL CHECK (total_licencas > 0),
    licencas_em_uso INTEGER NOT NULL DEFAULT 0 CHECK (licencas_em_uso >= 0),
    data_renovacao DATE NOT NULL DEFAULT CURRENT_DATE,
    data_expiracao DATE NOT NULL,
    CONSTRAINT chk_licencas_uso_limite CHECK (licencas_em_uso <= total_licencas),
    CONSTRAINT chk_datas_vigencia CHECK (data_expiracao >= data_renovacao),
    CONSTRAINT uq_software_nome_fornecedor UNIQUE (nome, fornecedor)
);

CREATE TABLE IF NOT EXISTS alocacoes (
    id SERIAL PRIMARY KEY,
    software_id INTEGER NOT NULL REFERENCES softwares(id) ON DELETE RESTRICT,
    responsavel VARCHAR(120) NOT NULL,
    setor VARCHAR(80) NOT NULL,
    alocado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    devolvido_em TIMESTAMP NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_devolucao_coerente CHECK (
        (ativo = TRUE AND devolvido_em IS NULL) OR
        (ativo = FALSE AND devolvido_em IS NOT NULL)
    )
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_alocacao_ativa_responsavel
    ON alocacoes (software_id, LOWER(TRIM(responsavel)))
    WHERE ativo = TRUE;

CREATE OR REPLACE FUNCTION fn_sync_licencas_em_uso()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$ BEGIN IF TG_OP = 'INSERT' THEN IF NEW.ativo = TRUE THEN UPDATE softwares SET licencas_em_uso = licencas_em_uso + 1 WHERE id = NEW.software_id;              IF NOT FOUND THEN RAISE EXCEPTION 'Software \% não encontrado.', NEW.software_id; END IF; END IF; RETURN NEW;      ELSIF TG_OP = 'UPDATE' THEN IF OLD.ativo = TRUE AND NEW.ativo = FALSE THEN UPDATE softwares SET licencas_em_uso = licencas_em_uso - 1 WHERE id = NEW.software_id; ELSIF OLD.ativo = FALSE AND NEW.ativo = TRUE THEN UPDATE softwares SET licencas_em_uso = licencas_em_uso + 1 WHERE id = NEW.software_id; END IF; RETURN NEW; END IF;      RETURN NULL; END; $$;

DROP TRIGGER IF EXISTS trg_sync_licencas_em_uso ON alocacoes;

CREATE TRIGGER trg_sync_licencas_em_uso
AFTER INSERT OR UPDATE OF ativo ON alocacoes
FOR EACH ROW
EXECUTE FUNCTION fn_sync_licencas_em_uso();

CREATE OR REPLACE VIEW vw_status_licencas AS
SELECT
    s.id,
    s.nome,
    s.fornecedor,
    s.total_licencas,
    s.licencas_em_uso,
    (s.total_licencas - s.licencas_em_uso) AS disponiveis,
    s.data_renovacao,
    s.data_expiracao,
    (s.data_expiracao - CURRENT_DATE) AS dias_para_vencer,
    COUNT(a.id) FILTER (WHERE a.ativo = TRUE) AS alocacoes_ativas,
    CASE
        WHEN s.data_expiracao < CURRENT_DATE THEN 'VENCIDA'
        WHEN (s.data_expiracao - CURRENT_DATE) <= 30 THEN 'VENCE_EM_BREVE'
        ELSE 'OK'
    END AS status_vencimento
FROM softwares s
LEFT JOIN alocacoes a ON a.software_id = s.id
GROUP BY
    s.id, s.nome, s.fornecedor, s.total_licencas, s.licencas_em_uso,
    s.data_renovacao, s.data_expiracao;