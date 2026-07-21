import ast
import networkx as nx
from pathlib import Path

def build_dependency_graph(files: list[dict]) -> nx.DiGraph:
    G = nx.DiGraph()
    for file in files:
        if file["extension"] != ".py":
            continue
        src = file["path"]
        G.add_node(src)
        try:
            tree = ast.parse(file["content"])
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.ImportFrom) and node.module:
                        G.add_edge(src, node.module)
                    elif isinstance(node, ast.Import):
                        for alias in node.names:
                            G.add_edge(src, alias.name)
        except SyntaxError:
            pass
    return G

def graph_to_pyvis_html(G: nx.DiGraph) -> str:
    from pyvis.network import Network
    net = Network(height="500px", width="100%", directed=True, bgcolor="#0e1117", font_color="white")
    for node in G.nodes():
        net.add_node(node, title=node, color="#4c9be8")
    for src, dst in G.edges():
        net.add_edge(src, dst)
    net.set_options('{"physics": {"stabilization": {"iterations": 100}}}')
    html = net.generate_html()
    return html