"""
Semáforo Inteligente - A3 Matemática Computacional Aplicada
Unicuritiba - Sistema de controle baseado em lógica booleana e máquina de estados
"""


# 1. MODELAGEM COM CONJUNTOS

# Universo: U = {veículos_A, veículos_B, pedestres}
# V_A = conjunto de veículos na via A (horizontal)
# V_B = conjunto de veículos na via B (vertical)
# P  = conjunto de pedestres aguardando travessia


# 2. DEFINIÇÃO DOS ESTADOS (binário)
# Formato: (luz_verde_A, luz_verde_B, amarelo, pedestre)

ESTADOS = {
    "VIA_A_VERDE":    {"bits": (1, 0, 0, 0), "descricao": "Via A aberta, via B fechada"},
    "AMARELO_A":      {"bits": (0, 0, 1, 0), "descricao": "Transição via A → via B"},
    "VIA_B_VERDE":    {"bits": (0, 1, 0, 0), "descricao": "Via B aberta, via A fechada"},
    "AMARELO_B":      {"bits": (0, 0, 1, 0), "descricao": "Transição via B → pedestre/A"},
    "PEDESTRE_ATIVO": {"bits": (0, 0, 0, 1), "descricao": "Travessia de pedestres liberada"},
}

# Duração de cada estado em segundos
DURACAO = {
    "VIA_A_VERDE":    30,
    "AMARELO_A":       3,
    "VIA_B_VERDE":    30,
    "AMARELO_B":       3,
    "PEDESTRE_ATIVO": 15,
}



# 3. REGRAS LÓGICAS (lógica proposicional)

# Proposições:
#   v_a = presença de veículos na via A
#   v_b = presença de veículos na via B
#   p   = presença de pedestres
#
# Regras de decisão:
#   Estado VIA_A_VERDE  : v_a AND NOT v_b AND NOT p
#   Estado VIA_B_VERDE  : v_b AND NOT v_a AND NOT p
#   Estado PEDESTRE_ATIVO: p AND NOT v_a AND NOT v_b
#   Estado VIA_A_VERDE  : v_a AND v_b  (prioridade A por padrão)
#   Estado PEDESTRE_ATIVO: p AND (v_a OR v_b)  → aguarda ciclo

def decidir_estado(v_a: bool, v_b: bool, p: bool) -> str:
    """
    Tabela de decisão com lógica proposicional.
    Retorna o estado inicial recomendado para as entradas fornecidas.
    Prioridade: pedestres > via A > via B (configurável)
    """
    # Regra 1: pedestres têm prioridade máxima (quando sozinhos)
    if p and not v_a and not v_b:
        return "PEDESTRE_ATIVO"

    # Regra 2: apenas via A com veículos
    if v_a and not v_b and not p:
        return "VIA_A_VERDE"

    # Regra 3: apenas via B com veículos
    if v_b and not v_a and not p:
        return "VIA_B_VERDE"

    # Regra 4: ambas as vias com veículos (sem pedestre)
    if v_a and v_b and not p:
        return "VIA_A_VERDE"  # prioridade A

    # Regra 5: pedestres com veículos → início pela via mais carregada
    if p and v_a and not v_b:
        return "VIA_A_VERDE"
    if p and v_b and not v_a:
        return "VIA_B_VERDE"
    if p and v_a and v_b:
        return "VIA_A_VERDE"

    # Regra 6: sem nenhuma presença → ciclo padrão
    return "VIA_A_VERDE"



# 4. TABELA-VERDADE COMPLETA

def imprimir_tabela_verdade():
    cabecalho = f"{'v_A':>5} {'v_B':>5} {'p':>5} | {'Estado Resultante':<20} | {'Bits (V_A,V_B,Amar,Ped)'}"
    print("=" * 75)
    print("TABELA-VERDADE DO SISTEMA DE SEMÁFORO INTELIGENTE")
    print("=" * 75)
    print(cabecalho)
    print("-" * 75)

    for v_a in [False, True]:
        for v_b in [False, True]:
            for p in [False, True]:
                estado = decidir_estado(v_a, v_b, p)
                bits = ESTADOS[estado]["bits"]
                v_a_str = "1" if v_a else "0"
                v_b_str = "1" if v_b else "0"
                p_str   = "1" if p   else "0"
                bits_str = str(bits)
                print(f"{v_a_str:>5} {v_b_str:>5} {p_str:>5} | {estado:<20} | {bits_str}")
    print("=" * 75)



# 5. MÁQUINA DE ESTADOS (grafo de transições)

TRANSICOES = {
    "VIA_A_VERDE":    "AMARELO_A",
    "AMARELO_A":      "VIA_B_VERDE",    # pode ser PEDESTRE_ATIVO se detectado
    "VIA_B_VERDE":    "AMARELO_B",
    "AMARELO_B":      "PEDESTRE_ATIVO", # pode ser VIA_A_VERDE se não há pedestre
    "PEDESTRE_ATIVO": "VIA_A_VERDE",
}


class SemaforoInteligente:
    """Simulador da máquina de estados do semáforo inteligente."""

    def __init__(self):
        self.estado_atual = "VIA_A_VERDE"
        self.ciclo = 0
        self.tempo_decorrido = 0
        self.log = []

    def _registrar(self, msg: str):
        self.log.append(msg)
        print(msg)

    def exibir_estado(self):
        e = self.estado_atual
        bits = ESTADOS[e]["bits"]
        desc = ESTADOS[e]["descricao"]
        dur  = DURACAO[e]
        self._registrar(
            f"  Ciclo {self.ciclo:02d} | Estado: {e:<20} | Bits: {bits} | "
            f"Duração: {dur}s | {desc}"
        )

    def transicionar(self, v_a: bool, v_b: bool, p: bool):
        """Avança para o próximo estado considerando as entradas atuais."""
        proximo = TRANSICOES[self.estado_atual]

        # Lógica de desvio: no AMARELO_B verificar pedestre
        if self.estado_atual == "AMARELO_B" and not p:
            proximo = "VIA_A_VERDE"

        # Emergência: se pedestre detectado após AMARELO_A, inserir PEDESTRE antes de VIA_B
        if self.estado_atual == "AMARELO_A" and p and not v_b:
            proximo = "PEDESTRE_ATIVO"

        self.estado_atual = proximo
        self.ciclo += 1
        self.tempo_decorrido += DURACAO[self.estado_atual]

    def simular(self, cenarios: list):
        """
        Simula o semáforo para uma lista de cenários.
        Cada cenário é um dict: {"v_a": bool, "v_b": bool, "p": bool, "descricao": str}
        """
        print("\n" + "=" * 75)
        print("SIMULAÇÃO DO SEMÁFORO INTELIGENTE")
        print("=" * 75)
        self.exibir_estado()

        for cenario in cenarios:
            v_a = cenario.get("v_a", False)
            v_b = cenario.get("v_b", False)
            p   = cenario.get("p",   False)
            desc = cenario.get("descricao", "")

            print(f"\n  → Entradas: v_A={int(v_a)} v_B={int(v_b)} p={int(p)}  [{desc}]")
            self.transicionar(v_a, v_b, p)
            self.exibir_estado()

        print(f"\n  Tempo total simulado: {self.tempo_decorrido}s | Ciclos: {self.ciclo}")
        print("=" * 75)

    def exibir_grafo_estados(self):
        """Representação textual do grafo de transições (máquina de estados)."""
        print("\n" + "=" * 75)
        print("GRAFO DE TRANSIÇÕES (Máquina de Estados Finitos)")
        print("=" * 75)
        for origem, destino in TRANSICOES.items():
            bits_o = ESTADOS[origem]["bits"]
            bits_d = ESTADOS[destino]["bits"]
            print(f"  {origem:<20} {bits_o}  ──►  {destino:<20} {bits_d}")
        print("=" * 75)

    def representacao_binaria(self):
        """Exibe a representação binária de todos os estados."""
        print("\n" + "=" * 75)
        print("REPRESENTAÇÃO BINÁRIA DOS ESTADOS")
        print(f"  {'Estado':<20} {'V_A':>4} {'V_B':>4} {'Amar':>6} {'Ped':>5}  Decimal")
        print("-" * 75)
        for nome, info in ESTADOS.items():
            b = info["bits"]
            decimal = int("".join(str(x) for x in b), 2)
            print(f"  {nome:<20} {b[0]:>4} {b[1]:>4} {b[2]:>6} {b[3]:>5}  = {decimal}")
        print("=" * 75)



# 6. PROGRAMA PRINCIPAL

if __name__ == "__main__":
    semaforo = SemaforoInteligente()

    # Representação binária
    semaforo.representacao_binaria()

    # Tabela-verdade
    imprimir_tabela_verdade()

    # Grafo de estados
    semaforo.exibir_grafo_estados()

    # Simulação com 6 cenários
    cenarios = [
        {"v_a": True,  "v_b": False, "p": False, "descricao": "Apenas via A com tráfego"},
        {"v_a": True,  "v_b": True,  "p": False, "descricao": "Ambas as vias com tráfego"},
        {"v_a": False, "v_b": True,  "p": False, "descricao": "Apenas via B com tráfego"},
        {"v_a": True,  "v_b": False, "p": True,  "descricao": "Via A + pedestre aguardando"},
        {"v_a": False, "v_b": False, "p": True,  "descricao": "Apenas pedestres"},
        {"v_a": True,  "v_b": True,  "p": True,  "descricao": "Todas as entradas ativas"},
    ]
    semaforo.simular(cenarios)

    print("\n✓ Simulação concluída com sucesso.")