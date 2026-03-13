import networkx as nx
import matplotlib.pyplot as plt
from neo4j import GraphDatabase
import logging

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.driver = None
        self.logger = logging.getLogger('KnowledgeGraph')

    def connect_neo4j(self, uri, user, password):
        """Connect to Neo4j database."""
        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            self.logger.info("Connected to Neo4j.")
        except Exception as e:
            self.logger.error(f"Failed to connect to Neo4j: {e}")

    def close(self):
        if self.driver:
            self.driver.close()

    def add_node(self, node_id, labels=None, properties=None):
        """Add a node to the graph (NetworkX and Neo4j)."""
        if properties is None:
            properties = {}
        
        # Add to NetworkX
        self.graph.add_node(node_id, **properties)
        if labels:
            nx.set_node_attributes(self.graph, {node_id: labels}, 'labels')

        # Add to Neo4j
        if self.driver:
            with self.driver.session() as session:
                session.execute_write(self._create_neo4j_node, node_id, labels, properties)

    def add_edge(self, source, target, relationship, properties=None):
        """Add an edge to the graph (NetworkX and Neo4j)."""
        if properties is None:
            properties = {}

        # Add to NetworkX
        self.graph.add_edge(source, target, relationship=relationship, **properties)

        # Add to Neo4j
        if self.driver:
            with self.driver.session() as session:
                session.execute_write(self._create_neo4j_edge, source, target, relationship, properties)

    @staticmethod
    def _create_neo4j_node(tx, node_id, labels, properties):
        label_str = ""
        if labels:
            if isinstance(labels, list):
                label_str = ":" + ":".join(labels)
            else:
                label_str = f":{labels}"
        
        query = f"MERGE (n{label_str} {{id: $id}}) SET n += $props"
        tx.run(query, id=node_id, props=properties)

    @staticmethod
    def _create_neo4j_edge(tx, source, target, relationship, properties):
        query = (
            "MATCH (a {id: $source}), (b {id: $target}) "
            f"MERGE (a)-[r:{relationship}]->(b) "
            "SET r += $props"
        )
        tx.run(query, source=source, target=target, props=properties)

    def visualize(self, output_path="knowledge_graph.png"):
        """Visualize the graph using Matplotlib."""
        if self.graph.number_of_nodes() == 0:
            self.logger.warning("Graph is empty. Nothing to visualize.")
            return

        plt.figure(figsize=(12, 8))
        pos = nx.spring_layout(self.graph)
        nx.draw(
            self.graph, pos, 
            with_labels=True, 
            node_color='skyblue', 
            node_size=1500, 
            edge_color='gray', 
            arrows=True
        )
        edge_labels = nx.get_edge_attributes(self.graph, 'relationship')
        nx.draw_networkx_edge_labels(self.graph, pos, edge_labels=edge_labels)
        
        plt.title("Web Crawled Knowledge Graph")
        plt.savefig(output_path)
        plt.close()
        self.logger.info(f"Graph visualization saved to {output_path}")

