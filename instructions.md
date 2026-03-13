# Intelligent Web Crawler & Knowledge Graph Builder

This project crawls a website, extracts links, and builds a knowledge graph using NetworkX and optionally Neo4j.

## Prerequisites

1.  Python 3.8+
2.  (Optional) Neo4j Database running locally

## Installation

1.  Install the required Python packages (already done via agent, or run manually):

    ```bash
    pip install -r requirements.txt
    ```

    *Note: The user has opted to install other dependencies manually.*

## Usage

1.  Run the main script:

    ```bash
    python main.py
    ```

    This will start the crawler on `http://books.toscrape.com/` (default), build the graph, and generate a visualization image `knowledge_graph.png`.

## Configuration

-   **Target Website**: Modify `start_urls` in `crawler/scrapy_crawler/spiders/knowledge_spider.py`.
-   **Neo4j Connection**: Uncomment and configure the `graph.connect_neo4j` line in `main.py` with your Neo4j credentials.

## Output

-   `items.json`: Contains the raw crawled data.
-   `knowledge_graph.png`: Visual representation of the link structure.
