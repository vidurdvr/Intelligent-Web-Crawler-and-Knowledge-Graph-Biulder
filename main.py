import os
import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from twisted.internet import reactor
import threading
import time

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from graph_builder.graph_manager import KnowledgeGraph
from crawler.scrapy_crawler.spiders.knowledge_spider import KnowledgeSpider

def run_spider(graph_manager):
    """
    Run the Scrapy spider.
    """
    print("Starting Crawler...")
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'FEEDS': {
            'items.json': {'format': 'json', 'overwrite': True},
        },
        'ITEM_PIPELINES': {
            'crawler.scrapy_crawler.pipelines.GraphBuilderPipeline': 300,
        },
        'LOG_LEVEL': 'INFO',
        'GRAPH_MANAGER': graph_manager  # Pass graph manager to spider/pipeline
    })

    process.crawl(KnowledgeSpider, graph_manager=graph_manager)
    process.start()

def main():
    print("Initializing Knowledge Graph...")
    graph = KnowledgeGraph()
    
    # Optional connection to Neo4J - user can configure this
    # graph.connect_neo4j("bolt://localhost:7687", "neo4j", "password")

    # Run the crawler
    # Scrapy runs in the main thread as it uses Twisted reactor
    try:
        run_spider(graph)
    except Exception as e:
        print(f"Error running crawler: {e}")

    print("Crawling complete.")
    
    # Visualize the graph
    print("Generating Knowledge Graph visualization...")
    graph.visualize("knowledge_graph.png")
    
    # Print stats
    print(f"Nodes: {graph.graph.number_of_nodes()}")
    print(f"Edges: {graph.graph.number_of_edges()}")

if __name__ == "__main__":
    main()
