from itemadapter import ItemAdapter

class GraphBuilderPipeline:
    def __init__(self, graph_manager):
        self.graph_manager = graph_manager

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            graph_manager=crawler.settings.get('GRAPH_MANAGER')
        )

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        url = adapter.get('url')
        title = adapter.get('title')
        links = adapter.get('links')

        if not url:
            return item

        # Add current page as a node
        self.graph_manager.add_node(url, labels=['Page'], properties={'title': title or ""})

        # Add edges to all linked pages
        if links:
            for link in links:
                # Add target node (we might not know its title yet)
                self.graph_manager.add_node(link, labels=['Page'])
                # Add relationship
                self.graph_manager.add_edge(url, link, relationship='LINKS_TO')

        return item
