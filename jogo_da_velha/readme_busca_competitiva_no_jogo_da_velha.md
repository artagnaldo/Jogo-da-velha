# Busca Competitiva: Minimax e Poda Alfa-Beta no Jogo da Velha

Implementação completa em Python de um agente inteligente para o Jogo da Velha baseado nos algoritmos **Minimax** e **Minimax com Poda Alfa-Beta**, com interface textual interativa e instrumentação de métricas de busca (nós visitados, valor Minimax e tempo de execução).

---

## Integrantes do Grupo

* **CÍCERO ARTAGNALDO COELHO VALE** — Matrícula: `500660`

---

## Requisitos e Dependências

* **Linguagem:** Python 3.8 ou superior.
* **Dependências externas:** Nenhuma. O projeto utiliza exclusivamente módulos da biblioteca padrão do Python (`math`, `time` e `typing`).

---

## Instruções de Execução

1. Certifique-se de ter o Python 3 instalado verificando no terminal:
   ```bash
   python3 --version
   ```
2. Salve o código-fonte no arquivo `jogo_da_velha.py` e execute-o no terminal:
   ```bash
   python3 jogo_da_velha.py
   ```
   *(No Windows, caso utilize o launcher padrão do Python, execute:)*
   ```bash
   py jogo_da_velha.py
   ```

---

## Controles e Modos de Uso

Ao iniciar o programa, utilize o teclado para navegar pelo menu principal:

* **`1` — Pessoa vs Computador:** Permite escolher jogar com `X` (inicia a partida) ou `O` (o computador inicia com `X`), além de selecionar entre o algoritmo **Minimax** puro (`1`) ou **Minimax com Poda Alfa-Beta** (`2`).
* **`2` — Computador vs Computador:** Executa automaticamente partidas completas entre **Minimax** e **Poda Alfa-Beta** alternando os papéis de `X` e `O`.
* **`3` — Experimentos Comparativos:** Executa o benchmark controlado em 5 estados não terminais ($E_1$ a $E_5$) com 10 repetições cada e verifica o impacto da inversão da ordem de geração das jogadas na poda alfa-beta.
* **`0` — Sair:** Encerra a aplicação.

### Entrada de Jogadas

Durante o seu turno, o tabuleiro exibe os símbolos já posicionados (`X` e `O`) e os números de **`1` a `9`** nas casas disponíveis, seguindo o mapeamento:

```text
+---+---+---+
| 1 | 2 | 3 |
+---+---+---+
| 4 | 5 | 6 |
+---+---+---+
| 7 | 8 | 9 |
+---+---+---+
```

Digite o número correspondente à casa desejada e pressione `Enter`. Entradas não numéricas, fora do intervalo `1–9` ou referentes a casas já ocupadas exibem uma mensagem de aviso e solicitam nova entrada sem consumir o turno.