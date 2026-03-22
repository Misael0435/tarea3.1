import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import json
import csv
import io
from collections import deque

st.set_page_config(
    page_title="Algoritmos de Búsqueda en Grafos",
    layout="wide",
)

st.title("Algoritmos de Búsqueda en Grafos")
st.markdown(
    "Carga un archivo con la definición del grafo y visualiza los algoritmos BFS y DFS paso a paso."
)
def bfs(grafo: dict, inicio: str) -> tuple[list[str], list[tuple]]:
    visitados = set()
    cola = deque([inicio])
    visitados.add(inicio)
    orden = []
    pasos = []

    while cola:
        nodo = cola.popleft()
        orden.append(nodo)
        vecinos_nuevos = []
        for vecino in grafo.get(nodo, []):
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(vecino)
                vecinos_nuevos.append(vecino)
        pasos.append((nodo, list(cola), vecinos_nuevos))

    return orden, pasos


def dfs(grafo: dict, inicio: str) -> tuple[list[str], list[tuple]]:
    visitados = set()
    pila = [inicio]
    orden = []
    pasos = []

    while pila:
        nodo = pila.pop()
        if nodo not in visitados:
            visitados.add(nodo)
            orden.append(nodo)
            vecinos_nuevos = []
            for vecino in reversed(grafo.get(nodo, [])):
                if vecino not in visitados:
                    pila.append(vecino)
                    vecinos_nuevos.append(vecino)
            pasos.append((nodo, list(pila), vecinos_nuevos))

    return orden, pasos

def dibujar_grafo(
    grafo: dict,
    visitados: list[str],
    actual: str | None = None,
    en_estructura: list[str] = None,
    dirigido: bool = False,
    ponderado: bool = False,
    pesos: dict = None,
):
    G = nx.DiGraph() if dirigido else nx.Graph()
    for nodo, vecinos in grafo.items():
        G.add_node(nodo)
        if ponderado and pesos:
            for vecino in vecinos:
                peso = pesos.get((nodo, vecino), pesos.get((vecino, nodo), 1))
                G.add_edge(nodo, vecino, weight=peso)
        else:
            for vecino in vecinos:
                G.add_edge(nodo, vecino)

    pos = nx.spring_layout(G, seed=42, k=2)

    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor("#0e1117")
    ax.set_facecolor("#0e1117")

    color_map = []
    for nodo in G.nodes():
        if nodo == actual:
            color_map.append("#FF6B6B")  
        elif nodo in visitados:
            color_map.append("#4ECDC4")   
        elif en_estructura and nodo in en_estructura:
            color_map.append("#FFE66D")   
        else:
            color_map.append("#95A5A6")   

    nx.draw_networkx_nodes(G, pos, node_color=color_map, node_size=900, ax=ax)
    nx.draw_networkx_labels(G, pos, font_color="white", font_size=9, font_weight="bold", ax=ax)

    edge_color = "#AAAAAA"
    nx.draw_networkx_edges(
        G, pos,
        edge_color=edge_color,
        arrows=dirigido,
        arrowsize=20,
        width=2,
        ax=ax,
    )

    if ponderado and pesos:
        edge_labels = nx.get_edge_attributes(G, "weight")
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color="#FFE66D", ax=ax)

    leyenda = [
        mpatches.Patch(color="#FF6B6B", label="Nodo actual"),
        mpatches.Patch(color="#4ECDC4", label="Visitado"),
        mpatches.Patch(color="#FFE66D", label="En cola/pila"),
        mpatches.Patch(color="#95A5A6", label="Sin visitar"),
    ]
    ax.legend(handles=leyenda, loc="lower right", facecolor="#1a1a2e", labelcolor="white", fontsize=8)
    ax.axis("off")
    plt.tight_layout()
    return fig

def parsear_archivo(contenido: str, extension: str) -> tuple[dict, dict | None]:
    grafo = {}
    pesos = None

    if extension == "json":
        data = json.loads(contenido)
        for nodo, vecinos in data.items():
            if isinstance(vecinos, list):
                grafo[nodo] = vecinos
            elif isinstance(vecinos, dict):
                grafo[nodo] = list(vecinos.keys())
                if pesos is None:
                    pesos = {}
                for v, w in vecinos.items():
                    pesos[(nodo, v)] = w

    elif extension == "csv":
        reader = csv.reader(io.StringIO(contenido))
        for fila in reader:
            if len(fila) < 2:
                continue
            a, b = fila[0].strip(), fila[1].strip()
            grafo.setdefault(a, [])
            grafo.setdefault(b, [])
            if b not in grafo[a]:
                grafo[a].append(b)
            if len(fila) >= 3:
                if pesos is None:
                    pesos = {}
                try:
                    pesos[(a, b)] = float(fila[2].strip())
                except ValueError:
                    pass

    elif extension == "txt":
        for linea in contenido.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            if ":" in linea:
                nodo, resto = linea.split(":", 1)
                vecinos = [v.strip() for v in resto.split(",") if v.strip()]
                grafo[nodo.strip()] = vecinos
            else:
                partes = linea.split()
                if len(partes) >= 2:
                    a, b = partes[0], partes[1]
                    grafo.setdefault(a, [])
                    grafo.setdefault(b, [])
                    if b not in grafo[a]:
                        grafo[a].append(b)

    return grafo, pesos

with st.sidebar:

    opcion = st.radio("Fuente", ["Cargar archivo", "Ejemplo"])

    grafo = None
    pesos = None

    if opcion == "Cargar archivo":
        archivo = st.file_uploader(
            "Sube tu archivo de grafo",
            type=["json", "csv", "txt"],
            help="JSON, CSV (origen,destino[,peso]) o TXT (nodo: vecino1, vecino2)",
        )
        if archivo:
            contenido = archivo.read().decode("utf-8")
            ext = archivo.name.rsplit(".", 1)[-1].lower()
            try:
                grafo, pesos = parsear_archivo(contenido, ext)
                st.success(f"Grafo cargado: {len(grafo)} nodos")
            except Exception as e:
                st.error(f"Error al parsear el archivo: {e}")

    else:
        ejemplo = st.selectbox(
            "Selecciona un ejemplo",
            ["Red Social ", "Ciudades con distancias", "Árbol binario"],
        )
        if ejemplo == "Red Social ":
            grafo = {
                "TU":     ["BETO", "ANA"],
                "BETO":   ["TU", "CARLOS", "DIANA"],
                "ANA":    ["TU", "ELENA"],
                "CARLOS": ["BETO"],
                "DIANA":  ["BETO", "FACUNDO"],
                "ELENA":  ["ANA"],
                "FACUNDO":["DIANA"],
            }
        elif ejemplo == "Ciudades con distancias":
            grafo = {
                "MTY":  ["SALTILLO", "LINARES"],
                "SALTILLO": ["MTY", "TORREON"],
                "LINARES":  ["MTY", "VICTORIA"],
                "TORREON":  ["SALTILLO"],
                "VICTORIA": ["LINARES"],
            }
            pesos = {
                ("MTY","SALTILLO"):85, ("SALTILLO","MTY"):85,
                ("MTY","LINARES"):135, ("LINARES","MTY"):135,
                ("SALTILLO","TORREON"):290, ("TORREON","SALTILLO"):290,
                ("LINARES","VICTORIA"):165, ("VICTORIA","LINARES"):165,
            }
        else:
            grafo = {
                "A": ["B","C"],
                "B": ["D","E"],
                "C": ["F","G"],
                "D": [], "E": [], "F": [], "G": [],
            }

    st.divider()

    if grafo:
        dirigido = st.toggle("Grafo dirigido", value=False)
        algoritmo = st.radio("Algoritmo", ["BFS (Amplitud)", "DFS (Profundidad)"])
        nodo_inicio = st.selectbox("Nodo de inicio", sorted(grafo.keys()))

        st.divider()

if grafo is None:
    st.info("Carga un archivo o selecciona un ejemplo en el panel izquierdo para comenzar.")
    st.stop()

ponderado = pesos is not None

# Ejecutar algoritmo
if "BFS" in algoritmo:
    orden, pasos = bfs(grafo, nodo_inicio)
    nombre_alg = "BFS – Búsqueda en Amplitud"
    icono_alg = ""
    nombre_estructura = "Cola (FIFO)"
else:
    orden, pasos = dfs(grafo, nodo_inicio)
    nombre_alg = "DFS – Búsqueda en Profundidad"
    icono_alg = ""
    nombre_estructura = "Pila (LIFO)"

col_izq, col_der = st.columns([3, 2])

with col_izq:
    st.subheader(f"{icono_alg} {nombre_alg}")

    paso_actual = st.slider(
        "Paso de la animación",
        min_value=0,
        max_value=len(pasos),
        value=0,
        help="Arrastra para ver el algoritmo paso a paso",
    )

    if paso_actual == 0:
        fig = dibujar_grafo(grafo, [], None, [], dirigido, ponderado, pesos)
        st.pyplot(fig)
        plt.close()
        st.info(f" Inicio: nodo **{nodo_inicio}**. Mueve el control para avanzar.")
    else:
        nodo_vis, estructura, vecinos_nuevos = pasos[paso_actual - 1]
        visitados_hasta_ahora = orden[:paso_actual]
        fig = dibujar_grafo(
            grafo,
            visitados_hasta_ahora[:-1],  
            nodo_vis,
            estructura,
            dirigido,
            ponderado,
            pesos,
        )
        st.pyplot(fig)
        plt.close()

        st.markdown(
            f"**Paso {paso_actual}/{len(pasos)}** — Visitando: `{nodo_vis}`  \n"
            f"Vecinos nuevos añadidos a {nombre_estructura}: `{vecinos_nuevos if vecinos_nuevos else 'ninguno'}`"
        )


with col_der:
    st.subheader(" Estado del algoritmo")

    if paso_actual == 0:
        st.markdown(f"**{nombre_estructura}:** `[{nodo_inicio}]`")
        st.markdown("**Visitados:** —")
    else:
        nodo_vis, estructura, _ = pasos[paso_actual - 1]
        st.markdown(f"**Nodo actual:** 🔴 `{nodo_vis}`")
        st.markdown(f"**{nombre_estructura}:** `{estructura if estructura else 'vacía'}`")
        st.markdown(f"**Visitados:** `{orden[:paso_actual]}`")

    st.divider()
    st.subheader(" Orden de visita completo")
    for i, nodo in enumerate(orden, 1):
        color = "🔴" if i == paso_actual else ("🟢" if i < paso_actual else "⚪")
        st.markdown(f"{color} **{i}.** {nodo}")

    st.divider()
    st.subheader(" Estructura del grafo")
    for nodo, vecinos in grafo.items():
        st.markdown(f"**{nodo}** → `{vecinos if vecinos else '[]'}`")

