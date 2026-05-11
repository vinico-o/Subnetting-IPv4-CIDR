from math import log2
from math import ceil

def sistema():
    validacao = False
    redes = []
    while validacao != True:
        num_deptos = input("Digite o número de Departamentos: ")
        validacao = validar_qntd_detptos(num_deptos)

    num_deptos = int(num_deptos)
    validacao = False
    for i in range(num_deptos):
        validacao = False
        while validacao != True:
            nome = input(f"\nDigite o nome do Departamento {i + 1}: ").strip()
            hosts = input("Digite a quantidade de hosts: ").strip()
            validacao = verificar_entrada(nome, hosts)

        #colocando hosts primeiro para facilitar na ordenacao
        hosts = int(hosts)
        redes.append((hosts, nome))

    validacao = False
    while validacao != True:
        # strip remove os espaços em branco
        entrada = input("Digite o endereço do bloco principal: ").strip()
        validacao = verificar_ip(entrada)

    validacao = validar_quantidade_hosts(redes, entrada)
    if validacao == False:
        return
    
    #ordena a lista redes em ordem decrescente
    redes.sort(reverse=True)

    #ajusrta o ip para os calculos
    ip = (entrada.split("/"))[0]
    proximo_ip = get_int_ip(ip)

    for hosts, nome in redes:
        cidr = calcular_cidr_host(hosts)
        mascara = criar_mascara(cidr)
        endereco_rede = calcular_endereco_rede(mascara, proximo_ip)
        endereco_broadcast = calcular_endereco_broadcast(mascara, proximo_ip)

        # os hosts disponiveis sao os hosts com o ip dentro do intervalo rede - broadcast
        primeiro_host = endereco_rede + 1
        ultimo_host = endereco_broadcast - 1

        #atualiza o proximo ip disponivel para o proximo em relacao ao broadcast
        proximo_ip = endereco_broadcast + 1

        imprimir_informacoes(nome, endereco_rede, mascara, cidr, 
                             endereco_broadcast, primeiro_host, ultimo_host)

def validar_qntd_detptos(entrada):
    if not entrada.isdigit():
        print("Digite um número inteiro válido.")
        return False

    numero = int(entrada)
    if numero <= 0:
        print("Digite um número maior que 0.")
        return False
    
    return True

def validar_quantidade_hosts(redes, ip):
    total_necessario = 0

    for host_fornecido in redes:
        cidr_bloco = calcular_cidr_host(host_fornecido[0])
        total_necessario += calcular_tamanho_bloco(cidr_bloco)
    
    cidr_fornecido = get_cidr_ip(ip)
    total_disponivel = calcular_tamanho_bloco(cidr_fornecido)

    if total_disponivel < total_necessario:
        print("Quantidade de endereços desejados é maior que a quantidade disponível!")
        return False
    
    return True

def get_cidr_ip(ip):
    cidr = ip.split("/")

    return int(cidr[1])

def verificar_entrada(nome, hosts):
    if not nome:
        print("\nNome inválido! Digite Novamente!")
        return False
    
    if not hosts.isdigit():
        print("\nDigite inteiros para os hosts!")
        return False

    numero = int(hosts)

    if numero <= 0:
        print("\nDigite inteiros positivos para os hosts!")
        return False

    return True

def formatar_endereco_string(endereco):
    #transforma em binario e completa com 0
    #caso existam zeros a esquerda que foram omitidos
    f_endereco = format(endereco, '032b')

    #separa os octetos
    octetos = [f_endereco[0:8], f_endereco[8:16], f_endereco[16:24], f_endereco[24:32]]

    #transormando em decimais representados com strings
    for i in range(len(octetos)):
        octetos[i] = int(octetos[i], 2)
        octetos[i] = str(octetos[i])

    #concatena tudo com o "." entre cada elemento
    f_endereco = ".".join(octetos)

    return f_endereco

def imprimir_informacoes(nome, endereco_rede, mascara, cidr, endereco_broadcast, primeiro_host, ultimo_host):
    f_endereco_rede = formatar_endereco_string(endereco_rede)
    f_mascara = formatar_endereco_string(mascara)
    f_endereco_broadcast = formatar_endereco_string(endereco_broadcast)
    f_primeiro_host = formatar_endereco_string(primeiro_host)
    f_ultimo_host = formatar_endereco_string(ultimo_host)

    print(f"\nRede: {nome}")
    print(f"Endereço de Rede: {f_endereco_rede}")
    print(f"Máscara: {f_mascara}")
    print(f"CIDR: /{cidr}")
    print(f"Broadcast: {f_endereco_broadcast}")
    print(f"Hosts: {f_primeiro_host} - {f_ultimo_host}")

def calcular_endereco_rede(mascara, ip):
    return mascara & ip

def calcular_endereco_broadcast(mascara, ip):

    #invertendo logicamente o ultimo octeto do ip
    #utilizando o xor, ja que o not (~) eh baseado em complemento de dois
    # e retorna numeros negativos
    #0xFFFFFFFF eh uma sequencia de 32 its de 1s
    mascara = mascara ^ 0xFFFFFFFF

    #realiza o or logico entre o ip e mascara para 
    return ip | mascara

def criar_mascara(cidr):
    cidr = int(cidr)
    #cria uma string com 1s ate o n-esimo bit, indicado pelo cidr
    # o restante completa com 0
    mascara = "1" * (cidr) + "0" * (32 - cidr)

    #converte os 1s e 0s para binario e passa para int
    mascara = int(mascara, 2)

    return mascara

def calcular_tamanho_bloco(cidr):
    # retorna o tamanho necessario do bloco
    # para comportar esses hosts
    return 2 ** (32 - cidr)

def calcular_cidr_host(host):
    # faz o calculo de 2^n - 2 >= host
    # eh utilizado ceil para garantir que a divisao feita seja
    # sempre superior ao numero de hosts necessarios
    n = ceil(log2(host + 2))

    # retorna o numero do cidr
    return 32 - n

def get_int_ip(ip):
    ip = ip.split(".")
    for i in range(len(ip)):
        ip[i] = int(ip[i])

    return (ip[0] << 24) + (ip[1] << 16) + (ip[2] << 8) + (ip[3] << 0)

def verificar_ip(entrada):
    #separa o ip do cidr
    partes = entrada.split("/")

    #verificca se foi separado em duas partes
    if len(partes) != 2:
        print("Entrada Inválida! Tente novamente!\n")
        return False
    
    ip_str, cidr = partes

    #verifica se é um digito
    if not cidr.isdigit():
        print("Entrada Inválida! Tente novamente!\n")
        return False

    numero = int(cidr)
    #verifica se o numero esta entre 0 e 32 (minimo e maximo de um cidr)
    if not (numero <= 32 and numero >= 0):
        print("Entrada Inválida! Tente novamente!\n")
        return False 
    
    #separa onde ha "."
    ip = ip_str.split(".")

    #verifica se os quatro octetos existem
    if len(ip) != 4:

        print("Entrada Inválida! Tente novamente!\n")
        return False
    
    #percorre cada parte do ip
    for i in ip:
        #verifica se é digito
        if not i.isdigit():
            print("Entrada Inválida! Tente novamente!\n")
            return False

        numero = int(i)
        #verifica se o octeto esta entre 0 e 255
        if not (numero <= 255 and numero >= 0):
            print("Entrada Inválida! Tente novamente!\n")
            return False
        
    print("Entrada Válida!\n")
    return True

sistema()