import psycopg
from psycopg import errors as pg_errors
try:
    from src.licencas import (
    alocar_licenca,
    cadastrar_software,
    devolver_licenca,
    listar_alocacoes_ativas,
    listar_historico,
    listar_status,
    renovar_licenca,
)
except ModuleNotFoundError:
    from licencas import (
        alocar_licenca,
        cadastrar_software,
        devolver_licenca,
        listar_alocacoes_ativas,
        listar_historico,
        listar_status,
        renovar_licenca,
    )


def _ler_inteiro(mensagem: str) -> int:
    valor = int(input(mensagem).strip())
    if valor <= 0:
        raise ValueError("Informe um número inteiro maior que zero.")
    return valor


def _exibir_status(rows: list[dict]) -> None:
    if not rows:
        print("Nenhum registro encontrado.")
        return
    for r in rows:
        print(
            f"ID {r['id']} | {r['nome']} ({r['fornecedor']}) "
            f"| Uso: {r['licencas_em_uso']}/{r['total_licencas']} "
            f"| Disp: {r['disponiveis']} | Renovação: {r['data_renovacao_br']} "
            f"| Expira: {r['data_expiracao_br']} ({r['dias_para_vencer']} dias) "
            f"| Status: {r['status_vencimento']}"
        )


def menu():
    while True:
        print("\n=== CONTROLE DE LICENÇAS (PYTHON + POSTGRESQL) ===")
        print("1 - Cadastrar software")
        print("2 - Listar status e vencimentos")
        print("3 - Alocar licença")
        print("4 - Ver responsáveis pelas licenças ativas")
        print("5 - Devolver licença")
        print("6 - Renovar licença / alterar total de licenças")
        print("7 - Ver alertas de vencimento (vencidas ou <= 30 dias)")
        print("8 - Ver histórico de alocações")
        print("0 - Sair")
        opcao = input("Escolha: ").strip()

        try:
            if opcao == "1":
                nome = input("Nome do software: ")
                fornecedor = input("Fornecedor: ")
                total = _ler_inteiro("Total de licenças: ")
                renov = input("Data de compra/renovação DD/MM/YYYY (ou Enter para hoje): ").strip()
                expira = input("Data de expiração (DD/MM/YYYY): ")
                novo_id = cadastrar_software(
                    nome,
                    fornecedor,
                    total,
                    expira,
                    renov if renov else None,
                )
                print(f"Software cadastrado com ID {novo_id}.")

            elif opcao == "2":
                _exibir_status(listar_status(apenas_alerta=False))

            elif opcao == "3":
                sw_id = _ler_inteiro("ID do software: ")
                resp = input("Responsável: ")
                setor = input("Setor: ")
                aloc_id = alocar_licenca(sw_id, resp, setor)
                print(f"Licença alocada com sucesso (Alocação #{aloc_id}).")

            elif opcao == "4":
                filtro = input("Filtrar por ID do software (ou Enter para todos): ").strip()
                sw_id = int(filtro) if filtro else None
                if sw_id is not None and sw_id <= 0:
                    raise ValueError("O ID do software deve ser maior que zero.")
                alocs = listar_alocacoes_ativas(sw_id)
                if not alocs:
                    print("Nenhuma licença ativa alocada no momento.")
                for a in alocs:
                    print(
                        f"Alocação #{a['alocacao_id']} | Software: {a['software_nome']} "
                        f"(ID {a['software_id']}) | Responsável: {a['responsavel']} "
                        f"| Setor: {a['setor']} | Desde: {a['alocado_em_br']}"
                    )

            elif opcao == "5":
                aloc_id = _ler_inteiro("ID da alocação a devolver: ")
                res = devolver_licenca(aloc_id)
                print(
                    f"Licença da alocação #{res['alocacao_id']} "
                    f"({res['responsavel']}) devolvida com sucesso."
                )

            elif opcao == "6":
                sw_id = _ler_inteiro("ID do software: ")
                data_renov = input("Data da renovação/compra DD/MM/YYYY (ou Enter para manter): ").strip()
                meses_str = input("Meses de vigência a partir da renovação (ou Enter para não usar meses): ").strip()
                nova_exp = input("Nova data de expiração direta DD/MM/YYYY (ou Enter para calcular/manter): ").strip()
                novo_total_str = input("Novo total de licenças (ou Enter para manter): ").strip()

                meses_arg = int(meses_str) if meses_str else None
                if meses_arg is not None and meses_arg <= 0:
                    raise ValueError("A quantidade de meses deve ser maior que zero.")

                novo_total_arg = int(novo_total_str) if novo_total_str else None
                if novo_total_arg is not None and novo_total_arg <= 0:
                    raise ValueError("O novo total de licenças deve ser maior que zero.")

                res = renovar_licenca(
                    software_id=sw_id,
                    data_renovacao_br=data_renov if data_renov else None,
                    meses_vigencia=meses_arg,
                    nova_data_expiracao_br=nova_exp if nova_exp else None,
                    novo_total_licencas=novo_total_arg,
                )
                print(
                    f"Software #{res['software_id']} ({res['nome']}) renovado: "
                    f"Renovação: {res['data_renovacao_br']} | Expira: {res['data_expiracao_br']} "
                    f"| Total: {res['total_licencas']}."
                )

            elif opcao == "7":
                _exibir_status(listar_status(apenas_alerta=True))

            elif opcao == "8":
                filtro_id = input("Filtrar por ID do software (ou Enter para todos): ").strip()
                sw_id = int(filtro_id) if filtro_id else None
                if sw_id is not None and sw_id <= 0:
                    raise ValueError("O ID do software deve ser maior que zero.")
                resp_filtro = input("Filtrar por responsável (ou Enter para todos): ").strip()
                hist = listar_historico(sw_id, resp_filtro if resp_filtro else None)
                if not hist:
                    print("Nenhuma alocação encontrada no histórico.")
                for h in hist:
                    print(
                        f"#{h['alocacao_id']} | {h['software_nome']} (ID {h['software_id']}) "
                        f"| Resp: {h['responsavel']} ({h['setor']}) | Status: {h['status']} "
                        f"| Alocado: {h['alocado_em_br']} | Devolvido: {h['devolvido_em_br']}"
                    )

            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except ValueError as e:
            print(f"Entrada inválida: {e}")
        except pg_errors.UniqueViolation:
            print("Registro duplicado: já existe um software com esse nome/fornecedor ou alocação ativa para esse responsável.")
        except pg_errors.CheckViolation:
            print("Violação de regra no banco: verifique datas de vigência, limites de licenças ou devolução.")
        except psycopg.OperationalError as e:
            print(f"Erro de conexão com o PostgreSQL: {e}")
        except psycopg.Error as e:
            print(f"Erro no PostgreSQL: {e}")
        except Exception as e:
            print(f"Erro: {e}")


if __name__ == "__main__":
    menu()