INSERT INTO softwares (nome, fornecedor, total_licencas, licencas_em_uso, data_renovacao, data_expiracao)
VALUES
    ('Microsoft 365 Business Standard', 'Microsoft', 15, 0, '2026-08-15', '2027-08-15'),
    ('AutoCAD LT', 'Autodesk', 5, 0, '2026-01-05', '2027-01-05'),
    ('JetBrains IntelliJ IDEA Ultimate', 'JetBrains', 8, 0, '2026-11-30', '2027-11-30'),
    ('Figma Organization', 'Figma', 6, 0, '2026-04-20', '2027-04-20'),
    ('Adobe Creative Cloud All Apps', 'Adobe', 4, 0, '2025-12-28', '2026-12-28')
ON CONFLICT (nome, fornecedor) DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, ativo)
SELECT id, 'Lucas Almeida', 'Infraestrutura', TRUE
FROM softwares WHERE nome = 'Microsoft 365 Business Standard'
ON CONFLICT DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, ativo)
SELECT id, 'Mariana Costa', 'Suporte', TRUE
FROM softwares WHERE nome = 'Microsoft 365 Business Standard'
ON CONFLICT DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, ativo)
SELECT id, 'Rafael Souza', 'Engenharia', TRUE
FROM softwares WHERE nome = 'AutoCAD LT'
ON CONFLICT DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, ativo)
SELECT id, 'Camila Rocha', 'Desenvolvimento', TRUE
FROM softwares WHERE nome = 'JetBrains IntelliJ IDEA Ultimate'
ON CONFLICT DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, ativo)
SELECT id, 'Beatriz Lima', 'Design', TRUE
FROM softwares WHERE nome = 'Figma Organization'
ON CONFLICT DO NOTHING;

INSERT INTO alocacoes (software_id, responsavel, setor, alocado_em, devolvido_em, ativo)
SELECT id, 'Thiago Nunes', 'Design', NOW() - INTERVAL '20 days', NOW() - INTERVAL '3 days', FALSE
FROM softwares WHERE nome = 'Adobe Creative Cloud All Apps'
ON CONFLICT DO NOTHING;