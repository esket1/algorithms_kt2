from collections import deque, defaultdict
from typing import List, Set, Dict, Tuple, Optional
import matplotlib.pyplot as plt
import networkx as nx

class DependencyGraph:
    def __init__(self):
        self.graph = defaultdict(set)
        self.components = set()
        self.edge_weights = {}
        
    def add_component(self, name: str) -> None:
        self.components.add(name)
        
    def add_dependency(self, from_component: str, to_component: str, weight: float = 1.0) -> None:
        self.add_component(from_component)
        self.add_component(to_component)
        self.graph[from_component].add(to_component)
        self.edge_weights[(from_component, to_component)] = weight
        
    def get_topological_order(self) -> Optional[List[str]]:
        in_degree = {node: 0 for node in self.components}
        for node in self.components:
            for neighbor in self.graph[node]:
                in_degree[neighbor] += 1
                
        queue = deque([node for node in self.components if in_degree[node] == 0])
        topological_order = []
        
        while queue:
            current = queue.popleft()
            topological_order.append(current)
            
            for neighbor in self.graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
                    
        if len(topological_order) == len(self.components):
            return topological_order
        else:
            return None
            
    def get_critical_path(self) -> Tuple[List[str], float]:
        topo_order = self.get_topological_order()
        if not topo_order:
            raise ValueError("Граф содержит циклы")
            
        dist = {node: 0 for node in self.components}
        prev = {node: None for node in self.components}
        
        for u in topo_order:
            for v in self.graph[u]:
                weight = self.edge_weights.get((u, v), 1.0)
                if dist[v] < dist[u] + weight:
                    dist[v] = dist[u] + weight
                    prev[v] = u
                    
        end_node = max(dist, key=dist.get)
        max_distance = dist[end_node]
        
        path = []
        current = end_node
        while current is not None:
            path.append(current)
            current = prev[current]
        path.reverse()
        
        return path, max_distance

class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self.dfs_cache = {}
        
    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        if start not in self.graph.components:
            return []
            
        visited = set([start])
        queue = deque([start])
        levels = []
        
        while queue:
            level_size = len(queue)
            current_level = []
            
            for _ in range(level_size):
                node = queue.popleft()
                for neighbor in self.graph.graph[node]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)
                        current_level.append(neighbor)
                        
            if current_level:
                levels.append(current_level)
                
        return levels
        
    def find_dependencies_dfs(self, start: str, use_cache: bool = True) -> Set[str]:
        if start not in self.graph.components:
            return set()
            
        if use_cache and start in self.dfs_cache:
            return self.dfs_cache[start]
            
        visited = set()
        stack = [start]
        
        while stack:
            node = stack.pop()
            for neighbor in self.graph.graph[node]:
                if neighbor not in visited and neighbor != start:
                    visited.add(neighbor)
                    stack.append(neighbor)
                    
        if use_cache:
            self.dfs_cache[start] = visited
            
        return visited

def visualize_graph(graph: DependencyGraph):
        
    G = nx.DiGraph()
    G.add_nodes_from(graph.components)
    
    for from_node in graph.graph:
        for to_node in graph.graph[from_node]:
            weight = graph.edge_weights.get((from_node, to_node), 1.0)
            G.add_edge(from_node, to_node, weight=weight)
                
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(10, 6))
    
    nx.draw_networkx_nodes(G, pos, node_size=1500, node_color='lightblue')
    nx.draw_networkx_edges(G, pos, arrowstyle='->', arrowsize=20, edge_color='gray', width=2)
    nx.draw_networkx_labels(G, pos, font_size=12, font_weight='bold')
    
    edge_labels = {(u, v): f"{d['weight']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=10)
    
    plt.axis('off')
    plt.tight_layout()
    plt.show()

def main():
    graph = DependencyGraph()
    
    dependencies = [
        ("A", "B", 2.0),
        ("A", "C", 1.5),
        ("B", "D", 3.0),
        ("C", "D", 2.5),
        ("C", "E", 1.0),
        ("E", "B", 0.5),
    ]
    
    for from_comp, to_comp, weight in dependencies:
        graph.add_dependency(from_comp, to_comp, weight)
    
    analyzer = DependencyAnalyzer(graph)
    
    print("Топологическая сортировка:")
    topo_order = graph.get_topological_order()
    print(topo_order if topo_order else "Обнаружен цикл")
    
    print("\nBFS для A:")
    bfs_deps = analyzer.find_dependencies_bfs("A")
    for level, deps in enumerate(bfs_deps, 1):
        print(f"Уровень {level}: {deps}")
    
    print("\nDFS для A:")
    dfs_deps = analyzer.find_dependencies_dfs("A")
    print(sorted(dfs_deps))
    
    print("\nКритический путь:")
    try:
        critical_path, total_time = graph.get_critical_path()
        print(f"Путь: {' -> '.join(critical_path)}")
        print(f"Время: {total_time}")
    except ValueError as e:
        print(e)
    
    visualize_graph(graph)

if __name__ == "__main__":
    main()