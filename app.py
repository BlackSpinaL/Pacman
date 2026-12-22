"""
Pac-Man Tabuleiro — jogo por turnos para dois jogadores (Streamlit).
Layout: menu (sala/papel/reinício) na barra lateral; status e controles ACIMA do tabuleiro.

Requisitos: streamlit>=1.37 (st.fragment com run_every), Pillow>=9.1 (recomendado).
Estrutura esperada:
    app.py
    assets/pacman.png, fantasmavermelho.png, fantasmaazul.png,
           fantasmaverde.png, fantasmabranco.png, porta.png,
           pastilha.png, superpastilha.png
(Se algum asset faltar, o jogo continua jogável usando emojis/formas CSS.)
"""
import base64
import copy
import random
import re
import threading
import time
import uuid
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image

# =====================================
# CONFIGURAÇÕES INICIAIS
# =====================================
st.set_page_config(
    page_title="Pac-Man Tabuleiro", page_icon="🟡", layout="wide", initial_sidebar_state="expanded"
)

# =====================================
# TABULEIRO (28x31)
# =====================================
# Legenda:
# 0 = pastilha comum | 1 = parede | 2 = super pastilha | 3 = túnel
# 4 = interior da casa dos fantasmas | 5 = Pac-Man
# 7/8/10 = marcadores dentro da casa | 9 = porta (fechada a todos; fantasmas saem sozinhos)
LABIRINTO = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,2,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,2,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,0,1],
    [1,0,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,0,1,1,1,1,1,3,1,1,3,1,1,1,1,1,0,1,1,1,1,1,1],
    [3,3,3,3,3,1,0,1,1,1,1,1,3,1,1,3,1,1,1,1,1,0,1,3,3,3,3,3],
    [3,3,3,3,3,1,0,1,1,3,3,3,3,3,3,3,3,3,3,1,1,0,1,3,3,3,3,3],
    [3,3,3,3,3,1,0,1,1,3,1,1,1,9,9,1,1,1,3,1,1,0,1,3,3,3,3,3],
    [1,1,1,1,1,1,0,1,1,3,1,4,4,4,4,4,4,1,3,1,1,0,1,1,1,1,1,1],
    [3,3,3,3,3,3,0,3,3,3,1,4,7,4,8,4,10,1,3,3,3,0,3,3,3,3,3,3],
    [1,1,1,1,1,1,0,1,1,3,1,4,4,4,4,4,4,1,3,1,1,0,1,1,1,1,1,1],
    [3,3,3,3,3,1,0,1,1,3,1,1,1,1,1,1,1,1,3,1,1,0,1,3,3,3,3,3],
    [3,3,3,3,3,1,0,1,1,3,3,3,3,3,3,3,3,3,3,1,1,0,1,3,3,3,3,3],
    [3,3,3,3,3,1,0,1,1,3,1,1,1,1,1,1,1,1,3,1,1,0,1,3,3,3,3,3],
    [1,1,1,1,1,1,0,1,1,3,1,1,1,1,1,1,1,1,3,1,1,0,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,2,0,0,1,1,0,5,0,0,0,0,0,3,3,0,0,0,0,0,0,0,1,1,0,0,2,1],
    [1,1,1,0,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,0,1,1,1],
    [1,1,1,0,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,0,1,1,1],
    [1,0,0,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,1,1,0,1],
    [1,0,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

LINHAS = len(LABIRINTO)
COLUNAS = len(LABIRINTO[0])
if not all(len(_l) == COLUNAS for _l in LABIRINTO):
    raise ValueError("Todas as linhas do LABIRINTO devem ter o mesmo tamanho.")


def _localizar(marcador):
    """Procura no labirinto a célula marcada (5=Pac-Man, 6/7/8/10=fantasmas)."""
    for r, linha in enumerate(LABIRINTO):
        for c, valor in enumerate(linha):
            if valor == marcador:
                return (r, c)
    raise ValueError(f"Marcador {marcador} não encontrado no LABIRINTO.")


POS_INICIAL_PACMAN = _localizar(5)

# Os 4 fantasmas começam JUNTOS, lado a lado, no centro da casa (linha 14, colunas 12 a 15).
POS_INICIAIS_FANTASMAS = {
    "fantasmavermelho": (14, 12),
    "fantasmaazul": (14, 13),
    "fantasmaverde": (14, 14),
    "fantasmabranco": (14, 15),
}

# Células do interior da casa (4 = vazio; 7, 8, 10 = marcadores de fantasma).
CASA_FANTASMAS = frozenset(
    (r, c) for r, linha in enumerate(LABIRINTO) for c, v in enumerate(linha) if v in (4, 7, 8, 10)
)
# Casa logo acima de cada porta (9): ponto onde o fantasma "aparece" ao sair.
SAIDAS_DA_CASA = [
    (r - 1, c) for r, linha in enumerate(LABIRINTO) for c, v in enumerate(linha) if v == 9
]
if not all(p in CASA_FANTASMAS for p in POS_INICIAIS_FANTASMAS.values()):
    raise ValueError("Fantasmas devem iniciar na casa.")
if not SAIDAS_DA_CASA:
    raise ValueError("O labirinto precisa ter ao menos uma porta (9).")


def saida_da_casa(pos):
    """Casa de saída (fora da porta) mais próxima de 'pos', na horizontal."""
    return min(SAIDAS_DA_CASA, key=lambda s_: abs(s_[1] - pos[1]))


NOMES_FANTASMAS = {
    "fantasmavermelho": "Blinky (vermelho)",
    "fantasmaazul": "Inky (azul)",
    "fantasmaverde": "Pinky (verde)",
    "fantasmabranco": "Clyde (branco)",
}

DIRECOES = {
    "cima": (-1, 0),
    "baixo": (1, 0),
    "esquerda": (0, -1),
    "direita": (0, 1),
}
# (chave, emoji do botão, nome para a dica) — ordem de "D-pad" horizontal.
ROTULOS_DIRECOES = [
    ("esquerda", "⬅️", "Esquerda"),
    ("cima", "⬆️", "Cima"),
    ("baixo", "⬇️", "Baixo"),
    ("direita", "➡️", "Direita"),
]

PAPEIS = ("pacman", "fantasmas")

# Todas as pastilhas (comuns e super) existentes no mapa: base da condição de vitória.
TODAS_PASTILHAS = frozenset(
    (r, c) for r, linha in enumerate(LABIRINTO) for c, v in enumerate(linha) if v in (0, 2)
)
TOTAL_PASTILHAS = len(TODAS_PASTILHAS)

# Regras / parâmetros
VIDAS_INICIAIS = 3
PONTOS_PASTILHA = 10
PONTOS_SUPER = 50
PONTOS_FANTASMA = 200
PODER_RODADAS = 5                    # rodadas completas (Pac-Man + Fantasmas)
RESETAR_FANTASMAS_NA_MORTE = True    # como no Pac-Man clássico: evita "spawn camping"

# Infraestrutura
MAX_SALAS = 100
SALA_TTL_SEGUNDOS = 2 * 60 * 60      # salas inativas por 2h são removidas
PRESENCA_TIMEOUT = 20                # segundos sem sinal => papel liberado
INTERVALO_POLLING = 2                # segundos entre verificações de nova jogada
# =====================================
# CARREGAMENTO DE IMAGENS (COM CACHE E REDIMENSIONAMENTO)
# =====================================
try:
    _RESAMPLE = Image.Resampling.LANCZOS
except AttributeError:  # Pillow < 9.1
    _RESAMPLE = Image.LANCZOS

# True: pastilhas desenhadas em CSS (brancas e superpastilhas azuis, ideal para daltonismo).
PASTILHAS_EM_CSS = True
# "classico": paredes só com contorno neon (estilo Pac-Man) | "bloco": quadrados azuis cheios.
ESTILO_PAREDES = "classico"

ARQUIVOS_IMAGENS = {
    # Tamanhos máximos (a proporção é mantida). Maiores que a tela: o navegador reduz suavemente.
    "pacman": ("assets/pacman.png", (96, 96)),
    "fantasmavermelho": ("assets/fantasmavermelho.png", (96, 96)),
    "fantasmaazul": ("assets/fantasmaazul.png", (96, 96)),
    "fantasmaverde": ("assets/fantasmaverde.png", (96, 96)),
    "fantasmabranco": ("assets/fantasmabranco.png", (96, 96)),
    "porta": ("assets/porta.png", (96, 48)),
    "pastilha": ("assets/pastilha.png", (64, 64)),
    "superpastilha": ("assets/superpastilha.png", (80, 80)),
}


def _carregar_imagem_base64(caminho, tamanho=None):
    """Lê, ignora pixels quase transparentes ao recortar e força o mesmo tamanho visual."""
    if not caminho.exists():
        return None
    try:
        with Image.open(caminho) as original:
            img = original.convert("RGBA")
        # Ignora pixels fantasma/sujeira quase invisíveis (alpha < 20) antes de recortar
        alfa = img.getchannel("A")
        mascara = alfa.point(lambda p: 255 if p > 20 else 0)
        caixa = mascara.getbbox()
        if caixa:
            img = img.crop(caixa)
        if tamanho:
            img.thumbnail(tamanho, _RESAMPLE)
            canvas = Image.new("RGBA", tamanho, (0, 0, 0, 0))
            canvas.paste(
                img,
                ((tamanho[0] - img.width) // 2, (tamanho[1] - img.height) // 2),
                img,
            )
            img = canvas
        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def obter_imagens(versao_assets=2):
    """Carrega todos os assets UMA vez (mude versao_assets se trocar algum PNG)."""
    base = Path(__file__).parent
    return {
        chave: _carregar_imagem_base64(base / rel, tam)
        for chave, (rel, tam) in ARQUIVOS_IMAGENS.items()
    }


# =====================================
# SERVIDOR DE SALAS (MULTIPLAYER)
# =====================================
# Aumente SCHEMA_SALA sempre que mudar o formato do dicionário da sala: o cache
# (@st.cache_resource) sobrevive a atualizações de código e manteria salas antigas.
SCHEMA_SALA = 5


@st.cache_resource
def obter_servidor(schema):
    return {"salas": {}, "lock": threading.RLock()}


SERVIDOR = obter_servidor(SCHEMA_SALA)
SALAS = SERVIDOR["salas"]
LOCK = SERVIDOR["lock"]

_CODIGO_RE = re.compile(r"^[A-Z0-9_-]{3,20}$")


def normalizar_codigo(texto):
    """Padroniza o código da sala. Retorna None se for inválido."""
    codigo = (texto or "").strip().upper()
    return codigo if _CODIGO_RE.fullmatch(codigo) else None


def nova_sala():
    return {
        "versao": 0,
        "turno": "pacman",
        "pos_pacman": POS_INICIAL_PACMAN,
        "pos_fantasmas": dict(POS_INICIAIS_FANTASMAS),
        "pastilhas_comidas": set(),
        "pontos": 0,
        "vidas": VIDAS_INICIAIS,
        "poder_ativo": 0,
        "dado_pacman": None,   # agora fica no servidor: não dá para re-rolar nem perder no F5
        "dado_cor": None,
        "dado_mov": None,
        "ultimo_evento": "Pac-Man começa! Role o dado.",
        "log_jogada": [],      # eventos de cada passo da jogada atual
        "fase": "jogando",
        "donos": {},           # papel -> {"token": str, "visto": timestamp}
        "ultimo_acesso": time.time(),
    }


def tocar(estado):
    estado["versao"] += 1


def garantir_sala(codigo):
    """Obtém (ou cria) a sala. Chamar SEMPRE com LOCK adquirido.
    Retorna None se o servidor atingiu o limite de salas."""
    agora = time.time()
    # .get(): salas de formato antigo (sem "ultimo_acesso") são descartadas, nunca quebram o app.
    for cod in [c for c, s in SALAS.items()
                if agora - s.get("ultimo_acesso", 0) > SALA_TTL_SEGUNDOS]:
        del SALAS[cod]
    sala = SALAS.get(codigo)
    if sala is not None and not set(nova_sala()).issubset(sala):
        del SALAS[codigo]  # formato incompatível: recria do zero
        sala = None
    if sala is None:
        if len(SALAS) >= MAX_SALAS:
            return None
        sala = SALAS[codigo] = nova_sala()
    sala["ultimo_acesso"] = agora
    return sala


def reiniciar_sala(codigo):
    """Recria a sala preservando donos dos papéis e avançando a versão. Chamar com LOCK."""
    antiga = SALAS.get(codigo)
    nova = nova_sala()
    if antiga is not None:
        nova["donos"] = antiga["donos"]
        nova["versao"] = antiga["versao"] + 1
    SALAS[codigo] = nova


def reivindicar_papel(sala, papel, token):
    """Garante que apenas UMA sessão controle cada papel. Chamar com LOCK.
    Retorna True se esta sessão é a dona do papel."""
    agora = time.time()
    # Se a sessão trocou de papel, libera o anterior.
    for outro in [p for p, d in sala["donos"].items() if p != papel and d["token"] == token]:
        del sala["donos"][outro]
    dono = sala["donos"].get(papel)
    if dono is None or dono["token"] == token or agora - dono["visto"] > PRESENCA_TIMEOUT:
        if dono is None or dono["token"] != token:
            tocar(sala)  # alguém entrou/assumiu: avisa a outra aba
        sala["donos"][papel] = {"token": token, "visto": agora}
        return True
    return False


def _vigiar_sala(codigo, papel, token, versao_vista, pode_jogar):
    """Roda a cada poucos segundos: mantém presença e força rerun se houve jogada nova."""
    with LOCK:
        sala = SALAS.get(codigo)
        if sala is None:
            atual = None
        else:
            sala["ultimo_acesso"] = time.time()
            if pode_jogar:
                reivindicar_papel(sala, papel, token)
            atual = sala["versao"]
    if atual is not None and atual != versao_vista:
        st.rerun()


# st.fragment(run_every=...) exige Streamlit >= 1.37. Sem ele, resta o botão manual.
if hasattr(st, "fragment"):
    vigiar_sala = st.fragment(run_every=INTERVALO_POLLING)(_vigiar_sala)
else:  # pragma: no cover
    vigiar_sala = None
    # =====================================
# LÓGICA DO JOGO
# =====================================
def verificar_parede(labirinto, r, c):
    if r < 0 or r >= LINHAS or c < 0 or c >= COLUNAS:
        return True
    return labirinto[r][c] == 1


def mover(pos, direcao, labirinto, personagem):
    r, c = pos
    dr, dc = DIRECOES[direcao]
    nr, nc = r + dr, c + dc

    # Wrap-around (túnel)
    if nc < 0:
        nc = COLUNAS - 1
    elif nc >= COLUNAS:
        nc = 0

    if verificar_parede(labirinto, nr, nc):
        return pos, "parede"
    if labirinto[nr][nc] == 9:
        return pos, "porta"  # ninguém atravessa a porta andando: fantasmas saem sozinhos
    if personagem == "pacman" and (nr, nc) in CASA_FANTASMAS:
        return pos, "porta"  # impede o Pac-Man de entrar na casa dos fantasmas
    return (nr, nc), "ok"


def direcoes_validas(pos, personagem):
    """Direções em que um passo é possível a partir de 'pos' (usado para habilitar botões)."""
    return [d for d in DIRECOES if mover(pos, d, LABIRINTO, personagem)[1] == "ok"]


def _pacman_morre(estado, nome, eventos):
    estado["vidas"] -= 1
    estado["pos_pacman"] = POS_INICIAL_PACMAN
    if RESETAR_FANTASMAS_NA_MORTE:
        estado["pos_fantasmas"] = dict(POS_INICIAIS_FANTASMAS)
    eventos.append(f"💀 {NOMES_FANTASMAS[nome]} pegou o Pac-Man! Vidas: {max(estado['vidas'], 0)}")
    if estado["vidas"] <= 0:
        estado["vidas"] = 0
        estado["fase"] = "derrota"


def _resolver_encontro(estado, nome, eventos):
    """Pac-Man e fantasma na mesma casa. Retorna True se o Pac-Man morreu."""
    if estado["poder_ativo"] > 0:
        estado["pontos"] += PONTOS_FANTASMA
        estado["pos_fantasmas"][nome] = POS_INICIAIS_FANTASMAS[nome]
        eventos.append(f"👻 {NOMES_FANTASMAS[nome]} foi comido! +{PONTOS_FANTASMA}")
        return False
    _pacman_morre(estado, nome, eventos)
    return True


def processar_movimento_pacman(estado, direcao, passos):
    """Move o Pac-Man até 'passos' casas.
    Retorna None (sem alterar nada) se já o primeiro passo for inválido; senão retorna
    (casas_andadas, encerrar). 'encerrar' = True quando a jogada acaba de vez (morte/vitória),
    mesmo que sobrem passos. Bater na parede NÃO encerra: os passos restantes continuam."""
    pos = estado["pos_pacman"]
    eventos = []
    andou = 0
    pastilhas = 0
    encerrar = False

    for _ in range(passos):
        nova_pos, motivo = mover(pos, direcao, LABIRINTO, "pacman")
        if motivo == "parede":
            eventos.append("🚫 Bateu na parede.")
            break
        if motivo == "porta":
            eventos.append("🚪 A porta da casa dos fantasmas está fechada para o Pac-Man.")
            break

        pos = nova_pos
        andou += 1
        estado["pos_pacman"] = pos

        # 1) Coleta
        celula = LABIRINTO[pos[0]][pos[1]]
        if celula in (0, 2) and pos not in estado["pastilhas_comidas"]:
            estado["pastilhas_comidas"].add(pos)
            if celula == 0:
                estado["pontos"] += PONTOS_PASTILHA
                pastilhas += 1
            else:
                estado["pontos"] += PONTOS_SUPER
                estado["poder_ativo"] = PODER_RODADAS
                eventos.append(
                    f"🍒 PODER! Fantasmas comestíveis por {PODER_RODADAS} rodadas. +{PONTOS_SUPER}"
                )

        # 2) Colisão (no máximo UMA morte por passo, mesmo com fantasmas empilhados)
        morreu = False
        for nome in [n for n, p in estado["pos_fantasmas"].items() if p == pos]:
            if _resolver_encontro(estado, nome, eventos):
                morreu = True
                break
        if morreu:
            encerrar = True  # a jogada termina na morte (não continua a partir do respawn)
            break

        # 3) Vitória
        if estado["pastilhas_comidas"] >= TODAS_PASTILHAS:
            estado["fase"] = "vitoria"
            eventos.append("🏆 Todas as pastilhas foram comidas!")
            encerrar = True
            break

    if andou == 0:
        estado["ultimo_evento"] = (
            (eventos[0] if eventos else "Movimento inválido.") + " Escolha outra direção."
        )
        return None

    if pastilhas:
        eventos.insert(0, f"• {pastilhas} pastilha(s) +{pastilhas * PONTOS_PASTILHA}")
    estado["ultimo_evento"] = " | ".join(eventos) if eventos else "Pac-Man moveu."
    return andou, encerrar


def processar_movimento_fantasma(estado, nome, direcao, passos):
    """Move um fantasma até 'passos' casas. Mesmo contrato do Pac-Man: None se inválido
    no primeiro passo; senão (casas_andadas, encerrar). Parede NÃO encerra a jogada.

    Se o fantasma está dentro da casa, ele SAI automaticamente (sem gastar passo) pela
    porta mais próxima e só então dá o passo na direção escolhida."""
    pos = estado["pos_fantasmas"][nome]
    eventos = []
    andou = 0
    encerrar = False
    rotulo = NOMES_FANTASMAS[nome]

    saindo = pos in CASA_FANTASMAS
    inicio = saida_da_casa(pos) if saindo else pos

    # Valida o primeiro passo ANTES de alterar qualquer coisa.
    if mover(inicio, direcao, LABIRINTO, "fantasma")[1] != "ok":
        estado["ultimo_evento"] = f"🚫 {rotulo} não pode ir nessa direção. Escolha outra."
        return None

    if saindo:
        pos = inicio
        estado["pos_fantasmas"][nome] = pos
        eventos.append(f"🚪 {rotulo} saiu da casa.")
        if pos == estado["pos_pacman"]:  # apareceu em cima do Pac-Man
            _resolver_encontro(estado, nome, eventos)
            estado["ultimo_evento"] = " | ".join(eventos)
            return 0, True

    for _ in range(passos):
        nova_pos, motivo = mover(pos, direcao, LABIRINTO, "fantasma")
        if motivo != "ok":
            eventos.append(f"🚫 {rotulo} bateu na parede.")
            break

        pos = nova_pos
        andou += 1
        estado["pos_fantasmas"][nome] = pos

        if pos == estado["pos_pacman"]:
            _resolver_encontro(estado, nome, eventos)
            encerrar = True  # comido ou matou: a jogada deste fantasma termina aqui
            break

    estado["ultimo_evento"] = " | ".join(eventos) if eventos else f"{rotulo} moveu."
    return andou, encerrar


def _finalizar_jogada(sala, papel):
    """Passa o turno e zera os dados. O poder só decai ao fim de cada rodada completa."""
    sala["dado_pacman"] = None
    sala["dado_cor"] = None
    sala["dado_mov"] = None
    if sala["fase"] != "jogando":
        return
    if papel == "fantasmas":
        sala["poder_ativo"] = max(0, sala["poder_ativo"] - 1)
        sala["turno"] = "pacman"
    else:
        sala["turno"] = "fantasmas"


def _concluir_movimento(sala, papel, chave_dado, andou, encerrar):
    """Desconta os passos usados. Se sobraram passos (bateu na parede) e a jogada não foi
    encerrada, o turno continua com os passos restantes; senão passa o turno."""
    restantes = sala[chave_dado] - andou
    if encerrar or restantes <= 0 or sala["fase"] != "jogando":
        _finalizar_jogada(sala, papel)
    else:
        sala[chave_dado] = restantes
        sala["ultimo_evento"] += f" ➜ ↪️ Restam {restantes} passo(s): escolha a próxima direção."


def _executar_passo(sala, papel, chave_dado, processar):
    """Executa UM passo (uma casa). Se for inválido (parede/porta), nada muda: os passos
    continuam disponíveis e o jogador escolhe outra direção."""
    anterior = sala["ultimo_evento"]
    resultado = processar()
    if resultado is None:
        aviso = sala["ultimo_evento"]
        sala["ultimo_evento"] = anterior
        return False, aviso
    sala["log_jogada"].append(sala["ultimo_evento"])
    sala["ultimo_evento"] = " ➜ ".join(sala["log_jogada"])
    _concluir_movimento(sala, papel, chave_dado, *resultado)
    return True, None


def aplicar_acao(sala, papel, token, acao, valor=None):
    """Valida e executa UMA ação, sempre contra o estado ATUAL do servidor.
    Chamar com LOCK adquirido. Retorna (ok, mensagem_de_erro)."""
    if sala is None:
        return False, "Sala não encontrada."
    if sala["donos"].get(papel, {}).get("token") != token:
        return False, "Você não controla este papel nesta sala."
    if sala["fase"] != "jogando":
        return False, "A partida já terminou."
    if sala["turno"] != papel:
        return False, "Não é o seu turno."

    if papel == "pacman":
        if acao == "rolar":
            if sala["dado_pacman"] is not None:
                return False, "O dado já foi rolado neste turno."
            sala["dado_pacman"] = random.randint(1, 6)
            sala["ultimo_evento"] = f"🎲 Pac-Man tirou {sala['dado_pacman']}."
            sala["log_jogada"] = [sala["ultimo_evento"]]
        elif acao == "mover":
            if sala["dado_pacman"] is None:
                return False, "Role o dado primeiro."
            if valor not in DIRECOES:
                return False, "Direção inválida."
            ok, msg = _executar_passo(
                sala, papel, "dado_pacman", lambda: processar_movimento_pacman(sala, valor, 1)
            )
            if not ok:
                return False, msg
        else:
            return False, "Ação inválida."

    else:  # fantasmas
        if acao == "rolar_cor":
            if sala["dado_cor"] is not None:
                return False, "O dado de cor já foi rolado."
            sala["dado_cor"] = random.choice(list(POS_INICIAIS_FANTASMAS.keys()))
            sala["ultimo_evento"] = f"🎲 O dado escolheu {NOMES_FANTASMAS[sala['dado_cor']]}."
            sala["log_jogada"] = [sala["ultimo_evento"]]
        elif acao == "rolar_mov":
            if sala["dado_cor"] is None:
                return False, "Role o dado de cor primeiro."
            if sala["dado_mov"] is not None:
                return False, "O dado de movimento já foi rolado."
            sala["dado_mov"] = random.randint(1, 6)
            sala["log_jogada"].append(f"🎲 Movimento sorteado: {sala['dado_mov']}.")
            sala["ultimo_evento"] = " ➜ ".join(sala["log_jogada"])
        elif acao == "mover":
            if sala["dado_cor"] is None or sala["dado_mov"] is None:
                return False, "Role os dois dados primeiro."
            if valor not in DIRECOES:
                return False, "Direção inválida."
            ok, msg = _executar_passo(
                sala, papel, "dado_mov",
                lambda: processar_movimento_fantasma(sala, sala["dado_cor"], valor, 1),
            )
            if not ok:
                return False, msg
        else:
            return False, "Ação inválida."

    tocar(sala)
    return True, None
    # =====================================
# RENDERIZAÇÃO DO TABULEIRO (HTML/CSS puro, sem iframe: acompanha a largura da tela)
# =====================================
EMOJIS = {
    "pacman": "🟡",
    "fantasmavermelho": "🔴",
    "fantasmaazul": "🔵",
    "fantasmaverde": "🟢",
    "fantasmabranco": "⚪",
}

CSS_TABULEIRO = """
.pm-board{display:grid;grid-template-columns:repeat(__COLUNAS__,minmax(0,1fr));aspect-ratio:__COLUNAS__/__LINHAS__;width:100%;max-width:min(100%,960px,calc((100vh - 40px) * __COLUNAS__ / __LINHAS__));margin:0 auto;background:#000;container-type:inline-size}
.pm-cell{position:relative;aspect-ratio:1/1;overflow:hidden;background:#000}
.pm-wall{background:#070b2e;box-sizing:border-box}
.pm-wt{border-top:2px solid #3d6bff;border-top:calc(100cqw / __COLUNAS__ * .11) solid #3d6bff}
.pm-wb{border-bottom:2px solid #3d6bff;border-bottom:calc(100cqw / __COLUNAS__ * .11) solid #3d6bff}
.pm-wl{border-left:2px solid #3d6bff;border-left:calc(100cqw / __COLUNAS__ * .11) solid #3d6bff}
.pm-wr{border-right:2px solid #3d6bff;border-right:calc(100cqw / __COLUNAS__ * .11) solid #3d6bff}
.pm-bloco{background:#1a1aff;border:1px solid #0000aa;border-radius:2px;box-sizing:border-box}
.pm-spr{background-repeat:no-repeat;background-position:center;background-size:contain}
.pm-item{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%)}
.pm-char{width:90%;height:90%;filter:drop-shadow(0 0 3px rgba(0,0,0,.8))}
.pm-spr-fantasmavermelho{width:102%;height:102%}
.pm-pacman{animation:pm-girar .3s linear infinite}
@keyframes pm-girar{from{transform:translate(-50%,-50%) rotate(0deg)}to{transform:translate(-50%,-50%) rotate(360deg)}}
.pm-comestivel{filter:sepia(1) saturate(3) hue-rotate(240deg) brightness(1.5) opacity(.7)}
.pm-poder{box-shadow:inset 0 0 10px rgba(255,100,100,.8)}
.pm-pastilha{width:50%;height:50%}
.pm-super{width:80%;height:80%}
.pm-pastilha-css{width:24%;height:24%;border-radius:50%;background:#FFFFFF;box-shadow:0 0 3px rgba(255,255,255,.7)}
.pm-super-css{width:60%;height:60%;border-radius:50%;background:#00BFFF;border:2px solid #FFFFFF;box-shadow:0 0 8px #00BFFF;animation:pm-pulsa .8s ease-in-out infinite alternate}
@keyframes pm-pulsa{from{opacity:.55}to{opacity:1}}
.pm-porta{width:100%;height:50%}
.pm-porta-css{width:100%;height:20%;background:#ffb8de}
.pm-emoji{display:flex;align-items:center;justify-content:center;line-height:1;font-size:clamp(9px,2.6vw,22px);font-size:calc(100cqw / __COLUNAS__ * .75)}
"""


def html_tabuleiro(estado):
    """Gera o tabuleiro como UMA string HTML numa linha só (sem linhas em branco, que
    quebrariam o parser de Markdown). Cada imagem entra uma única vez, no CSS."""
    imgs = obter_imagens()
    ok = {k for k, v in imgs.items() if v}

    css = CSS_TABULEIRO.replace("__COLUNAS__", str(COLUNAS)).replace("__LINHAS__", str(LINHAS))
    css += "".join(
        f".pm-spr-{k}{{background-image:url(data:image/png;base64,{imgs[k]})}}\n" for k in sorted(ok)
    )
    css = " ".join(linha.strip() for linha in css.splitlines() if linha.strip())

    def sprite(nome, classes):
        if nome in ok:
            return f'<div class="pm-spr pm-item {classes} pm-spr-{nome}"></div>'
        return f'<div class="pm-item pm-emoji {classes}">{EMOJIS[nome]}</div>'

    def parede(r, c):  # fora do mapa conta como parede (sem contorno na borda externa)
        return r < 0 or r >= LINHAS or c < 0 or c >= COLUNAS or LABIRINTO[r][c] == 1

    usar_imagem_pastilha = "pastilha" in ok and not PASTILHAS_EM_CSS
    usar_imagem_super = "superpastilha" in ok and not PASTILHAS_EM_CSS
    comidas = estado["pastilhas_comidas"]
    poder = estado["poder_ativo"] > 0
    fantasmas_em = {}
    for nome, pos in estado["pos_fantasmas"].items():
        fantasmas_em.setdefault(tuple(pos), []).append(nome)

    celulas = []
    for r, linha in enumerate(LABIRINTO):
        for c, tipo in enumerate(linha):
            if tipo == 1:
                if ESTILO_PAREDES == "bloco":
                    celulas.append('<div class="pm-cell pm-bloco"></div>')
                else:
                    lados = "".join(
                        f" pm-w{letra}"
                        for letra, (dr, dc) in (("t", (-1, 0)), ("b", (1, 0)), ("l", (0, -1)), ("r", (0, 1)))
                        if not parede(r + dr, c + dc)
                    )
                    celulas.append(f'<div class="pm-cell pm-wall{lados}"></div>')
                continue
            pos = (r, c)
            filhos = []
            if tipo == 0 and pos not in comidas:
                filhos.append(sprite("pastilha", "pm-pastilha") if usar_imagem_pastilha
                              else '<div class="pm-item pm-pastilha-css"></div>')
            elif tipo == 2 and pos not in comidas:
                filhos.append(sprite("superpastilha", "pm-super") if usar_imagem_super
                              else '<div class="pm-item pm-super-css"></div>')
            elif tipo == 9:
                filhos.append(sprite("porta", "pm-porta") if "porta" in ok
                              else '<div class="pm-item pm-porta-css"></div>')
            if tuple(estado["pos_pacman"]) == pos:
                filhos.append(sprite("pacman", "pm-char pm-pacman"))
            classe_cel = "pm-cell"
            for nome in fantasmas_em.get(pos, []):
                filhos.append(sprite(nome, "pm-char" + (" pm-comestivel" if poder else "")))
                if poder:
                    classe_cel += " pm-poder"
            celulas.append(f'<div class="{classe_cel}">{"".join(filhos)}</div>')

    return f"<style>{css}</style><div class=\"pm-board\">{''.join(celulas)}</div>"


def renderizar_tabuleiro(estado):
    st.markdown(html_tabuleiro(estado), unsafe_allow_html=True)
    # =====================================
# CALLBACKS (rodam ANTES do rerun, com o estado real do servidor)
# =====================================
def cb_acao(codigo, papel, token, acao, valor=None):
    with LOCK:
        ok, msg = aplicar_acao(SALAS.get(codigo), papel, token, acao, valor)
    if not ok:
        st.session_state["aviso"] = msg


def cb_reiniciar(codigo, papel, token):
    with LOCK:
        sala = SALAS.get(codigo)
        if sala is None or sala["donos"].get(papel, {}).get("token") != token:
            st.session_state["aviso"] = "Você não controla este papel nesta sala."
            return
        reiniciar_sala(codigo)
    st.session_state["conf_reset"] = False


# =====================================
# INTERFACE PRINCIPAL
# =====================================
def desenhar_direcoes(prefixo, texto, validas, codigo, papel, token):
    """Uma linha: texto à esquerda e os 4 botões de direção à direita (só os válidos ficam ativos)."""
    colunas = st.columns([3, 1, 1, 1, 1])
    colunas[0].markdown(texto)
    for col, (chave, emoji, nome) in zip(colunas[1:], ROTULOS_DIRECOES):
        col.button(
            emoji,
            key=f"{prefixo}_{chave}",
            help=nome,
            disabled=chave not in validas,
            on_click=cb_acao,
            args=(codigo, papel, token, "mover", chave),
        )


st.markdown("### 🟡 Pac-Man Tabuleiro")

# Sala e papel sobrevivem ao F5 via parâmetros da URL.
st.session_state.setdefault("token", uuid.uuid4().hex)
st.session_state.setdefault("input_sala", st.query_params.get("sala", "TESTE01"))
_papel_url = st.query_params.get("papel", "pacman")
st.session_state.setdefault("input_papel", _papel_url if _papel_url in PAPEIS else "pacman")

with st.sidebar:
    st.header("⚙️ Configuração")
    st.text_input("Código da Sala:", key="input_sala", max_chars=20)
    st.radio(
        "Seu Papel:",
        PAPEIS,
        key="input_papel",
        format_func=lambda x: "🟡 Pac-Man" if x == "pacman" else "👻 Fantasmas",
    )
    st.caption("Abra duas abas (ou dois aparelhos) com o mesmo código, cada um com um papel.")

    faltando = [k for k, v in obter_imagens().items() if not v]
    if faltando:
        st.warning("Assets não encontrados (usando emojis no lugar): " + ", ".join(faltando))

    st.divider()
    slot_reinicio = st.container()  # preenchido mais abaixo, quando soubermos se pode jogar

codigo = normalizar_codigo(st.session_state["input_sala"])
papel = st.session_state["input_papel"]
token = st.session_state["token"]

if codigo is None:
    st.error("Código de sala inválido. Use de 3 a 20 caracteres: letras, números, '-' ou '_'.")
    st.stop()

if st.query_params.get("sala") != codigo:
    st.query_params["sala"] = codigo
if st.query_params.get("papel") != papel:
    st.query_params["papel"] = papel

estado = None
pode_jogar = False
with LOCK:
    sala_ref = garantir_sala(codigo)
    if sala_ref is not None:
        pode_jogar = reivindicar_papel(sala_ref, papel, token)
        estado = copy.deepcopy(sala_ref)

if estado is None:
    st.error("O servidor atingiu o limite de salas simultâneas. Tente novamente mais tarde.")
    st.stop()

# Atualização automática: detecta jogadas do outro jogador sem precisar clicar em nada.
if vigiar_sala is not None:
    vigiar_sala(codigo, papel, token, estado["versao"], pode_jogar)

# ---- Reinício (na barra lateral) ----
with slot_reinicio:
    if pode_jogar:
        confirmar = st.checkbox("Confirmo reiniciar a partida", key="conf_reset")
        st.button(
            "🔄 Reiniciar Jogo",
            key="btn_reiniciar",
            disabled=not confirmar,
            on_click=cb_reiniciar,
            args=(codigo, papel, token),
        )

# ---- Barra de status (horizontal, compacta) ----
outro_papel = "fantasmas" if papel == "pacman" else "pacman"
_dono_outro = estado["donos"].get(outro_papel)
_outro_online = _dono_outro is not None and (time.time() - _dono_outro["visto"]) <= PRESENCA_TIMEOUT
_turno_txt = "🟡 Pac-Man" if estado["turno"] == "pacman" else "👻 Fantasmas"
st.markdown(
    '<div style="display:flex;flex-wrap:wrap;gap:.25rem 1.1rem;align-items:center;font-size:1.05rem;margin:.1rem 0 .3rem">'
    f'<span>⭐ <b>{estado["pontos"]}</b></span>'
    f'<span>❤️ <b>{estado["vidas"]}</b></span>'
    f'<span>⚡ <b>{estado["poder_ativo"]}</b></span>'
    f'<span>🍬 <b>{len(estado["pastilhas_comidas"])}/{TOTAL_PASTILHAS}</b></span>'
    f'<span>🎲 <b>{_turno_txt}</b></span>'
    f'<span>{"🟢" if _outro_online else "⚪"} {codigo}</span>'
    "</div>",
    unsafe_allow_html=True,
)

st.info(estado["ultimo_evento"])

aviso = st.session_state.pop("aviso", None)
if aviso:
    st.warning(aviso)

# ---- Controles (acima do tabuleiro) ----
if estado["fase"] == "derrota":
    st.error("💀 O Pac-Man perdeu!")
elif estado["fase"] == "vitoria":
    st.success("🏆 O Pac-Man venceu!")

if estado["fase"] != "jogando":
    if pode_jogar:
        st.button(
            "🔁 Jogar novamente",
            key="btn_jogar_novamente",
            on_click=cb_reiniciar,
            args=(codigo, papel, token),
        )

elif not pode_jogar:
    st.warning(
        "Este papel já está sendo usado por outra pessoa nesta sala. "
        "Escolha o outro papel no menu lateral ou aguarde (o papel é liberado após "
        f"{PRESENCA_TIMEOUT}s sem atividade)."
    )

elif papel == "pacman" and estado["turno"] == "pacman":
    passos = estado["dado_pacman"]
    if passos is None:
        t, b = st.columns([3, 2])
        t.markdown("**🟡 Seu turno, Pac-Man!**")
        b.button(
            "🎲 Rolar dado",
            key="p_rolar",
            on_click=cb_acao,
            args=(codigo, papel, token, "rolar"),
        )
    else:
        validas = direcoes_validas(estado["pos_pacman"], "pacman")
        desenhar_direcoes(
            "p", f"**🟡 Passos: {passos}**<br>1 casa por clique", validas, codigo, papel, token
        )

elif papel == "fantasmas" and estado["turno"] == "fantasmas":
    cor = estado["dado_cor"]
    passos = estado["dado_mov"]
    if cor is None:
        t, b = st.columns([3, 2])
        t.markdown("**👻 Seu turno, Fantasmas!**")
        b.button(
            "🎲 Dado de cor",
            key="f_rolar_cor",
            on_click=cb_acao,
            args=(codigo, papel, token, "rolar_cor"),
        )
    elif passos is None:
        t, b = st.columns([3, 2])
        t.markdown(f"**👻 {NOMES_FANTASMAS[cor]}**")
        b.button(
            "🎲 Dado de movimento",
            key="f_rolar_mov",
            on_click=cb_acao,
            args=(codigo, papel, token, "rolar_mov"),
        )
    else:
        pos_f = estado["pos_fantasmas"][cor]
        na_casa = pos_f in CASA_FANTASMAS
        validas = direcoes_validas(saida_da_casa(pos_f) if na_casa else pos_f, "fantasma")
        dica = "🏠 sai da casa ao mover" if na_casa else "1 casa por clique"
        desenhar_direcoes(
            "f",
            f"**👻 {NOMES_FANTASMAS[cor]}**<br>Passos: {passos} · {dica}",
            validas, codigo, papel, token,
        )

else:
    t, b = st.columns([4, 1])
    t.markdown(f"⏳ Aguardando o outro jogador… (turno: **{estado['turno'].upper()}**)")
    # Atualização manual (útil se o Streamlit for mais antigo que 1.37 ou a rede oscilar)
    b.button("🔄", key="btn_atualizar", help="Atualizar")

# ---- Tabuleiro (abaixo de tudo, ocupando a largura da tela) ----
renderizar_tabuleiro(estado)
