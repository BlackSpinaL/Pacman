import streamlit as st
import streamlit.components.v1 as components
import random
import json
import threading
import time
import copy
import base64
from pathlib import Path
from io import BytesIO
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

POS_INICIAL_PACMAN = (23, 7)
POS_INICIAIS_FANTASMAS = {
    "fantasmavermelho": (14, 12),
    "fantasmaazul":   (14, 13),
    "fantasmaverde":  (14, 14),
    "fantasmabranco": (14, 16),
}

DIRECOES = {
    "cima": (-1, 0),
    "baixo": (1, 0),
    "esquerda": (0, -1),
    "direita": (0, 1),
}

# =====================================
# CARREGAMENTO DE IMAGENS (COM REDIMENSIONAMENTO)
# =====================================
def carregar_imagem_base64(caminho_relativo, tamanho=None):
    caminho = Path(__file__).parent / caminho_relativo
    if not caminho.exists():
        return None
    try:
        img = Image.open(caminho).convert("RGBA")
        if tamanho:
            # Usa NEAREST para não borrar a pixel art
            img = img.resize(tamanho, Image.Resampling.NEAREST)
        buf = BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return None

# Carregando as imagens com os nomes exatos da sua pasta
PACMAN_B64 = carregar_imagem_base64("assets/pacman.png", (64, 64))
F_VERMELHO_B64 = carregar_imagem_base64("assets/fantasmavermelho.png", (64, 64))
F_AZUL_B64 = carregar_imagem_base64("assets/fantasmaazul.png", (64, 64))
F_VERDE_B64 = carregar_imagem_base64("assets/fantasmaverde.png", (64, 64))
F_BRANCO_B64 = carregar_imagem_base64("assets/fantasmabranco.png", (64, 64))
CEREJA_B64 = carregar_imagem_base64("assets/cereja.png", (64, 64))
PORTA_B64 = carregar_imagem_base64("assets/porta.png", (64, 32))
PASTILHA_B64 = carregar_imagem_base64("assets/pastilha.png", (32, 32))
SUPER_PASTILHA_B64 = carregar_imagem_base64("assets/superpastilha.png", (48, 48))

# =====================================
# SERVIDOR DE SALAS (MULTIPLAYER)
# =====================================
@st.cache_resource
def obter_servidor():
    return {"salas": {}, "lock": threading.RLock()}

SERVIDOR = obter_servidor()
SALAS = SERVIDOR["salas"]
LOCK = SERVIDOR["lock"]

def nova_sala():
    return {
        "versao": 0,
        "turno": "pacman",
        "pos_pacman": POS_INICIAL_PACMAN,
        "pos_fantasmas": dict(POS_INICIAIS_FANTASMAS),
        "pastilhas_comidas": [],
        "pontos": 0,
        "vidas": 3,
        "poder_ativo": 0,
        "dado_cor": None,
        "dado_mov": None,
        "ultimo_evento": "Pac-Man começa! Role o dado.",
        "fase": "jogando",
    }

def tocar(estado):
    estado["versao"] += 1

def garantir_sala(codigo):
    if codigo not in SALAS:
        SALAS[codigo] = nova_sala()
    return SALAS[codigo]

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

def processar_movimento_pacman(estado, direcao, passos):
    r, c = estado["pos_pacman"]
    eventos = []
    for _ in range(passos):
        nova_pos, motivo = mover((r, c), direcao, LABIRINTO, "pacman")
        if nova_pos == (r, c):
            eventos.append(f"🚫 Bateu na parede.")
            break
        r, c = nova_pos
        estado["pos_pacman"] = (r, c)
        
        celula = LABIRINTO[r][c]
        if celula == 0 and (r, c) not in estado["pastilhas_comidas"]:
            estado["pastilhas_comidas"].append((r, c))
            estado["pontos"] += 10
            eventos.append("• +10")
        elif celula == 2 and (r, c) not in estado["pastilhas_comidas"]:
            estado["pastilhas_comidas"].append((r, c))
            estado["pontos"] += 50
            estado["poder_ativo"] = 5
            eventos.append("🍒 PODER! Fantasmas comestíveis por 5 turnos.")
            
        for nome, pos_f in estado["pos_fantasmas"].items():
            if pos_f == (r, c):
                if estado["poder_ativo"] > 0:
                    estado["pontos"] += 200
                    estado["pos_fantasmas"][nome] = POS_INICIAIS_FANTASMAS[nome]
                    eventos.append(f"👻 Comeu {nome.upper()}! +200")
                else:
                    estado["vidas"] -= 1
                    estado["pos_pacman"] = POS_INICIAL_PACMAN
                    eventos.append(f"💀 {nome.upper()} pegou você! Vidas: {estado['vidas']}")
                    if estado["vidas"] <= 0:
                        estado["fase"] = "derrota"
                    r, c = estado["pos_pacman"]
                    break
                    
    if estado["poder_ativo"] > 0:
        estado["poder_ativo"] -= 1
    estado["ultimo_evento"] = " | ".join(eventos) if eventos else "Pac-Man moveu."
    estado["turno"] = "fantasmas"

def processar_movimento_fantasma(estado, nome, direcao, passos):
    r, c = estado["pos_fantasmas"][nome]
    eventos = []
    for _ in range(passos):
        nova_pos, motivo = mover((r, c), direcao, LABIRINTO, "fantasma")
        if nova_pos == (r, c):
            eventos.append(f"🚫 {nome} bateu na parede.")
            break
        r, c = nova_pos
        estado["pos_fantasmas"][nome] = (r, c)
        if (r, c) == estado["pos_pacman"]:
            if estado["poder_ativo"] > 0:
                estado["pontos"] += 200
                estado["pos_fantasmas"][nome] = POS_INICIAIS_FANTASMAS[nome]
                eventos.append(f"👻 {nome} foi comido! +200")
            else:
                estado["vidas"] -= 1
                estado["pos_pacman"] = POS_INICIAL_PACMAN
                eventos.append(f"💀 {nome} pegou o Pac-Man! Vidas: {estado['vidas']}")
                if estado["vidas"] <= 0:
                    estado["fase"] = "derrota"
            break
            
    if estado["poder_ativo"] > 0:
        estado["poder_ativo"] -= 1
    estado["ultimo_evento"] = " | ".join(eventos) if eventos else f"{nome} moveu."
    estado["turno"] = "pacman"
    estado["dado_cor"] = None
    estado["dado_mov"] = None

# =====================================
# RENDERIZAÇÃO DO TABULEIRO (HTML/JS)
# =====================================
def renderizar_tabuleiro(estado, papel):
    pacman_pos = f"{estado['pos_pacman'][0]},{estado['pos_pacman'][1]}"
    fantasmas = {nome: f"{pos[0]},{pos[1]}" for nome, pos in estado["pos_fantasmas"].items()}
    comidas = [f"{r},{c}" for r, c in estado["pastilhas_comidas"]]
    poder = estado["poder_ativo"] > 0

    payload = json.dumps({
        "labirinto": LABIRINTO,
        "pacman": pacman_pos,
        "fantasmas": fantasmas,
        "comidas": comidas,
        "poder": poder,
        "imgs": {
            "pacman": PACMAN_B64,
            "fantasmavermelho": F_VERMELHO_B64,
            "fantasmaazul": F_AZUL_B64,
            "fantasmaverde": F_VERDE_B64,
            "fantasmabranco": F_BRANCO_B64,
            "cereja": CEREJA_B64,
            "porta": PORTA_B64,
            "pastilha": PASTILHA_B64,
            "superpastilha": SUPER_PASTILHA_B64,
        },
    })

    html = f"""
    <style>
        body {{ margin: 0; background: #000; display: flex; justify-content: center; }}
        /* Força as células a serem quadradas */
        .grid {{
            display: grid;
            grid-template-columns: repeat({COLUNAS}, 1fr);
            /* O aspect-ratio garante que a altura seja proporcional à largura */
            aspect-ratio: {COLUNAS} / {LINHAS};
            width: 100%;
            max-width: 800px; 
            margin: auto;
        }}
        .cell {{
            display: flex; align-items: center; justify-content: center;
            user-select: none; position: relative;
            /* Força o quadrado */
            aspect-ratio: 1 / 1;
        }}
        .parede {{ background: #1a1aff; border-radius: 2px; border: 1px solid #0000aa; }}
        .corredor {{ background: #000; }}
        
        .personagem {{
            width: 90%; height: 90%;
            object-fit: contain;
            position: absolute;
            top: 50%; left: 50%;
            transform: translate(-50%, -50%);
            filter: drop-shadow(0 0 3px rgba(0,0,0,0.8));
        }}
        .pacman-img {{ animation: girar 0.3s linear infinite; }}
        @keyframes girar {{
            from {{ transform: translate(-50%, -50%) rotate(0deg); }}
            to {{ transform: translate(-50%, -50%) rotate(360deg); }}
        }}
        .fantasma-img {{ filter: drop-shadow(0 0 2px rgba(0,0,0,0.9)); }}
        .fantasma-comestivel {{ filter: sepia(1) saturate(3) hue-rotate(240deg) brightness(1.5) opacity(0.7); }}
        .poder-ativo {{ box-shadow: inset 0 0 10px rgba(255, 100, 100, 0.8); }}
    </style>
    <div id="raiz" style="width:100%; display:flex; justify-content:center;">
        <div id="grid" class="grid"></div>
    </div>
    <script>
        const data = {payload};
        const grid = document.getElementById("grid");
        for (let r = 0; r < data.labirinto.length; r++) {{
            for (let c = 0; c < data.labirinto[r].length; c++) {{
                const cell = document.createElement("div");
                cell.className = "cell";
                const tipo = data.labirinto[r][c];
                const key = r + "," + c;

                if (tipo === 1) {{
                    cell.classList.add("parede");
                }} else {{
                    cell.classList.add("corredor");
                }}

                if (tipo === 0 && !data.comidas.includes(key) && data.imgs.pastilha) {{
                    const img = document.createElement("img");
                    img.src = "data:image/png;base64," + data.imgs.pastilha;
                    img.style.width = "40%"; img.style.height = "40%";
                    img.style.objectFit = "contain";
                    cell.appendChild(img);
                }} else if (tipo === 2 && !data.comidas.includes(key) && data.imgs.superpastilha) {{
                    const img = document.createElement("img");
                    img.src = "data:image/png;base64," + data.imgs.superpastilha;
                    img.style.width = "70%"; img.style.height = "70%";
                    img.style.objectFit = "contain";
                    cell.appendChild(img);
                }} else if (tipo === 9 && data.imgs.porta) {{
                    const img = document.createElement("img");
                    img.src = "data:image/png;base64," + data.imgs.porta;
                    img.className = "personagem";
                    cell.appendChild(img);
                }}

                if (data.pacman === key && data.imgs.pacman) {{
                    const img = document.createElement("img");
                    img.src = "data:image/png;base64," + data.imgs.pacman;
                    img.className = "personagem pacman-img";
                    cell.appendChild(img);
                }}

                for (const [nome, pos] of Object.entries(data.fantasmas)) {{
                    if (pos === key && data.imgs[nome]) {{
                        const img = document.createElement("img");
                        img.src = "data:image/png;base64," + data.imgs[nome];
                        img.className = "personagem fantasma-img";
                        if (data.poder) {{
                            img.classList.add("fantasma-comestivel");
                            cell.classList.add("poder-ativo");
                        }}
                        cell.appendChild(img);
                    }}
                }}

                grid.appendChild(cell);
            }}
        }}
    </script>
    """
    # Aumentamos a altura do iframe para o labirinto caber inteiro
    components.html(html, height=900, scrolling=False)

# =====================================
# INTERFACE PRINCIPAL
# =====================================
st.title("🟡 Pac-Man Tabuleiro")
st.markdown("Jogo por turnos • Jogador 1: Pac-Man • Jogador 2: Fantasmas")

st.session_state.setdefault("papel", "pacman")
st.session_state.setdefault("codigo_sala", "TESTE01")

with st.sidebar:
    st.header("⚙️ Configuração")
    st.session_state["codigo_sala"] = st.text_input("Código da Sala:", value=st.session_state["codigo_sala"])
    st.session_state["papel"] = st.radio(
        "Seu Papel:",
        ("pacman", "fantasmas"),
        format_func=lambda x: "🟡 Pac-Man" if x == "pacman" else "👻 Fantasmas"
    )
    st.caption("Abra duas abas do navegador com o mesmo código para jogar.")

codigo = st.session_state["codigo_sala"]
papel = st.session_state["papel"]

with LOCK:
    estado = copy.deepcopy(garantir_sala(codigo))

renderizar_tabuleiro(estado, papel)

# Status
c1, c2, c3, c4 = st.columns(4)
c1.metric("⭐ Pontos", estado["pontos"])
c2.metric("❤️ Vidas", estado["vidas"])
c3.metric("⚡ Poder", estado["poder_ativo"])
c4.metric("🎲 Turno", "Pac-Man" if estado["turno"] == "pacman" else "Fantasmas")

st.info(estado["ultimo_evento"])

if estado["fase"] == "derrota":
    st.error("💀 O Pac-Man perdeu! Recarregue a página para reiniciar.")
    st.stop()
elif estado["fase"] == "vitoria":
    st.success("🏆 O Pac-Man venceu! Recarregue a página para reiniciar.")
    st.stop()

# =====================================
# CONTROLES DO PAC-MAN
# =====================================
if papel == "pacman" and estado["turno"] == "pacman":
    st.subheader("🟡 Seu turno, Pac-Man!")
    if st.button("🎲 Rolar Dado de Movimento"):
        st.session_state["dado_pacman"] = random.randint(1, 6)
        st.rerun()
    if "dado_pacman" in st.session_state:
        passos = st.session_state["dado_pacman"]
        st.write(f"Você tirou **{passos}**! Escolha a direção:")
        d1, d2, d3, d4 = st.columns(4)
        with d1:
            if st.button("⬆️ Cima"):
                with LOCK:
                    processar_movimento_pacman(SALAS[codigo], "cima", passos)
                    tocar(SALAS[codigo])
                del st.session_state["dado_pacman"]
                st.rerun()
        with d2:
            if st.button("⬇️ Baixo"):
                with LOCK:
                    processar_movimento_pacman(SALAS[codigo], "baixo", passos)
                    tocar(SALAS[codigo])
                del st.session_state["dado_pacman"]
                st.rerun()
        with d3:
            if st.button("⬅️ Esquerda"):
                with LOCK:
                    processar_movimento_pacman(SALAS[codigo], "esquerda", passos)
                    tocar(SALAS[codigo])
                del st.session_state["dado_pacman"]
                st.rerun()
        with d4:
            if st.button("➡️ Direita"):
                with LOCK:
                    processar_movimento_pacman(SALAS[codigo], "direita", passos)
                    tocar(SALAS[codigo])
                del st.session_state["dado_pacman"]
                st.rerun()

# =====================================
# CONTROLES DOS FANTASMAS
# =====================================
elif papel == "fantasmas" and estado["turno"] == "fantasmas":
    st.subheader("👻 Seu turno, Fantasmas!")
    if estado["dado_cor"] is None:
        if st.button("🎲 Rolar Dado de Cor (escolhe o fantasma)"):
            with LOCK:
                SALAS[codigo]["dado_cor"] = random.choice(list(POS_INICIAIS_FANTASMAS.keys()))
                tocar(SALAS[codigo])
            st.rerun()
    else:
        cor = estado["dado_cor"]
        st.write(f"O dado escolheu: **{cor.upper()}**")
        if estado["dado_mov"] is None:
            if st.button("🎲 Rolar Dado de Movimento"):
                with LOCK:
                    SALAS[codigo]["dado_mov"] = random.randint(1, 6)
                    tocar(SALAS[codigo])
                st.rerun()
        else:
            passos = estado["dado_mov"]
            st.write(f"Movimento sorteado: **{passos}** casas. Escolha a direção:")
            f1, f2, f3, f4 = st.columns(4)
            with f1:
                if st.button("⬆️ Cima", key="f_cima"):
                    with LOCK:
                        processar_movimento_fantasma(SALAS[codigo], cor, "cima", passos)
                        tocar(SALAS[codigo])
                    st.rerun()
            with f2:
                if st.button("⬇️ Baixo", key="f_baixo"):
                    with LOCK:
                        processar_movimento_fantasma(SALAS[codigo], cor, "baixo", passos)
                        tocar(SALAS[codigo])
                    st.rerun()
            with f3:
                if st.button("⬅️ Esquerda", key="f_esq"):
                    with LOCK:
                        processar_movimento_fantasma(SALAS[codigo], cor, "esquerda", passos)
                        tocar(SALAS[codigo])
                    st.rerun()
            with f4:
                if st.button("➡️ Direita", key="f_dir"):
                    with LOCK:
                        processar_movimento_fantasma(SALAS[codigo], cor, "direita", passos)
                        tocar(SALAS[codigo])
                    st.rerun()

elif estado["turno"] != papel:
    st.info(f"⏳ Aguardando o turno do outro jogador... (Turno atual: {estado['turno'].upper()})")
    if st.button("🔄 Atualizar"):
        st.rerun()

if st.button("🔄 Reiniciar Jogo"):
    with LOCK:
        SALAS[codigo] = nova_sala()
    st.rerun()