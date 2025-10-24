import requests
from utils.web_search import WebSearcher
from utils.image_search import ImageSearcher
import re
import time

class CartographerAgent:
    def __init__(self, graph_manager):
        self.graph_manager = graph_manager
        self.web_searcher = WebSearcher()
        self.image_searcher = ImageSearcher()
        self.action_log = []
    
    def execute_exploration(self, exploration_plan):
        """Execute the Curator's exploration plan"""
        print(f"Cartographer executing: {exploration_plan['reason']}")
        
        # Add delay to be respectful to APIs
        time.sleep(2)
        
        if exploration_plan["type"] == "deepen_connection":
            return self.deepen_connection(exploration_plan)
        elif exploration_plan["type"] == "create_bridge":
            return self.create_bridge(exploration_plan)
        elif exploration_plan["type"] == "random_connection":
            return self.create_bridge(exploration_plan)
        
        return None
    
    def deepen_connection(self, plan):
        """Deepen connections around a specific node"""
        focus_node = plan["focus_node"]
        focus_name = plan["focus_node_name"]
        
        # Search for more information about this concept
        search_query = f"{focus_name} connections relationships related concepts"
        search_results = self.web_searcher.search(search_query)
        
        new_connections = []
        summary = f"Exploring '{focus_name}' and its potential connections.\n\n"
        
        if search_results:
            for result in search_results[:2]:  # Use fewer results to be faster
                text = result.get('body', '')
                summary += f"From: {result.get('title', 'Unknown')}\n"
                summary += f"{text[:150]}...\n\n"
                
                # Extract potential new concepts
                existing_nodes = set(self.graph_manager.graph.nodes())
                new_concepts = self.web_searcher.extract_key_concepts(text, existing_nodes)
                
                for concept in new_concepts[:3]:  # Limit new connections
                    # Create normalized node ID
                    node_id = concept.lower().replace(' ', '_')
                    
                    # Create new node and connect it
                    if node_id not in self.graph_manager.graph.nodes():
                        self.graph_manager.add_node(node_id, concept.title())
                    
                    relationship = self.infer_relationship(focus_name, concept)
                    if self.graph_manager.add_connection(focus_node, node_id, relationship):
                        new_connections.append({
                            "new_node": node_id,
                            "relationship": relationship
                        })
        else:
            summary = f"No new information found for '{focus_name}'. Consider manual exploration."
        
        # Find an image for the focus concept
        images = self.image_searcher.search_wikimedia(focus_name) or self.image_searcher.search_simple(focus_name)
        image_info = images[0] if images else None
        
        result = {
            "action": "deepen_connection",
            "focus_node": focus_node,
            "new_connections": new_connections,
            "summary": summary,
            "image": image_info,
            "search_query": search_query,
            "timestamp": time.time()
        }
        
        self.graph_manager.save_graph()
        self.action_log.append(result)
        return result
    
    def create_bridge(self, plan):
        """Create a connection between two existing nodes"""
        node1 = plan["node1"]
        node2 = plan["node2"]
        node1_name = plan["node1_name"]
        node2_name = plan["node2_name"]
        
        # Search for relationship between these two concepts
        search_query = f"relationship between {node1_name} and {node2_name}"
        search_results = self.web_searcher.search(search_query)
        
        summary = f"Exploring connection between '{node1_name}' and '{node2_name}'.\n\n"
        relationship = "related_to"
        
        if search_results:
            for result in search_results[:2]:
                text = result.get('body', '')
                summary += f"From: {result.get('title', 'Unknown')}\n"
                summary += f"{text[:200]}...\n\n"
                
                # Try to infer relationship from text
                inferred_rel = self.infer_specific_relationship(node1_name, node2_name, text)
                if inferred_rel and inferred_rel != "related_to":
                    relationship = inferred_rel
                    break
        else:
            summary = f"No specific information found about relationship between {node1_name} and {node2_name}."
        
        # Create the connection
        connection_made = self.graph_manager.add_connection(node1, node2, relationship)
        
        # Find an image that represents this connection
        connection_images = self.image_searcher.search_wikimedia(f"{node1_name} {node2_name}") or self.image_searcher.search_simple(f"{node1_name} and {node2_name}")
        image_info = connection_images[0] if connection_images else None
        
        result = {
            "action": "create_bridge",
            "node1": node1,
            "node2": node2,
            "relationship": relationship,
            "connection_made": connection_made,
            "summary": summary,
            "image": image_info,
            "search_query": search_query,
            "timestamp": time.time()
        }
        
        self.graph_manager.save_graph()
        self.action_log.append(result)
        return result
    
    def infer_relationship(self, concept1, concept2):
        """Infer relationship type between two concepts"""
        relationships = [
            "is_type_of", "uses", "related_to", "influences", 
            "is_part_of", "contrasts_with", "enables", "depends_on"
        ]
        return "related_to"
    
    def infer_specific_relationship(self, concept1, concept2, text):
        """Infer specific relationship from text"""
        text_lower = text.lower()
        concept1_lower = concept1.lower()
        concept2_lower = concept2.lower()
        
        relationship_keywords = {
            "influences": ["influence", "inspire", "affect", "impact"],
            "uses": ["use", "utilize", "employ", "apply"],
            "is_type_of": ["type of", "kind of", "category of", "form of"],
            "is_part_of": ["part of", "component of", "element of"],
            "contrasts_with": ["contrast", "opposite", "difference", "versus"],
            "enables": ["enable", "allow", "permit", "facilitate"],
            "depends_on": ["depend", "rely", "require", "need"]
        }
        
        for relationship, keywords in relationship_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return relationship
        
        return "related_to"