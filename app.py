"""
Pac-Man Tabuleiro — jogo por turnos para dois jogadores (Streamlit).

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
import json
import random
import re
import threading
import time
import uuid
from io import BytesIO
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

# =====================================
# CONFIGURAÇÕES INICIAIS
# =====================================
st.set_page_config(page_title="Pac-Man Tabuleiro", page_icon="🟡", layout="wide")

# =====================================
# TABULEIRO (28x31)
# =====================================
# Legenda:
# 0 = pastilha comum | 1 = parede | 2 = super pastilha | 3 = túnel
# 4 = corredor vazio | 5 = Pac-Man | 6 = Blinky (vermelho)
# 7 = Inky (azul) | 8 = Pinky (verde) | 9 = porta | 10 = Clyde (branco)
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
    [3,3,3,3,3,1,0,1,1,6,3,3,3,3,3,3,3,3,3,1,1,0,1,3,3,3,3,3],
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
# Falha cedo e com mensagem clara se alguma linha do mapa tiver tamanho errado.
assert all(len(_l) == COLUNAS for _l in LABIRINTO), "Todas as linhas do LABIRINTO devem ter o mesmo tamanho."


def _localizar(marcador):
    """Procura no labirinto a célula marcada (5=Pac-Man, 6/7/8/10=fantasmas)."""
    for r, linha in enumerate(LABIRINTO):
        for c, valor in enumerate(linha):
            if valor == marcador:
                return (r, c)
    raise ValueError(f"Marcador {marcador} não encontrado no LABIRINTO.")


# Posições iniciais derivadas dos marcadores do próprio mapa (fonte única de verdade).
POS_INICIAL_PACMAN = _localizar(5)
POS_INICIAIS_FANTASMAS = {
    "fantasmavermelho": _localizar(6),
    "fantasmaazul": _localizar(7),
    "fantasmaverde": _localizar(8),
    "fantasmabranco": _localizar(10),
}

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
ROTULOS_DIRECOES = [
    ("cima", "⬆️ Cima"),
    ("baixo", "⬇️ Baixo"),
    ("esquerda", "⬅️ Esquerda"),
    ("direita", "➡️ Direita"),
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
    _RESAMPLE = Image.Resampling.NEAREST
except AttributeError:  # Pillow < 9.1
    _RESAMPLE = Image.NEAREST

ARQUIVOS_IMAGENS = {
    "pacman": ("assets/pacman.png", (64, 64)),
    "fantasmavermelho": ("assets/fantasmavermelho.png", (64, 64)),
    "fantasmaazul": ("assets/fantasmaazul.png", (64, 64)),
    "fantasmaverde": ("assets/fantasmaverde.png", (64, 64)),
    "fantasmabranco": ("assets/fantasmabranco.png", (64, 64)),
    "porta": ("assets/porta.png", (64, 32)),
    "pastilha": ("assets/pastilha.png", (32, 32)),
    "superpastilha": ("assets/superpastilha.png", (48, 48)),
}


def _carregar_imagem_base64(caminho, tamanho=None):
    """Lê, redimensiona e codifica uma imagem. Retorna None se não existir/for inválida."""
    if not caminho.exists():
        return None
    try:
        with Image.open(caminho) as original:
            img = original.convert("RGBA")
        if tamanho:
            # NEAREST para não borrar a pixel art
            img = img.resize(tamanho, _RESAMPLE)
        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def obter_imagens():
    """Carrega todos os assets UMA vez (e não a cada rerun do Streamlit)."""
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
SCHEMA_SALA = 3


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
    if atual != versao_vista:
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
    if labirinto[nr][nc] == 9 and personagem == "pacman":
        return pos, "porta"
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
    no primeiro passo; senão (casas_andadas, encerrar). Parede NÃO encerra a jogada."""
    pos = estado["pos_fantasmas"][nome]
    eventos = []
    andou = 0
    encerrar = False
    rotulo = NOMES_FANTASMAS[nome]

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

    if andou == 0:
        estado["ultimo_evento"] = (
            (eventos[0] if eventos else "Movimento inválido.") + " Escolha outra direção."
        )
        return None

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
# RENDERIZAÇÃO DO TABULEIRO (HTML/JS)
# =====================================
TEMPLATE_HTML = """
<style>
  :root { --cell: 28px; }
  html, body { margin: 0; background: #000; }
  body { display: flex; justify-content: center; }
  #grid {
    display: grid;
    grid-template-columns: repeat(__COLUNAS__, minmax(0, 1fr));
    aspect-ratio: __COLUNAS__ / __LINHAS__;
    width: 100%;
    max-width: 800px;
    margin: auto;
  }
  .cell {
    position: relative; aspect-ratio: 1 / 1; overflow: hidden;
    user-select: none; background: #000;
  }
  .parede { background: #1a1aff; border: 1px solid #0000aa; border-radius: 2px; box-sizing: border-box; }
  .spr { background-repeat: no-repeat; background-position: center; background-size: contain; image-rendering: pixelated; }
  .item { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); }
  .personagem { width: 90%; height: 90%; filter: drop-shadow(0 0 3px rgba(0,0,0,0.8)); }
  .pacman { animation: girar 0.3s linear infinite; }
  @keyframes girar {
    from { transform: translate(-50%, -50%) rotate(0deg); }
    to   { transform: translate(-50%, -50%) rotate(360deg); }
  }
  .comestivel { filter: sepia(1) saturate(3) hue-rotate(240deg) brightness(1.5) opacity(0.7); }
  .poder-ativo { box-shadow: inset 0 0 10px rgba(255, 100, 100, 0.8); }
  .pastilha { width: 40%; height: 40%; }
  .superpastilha { width: 70%; height: 70%; }
  .pastilha-css { width: 22%; height: 22%; border-radius: 50%; background: #ffb8ae; }
  .superpastilha-css { width: 55%; height: 55%; border-radius: 50%; background: #ffb8ae;
                       animation: pulsa 0.8s ease-in-out infinite alternate; }
  @keyframes pulsa { from { opacity: 0.45; } to { opacity: 1; } }
  .porta { width: 100%; height: 50%; }
  .porta-css { width: 100%; height: 20%; background: #ffb8de; }
  .emoji { display: flex; align-items: center; justify-content: center;
           font-size: calc(var(--cell) * 0.75); line-height: 1; }
__CSS_SPRITES__
</style>
<div id="grid"></div>
<script>
  const data = __PAYLOAD__;
  const grid = document.getElementById("grid");
  const comidas = new Set(data.comidas);
  const tem = new Set(data.sprites);
  const EMOJI = {
    pacman: "🟡", fantasmavermelho: "🔴", fantasmaazul: "🔵",
    fantasmaverde: "🟢", fantasmabranco: "⚪"
  };

  function sprite(nome, classes) {
    const el = document.createElement("div");
    el.className = "spr item " + classes;
    if (tem.has(nome)) {
      el.classList.add("spr-" + nome);
    } else {
      el.classList.add("emoji");
      el.textContent = EMOJI[nome] || "?";
    }
    return el;
  }

  function forma(classes) {
    const el = document.createElement("div");
    el.className = "item " + classes;
    return el;
  }

  const frag = document.createDocumentFragment();
  for (let r = 0; r < data.labirinto.length; r++) {
    for (let c = 0; c < data.labirinto[r].length; c++) {
      const cell = document.createElement("div");
      cell.className = "cell";
      const tipo = data.labirinto[r][c];
      const key = r + "," + c;

      if (tipo === 1) {
        cell.classList.add("parede");
      } else if (tipo === 0 && !comidas.has(key)) {
        cell.appendChild(tem.has("pastilha") ? sprite("pastilha", "pastilha") : forma("pastilha-css"));
      } else if (tipo === 2 && !comidas.has(key)) {
        cell.appendChild(tem.has("superpastilha") ? sprite("superpastilha", "superpastilha") : forma("superpastilha-css"));
      } else if (tipo === 9) {
        cell.appendChild(tem.has("porta") ? sprite("porta", "porta") : forma("porta-css"));
      }

      if (data.pacman === key) {
        cell.appendChild(sprite("pacman", "personagem pacman"));
      }

      for (const [nome, pos] of Object.entries(data.fantasmas)) {
        if (pos === key) {
          const el = sprite(nome, "personagem");
          if (data.poder) {
            el.classList.add("comestivel");
            cell.classList.add("poder-ativo");
          }
          cell.appendChild(el);
        }
      }
      frag.appendChild(cell);
    }
  }
  grid.appendChild(frag);

  function ajustar() {
    document.documentElement.style.setProperty("--cell", (grid.clientWidth / data.labirinto[0].length) + "px");
  }
  window.addEventListener("resize", ajustar);
  ajustar();
</script>
"""


def renderizar_tabuleiro(estado):
    imgs = obter_imagens()
    sprites_ok = [k for k, v in imgs.items() if v]

    # Cada imagem entra UMA vez no CSS (antes: repetida em cada <img>, centenas de vezes).
    css_sprites = "\n".join(
        f"  .spr-{k} {{ background-image: url(data:image/png;base64,{imgs[k]}); }}"
        for k in sprites_ok
    )

    payload = json.dumps(
        {
            "labirinto": LABIRINTO,
            "pacman": f"{estado['pos_pacman'][0]},{estado['pos_pacman'][1]}",
            "fantasmas": {n: f"{p[0]},{p[1]}" for n, p in estado["pos_fantasmas"].items()},
            "comidas": [f"{r},{c}" for r, c in estado["pastilhas_comidas"]],
            "poder": estado["poder_ativo"] > 0,
            "sprites": sprites_ok,
        }
    ).replace("</", "<\\/")  # nunca permite fechar a tag <script> por dentro do JSON

    html = (
        TEMPLATE_HTML.replace("__COLUNAS__", str(COLUNAS))
        .replace("__LINHAS__", str(LINHAS))
        .replace("__CSS_SPRITES__", css_sprites)
        .replace("__PAYLOAD__", payload)
    )
    components.html(html, height=900, scrolling=False)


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
st.title("🟡 Pac-Man Tabuleiro")
st.markdown("Jogo por turnos • Jogador 1: Pac-Man • Jogador 2: Fantasmas")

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

outro_papel = "fantasmas" if papel == "pacman" else "pacman"
_dono_outro = estado["donos"].get(outro_papel)
_outro_online = _dono_outro is not None and (time.time() - _dono_outro["visto"]) <= PRESENCA_TIMEOUT
with st.sidebar:
    st.caption("🟢 Oponente conectado" if _outro_online else "⚪ Aguardando oponente entrar na sala")

renderizar_tabuleiro(estado)

# Status
c1, c2, c3, c4 = st.columns(4)
c1.metric("⭐ Pontos", estado["pontos"])
c2.metric("❤️ Vidas", estado["vidas"])
c3.metric("⚡ Poder (rodadas)", estado["poder_ativo"])
c4.metric("🎲 Turno", "Pac-Man" if estado["turno"] == "pacman" else "Fantasmas")
st.caption(f"Pastilhas: {len(estado['pastilhas_comidas'])}/{TOTAL_PASTILHAS}")

st.info(estado["ultimo_evento"])

aviso = st.session_state.pop("aviso", None)
if aviso:
    st.warning(aviso)

# Reinício da partida (com confirmação durante o jogo)
with st.sidebar:
    st.divider()
    if pode_jogar:
        confirmar = st.checkbox("Confirmo reiniciar a partida", key="conf_reset")
        st.button(
            "🔄 Reiniciar Jogo",
            key="btn_reiniciar",
            disabled=not confirmar,
            on_click=cb_reiniciar,
            args=(codigo, papel, token),
        )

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
    st.stop()

# =====================================
# CONTROLES
# =====================================
if not pode_jogar:
    st.warning(
        "Este papel já está sendo usado por outra pessoa nesta sala. "
        "Escolha o outro papel na barra lateral ou aguarde (o papel é liberado após "
        f"{PRESENCA_TIMEOUT}s sem atividade)."
    )

elif papel == "pacman" and estado["turno"] == "pacman":
    st.subheader("🟡 Seu turno, Pac-Man!")
    passos = estado["dado_pacman"]

    if passos is None:
        st.button(
            "🎲 Rolar Dado de Movimento",
            key="p_rolar",
            on_click=cb_acao,
            args=(codigo, papel, token, "rolar"),
        )
    else:
        st.write(f"Passos restantes: **{passos}** — cada clique move 1 casa. Escolha a direção:")
        validas = direcoes_validas(estado["pos_pacman"], "pacman")
        colunas = st.columns(4)
        for col, (chave, rotulo) in zip(colunas, ROTULOS_DIRECOES):
            with col:
                st.button(
                    rotulo,
                    key=f"p_{chave}",
                    disabled=chave not in validas,
                    on_click=cb_acao,
                    args=(codigo, papel, token, "mover", chave),
                )

elif papel == "fantasmas" and estado["turno"] == "fantasmas":
    st.subheader("👻 Seu turno, Fantasmas!")
    cor = estado["dado_cor"]

    if cor is None:
        st.button(
            "🎲 Rolar Dado de Cor (escolhe o fantasma)",
            key="f_rolar_cor",
            on_click=cb_acao,
            args=(codigo, papel, token, "rolar_cor"),
        )
    else:
        st.write(f"O dado escolheu: **{NOMES_FANTASMAS[cor].upper()}**")
        passos = estado["dado_mov"]

        if passos is None:
            st.button(
                "🎲 Rolar Dado de Movimento",
                key="f_rolar_mov",
                on_click=cb_acao,
                args=(codigo, papel, token, "rolar_mov"),
            )
        else:
            st.write(f"Passos restantes: **{passos}** — cada clique move 1 casa. Escolha a direção:")
            validas = direcoes_validas(estado["pos_fantasmas"][cor], "fantasma")
            colunas = st.columns(4)
            for col, (chave, rotulo) in zip(colunas, ROTULOS_DIRECOES):
                with col:
                    st.button(
                        rotulo,
                        key=f"f_{chave}",
                        disabled=chave not in validas,
                        on_click=cb_acao,
                        args=(codigo, papel, token, "mover", chave),
                    )

else:
    st.info(f"⏳ Aguardando o turno do outro jogador... (Turno atual: {estado['turno'].upper()})")

# Atualização manual (útil se o Streamlit for mais antigo que 1.37 ou a rede oscilar)
st.button("🔄 Atualizar", key="btn_atualizar")
