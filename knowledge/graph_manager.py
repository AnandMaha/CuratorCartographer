import json
import networkx as nx
import os
from datetime import datetime

class KnowledgeGraphManager:
    def __init__(self, graph_file="knowledge/knowledge_graph.json"):
        self.graph_file = graph_file
        self.graph = nx.Graph()
        
        # Ensure knowledge directory exists
        os.makedirs(os.path.dirname(self.graph_file), exist_ok=True)
        
        self.load_graph()
        
        # Initial seed if graph is empty
        if len(self.graph.nodes) == 0:
            print("Initializing seed knowledge...")
            self.initialize_seed_knowledge()
    
    def initialize_seed_knowledge(self):
        """Initialize with some starting knowledge"""
        seed_nodes = [
            {"id": "artificial_intelligence", "name": "Artificial Intelligence", "type": "concept"},
            {"id": "machine_learning", "name": "Machine Learning", "type": "concept"},
            {"id": "neural_networks", "name": "Neural Networks", "type": "concept"},
            {"id": "philosophy", "name": "Philosophy", "type": "concept"},
            {"id": "ethics", "name": "Ethics", "type": "concept"},
            {"id": "science", "name": "Science", "type": "concept"},
            {"id": "technology", "name": "Technology", "type": "concept"},
            {"id": "innovation", "name": "Innovation", "type": "concept"}
        ]
        
        for node in seed_nodes:
            self.add_node(node["id"], node["name"], node["type"])
        
        # Add some initial connections
        self.add_connection("artificial_intelligence", "machine_learning", "is_parent_field_of")
        self.add_connection("machine_learning", "neural_networks", "uses_technique")
        self.add_connection("artificial_intelligence", "ethics", "raises_questions_about")
        self.add_connection("ethics", "philosophy", "is_branch_of")
        self.add_connection("science", "technology", "enables")
        self.add_connection("technology", "innovation", "drives")
        self.add_connection("artificial_intelligence", "science", "is_field_of")
        self.add_connection("artificial_intelligence", "technology", "advances")
        
        self.save_graph()
        print(f"Seed knowledge initialized with {len(self.graph.nodes)} nodes and {len(self.graph.edges)} edges")
    
    def add_node(self, node_id, name, node_type="concept"):
        """Add a node to the graph"""
        self.graph.add_node(node_id, 
                           name=name, 
                           type=node_type, 
                           created_at=datetime.now().isoformat())
        return node_id
    
    def add_connection(self, node1, node2, relationship, strength=1.0):
        """Add a connection between two nodes"""
        if node1 in self.graph and node2 in self.graph:
            self.graph.add_edge(node1, node2, 
                              relationship=relationship,
                              strength=strength,
                              created_at=datetime.now().isoformat())
            return True
        return False
    
    def find_under_explored_nodes(self, max_connections=2):
        """Find nodes with few connections that might be worth exploring"""
        under_explored = []
        for node in self.graph.nodes():
            connections = len(list(self.graph.neighbors(node)))
            if 1 <= connections <= max_connections:
                under_explored.append((node, connections))
        
        # Sort by number of connections (fewest first)
        under_explored.sort(key=lambda x: x[1])
        return [node[0] for node in under_explored]
    
    def get_node_info(self, node_id):
        """Get information about a node"""
        if node_id in self.graph.nodes:
            return self.graph.nodes[node_id]
        return None
    
    def get_graph_data(self):
        """Convert graph to format suitable for visualization"""
        nodes = []
        edges = []
        
        for node_id in self.graph.nodes():
            node_data = self.graph.nodes[node_id]
            nodes.append({
                "id": node_id,
                "label": node_data.get("name", node_id),
                "type": node_data.get("type", "concept"),
                "connections": len(list(self.graph.neighbors(node_id)))
            })
        
        for edge in self.graph.edges():
            edge_data = self.graph.edges[edge]
            edges.append({
                "from": edge[0],
                "to": edge[1],
                "label": edge_data.get("relationship", "related_to"),
                "strength": edge_data.get("strength", 1.0)
            })
        
        return {"nodes": nodes, "edges": edges}
    
    def save_graph(self):
        """Save graph to JSON file"""
        try:
            graph_data = {
                "nodes": {node: dict(self.graph.nodes[node]) for node in self.graph.nodes()},
                "edges": [{"from": u, "to": v, **dict(self.graph.edges[u, v])} 
                         for u, v in self.graph.edges()]
            }
            
            with open(self.graph_file, 'w', encoding='utf-8') as f:
                json.dump(graph_data, f, indent=2, ensure_ascii=False)
            
            print(f"Graph saved: {len(self.graph.nodes)} nodes, {len(self.graph.edges)} edges")
            return True
        except Exception as e:
            print(f"Error saving graph: {e}")
            return False
    
    def load_graph(self):
        """Load graph from JSON file"""
        if not os.path.exists(self.graph_file):
            print(f"Graph file {self.graph_file} does not exist. Starting with empty graph.")
            return
        
        try:
            with open(self.graph_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    print("Graph file is empty. Starting with empty graph.")
                    return
                
                graph_data = json.loads(content)
            
            self.graph = nx.Graph()
            
            # Add nodes
            for node_id, node_data in graph_data.get("nodes", {}).items():
                self.graph.add_node(node_id, **node_data)
            
            # Add edges
            for edge_data in graph_data.get("edges", []):
                self.graph.add_edge(edge_data["from"], edge_data["to"], 
                                  **{k: v for k, v in edge_data.items() 
                                     if k not in ['from', 'to']})
            
            print(f"Graph loaded: {len(self.graph.nodes)} nodes, {len(self.graph.edges)} edges")
            
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON from {self.graph_file}: {e}")
            print("Starting with empty graph. The file will be recreated on save.")
            self.graph = nx.Graph()
        except Exception as e:
            print(f"Error loading graph: {e}")
            self.graph = nx.Graph()