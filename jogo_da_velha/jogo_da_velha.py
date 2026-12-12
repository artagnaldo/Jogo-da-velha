"""
Busca Competitiva: Minimax e Poda Alfa-Beta no Jogo da Velha
Implementação completa e jogável com instrumentação de desempenho.
"""

import math  # Importa a biblioteca matemática (usada para representar infinito: math.inf)
import time  # Importa a biblioteca de tempo (usada para medir a duração da busca com precisão)
from typing import List, Optional, Tuple  # Importa tipos para documentar entradas e saídas das funções

# Constantes de representação dos símbolos no tabuleiro
VAZIO = " "  # Define um espaço em branco para representar uma casa livre
JOGADOR_X = "X"  # Define o símbolo do jogador X (inicia o jogo e busca maximizar o resultado)
JOGADOR_O = "O"  # Define o símbolo do jogador O (joga em segundo e busca minimizar o resultado)

# Tupla imutável contendo todas as 8 combinações de índices (0 a 8) que dão vitória
COMBINACOES_VITORIA: Tuple[Tuple[int, int, int], ...] = (
    (0, 1, 2),  # Linha 1 (superior: casas 1, 2 e 3)
    (3, 4, 5),  # Linha 2 (central: casas 4, 5 e 6)
    (6, 7, 8),  # Linha 3 (inferior: casas 7, 8 e 9)
    (0, 3, 6),  # Coluna 1 (esquerda: casas 1, 4 e 7)
    (1, 4, 7),  # Coluna 2 (meio: casas 2, 5 e 8)
    (2, 5, 8),  # Coluna 3 (direita: casas 3, 6 e 9)
    (0, 4, 8),  # Diagonal principal (canto superior esquerdo ao inferior direito: 1, 5 e 9)
    (2, 4, 6),  # Diagonal secundária (canto superior direito ao inferior esquerdo: 3, 5 e 7)
)


# ============================================================================
# 1. REPRESENTAÇÃO DO TABULEIRO E REGRAS DO JOGO
# ============================================================================

def criar_tabuleiro() -> List[str]:  # Função que inicializa um novo tabuleiro vazio
    """Cria e retorna um tabuleiro 3x3 vazio representado como lista de 9 posições."""
    return [VAZIO] * 9  # Cria e devolve uma lista contendo 9 espaços em branco


def exibir_tabuleiro(tabuleiro: List[str]) -> None:  # Função que desenha o tabuleiro na tela
    """
    Exibe o tabuleiro atual no terminal.
    Posições ocupadas mostram 'X' ou 'O'; posições livres mostram seu número (1 a 9).
    """
    celulas = [  # Inicia a montagem da lista de textos que aparecerão em cada casa
        tabuleiro[i] if tabuleiro[i] != VAZIO else str(i + 1)  # Mostra 'X'/'O' se ocupada, ou o número (1 a 9) se livre
        for i in range(9)  # Repete essa verificação para cada uma das 9 posições (índices 0 a 8)
    ]  # Finaliza a criação da lista de células formatadas
    print("\n+---+---+---+")  # Imprime a borda superior do tabuleiro com uma quebra de linha antes
    for linha in range(3):  # Percorre as 3 linhas do tabuleiro (índices 0, 1 e 2)
        inicio = linha * 3  # Calcula o índice inicial da linha atual (0 para linha 0, 3 para linha 1, 6 para linha 2)
        print(f"| {celulas[inicio]} | {celulas[inicio + 1]} | {celulas[inicio + 2]} |")  # Imprime as 3 casas da linha separadas por barras
        print("+---+---+---+")  # Imprime a linha horizontal divisória logo abaixo


def obter_jogador_atual(tabuleiro: List[str]) -> str:  # Função que descobre de quem é o turno atual
    """
    Identifica o jogador da vez com base na contagem de peças no tabuleiro.
    Como X sempre inicia, se houver quantidade igual de X e O, é a vez de X.
    """
    qtd_x = tabuleiro.count(JOGADOR_X)  # Conta quantos símbolos 'X' já estão no tabuleiro
    qtd_o = tabuleiro.count(JOGADOR_O)  # Conta quantos símbolos 'O' já estão no tabuleiro
    return JOGADOR_X if qtd_x == qtd_o else JOGADOR_O  # Se empatarem em quantidade, é a vez de 'X'; senão, é a vez de 'O'


def gerar_jogadas_legais(  # Função que lista todas as casas livres onde é permitido jogar
    tabuleiro: List[str],  # Recebe o estado atual do tabuleiro
    inverter_ordem: bool = False,  # Parâmetro opcional para inverter a ordem de geração (usado nos experimentos)
) -> List[int]:  # Retorna uma lista de números inteiros (índices das casas vazias)
    """
    Retorna a lista de índices (0 a 8) das posições vazias.
    Por padrão, segue a ordem crescente (1 a 9); se inverter_ordem=True, retorna (9 a 1).
    """
    jogadas = [i for i, celula in enumerate(tabuleiro) if celula == VAZIO]  # Coleta os índices (0 a 8) cujas casas estão vazias
    if inverter_ordem:  # Verifica se foi solicitado inverter a ordem das jogadas
        jogadas.reverse()  # Inverte a lista no próprio lugar (passa de 0->8 para 8->0)
    return jogadas  # Devolve a lista de índices disponíveis


def aplicar_jogada(  # Função que executa um movimento sem modificar o tabuleiro original
    tabuleiro: List[str],  # Recebe o tabuleiro atual
    posicao: int,  # Recebe o índice (0 a 8) onde a peça será colocada
    simbolo: str,  # Recebe o símbolo do jogador ('X' ou 'O')
) -> List[str]:  # Retorna uma nova lista representando o tabuleiro atualizado
    """
    Retorna uma NOVA cópia do tabuleiro com o símbolo aplicado na posição indicada,
    garantindo que o estado original não seja alterado durante simulações de busca.
    """
    if posicao < 0 or posicao > 8 or tabuleiro[posicao] != VAZIO:  # Verifica se a posição é inválida ou já está ocupada
        raise ValueError(f"Jogada inválida na posição {posicao + 1}.")  # Lança um erro interrompendo a operação caso seja ilegal
    novo_tabuleiro = tabuleiro.copy()  # Cria uma cópia independente do tabuleiro para não estragar o original na busca
    novo_tabuleiro[posicao] = simbolo  # Marca o símbolo ('X' ou 'O') na posição escolhida dentro da cópia
    return novo_tabuleiro  # Devolve o novo tabuleiro com a jogada aplicada


def verificar_vencedor(tabuleiro: List[str]) -> Optional[str]:  # Função que verifica se alguém ganhou a partida
    """Retorna 'X' ou 'O' se houver vencedor, ou None caso contrário."""
    for a, b, c in COMBINACOES_VITORIA:  # Percorre cada uma das 8 triplas vencedoras (desempacotando em a, b e c)
        if tabuleiro[a] != VAZIO and tabuleiro[a] == tabuleiro[b] == tabuleiro[c]:  # Verifica se as 3 casas não estão vazias e têm símbolos iguais
            return tabuleiro[a]  # Se formou trio igual, retorna o símbolo vencedor ('X' ou 'O')
    return None  # Se nenhuma combinação venceu, retorna None (ninguém ganhou ainda)


def tabuleiro_cheio(tabuleiro: List[str]) -> bool:  # Função que verifica se não há mais espaços livres
    """Verifica se todas as 9 posições do tabuleiro estão preenchidas."""
    return VAZIO not in tabuleiro  # Retorna True se não existir nenhum espaço vazio na lista; caso contrário, False


def jogo_encerrado(tabuleiro: List[str]) -> bool:  # Função que verifica se a partida chegou ao fim
    """Retorna True se houve vitória de algum jogador ou empate (tabuleiro cheio)."""
    return verificar_vencedor(tabuleiro) is not None or tabuleiro_cheio(tabuleiro)  # Encerra se houver vencedor OU se o tabuleiro encher


def avaliar_estado_terminal(tabuleiro: List[str]) -> int:  # Função de utilidade U(s) aplicada ao fim do jogo
    """
    Função de utilidade U(s) sempre sob a perspectiva do jogador X:
      +1 se X venceu;
      -1 se O venceu;
       0 se ocorreu empate.
    """
    vencedor = verificar_vencedor(tabuleiro)  # Consulta quem venceu nesse estado final
    if vencedor == JOGADOR_X:  # Se o vencedor for 'X'
        return 1  # Retorna +1 (melhor resultado possível para X)
    if vencedor == JOGADOR_O:  # Se o vencedor for 'O'
        return -1  # Retorna -1 (pior resultado para X / melhor para O)
    return 0  # Se não houve vencedor (empate), retorna 0


# ============================================================================
# 2. ALGORITMOS DE BUSCA COMPETITIVA (MINIMAX E PODA ALFA-BETA)
# ============================================================================

def minimax(  # Algoritmo Minimax clássico que explora toda a árvore de possibilidades
    tabuleiro: List[str],  # Estado atual do tabuleiro sendo analisado
    maximizando: bool,  # True se for o turno de X (maximizar), False se for o turno de O (minimizar)
    contador_nos: List[int],  # Lista de 1 elemento usada para contar quantos nós foram visitados
    inverter_ordem: bool = False,  # Define se a ordem dos sucessores deve ser invertida
) -> int:  # Retorna o valor Minimax garantido (+1, 0 ou -1) para esse estado
    """
    Algoritmo Minimax puro sem cache, tabela de transposição ou redução por simetria.
    Cada chamada incrementa contador_nos[0], incluindo estados terminais.
    """
    contador_nos[0] += 1  # Soma 1 ao contador de nós visitados toda vez que a função é chamada

    if jogo_encerrado(tabuleiro):  # Caso base da recursão: verifica se o jogo acabou neste estado
        return avaliar_estado_terminal(tabuleiro)  # Devolve a pontuação final (+1, -1 ou 0)

    jogadas = gerar_jogadas_legais(tabuleiro, inverter_ordem=inverter_ordem)  # Gera todas as jogadas possíveis a partir deste estado

    if maximizando:  # Se for a vez do jogador X (quer a MAIOR pontuação possível)
        melhor_valor = -math.inf  # Inicializa o melhor valor com infinito negativo para garantir que qualquer nota o supere
        for jogada in jogadas:  # Testa cada jogada legal disponível
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_X)  # Simula a jogada de X em uma cópia do tabuleiro
            valor = minimax(sucessor, False, contador_nos, inverter_ordem)  # Chama o Minimax recursivamente passando a vez para O (False)
            if valor > melhor_valor:  # Se o resultado dessa jogada for maior que o melhor encontrado até agora
                melhor_valor = valor  # Atualiza o melhor valor do maximizador
        return int(melhor_valor)  # Converte para inteiro e retorna a maior pontuação alcançável
    else:  # Se for a vez do jogador O (quer a MENOR pontuação possível)
        melhor_valor = math.inf  # Inicializa o melhor valor com infinito positivo para que qualquer nota menor o substitua
        for jogada in jogadas:  # Testa cada jogada legal disponível
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_O)  # Simula a jogada de O em uma cópia do tabuleiro
            valor = minimax(sucessor, True, contador_nos, inverter_ordem)  # Chama o Minimax recursivamente devolvendo a vez para X (True)
            if valor < melhor_valor:  # Se o resultado dessa jogada for menor que o melhor encontrado até agora
                melhor_valor = valor  # Atualiza o melhor valor do minimizador
        return int(melhor_valor)  # Converte para inteiro e retorna a menor pontuação alcançável


def alfa_beta(  # Algoritmo Minimax otimizado com Poda Alfa-Beta
    tabuleiro: List[str],  # Estado atual do tabuleiro sendo analisado
    maximizando: bool,  # True para turno de X (maximizador), False para turno de O (minimizador)
    alpha: float,  # Melhor (maior) valor já garantido para X ao longo do caminho até aqui
    beta: float,  # Melhor (menor) valor já garantido para O ao longo do caminho até aqui
    contador_nos: List[int],  # Contador de nós visitados na busca
    inverter_ordem: bool = False,  # Define se a ordem dos sucessores deve ser invertida
) -> int:  # Retorna o mesmo valor Minimax ótimo (+1, 0 ou -1), mas visitando menos nós
    """
    Algoritmo Minimax com Poda Alfa-Beta.
    Mantém exatamente a mesma função de utilidade, ordem de sucessores
    e critério de desempate da versão sem poda.
    """
    contador_nos[0] += 1  # Incrementa o contador de nós visitados (inclui estados terminais)

    if jogo_encerrado(tabuleiro):  # Caso base: se o tabuleiro já representa vitória ou empate
        return avaliar_estado_terminal(tabuleiro)  # Retorna a utilidade final (+1, -1 ou 0)

    jogadas = gerar_jogadas_legais(tabuleiro, inverter_ordem=inverter_ordem)  # Obtém as posições livres para explorar

    if maximizando:  # Turno do jogador X (maximizador)
        melhor_valor = -math.inf  # Começa com o pior cenário possível para X (-infinito)
        for jogada in jogadas:  # Percorre cada jogada candidata
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_X)  # Simula o lance de X em um novo tabuleiro
            valor = alfa_beta(sucessor, False, alpha, beta, contador_nos, inverter_ordem)  # Avalia o filho passando a vez para O
            if valor > melhor_valor:  # Se encontrou uma pontuação estritamente maior
                melhor_valor = valor  # Atualiza o melhor valor deste nó
            alpha = max(alpha, melhor_valor)  # Atualiza o limite inferior alpha com o melhor ganho garantido para X
            if beta <= alpha:  # Condição de poda: O já tem uma opção melhor em nível superior e nunca deixará o jogo chegar aqui
                break  # Interrompe o laço e descarta os ramos restantes (poda beta)
        return int(melhor_valor)  # Retorna o melhor valor encontrado para X
    else:  # Turno do jogador O (minimizador)
        melhor_valor = math.inf  # Começa com o pior cenário possível para O (+infinito)
        for jogada in jogadas:  # Percorre cada jogada candidata
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_O)  # Simula o lance de O em um novo tabuleiro
            valor = alfa_beta(sucessor, True, alpha, beta, contador_nos, inverter_ordem)  # Avalia o filho passando a vez para X
            if valor < melhor_valor:  # Se encontrou uma pontuação estritamente menor
                melhor_valor = valor  # Atualiza o melhor valor deste nó
            beta = min(beta, melhor_valor)  # Atualiza o limite superior beta com o melhor resultado garantido para O
            if beta <= alpha:  # Condição de poda: X já tem uma opção melhor em nível superior e evitará este caminho
                break  # Interrompe o laço e descarta os ramos restantes (poda alfa)
        return int(melhor_valor)  # Retorna o melhor valor encontrado para O


def escolher_jogada_computador(  # Função raiz que decide qual casa o computador vai jogar
    tabuleiro: List[str],  # Tabuleiro atual da partida
    jogador: str,  # Símbolo do computador ('X' ou 'O')
    usar_poda: bool = True,  # True para usar Poda Alfa-Beta; False para usar Minimax puro
    inverter_ordem: bool = False,  # Controla se a ordem das jogadas candidatas será invertida
) -> Tuple[int, int, int, float]:  # Retorna (índice_jogada, valor_minimax, nós_visitados, tempo_em_segundos)
    """
    Avalia todas as jogadas legais a partir do estado atual e escolhe a ação ótima.
    Critério de desempate: desigualdade estrita (> para X, < para O), mantendo a primeira
    jogada encontrada na ordem de geração.

    Retorna:
        (melhor_jogada, valor_minimax, nos_visitados, tempo_segundos)
    """
    contador_nos = [0]  # Zera o contador de nós antes de iniciar a decisão
    jogadas = gerar_jogadas_legais(tabuleiro, inverter_ordem=inverter_ordem)  # Lista todas as casas livres que o computador pode escolher

    inicio = time.perf_counter()  # Registra o instante exato de início da busca (cronômetro de alta precisão)

    if jogador == JOGADOR_X:  # Se o computador estiver jogando como X (quer maximizar)
        melhor_valor = -math.inf  # Inicializa o melhor valor encontrado com -infinito
        melhor_jogada = jogadas[0]  # Define a primeira jogada livre como escolha padrão inicial
        alpha = -math.inf  # Inicializa alpha em -infinito na raiz
        beta = math.inf  # Inicializa beta em +infinito na raiz

        for jogada in jogadas:  # Avalia cada uma das jogadas candidatas na raiz
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_X)  # Simula a jogada candidata de X
            if usar_poda:  # Se a Poda Alfa-Beta estiver ativada
                valor = alfa_beta(sucessor, False, alpha, beta, contador_nos, inverter_ordem)  # Avalia o sucessor usando alfa-beta (próximo turno é de O)
            else:  # Caso contrário (Minimax puro)
                valor = minimax(sucessor, False, contador_nos, inverter_ordem)  # Avalia o sucessor usando Minimax completo (próximo turno é de O)

            if valor > melhor_valor:  # Desempate estrito (>): só troca se achar um valor realmente maior
                melhor_valor = valor  # Salva o novo melhor valor
                melhor_jogada = jogada  # Salva o índice da casa correspondente a esse melhor valor

            if usar_poda:  # Se estiver usando poda
                alpha = max(alpha, melhor_valor)  # Atualiza o alpha da raiz para podar ramos piores nas próximas candidatas
    else:  # Se o computador estiver jogando como O (quer minimizar)
        melhor_valor = math.inf  # Inicializa o melhor valor encontrado com +infinito
        melhor_jogada = jogadas[0]  # Define a primeira jogada livre como escolha padrão inicial
        alpha = -math.inf  # Inicializa alpha em -infinito na raiz
        beta = math.inf  # Inicializa beta em +infinito na raiz

        for jogada in jogadas:  # Avalia cada uma das jogadas candidatas na raiz
            sucessor = aplicar_jogada(tabuleiro, jogada, JOGADOR_O)  # Simula a jogada candidata de O
            if usar_poda:  # Se a Poda Alfa-Beta estiver ativada
                valor = alfa_beta(sucessor, True, alpha, beta, contador_nos, inverter_ordem)  # Avalia o sucessor usando alfa-beta (próximo turno é de X)
            else:  # Caso contrário (Minimax puro)
                valor = minimax(sucessor, True, contador_nos, inverter_ordem)  # Avalia o sucessor usando Minimax completo (próximo turno é de X)

            if valor < melhor_valor:  # Desempate estrito (<): só troca se achar um valor realmente menor
                melhor_valor = valor  # Salva o novo melhor valor
                melhor_jogada = jogada  # Salva o índice da casa correspondente a esse melhor valor

            if usar_poda:  # Se estiver usando poda
                beta = min(beta, melhor_valor)  # Atualiza o beta da raiz para podar ramos piores nas próximas candidatas

    tempo_gasto = time.perf_counter() - inicio  # Calcula o tempo total decorrido na busca (excluindo interface)
    return melhor_jogada, int(melhor_valor), contador_nos[0], tempo_gasto  # Devolve a jogada escolhida e todas as métricas coletadas


# ============================================================================
# 3. INTERFACE DE TEXTO E MODOS DE JOGO
# ============================================================================

def ler_opcao(mensagem: str, opcoes_validas: Tuple[str, ...]) -> str:  # Função auxiliar para ler menus com validação
    """Lê e valida uma opção textual do usuário sem encerrar o programa em caso de erro."""
    while True:  # Mantém o loop até o usuário digitar uma opção válida
        entrada = input(mensagem).strip().upper()  # Lê o texto, remove espaços nas pontas e converte para maiúsculo
        if entrada in opcoes_validas:  # Verifica se o que foi digitado está dentro das opções permitidas
            return entrada  # Se for válido, retorna a escolha do usuário
        print(f"Entrada inválida. Escolha uma das opções: {', '.join(opcoes_validas)}.")  # Avisa o erro e repete a pergunta


def ler_jogada_humana(tabuleiro: List[str]) -> int:  # Função que lê e valida a casa escolhida pelo jogador humano
    """
    Solicita ao jogador humano uma posição de 1 a 9.
    Valida formato numérico, intervalo e disponibilidade da casa sem consumir o turno.
    """
    jogadas_legais = gerar_jogadas_legais(tabuleiro)  # Obtém a lista de índices (0 a 8) que ainda estão vazios
    while True:  # Repete até que o humano digite uma jogada permitida
        entrada = input("Escolha uma posição disponível (1-9): ").strip()  # Lê a entrada do teclado removendo espaços extras
        if not entrada.isdigit():  # Verifica se o texto digitado contém apenas dígitos numéricos inteiros
            print("Entrada inválida! Digite um número inteiro entre 1 e 9.")  # Exibe aviso caso digite letras ou símbolos
            continue  # Volta ao início do loop sem perder o turno
        posicao = int(entrada) - 1  # Converte o número digitado (1 a 9) para o índice da lista (0 a 8)
        if posicao < 0 or posicao > 8:  # Verifica se o número está fora do intervalo válido do tabuleiro
            print("Posição fora do intervalo! Escolha um número entre 1 e 9.")  # Exibe aviso de número inválido
            continue  # Volta ao início do loop para nova tentativa
        if posicao not in jogadas_legais:  # Verifica se a casa escolhida já foi preenchida anteriormente
            print(f"A posição {posicao + 1} já está ocupada! Escolha uma casa livre.")  # Avisa que a casa está ocupada
            continue  # Volta ao início do loop para escolher outra casa
        return posicao  # Retorna o índice válido (0 a 8) escolhido pelo jogador


def exibir_relatorio_decisao(  # Função que imprime os dados da jogada do computador após cada turno
    jogador: str,  # Símbolo do computador ('X' ou 'O')
    usar_poda: bool,  # Indica qual algoritmo foi usado
    posicao: int,  # Índice (0 a 8) escolhido pelo computador
    valor: int,  # Valor Minimax calculado (+1, 0 ou -1)
    nos: int,  # Quantidade total de nós visitados
    tempo_s: float,  # Tempo gasto em segundos
) -> None:  # Não retorna nada, apenas imprime na tela
    """Exibe as métricas obrigatórias após cada decisão do computador."""
    nome_algoritmo = "Minimax com Poda Alfa-Beta" if usar_poda else "Minimax"  # Define o nome amigável do algoritmo usado
    linha = (posicao // 3) + 1  # Calcula o número da linha (1 a 3) usando divisão inteira
    coluna = (posicao % 3) + 1  # Calcula o número da coluna (1 a 3) usando o resto da divisão
    print(f"\n--- Decisão do Computador ({jogador}) ---")  # Imprime o cabeçalho do relatório da jogada
    print(f"Algoritmo utilizado : {nome_algoritmo}")  # Exibe qual algoritmo tomou a decisão
    print(f"Posição escolhida   : {posicao + 1} (Linha {linha}, Coluna {coluna})")  # Mostra a casa (1 a 9) e suas coordenadas
    print(f"Valor Minimax       : {valor:+d}" if valor != 0 else "Valor Minimax       : 0")  # Mostra o valor com sinal (+1, -1 ou 0)
    print(f"Nós visitados       : {nos}")  # Exibe a contagem de chamadas recursivas realizadas
    print(f"Tempo gasto         : {tempo_s * 1000:.4f} ms ({tempo_s:.6f} s)")  # Exibe o tempo em milissegundos e segundos
    print("-" * 38)  # Imprime uma linha separadora de 38 traços


def exibir_resultado_final(tabuleiro: List[str]) -> None:  # Função que mostra o desfecho quando a partida acaba
    """Exibe o tabuleiro final e anuncia o desfecho da partida."""
    exibir_tabuleiro(tabuleiro)  # Desenha o tabuleiro na configuração final
    vencedor = verificar_vencedor(tabuleiro)  # Verifica se houve um ganhador
    if vencedor is not None:  # Se alguém venceu
        print(f"\nFim de jogo! Vitória do jogador {vencedor}!")  # Anuncia o símbolo vencedor ('X' ou 'O')
    else:  # Se ninguém venceu (tabuleiro ficou cheio)
        print("\nFim de jogo! A partida terminou em EMPATE.")  # Anuncia que houve empate


def jogar_pessoa_vs_computador() -> None:  # Controla o fluxo completo de uma partida Humano vs IA
    """Executa uma partida completa entre usuário humano e o agente de busca."""
    simbolo_humano = ler_opcao("Você deseja jogar com X (inicia) ou O? [X/O]: ", ("X", "O"))  # Pergunta o símbolo do usuário
    simbolo_pc = JOGADOR_O if simbolo_humano == JOGADOR_X else JOGADOR_X  # Atribui ao computador o símbolo oposto

    alg_opcao = ler_opcao(  # Solicita a escolha do algoritmo do oponente virtual
        "Escolha o algoritmo do computador:\n"  # Título da pergunta
        "  [1] Minimax\n"  # Opção 1: busca sem poda
        "  [2] Minimax com Poda Alfa-Beta\n"  # Opção 2: busca com poda
        "Opção: ",  # Prompt de entrada
        ("1", "2"),  # Respostas válidas
    )  # Finaliza leitura da opção
    usar_poda = alg_opcao == "2"  # Converte a escolha em booleano (True se escolheu '2', False se '1')

    tabuleiro = criar_tabuleiro()  # Inicia um tabuleiro limpo de 9 casas
    historico_jogadas: List[str] = []  # Cria uma lista vazia para registrar a sequência de lances da partida

    while not jogo_encerrado(tabuleiro):  # Loop principal da partida: roda enquanto não houver vitória nem empate
        jogador_vez = obter_jogador_atual(tabuleiro)  # Descobre quem deve jogar neste turno ('X' ou 'O')
        exibir_tabuleiro(tabuleiro)  # Mostra a situação atual do tabuleiro

        if jogador_vez == simbolo_humano:  # Se for o turno do usuário humano
            print(f"\nSua vez ({simbolo_humano}).")  # Informa que é a vez do jogador
            pos = ler_jogada_humana(tabuleiro)  # Lê e valida a casa escolhida pelo humano
            tabuleiro = aplicar_jogada(tabuleiro, pos, simbolo_humano)  # Atualiza o tabuleiro com o lance do humano
            historico_jogadas.append(f"{simbolo_humano}->{pos + 1}")  # Salva o lance no histórico (ex: "X->5")
        else:  # Se for o turno do computador
            print(f"\nComputador ({simbolo_pc}) pensando...")  # Informa que a IA está calculando
            pos, valor, nos, tempo_s = escolher_jogada_computador(tabuleiro, simbolo_pc, usar_poda)  # Executa a busca e obtém a melhor jogada
            tabuleiro = aplicar_jogada(tabuleiro, pos, simbolo_pc)  # Atualiza o tabuleiro com o lance do computador
            historico_jogadas.append(f"{simbolo_pc}->{pos + 1}")  # Salva o lance do computador no histórico
            exibir_relatorio_decisao(simbolo_pc, usar_poda, pos, valor, nos, tempo_s)  # Mostra as métricas da decisão do computador

    exibir_resultado_final(tabuleiro)  # Quando sair do loop, mostra o tabuleiro final e o vencedor/empate
    print(f"Sequência de jogadas: {', '.join(historico_jogadas)}")  # Exibe todo o histórico de jogadas da partida


def jogar_computador_vs_computador() -> None:  # Controla uma partida automática entre dois agentes de IA
    """Executa uma partida automática entre dois agentes (Minimax vs Alfa-Beta)."""
    modo = ler_opcao(  # Pergunta qual algoritmo jogará com X e qual jogará com O
        "Escolha a configuração da partida automática:\n"  # Título da pergunta
        "  [1] Minimax (X) vs Poda Alfa-Beta (O)\n"  # Opção 1: X sem poda, O com poda
        "  [2] Poda Alfa-Beta (X) vs Minimax (O)\n"  # Opção 2: X com poda, O sem poda
        "Opção: ",  # Prompt de entrada
        ("1", "2"),  # Respostas aceitas
    )  # Finaliza leitura da opção
    poda_x = modo == "2"  # Define se o jogador X usará Poda Alfa-Beta
    poda_o = modo == "1"  # Define se o jogador O usará Poda Alfa-Beta

    tabuleiro = criar_tabuleiro()  # Cria um tabuleiro vazio para a disputa automática
    historico_jogadas: List[str] = []  # Inicia a lista que guardará os lances realizados

    while not jogo_encerrado(tabuleiro):  # Executa turnos alternados até o fim da partida
        jogador_vez = obter_jogador_atual(tabuleiro)  # Identifica se o turno atual é de X ou O
        exibir_tabuleiro(tabuleiro)  # Mostra o tabuleiro antes do lance
        usar_poda = poda_x if jogador_vez == JOGADOR_X else poda_o  # Seleciona o algoritmo configurado para o jogador da vez

        pos, valor, nos, tempo_s = escolher_jogada_computador(tabuleiro, jogador_vez, usar_poda)  # Calcula a melhor jogada do agente
        tabuleiro = aplicar_jogada(tabuleiro, pos, jogador_vez)  # Aplica a jogada no tabuleiro
        historico_jogadas.append(f"{jogador_vez}->{pos + 1}")  # Registra a jogada no histórico
        exibir_relatorio_decisao(jogador_vez, usar_poda, pos, valor, nos, tempo_s)  # Exibe as métricas dessa decisão

    exibir_resultado_final(tabuleiro)  # Exibe o resultado final (sempre empate entre agentes ótimos)
    print(f"Sequência de jogadas: {', '.join(historico_jogadas)}")  # Imprime todas as jogadas feitas


def executar_experimentos_comparativos() -> None:  # Roda os testes de benchmark da Seção 4c do trabalho
    """
    Executa a comparação controlada em 5 estados não terminais (E1 a E5),
    repetindo cada medição 10 vezes, e realiza o teste de inversão de ordem em E2.
    """
    estados = [  # Define a lista com os 5 tabuleiros intermediários selecionados para teste
        ("E1", ["X", "X", "O", "O", "O", " ", "X", " ", " "]),  # Estado E1: vez de X (precisa bloquear em 6)
        ("E2", ["O", " ", "X", "X", "X", " ", "O", " ", " "]),  # Estado E2: vez de O (precisa bloquear em 6)
        ("E3", ["X", "O", "X", "O", "X", "O", " ", "X", " "]),  # Estado E3: vez de O (derrota inevitável para O)
        ("E4", ["O", "X", " ", "X", "O", " ", "X", " ", " "]),  # Estado E4: vez de O (vitória imediata em 9)
        ("E5", ["X", "X", " ", "O", "O", " ", " ", " ", " "]),  # Estado E5: vez de X (vitória imediata em 3)
    ]  # Finaliza a definição dos 5 estados

    print("\n=== COMPARAÇÃO NAS MESMAS POSIÇÕES (10 REPETIÇÕES POR ESTADO) ===")  # Imprime título da tabela
    cabecalho = f"{'Estado':<6} | {'Algoritmo':<10} | {'Jogada':<6} | {'Valor':<6} | {'Nós':<6} | {'Tempo médio (ms)':<16}"  # Formata colunas alinhadas
    print(cabecalho)  # Imprime o cabeçalho da tabela
    print("-" * len(cabecalho))  # Imprime uma linha divisória do mesmo tamanho do cabeçalho

    for nome, tab in estados:  # Percorre cada um dos 5 estados (E1 a E5)
        vez = obter_jogador_atual(tab)  # Identifica de quem é a vez naquele tabuleiro
        resultados = {}  # Dicionário para guardar a contagem de nós de cada algoritmo e calcular a redução
        for usar_poda, rotulo in ((False, "Minimax"), (True, "Alfa-beta")):  # Testa primeiro Minimax puro e depois Alfa-Beta
            tempos = []  # Lista para armazenar os tempos das 10 execuções
            jogada_esc, valor_esc, nos_esc = 0, 0, 0  # Inicializa variáveis de resultado
            for _ in range(10):  # Repete a medição 10 vezes para obter uma média confiável de tempo
                jogada_esc, valor_esc, nos_esc, t = escolher_jogada_computador(tab, vez, usar_poda)  # Executa a busca
                tempos.append(t * 1000.0)  # Converte o tempo de segundos para milissegundos e guarda na lista
            tempo_medio = sum(tempos) / len(tempos)  # Calcula a média aritmética dos 10 tempos medidos
            resultados[rotulo] = nos_esc  # Armazena a quantidade de nós visitados por este algoritmo
            val_fmt = f"{valor_esc:+d}" if valor_esc != 0 else "0"  # Formata o valor com sinal (+1, -1 ou 0)
            print(  # Imprime a linha formatada na tabela comparativa
                f"{nome:<6} | {rotulo:<10} | {jogada_esc + 1:<6} | {val_fmt:<6} | "  # Primeiras colunas
                f"{nos_esc:<6} | {tempo_medio:<16.4f}"  # Colunas de nós e tempo médio
            )  # Finaliza impressão da linha
        reducao = ((resultados["Minimax"] - resultados["Alfa-beta"]) / resultados["Minimax"]) * 100  # Calcula o percentual de redução de nós
        print(f"   -> Vez de {vez} | Redução de nós em {nome}: {reducao:.2f}%\n")  # Exibe o percentual de economia obtido pela poda

    # Teste de inversão da ordem de geração das jogadas no estado E2
    _, tab_e2 = estados[1]  # Extrai o tabuleiro do estado E2 (índice 1 da lista)
    vez_e2 = obter_jogador_atual(tab_e2)  # Identifica o jogador da vez no estado E2 ('O')
    _, _, nos_normal, _ = escolher_jogada_computador(tab_e2, vez_e2, usar_poda=True, inverter_ordem=False)  # Roda Alfa-Beta na ordem padrão (1 -> 9)
    _, _, nos_invertido, _ = escolher_jogada_computador(tab_e2, vez_e2, usar_poda=True, inverter_ordem=True)  # Roda Alfa-Beta na ordem invertida (9 -> 1)
    print("=== EFEITO DA INVERSÃO DE ORDEM DE GERAÇÃO (ESTADO E2 - ALFA-BETA) ===")  # Imprime título do teste de ordenação
    print(f"Ordem padrão (1 -> 9)   : {nos_normal} nós visitados")  # Mostra quantos nós foram visitados na ordem padrão
    print(f"Ordem invertida (9 -> 1): {nos_invertido} nós visitados")  # Mostra quantos nós foram visitados na ordem invertida


def main() -> None:  # Função principal que controla o menu inicial do programa
    """Loop principal do menu interativo."""
    while True:  # Mantém o programa rodando até o usuário escolher sair
        print("\n==============================================")  # Imprime borda decorativa superior
        print("   JOGO DA VELHA - MINIMAX E PODA ALFA-BETA   ")  # Imprime o título do sistema
        print("==============================================")  # Imprime borda decorativa inferior
        opcao = ler_opcao(  # Solicita a escolha do modo de operação ao usuário
            "Escolha uma opção:\n"  # Cabeçalho das opções
            "  [1] Jogar: Pessoa vs Computador\n"  # Opção 1: partida interativa
            "  [2] Assistir: Computador vs Computador\n"  # Opção 2: simulação entre agentes
            "  [3] Executar Experimentos Comparativos (Seção 4c)\n"  # Opção 3: bateria de testes de desempenho
            "  [0] Sair\n"  # Opção 0: encerrar o programa
            "Opção: ",  # Prompt de digitação
            ("1", "2", "3", "0"),  # Tupla com as opções válidas do menu
        )  # Finaliza leitura da opção

        if opcao == "1":  # Se o usuário escolheu jogar contra o computador
            jogar_pessoa_vs_computador()  # Chama a função do modo Pessoa vs Computador
        elif opcao == "2":  # Se o usuário escolheu assistir IA vs IA
            jogar_computador_vs_computador()  # Chama a função do modo Computador vs Computador
        elif opcao == "3":  # Se o usuário escolheu rodar os benchmarks
            executar_experimentos_comparativos()  # Chama a função dos experimentos comparativos
        elif opcao == "0":  # Se o usuário escolheu sair
            print("Encerrando o programa.")  # Exibe mensagem de despedida
            break  # Sai do loop principal e encerra o programa

        continuar = ler_opcao("\nDeseja voltar ao menu principal? [S/N]: ", ("S", "N"))  # Pergunta se deseja jogar/testar novamente
        if continuar == "N":  # Se a resposta for Não ('N')
            print("Encerrando o programa.")  # Exibe mensagem de encerramento
            break  # Sai do loop principal e finaliza a execução


if __name__ == "__main__":  # Verifica se este arquivo está sendo executado diretamente (e não importado como módulo)
    main()  # Inicia a execução do programa chamando a função principal