import calendar
from datetime import date, datetime
try:
    from src.db import get_connection
except ModuleNotFoundError:
    from db import get_connection


def _parse_data_br(data_str: str) -> date:
    return datetime.strptime(data_str.strip(), "%d/%m/%Y").date()


def _formatar_data_br(valor) -> str:
    if valor is None:
        return "-"
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    return valor.strftime("%d/%m/%Y")


def _validar_texto(valor: str, campo: str) -> str:
    texto = (valor or "").strip()
    if not texto:
        raise ValueError(f"O campo '{campo}' não pode ficar vazio.")
    return texto


def _adicionar_meses(data_base: date, meses: int) -> date:
    if meses <= 0:
        raise ValueError("A quantidade de meses deve ser maior que zero.")
    total_meses = (data_base.year * 12 + (data_base.month - 1)) + meses
    ano_novo = total_meses // 12
    mes_novo = (total_meses % 12) + 1
    ultimo_dia = calendar.monthrange(ano_novo, mes_novo)[1]
    dia_novo = min(data_base.day, ultimo_dia)
    return date(ano_novo, mes_novo, dia_novo)


def cadastrar_software(
    nome: str,
    fornecedor: str,
    total_licencas: int,
    data_expiracao_br: str,
    data_renovacao_br: str | None = None,
) -> int:
    nome_limpo = _validar_texto(nome, "nome do software")
    fornecedor_limpo = _validar_texto(fornecedor, "fornecedor")
    if total_licencas <= 0:
        raise ValueError("O total de licenças deve ser maior que zero.")

    renovacao_pg = _parse_data_br(data_renovacao_br) if data_renovacao_br else date.today()
    expiracao_pg = _parse_data_br(data_expiracao_br)

    if expiracao_pg < renovacao_pg:
        raise ValueError("A data de expiração não pode ser anterior à data de compra/renovação.")
    if expiracao_pg < date.today():
        raise ValueError("A data de expiração não pode estar no passado ao cadastrar.")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO softwares (
                    nome, fornecedor, total_licencas, data_renovacao, data_expiracao
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (nome_limpo, fornecedor_limpo, total_licencas, renovacao_pg, expiracao_pg),
            )
            return cur.fetchone()[0]


def listar_status(apenas_alerta: bool = False) -> list[dict]:
    sql = """
        SELECT id, nome, fornecedor, total_licencas, licencas_em_uso,
               disponiveis, data_renovacao, data_expiracao, dias_para_vencer,
               alocacoes_ativas, status_vencimento
        FROM vw_status_licencas
    """
    if apenas_alerta:
        sql += " WHERE status_vencimento <> 'OK'"
    sql += " ORDER BY dias_para_vencer ASC, id ASC"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            return [
                {
                    "id": r[0],
                    "nome": r[1],
                    "fornecedor": r[2],
                    "total_licencas": r[3],
                    "licencas_em_uso": r[4],
                    "disponiveis": r[5],
                    "data_renovacao_br": _formatar_data_br(r[6]),
                    "data_expiracao_br": _formatar_data_br(r[7]),
                    "dias_para_vencer": r[8],
                    "alocacoes_ativas": r[9],
                    "status_vencimento": r[10],
                }
                for r in rows
            ]


def alocar_licenca(software_id: int, responsavel: str, setor: str) -> int:
    responsavel_limpo = _validar_texto(responsavel, "responsável")
    setor_limpo = _validar_texto(setor, "setor")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT total_licencas, licencas_em_uso, data_expiracao,
                       (data_expiracao < CURRENT_DATE) AS expirado
                FROM softwares
                WHERE id = %s
                FOR UPDATE
                """,
                (software_id,),
            )
            row = cur.fetchone()
            if not row:
                raise ValueError("Software não encontrado.")

            total, em_uso, expira, expirado = row
            if expirado:
                raise RuntimeError(
                    f"Software expirado em {_formatar_data_br(expira)}. Renove antes de alocar."
                )
            if em_uso >= total:
                raise RuntimeError("Não há licenças disponíveis para este software.")

            cur.execute(
                """
                INSERT INTO alocacoes (software_id, responsavel, setor)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (software_id, responsavel_limpo, setor_limpo),
            )
            return cur.fetchone()[0]


def devolver_licenca(alocacao_id: int) -> dict:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT software_id, responsavel, ativo
                FROM alocacoes
                WHERE id = %s
                FOR UPDATE
                """,
                (alocacao_id,),
            )
            aloc = cur.fetchone()
            if not aloc:
                raise ValueError("Alocação não encontrada.")

            software_id, responsavel, ativo = aloc
            if not ativo:
                raise RuntimeError("Esta licença já foi devolvida anteriormente.")

            cur.execute(
                """
                SELECT licencas_em_uso
                FROM softwares
                WHERE id = %s
                FOR UPDATE
                """,
                (software_id,),
            )
            sw = cur.fetchone()
            if not sw:
                raise ValueError("Software vinculado não encontrado.")
            if sw[0] <= 0:
                raise RuntimeError("Contador de licenças em uso já está em zero.")

            cur.execute(
                """
                UPDATE alocacoes
                SET ativo = FALSE, devolvido_em = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (alocacao_id,),
            )

            return {
                "alocacao_id": alocacao_id,
                "software_id": software_id,
                "responsavel": responsavel,
            }


def renovar_licenca(
    software_id: int,
    data_renovacao_br: str | None = None,
    meses_vigencia: int | None = None,
    nova_data_expiracao_br: str | None = None,
    novo_total_licencas: int | None = None,
) -> dict:
    renovacao_informada = _parse_data_br(data_renovacao_br) if data_renovacao_br else None
    expiracao_informada = _parse_data_br(nova_data_expiracao_br) if nova_data_expiracao_br else None

    if meses_vigencia is not None and meses_vigencia <= 0:
        raise ValueError("A quantidade de meses deve ser maior que zero.")
    if novo_total_licencas is not None and novo_total_licencas <= 0:
        raise ValueError("O total de licenças deve ser maior que zero.")

    if (
        renovacao_informada is None
        and meses_vigencia is None
        and expiracao_informada is None
        and novo_total_licencas is None
    ):
        raise ValueError("Informe data de renovação/meses, nova data de expiração ou novo total.")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT nome, total_licencas, licencas_em_uso, data_renovacao, data_expiracao
                FROM softwares
                WHERE id = %s
                FOR UPDATE
                """,
                (software_id,),
            )
            row = cur.fetchone()
            if not row:
                raise ValueError("Software não encontrado.")

            nome, total_atual, em_uso, renovacao_atual, expiracao_atual = row

            total_final = novo_total_licencas if novo_total_licencas is not None else total_atual
            if total_final < em_uso:
                raise RuntimeError(
                    f"Novo total ({total_final}) não pode ser menor que licenças em uso ({em_uso})."
                )

            renovacao_final = renovacao_informada if renovacao_informada is not None else renovacao_atual

            if expiracao_informada is not None:
                expiracao_final = expiracao_informada
            elif meses_vigencia is not None:
                base_calculo = renovacao_informada if renovacao_informada is not None else renovacao_atual
                expiracao_final = _adicionar_meses(base_calculo, meses_vigencia)
            elif renovacao_informada is not None:
                duracao_dias = max((expiracao_atual - renovacao_atual).days, 1)
                expiracao_final = date.fromordinal(renovacao_final.toordinal() + duracao_dias)
            else:
                expiracao_final = expiracao_atual

            if expiracao_final < renovacao_final:
                raise ValueError("A data de expiração não pode ser anterior à data de renovação.")
            if expiracao_final < date.today():
                raise ValueError("A nova data de expiração não pode estar no passado.")

            cur.execute(
                """
                UPDATE softwares
                SET total_licencas = %s,
                    data_renovacao = %s,
                    data_expiracao = %s
                WHERE id = %s
                """,
                (total_final, renovacao_final, expiracao_final, software_id),
            )

            return {
                "software_id": software_id,
                "nome": nome,
                "total_licencas": total_final,
                "data_renovacao_br": _formatar_data_br(renovacao_final),
                "data_expiracao_br": _formatar_data_br(expiracao_final),
            }


def listar_alocacoes_ativas(software_id: int | None = None) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            if software_id is not None:
                cur.execute(
                    """
                    SELECT a.id, a.software_id, s.nome, a.responsavel, a.setor, a.alocado_em
                    FROM alocacoes a
                    JOIN softwares s ON s.id = a.software_id
                    WHERE a.ativo = TRUE AND a.software_id = %s
                    ORDER BY a.id
                    """,
                    (software_id,),
                )
            else:
                cur.execute(
                    """
                    SELECT a.id, a.software_id, s.nome, a.responsavel, a.setor, a.alocado_em
                    FROM alocacoes a
                    JOIN softwares s ON s.id = a.software_id
                    WHERE a.ativo = TRUE
                    ORDER BY s.nome, a.id
                    """
                )
            rows = cur.fetchall()
            return [
                {
                    "alocacao_id": r[0],
                    "software_id": r[1],
                    "software_nome": r[2],
                    "responsavel": r[3],
                    "setor": r[4],
                    "alocado_em_br": _formatar_data_br(r[5]),
                }
                for r in rows
            ]


def listar_historico(software_id: int | None = None, responsavel: str | None = None) -> list[dict]:
    filtros = []
    params = []

    if software_id is not None:
        filtros.append("a.software_id = %s")
        params.append(software_id)

    resp_limpo = (responsavel or "").strip()
    if resp_limpo:
        filtros.append("LOWER(a.responsavel) LIKE LOWER(%s)")
        params.append(f"%{resp_limpo}%")

    where_clause = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT a.id, a.software_id, s.nome, a.responsavel, a.setor,
                       a.alocado_em, a.devolvido_em, a.ativo
                FROM alocacoes a
                JOIN softwares s ON s.id = a.software_id
                {where_clause}
                ORDER BY a.id DESC
                """,
                tuple(params),
            )
            rows = cur.fetchall()
            return [
                {
                    "alocacao_id": r[0],
                    "software_id": r[1],
                    "software_nome": r[2],
                    "responsavel": r[3],
                    "setor": r[4],
                    "alocado_em_br": _formatar_data_br(r[5]),
                    "devolvido_em_br": _formatar_data_br(r[6]),
                    "status": "ATIVA" if r[7] else "DEVOLVIDA",
                }
                for r in rows
            ]