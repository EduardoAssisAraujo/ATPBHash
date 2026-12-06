import sqlite3
from pathlib import Path
import time 
import sys

BASE_DIR = Path(__file__).resolve().parent #Pega o diretorio atual  do desse arquivo
#Criação do Banco 
DATABASE_DIR = BASE_DIR / "database" # define a pasta do banco
DATABASE_DIR.mkdir(exist_ok=True) #cria caso não esteja criado o exist_ok garante que não acontece erros nisso
DATABASE_PATH = DATABASE_DIR / "projeto.db" # define o caminho pro database

def conectar():
    conexao  = sqlite3.connect(DATABASE_PATH)
    conexao.execute("PRAGMA foreign_keys = ON") # habilita verificação de chaves estrangeiras nessa conexão 

    return conexao 
def inicializacao():
    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico (
            identificador TEXT PRIMARY KEY
        )
        """)

        cursor.execute("SELECT COUNT(*) FROM historico")
        quantidade = cursor.fetchone()[0]

        if quantidade == 0:
            with open("historico.txt", "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    identificador = linha.strip()

                    if identificador:
                        cursor.execute(
                            "INSERT INTO historico (identificador) VALUES (?)",
                            (identificador,)
                        )

            conexao.commit()

    finally:
        conexao.close()
def consultar_conhecido(indentificador, conexao):
    conexao
    
    cursor = conexao.cursor()
    cursor.execute("SELECT 1 FROM historico WHERE identificador = ?", (indentificador,))
    resultado = cursor.fetchone()
    return resultado
    