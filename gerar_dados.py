
import random
import os

quantidade_historico = 2_000_000
quantidade_consultas = 500_000
quantidade_conhecidos = 250_000
quantidade_desconhecidos = 250_000

semente = 20261206

gerador = random.Random(semente)

pasta = os.path.dirname(os.path.abspath(__file__))

print("Gerando historico.txt...")

historico = list(range(1, quantidade_historico + 1))
gerador.shuffle(historico)

with open(os.path.join(pasta, "historico.txt"), "w") as arquivo:
    for numero in historico:
        identificador = f"USR-{numero:08d}"
        arquivo.write(identificador + "\n")

print("Historico.txt gerado!")

print("Gerando consultas.txt...")

conhecidos = gerador.sample(historico, quantidade_conhecidos)

desconhecidos = list(
    range(10_000_001, 10_000_001 + quantidade_desconhecidos)
)

consultas = conhecidos + desconhecidos
gerador.shuffle(consultas)

with open(os.path.join(pasta, "consultas.txt"), "w") as arquivo:
    for numero in consultas:
        identificador = f"USR-{numero:08d}"
        arquivo.write(identificador + "\n")

print("Consultas.txt gerado!")

print("Quantidade de identificadores históricos:", quantidade_historico)
print("Quantidade de consultas:", quantidade_consultas)
print("Identificadores conhecidos:", quantidade_conhecidos)
print("Identificadores desconhecidos:", quantidade_desconhecidos)
print("Semente utilizada:", semente)
