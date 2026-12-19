import sqlite3

def login(usuario, senha):
    conexao = sqlite3.connect("banco.db")
    cursor = conexao.cursor()
    query = "SELECT * FROM usuarios WHERE usuario = ? AND senha = ?"
    cursor.execute(query, (usuario, senha))
    resultado = cursor.fetchone()
    conexao.close()
    return resultado is not None