# Requisitos

  Python 3

  SQLite (incluído na biblioteca padrão do Python)

  Não é necessário instalar bibliotecas externas.

# Arquivos

  -verificacao.py: implementação do filtro e execução das consultas.

  -database.py: gerenciamento do banco SQLite.

  -historico.txt: identificadores históricos.

  -consultas.txt: identificadores utilizados nos testes.

  -gerar_dados.py: geração dos arquivos de teste.

# Como executar

Entre na pasta:

  - cd ATPBHash

Para gerar novos arquivos de teste:

  - python gerar_dados.py

Execute o programa informando a quantidade esperada de registros e a taxa desejada de falsos positivos:

 - python verificacao.py 2000000(quantidade) 0.05(taxa)
