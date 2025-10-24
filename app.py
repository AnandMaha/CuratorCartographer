import streamlit as st
import plotly.graph_objects as go
import networkx as nx
import time
import json
from datetime import datetime
import numpy as np

from knowledge.graph_manager import KnowledgeGraphManager
from agents.curator import CuratorAgent
from agents.cartographer import CartographerAgent

class CuratorCartographerApp:
    def __init__(self):
        self.graph_manager = KnowledgeGraphManager()
        self.curator = CuratorAgent(self.graph_manager)
        self.cartographer = CartographerAgent(self.graph_manager)
        self.is_running = False
        
    def setup_streamlit_app(self):
        st.set_page_config(
            page_title="The Curator & The Cartographer",
            page_icon="🧠",
            layout="wide"
        )
        
        st.title("🧠 The Curator & The Cartographer")
        st.markdown("An autonomous AI system that explores knowledge and builds connections")
        
        # Sidebar for controls
        with st.sidebar:
            st.header("Controls")
            
            if st.button("Start Autonomous Exploration" if not self.is_running else "Stop Exploration"):
                self.is_running = not self.is_running
                st.rerun()
            
            if st.button("Run Single Exploration Cycle"):
                self.run_single_cycle()
                st.rerun()
            
            if st.button("Reset Knowledge Graph"):
                self.graph_manager.initialize_seed_knowledge()
                st.rerun()
            
            st.markdown("---")
            st.header("Statistics")
            graph_data = self.graph_manager.get_graph_data()
            st.metric("Concepts", len(graph_data["nodes"]))
            st.metric("Connections", len(graph_data["edges"]))
            
            if self.curator.exploration_log:
                st.metric("Explorations", len(self.curator.exploration_log))
            
            st.markdown("---")
            st.header("Status")
            if self.is_running:
                st.success("🟢 Autonomous exploration running")
                st.info("Next cycle in 15 seconds...")
            else:
                st.info("⏸️ Exploration paused")
        
        # Main content area
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Knowledge Map")
            self.render_knowledge_graph()
        
        with col2:
            st.subheader("Recent Activity")
            self.render_recent_activity()
        
        # Auto-refresh when running
        if self.is_running:
            time.sleep(15)  # Wait 15 seconds between cycles
            self.run_single_cycle()
            st.rerun()
    
    def render_knowledge_graph(self):
        """Render the interactive knowledge graph"""
        graph_data = self.graph_manager.get_graph_data()
        
        if not graph_data["nodes"]:
            st.info("No knowledge graph data yet. Click 'Run Single Exploration Cycle' to start!")
            return
        
        # Create networkx graph for layout
        G = nx.Graph()
        for node in graph_data["nodes"]:
            G.add_node(node["id"])
        for edge in graph_data["edges"]:
            G.add_edge(edge["from"], edge["to"])
        
        # Use spring layout
        try:
            pos = nx.spring_layout(G, k=1, iterations=50)
        except:
            # Fallback layout if spring layout fails
            pos = {}
            for i, node in enumerate(graph_data["nodes"]):
                angle = 2 * np.pi * i / len(graph_data["nodes"])
                pos[node["id"]] = [np.cos(angle), np.sin(angle)]
        
        # Create edge traces
        edge_x = []
        edge_y = []
        for edge in graph_data["edges"]:
            x0, y0 = pos[edge["from"]]
            x1, y1 = pos[edge["to"]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=1, color='#888'),
            hoverinfo='none',
            mode='lines')
        
        # Create node traces
        node_x = []
        node_y = []
        node_text = []
        node_size = []
        
        for node in graph_data["nodes"]:
            x, y = pos[node["id"]]
            node_x.append(x)
            node_y.append(y)
            connections = len([e for e in graph_data["edges"] 
                             if e["from"] == node["id"] or e["to"] == node["id"]])
            node_text.append(f"{node['label']}<br>Connections: {connections}")
            node_size.append(10 + min(connections * 2, 20))  # Size based on connections
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[node["label"] for node in graph_data["nodes"]],
            textposition="middle center",
            marker=dict(
                size=node_size,
                color='lightblue',
                line=dict(width=2, color='darkblue')
            ))
        
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20, l=5, r=5, t=40),
                           annotations=[dict(
                               text="Interactive Knowledge Graph - Zoom and pan to explore",
                               showarrow=False,
                               xref="paper", yref="paper",
                               x=0.005, y=-0.002)],
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           height=600))
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_recent_activity(self):
        """Display recent exploration activity"""
        if not self.cartographer.action_log:
            st.info("No recent activity. Run an exploration cycle to see results here!")
            return
        
        # Show last 5 actions
        recent_actions = sorted(self.cartographer.action_log, key=lambda x: x.get('timestamp', 0), reverse=True)[:5]
        
        for action in recent_actions:
            timestamp = datetime.fromtimestamp(action.get('timestamp', time.time())).strftime('%H:%M:%S')
            
            with st.expander(f"{action['action'].replace('_', ' ').title()} - {timestamp}"):
                if action["action"] == "deepen_connection":
                    st.write(f"**Focus:** {action.get('focus_node', 'Unknown')}")
                    if action.get("new_connections"):
                        st.write("**New connections:**")
                        for conn in action["new_connections"]:
                            st.write(f"- {conn['new_node']} ({conn['relationship']})")
                    else:
                        st.write("No new connections made")
                
                elif action["action"] == "create_bridge":
                    st.write(f"**Connected:** {action.get('node1', 'Unknown')} ↔ {action.get('node2', 'Unknown')}")
                    st.write(f"**Relationship:** {action.get('relationship', 'Unknown')}")
                    st.write(f"**Success:** {action.get('connection_made', False)}")
                
                if action.get("summary"):
                    st.write("**Summary:**")
                    st.text(action["summary"][:300] + "..." if len(action["summary"]) > 300 else action["summary"])
                
                if action.get("image"):
                    st.image(action["image"]["url"], 
                            caption=action["image"]["title"][:50], 
                            width=150)
                
                if action.get("search_query"):
                    st.write(f"**Search:** `{action['search_query']}`")
    
    def run_single_cycle(self):
        """Run one complete exploration cycle"""
        try:
            # Curator decides what to explore
            exploration_plan = self.curator.decide_next_exploration()
            
            if exploration_plan:
                # Cartographer executes the plan
                result = self.cartographer.execute_exploration(exploration_plan)
                
                if result:
                    st.sidebar.success(f"✅ Exploration completed!")
                else:
                    st.sidebar.warning("⚠️ Exploration completed with no results")
            else:
                st.sidebar.error("❌ No exploration plan could be generated")
        except Exception as e:
            st.sidebar.error(f"❌ Error during exploration: {str(e)}")

def main():
    app = CuratorCartographerApp()
    app.setup_streamlit_app()

if __name__ == "__main__":
    main()