import random
from datetime import datetime

class CuratorAgent:
    def __init__(self, graph_manager):
        self.graph_manager = graph_manager
        self.exploration_log = []
    
    def decide_next_exploration(self):
        """The Curator decides what to explore next"""
        # Check if we have enough nodes to explore
        if len(self.graph_manager.graph.nodes) < 2:
            return self.random_exploration()
        
        graph_data = self.graph_manager.get_graph_data()
        
        # Strategy 1: Find under-explored nodes
        under_explored = self.graph_manager.find_under_explored_nodes(max_connections=3)
        
        if under_explored:
            # Pick from top under-explored nodes (not too many to choose from)
            focus_node = random.choice(under_explored[:min(3, len(under_explored))])
            node_info = self.graph_manager.get_node_info(focus_node)
            
            # Get this node's neighbors to understand context
            neighbors = list(self.graph_manager.graph.neighbors(focus_node))
            neighbor_names = [self.graph_manager.get_node_info(n).get('name', n) 
                            for n in neighbors if self.graph_manager.get_node_info(n)]
            
            exploration_plan = {
                "type": "deepen_connection",
                "focus_node": focus_node,
                "focus_node_name": node_info.get('name', focus_node) if node_info else focus_node,
                "existing_connections": neighbor_names,
                "reason": f"Node '{node_info.get('name', focus_node) if node_info else focus_node}' has only {len(neighbors)} connections and needs deeper exploration",
                "timestamp": datetime.now().isoformat()
            }
            
            self.exploration_log.append(exploration_plan)
            return exploration_plan
        
        # Strategy 2: If no under-explored nodes, look for bridge opportunities
        else:
            bridge_plan = self.find_bridge_opportunity()
            if bridge_plan:
                return bridge_plan
        
        # Fallback: random exploration
        return self.random_exploration()
    
    def find_bridge_opportunity(self):
        """Find opportunities to connect disconnected parts of the graph"""
        nodes = list(self.graph_manager.graph.nodes())
        if len(nodes) < 3:
            return None
            
        # Simple implementation - find two nodes that aren't connected
        nodes_by_connections = sorted(
            nodes,
            key=lambda x: len(list(self.graph_manager.graph.neighbors(x))),
            reverse=True
        )
        
        # Check top nodes for missing connections
        for i, node1 in enumerate(nodes_by_connections[:5]):
            for node2 in nodes_by_connections[i+1:6]:
                if (node1 != node2 and 
                    not self.graph_manager.graph.has_edge(node1, node2)):
                    node1_info = self.graph_manager.get_node_info(node1)
                    node2_info = self.graph_manager.get_node_info(node2)
                    
                    exploration_plan = {
                        "type": "create_bridge",
                        "node1": node1,
                        "node2": node2,
                        "node1_name": node1_info.get('name', node1) if node1_info else node1,
                        "node2_name": node2_info.get('name', node2) if node2_info else node2,
                        "reason": f"Connect '{node1_info.get('name', node1) if node1_info else node1}' and '{node2_info.get('name', node2) if node2_info else node2}' to create new insights",
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    self.exploration_log.append(exploration_plan)
                    return exploration_plan
        
        return None
    
    def random_exploration(self):
        """Fallback exploration strategy"""
        all_nodes = list(self.graph_manager.graph.nodes())
        if len(all_nodes) >= 2:
            node1, node2 = random.sample(all_nodes, 2)
            node1_info = self.graph_manager.get_node_info(node1)
            node2_info = self.graph_manager.get_node_info(node2)
            
            exploration_plan = {
                "type": "random_connection",
                "node1": node1,
                "node2": node2,
                "node1_name": node1_info.get('name', node1) if node1_info else node1,
                "node2_name": node2_info.get('name', node2) if node2_info else node2,
                "reason": f"Random exploration to connect '{node1_info.get('name', node1) if node1_info else node1}' and '{node2_info.get('name', node2) if node2_info else node2}'",
                "timestamp": datetime.now().isoformat()
            }
            
            self.exploration_log.append(exploration_plan)
            return exploration_plan
        
        # If we have very few nodes, just explore one node
        elif len(all_nodes) == 1:
            node = all_nodes[0]
            node_info = self.graph_manager.get_node_info(node)
            exploration_plan = {
                "type": "deepen_connection",
                "focus_node": node,
                "focus_node_name": node_info.get('name', node) if node_info else node,
                "existing_connections": [],
                "reason": f"Initial exploration of '{node_info.get('name', node) if node_info else node}'",
                "timestamp": datetime.now().isoformat()
            }
            return exploration_plan
        
        return None