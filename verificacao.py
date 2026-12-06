import hashlib
import math 
from database import consultar_conhecido, inicializacao, conectar
import sys 
import time 
import os 
tamanho_vetor = 1000 # tamanho do vetor em bytes 
if len(sys.argv) > 1 and sys.argv[1] == "individual":
    quantidade_esperada = int(sys.argv[2]) if len(sys.argv) > 2 else 2000000 # quantidade esperada de registros historicos
    taxa_falsos_desejada = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05 # taxa de falsos positivos desejada (0,05; 0,01 ou 0,001).
else:
    quantidade_esperada = int(sys.argv[1]) if len(sys.argv) > 1 else 2000000
    taxa_falsos_desejada = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05

numero_de_indices = 0 
vetor = bytearray(tamanho_vetor) # 1byte = 8 bits


# Fórmula do tamanho do vetor: m = -(n * ln(p)) / (ln(2) ** 2)
# Fórmula da quantidade de índices: k = (m / n) * ln(2)
#n = quantidade de identificadores históricos (2.000.000).
#p = taxa de falsos positivos desejada (0,05; 0,01 ou 0,001).
#m = tamanho do vetor em bits.
#k = quantidade de índices por identificador.
def main():
    global tamanho_vetor, numero_de_indices, vetor
   
    tamanho_em_bits = (-quantidade_esperada * math.log(taxa_falsos_desejada)) / (math.log(2) ** 2)

    tamanho_vetor = math.ceil(tamanho_em_bits / 8)

    numero_de_indices = round((tamanho_em_bits / quantidade_esperada) * math.log(2))

    vetor = bytearray(tamanho_vetor)
    memoria_vetor = sys.getsizeof(vetor)
    memoria_historico = os.path.getsize("historico.txt")

    print("Tamanho integral do histórico:", memoria_historico, "bytes")
    print("Tamanho integral do histórico:", round(memoria_historico / 1024, 2), "KB")
    print("Tamanho integral do histórico:", round(memoria_historico / (1024 ** 2), 2), "MB")
    print("Memória do vetor:", memoria_vetor, "bytes")
    print("Memória do vetor:", round(memoria_vetor / 1024, 2), "KB")
    print("Memória do vetor:", round(memoria_vetor / (1024 ** 2), 2), "MB")
    print("Tamanho do vetor:", tamanho_vetor)
    print("Quantidade de índices:", numero_de_indices)
    print("Iniciando banco de dados...")
    inicializacao() # cria o banco de dados e insere os identificadores do historico.txt
    print("Banco de dados pronto!")
    inicio_armazenamento = time.perf_counter()
    armazenar()
    fim_armazenamento = time.perf_counter()
    tempo_armazenamento_vetor = fim_armazenamento - inicio_armazenamento
    print ("Vetor preenchido")
    print("Tempo para construir o vetor:", round(tempo_armazenamento_vetor, 4), "segundos")
    inicio_consultas = time.perf_counter()
    verificar()
    fim_consultas = time.perf_counter()
    tempo_consultas = fim_consultas - inicio_consultas
    print("Tempo para realizar as consultas:", round(tempo_consultas, 4), "segundos")




def armazenar():
    with open("historico.txt", "r",  ) as arquivo:
            for linha in arquivo:
                indentificador = linha.strip()
                resultado_hash1  = hashlib.sha256(indentificador.encode()).digest() # encode transforma em bytes e digest retorna eles 
                resultado_hash2  = hashlib.sha384(indentificador.encode()).digest()
                numero_hash1 = int.from_bytes(resultado_hash1, byteorder="big") # transforma o hash em um numero inteiro "big determina a ordem  de importancia dos bytes na hora da conta "
                numero_hash2 = int.from_bytes(resultado_hash2, byteorder="big")
                indices_bits = []
                contador = 0
                for indice in range(numero_de_indices):
                    indices_bits.append((numero_hash1 + contador * numero_hash2) % (tamanho_vetor * 8)) 
                    contador += 1
        
                for indice_bit in indices_bits:
                    indice_byte = indice_bit // 8 # calcula o indice do byte no vetor
                    posicao_bit = indice_bit % 8 # calcula a posição do bit dentro do byte
                    vetor[indice_byte] |= (1 << posicao_bit) # | combina os dois bytes um com o valor original e outro com o valor a ser alterado


def verificar_individual(indentificador):
    

        
    resultado_hash1 = hashlib.sha256(indentificador.encode()).digest() # encode transforma em bytes e digest retorna eles 
    resultado_hash2 = hashlib.sha384(indentificador.encode()).digest()
        
    numero_hash1 = int.from_bytes(resultado_hash1, byteorder="big") # transforma o hash em um numero inteiro "big determina a ordem  de importancia dos bytes na hora da conta "
    numero_hash2 = int.from_bytes(resultado_hash2, byteorder="big")
        
    indices_bits = []
    contador = 0
        
    for indice in range(numero_de_indices):
        indices_bits.append((numero_hash1 + contador * numero_hash2) % (tamanho_vetor * 8)) 
        contador += 1
        
    possivelmente_conhecido_bool = True
        
    for indice_bit in indices_bits:
        indice_byte = indice_bit // 8 # calcula o indice do byte no vetor
        posicao_bit = indice_bit % 8 # calcula a posição do bit dentro do byte
        
        if (vetor[indice_byte] & (1 << posicao_bit)) == 0: # verifica se os bits estão como 1 
            possivelmente_conhecido_bool = False
            break 
        
    if possivelmente_conhecido_bool:
        print("Possivelmente conhecido, verificando no banco de dados...")
        conexao = conectar()
        consultar_conhecido_resultado = consultar_conhecido(indentificador, conexao)
        
        if consultar_conhecido_resultado:
            print("Encontrado nos historicos")
        else:
            print("Não encontrado nos historicos")
                            
        conexao.close()
    else:
        print("Definitivamente desconhecido")
        
     
    
                
                
def verificar():
    conexao = conectar()

    total_consultas = 0
    definitivamente_desconhecidos = 0
    possivelmente_conhecidos = 0
    encontrados = 0
    nao_encontrados = 0
    alarmes_falsos = 0

    with open("consultas.txt", "r",  ) as arquivo:
        for linha in arquivo:
            indentificador = linha.strip()
            total_consultas += 1

            resultado_hash1 = hashlib.sha256(indentificador.encode()).digest() # encode transforma em bytes e digest retorna eles 
            resultado_hash2 = hashlib.sha384(indentificador.encode()).digest()

            numero_hash1 = int.from_bytes(resultado_hash1, byteorder="big") # transforma o hash em um numero inteiro "big determina a ordem  de importancia dos bytes na hora da conta "
            numero_hash2 = int.from_bytes(resultado_hash2, byteorder="big")

            indices_bits = []
            contador = 0

            for indice in range(numero_de_indices):
                indices_bits.append((numero_hash1 + contador * numero_hash2) % (tamanho_vetor * 8)) 
                contador += 1

            possivelmente_conhecido_bool = True

            for indice_bit in indices_bits:
                indice_byte = indice_bit // 8 # calcula o indice do byte no vetor
                posicao_bit = indice_bit % 8 # calcula a posição do bit dentro do byte

                if (vetor[indice_byte] & (1 << posicao_bit)) == 0: # verifica se os bits estão como 1 
                    possivelmente_conhecido_bool = False
                    break 

            if possivelmente_conhecido_bool:
                possivelmente_conhecidos += 1

                consultar_conhecido_resultado = consultar_conhecido(indentificador, conexao)

                if consultar_conhecido_resultado:
                    encontrados += 1
                else:
                    nao_encontrados += 1
                    alarmes_falsos += 1

            else:
                definitivamente_desconhecidos += 1

    print("Total de consultas:", total_consultas)
    print("Definitivamente desconhecidos:", definitivamente_desconhecidos)
    print("Possivelmente conhecidos:", possivelmente_conhecidos)
    print("Encontrados no historico:", encontrados)
    print("Não encontrados:", nao_encontrados)
    print("Alarmes falsos:", alarmes_falsos)
    conexao.close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "individual":
        tamanho_em_bits = (-quantidade_esperada * math.log(taxa_falsos_desejada)) / (math.log(2) ** 2)
        
        tamanho_vetor = math.ceil(tamanho_em_bits / 8)
        
        numero_de_indices = round((tamanho_em_bits / quantidade_esperada) * math.log(2))

        vetor = bytearray(tamanho_vetor)
        identificador = input("Digite o identificador: ")      
        print("Iniciando banco de dados...")
        inicializacao()  
        print("Banco de dados pronto!")
        armazenar()
        print("Vetor preenchido")
        verificar_individual(identificador)
    else:
        main()