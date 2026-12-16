import sqlite3
from decimal import Decimal
from datetime import date

# Conectar ao banco de dados
conexao = sqlite3.connect("financas.db")
cursor = conexao.cursor()

# Criar tabela
cursor.execute("""
CREATE TABLE IF NOT EXISTS movimentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,
    descricao TEXT NOT NULL,
    categoria TEXT NOT NULL,
    valor_centavos INTEGER NOT NULL,
    data TEXT NOT NULL
)
""")

conexao.commit()


def cadastrar_movimentacao():
    print("\n--- NOVA MOVIMENTAÇÃO ---")

    tipo = input("Receita ou despesa? ").strip().lower()

    if tipo not in ["receita", "despesa"]:
        print("Tipo inválido!")
        return

    descricao = input("Descrição: ").strip()
    categoria = input("Categoria: ").strip()

    if not descricao:
        print("A descrição não pode ficar vazia!")
        return

    if not categoria:
        print("A categoria não pode ficar vazia!")
        return



    try:
        valor = Decimal(input("Valor (ex: 50.00): ").replace(",", "."))
        centavos = int(valor * 100)

        if centavos <= 0:
            print("Digite um valor maior que zero!")
            return

    except Exception:
        print("Valor inválido!")
        return

    cursor.execute("""
    INSERT INTO movimentacoes
    (tipo, descricao, categoria, valor_centavos, data)
    VALUES (?, ?, ?, ?, ?)
    """, (tipo, descricao, categoria, centavos,
          date.today().isoformat()))

    conexao.commit()
    print("Movimentação cadastrada com sucesso!")


def consultar_movimentacoes():
    print("\n--- HISTÓRICO ---")

    cursor.execute("SELECT * FROM movimentacoes ORDER BY id DESC")
    registros = cursor.fetchall()

    if not registros:
        print("Nenhuma movimentação cadastrada.")
        return

    for registro in registros:
        id, tipo, descricao, categoria, valor, data_registro = registro

        print(f"\nID: {id}")
        print(f"Tipo: {tipo}")
        print(f"Descrição: {descricao}")
        print(f"Categoria: {categoria}")
        print(f"Valor: R$ {valor / 100:.2f}")
        print(f"Data: {data_registro}")


def consultar_saldo():
    cursor.execute("""
    SELECT
        SUM(CASE WHEN tipo = 'receita'
            THEN valor_centavos ELSE 0 END),
        SUM(CASE WHEN tipo = 'despesa'
            THEN valor_centavos ELSE 0 END)
    FROM movimentacoes
    """)

    receitas, despesas = cursor.fetchone()

    receitas = receitas or 0
    despesas = despesas or 0

    saldo = receitas - despesas

    print("\n--- RESUMO FINANCEIRO ---")
    print(f"Receitas: R$ {receitas / 100:.2f}")
    print(f"Despesas: R$ {despesas / 100:.2f}")
    print(f"Saldo: R$ {saldo / 100:.2f}")

def excluir_movimentacao():
    print("\n--- EXCLUIR MOVIMENTAÇÃO ---")

    consultar_movimentacoes()

    try:
        id_movimentacao = int(input("\nDigite o ID que deseja excluir: "))
    except ValueError:
        print("Digite um ID válido!")
        return

    cursor.execute(
        "DELETE FROM movimentacoes WHERE id = ?",
        (id_movimentacao,)
    )

    if cursor.rowcount > 0:
        conexao.commit()
        print("Movimentação excluída com sucesso!")
    else:
        print("ID não encontrado!")

def editar_movimentacao():
    print("\n--- EDITAR MOVIMENTAÇÃO ---")

    consultar_movimentacoes()

    try:
        id_movimentacao = int(input("\nDigite o ID que deseja editar: "))
    except ValueError:
        print("Digite um ID válido!")
        return

    cursor.execute(
        "SELECT tipo, descricao, categoria, valor_centavos "
        "FROM movimentacoes WHERE id = ?",
        (id_movimentacao,)
    )

    movimentacao = cursor.fetchone()

    if movimentacao is None:
        print("ID não encontrado!")
        return

    tipo_atual, descricao_atual, categoria_atual, valor_atual = movimentacao

    print("\nPressione ENTER para manter o valor atual.")

    tipo = input(f"Tipo ({tipo_atual}): ").strip().lower()
    descricao = input(f"Descrição ({descricao_atual}): ").strip()
    categoria = input(f"Categoria ({categoria_atual}): ").strip()
    valor_texto = input("Novo valor: ").strip()

    if not tipo:
        tipo = tipo_atual

    if tipo not in ["receita", "despesa"]:
        print("Tipo inválido!")
        return

    if not descricao:
        descricao = descricao_atual

    if not categoria:
        categoria = categoria_atual

    if valor_texto:
        try:
            valor = Decimal(valor_texto.replace(",", "."))
            centavos = int(valor * 100)

            if centavos <= 0:
                print("Digite um valor maior que zero!")
                return

        except Exception:
            print("Valor inválido!")
            return
    else:
        centavos = valor_atual

    cursor.execute(
        """
        UPDATE movimentacoes
        SET tipo = ?, descricao = ?, categoria = ?, valor_centavos = ?
        WHERE id = ?
        """,
        (tipo, descricao, categoria, centavos, id_movimentacao)
    )

    conexao.commit()
    print("Movimentação atualizada com sucesso!")

def menu():
    while True:
        print("\n============================")
        print("   CONTROLE FINANCEIRO")
        print("============================")
        print("1 - Cadastrar movimentação")
        print("2 - Consultar histórico")
        print("3 - Consultar saldo")
        print("4 - Excluir movimentação")
        print("5 - Editar movimentação")
        print("0 - Sair")

        opcao = input("\nEscolha uma opção: ")

        if opcao == "1":
            cadastrar_movimentacao()

        elif opcao == "2":
            consultar_movimentacoes()

        elif opcao == "3":
            consultar_saldo()

        elif opcao == "0":
            print("Sistema encerrado!")
            break

        elif opcao == "4" :
            excluir_movimentacao()

        elif opcao == "5":
            editar_movimentacao()

        else:
            print("Opção inválida!")


menu()
conexao.close()