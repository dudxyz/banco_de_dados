import psycopg2

# CONEXÃO COM O BANCO
conexao = psycopg2.connect(
    host="database-1.c5ra0gy06abx.us-east-1.rds.amazonaws.com",
    database="postgres",
    user="postgres",
    password="bd123456",
    port="5432"
)

cursor = conexao.cursor()


# CRUD PACIENTE

def inserir_paciente():
    print("--- Dados do Usuário ---")
    nome = input("Nome: ")
    email = input("Email: ")
    senha = input("Senha: ")
    data_nascimento = input("Data de Nascimento (YYYY-MM-DD): ")

    print("--- Dados do Paciente ---")
    endereco = input("Endereço: ")
    telefone = input("Telefone: ")

    try:
        # insere aqui na tabela usuario e retorna o id gerado
        sql_usuario = """
        INSERT INTO usuario (nome, senha, data_nascimento, email)
        VALUES (%s, %s, %s, %s) RETURNING id_usuario
        """
        cursor.execute(sql_usuario, (nome, senha, data_nascimento, email))
        # pega aquu o ID que acabou de ser criado
        id_usuario_gerado = cursor.fetchone()[0]

        # insere na tabela paciente usando o id do usuario
        sql_paciente = """
        INSERT INTO paciente (id_usuario, endereco, telefone)
        VALUES (%s, %s, %s)
        """
        cursor.execute(sql_paciente, (id_usuario_gerado, endereco, telefone))
        conexao.commit()
        print("Paciente inserido com sucesso!")

    except Exception as e:
        conexao.rollback()  # se der um erro desfaz a operação
        print(f"Erro ao inserir paciente: {e}")


def listar_pacientes():
    # faz um JOIN com tabela usuario para mostrar o nome e o email
    sql = """
    SELECT p.id_paciente, u.nome, u.email, p.endereco, p.telefone 
    FROM paciente p
    JOIN usuario u ON p.id_usuario = u.id_usuario
    """
    cursor.execute(sql)
    for linha in cursor.fetchall():
        print(linha)


def atualizar_paciente():
    id_paciente = input("ID do paciente que deseja atualizar: ")
    novo_endereco = input("Novo endereço: ")
    novo_telefone = input("Novo telefone: ")

    sql = """
    UPDATE paciente
    SET endereco=%s, telefone=%s
    WHERE id_paciente=%s
    """
    cursor.execute(sql, (novo_endereco, novo_telefone, id_paciente))
    conexao.commit()
    print("Paciente atualizado!")


def deletar_paciente():
    id_paciente = input("ID do paciente que deseja deletar: ")

    try:
        # pra saber o id_usuario desse paciente
        cursor.execute(
            "SELECT id_usuario FROM paciente WHERE id_paciente = %s", (id_paciente,))
        resultado = cursor.fetchone()

        if resultado:
            id_usuario = resultado[0]
            # deleta o usuário (o cascade do banco de dados deleta o paciente automaticamente)
            cursor.execute(
                "DELETE FROM usuario WHERE id_usuario=%s", (id_usuario,))
            conexao.commit()
            print("Paciente deletado!")
        else:
            print("Paciente não encontrado.")

    except Exception as e:
        conexao.rollback()
        print(f"Erro ao deletar: {e}")


# CRUD MEDICAMENTO

def inserir_medicamento():
    nome = input("Nome do medicamento: ")
    dosagem = input("Dosagem: ")

    sql = """
    INSERT INTO medicamento (nome, dosagem)
    VALUES (%s, %s)
    """
    cursor.execute(sql, (nome, dosagem))
    conexao.commit()
    print("Medicamento inserido!")


def listar_medicamentos():
    cursor.execute("SELECT * FROM medicamento")
    for linha in cursor.fetchall():
        print(linha)


def atualizar_medicamento():
    id_med = input("ID do medicamento: ")
    nova_dosagem = input("Nova dosagem: ")

    sql = """
    UPDATE medicamento
    SET dosagem=%s
    WHERE id_medicamento=%s
    """
    cursor.execute(sql, (nova_dosagem, id_med))
    conexao.commit()
    print("Medicamento atualizado!")


def deletar_medicamento():
    id_med = input("ID do medicamento: ")

    sql = "DELETE FROM medicamento WHERE id_medicamento=%s"
    cursor.execute(sql, (id_med,))
    conexao.commit()
    print("Medicamento deletado!")


# CRUD LEMBRETE (RELACIONAMENTO)

def inserir_lembrete():
    id_paciente = input("ID do paciente: ")
    id_medicamento = input("ID do medicamento: ")

    sql = """
    INSERT INTO lembrete (id_paciente, id_medicamento)
    VALUES (%s, %s)
    """
    cursor.execute(sql, (id_paciente, id_medicamento))
    conexao.commit()
    print("Lembrete criado!")


def listar_lembretes():
    sql = """
        SELECT l.id_lembrete, u.nome AS nome_paciente, m.nome AS nome_medicamento
        FROM lembrete l
        JOIN paciente p ON l.id_paciente = p.id_paciente
        JOIN usuario u ON p.id_usuario = u.id_usuario
        JOIN medicamento m ON l.id_medicamento = m.id_medicamento
    """
    cursor.execute(sql)
    for linha in cursor.fetchall():
        print(linha)


def atualizar_lembrete():
    id_lembrete = input("ID do lembrete a atualizar: ")
    novo_id_medicamento = input("Novo ID do medicamento: ")

    # Verifica se existe
    cursor.execute(
        "SELECT * FROM lembrete WHERE id_lembrete = %s", (id_lembrete,))
    if cursor.fetchone() is None:
        print("Lembrete não encontrado.")
        return

    sql = """
    UPDATE lembrete
    SET id_medicamento = %s
    WHERE id_lembrete = %s
    """

    cursor.execute(sql, (novo_id_medicamento, id_lembrete))
    conexao.commit()

    print("Lembrete atualizado com sucesso!")


def deletar_lembrete():
    id_lembrete = input("ID do lembrete: ")

    sql = "DELETE FROM lembrete WHERE id_lembrete=%s"
    cursor.execute(sql, (id_lembrete,))
    conexao.commit()
    print("Lembrete removido!")


# MENUS

def menu_pacientes():
    while True:
        print("\n--- PACIENTES ---")
        print("1. Inserir")
        print("2. Listar")
        print("3. Atualizar")
        print("4. Deletar")
        print("5. Voltar")
        op = input("Escolha: ")
        if op == "1":
            inserir_paciente()
        elif op == "2":
            listar_pacientes()
        elif op == "3":
            atualizar_paciente()
        elif op == "4":
            deletar_paciente()
        elif op == "5":
            break


def menu_medicamentos():
    while True:
        print("\n--- MEDICAMENTOS ---")
        print("1. Inserir")
        print("2. Listar")
        print("3. Atualizar")
        print("4. Deletar")
        print("5. Voltar")
        op = input("Escolha: ")
        if op == "1":
            inserir_medicamento()
        elif op == "2":
            listar_medicamentos()
        elif op == "3":
            atualizar_medicamento()
        elif op == "4":
            deletar_medicamento()
        elif op == "5":
            break


def menu_lembretes():
    while True:
        print("\n--- LEMBRETES ---")
        print("1. Criar")
        print("2. Listar")
        print("3. Atualizar")
        print("4. Deletar")
        print("5. Voltar")

        op = input("Escolha: ")

        if op == "1":
            inserir_lembrete()
        elif op == "2":
            listar_lembretes()
        elif op == "3":
            atualizar_lembrete()
        elif op == "4":
            deletar_lembrete()
        elif op == "5":
            break


def menu_principal():
    while True:
        print("\n--- MENU CRUD PSORILOG ---")
        print("1. Gerenciar Pacientes")
        print("2. Gerenciar Medicamentos")
        print("3. Gerenciar Lembretes")
        print("4. Sair")
        opcao = input("Escolha uma opção: ")
        if opcao == "1":
            menu_pacientes()
        elif opcao == "2":
            menu_medicamentos()
        elif opcao == "3":
            menu_lembretes()
        elif opcao == "4":
            print("Encerrando sistema...")
            break


# EXECUÇÃO

menu_principal()

cursor.close()
conexao.close()
