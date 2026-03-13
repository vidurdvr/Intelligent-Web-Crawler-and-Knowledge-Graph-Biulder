import scrapy
from crawler.scrapy_crawler.items import PageItem
from scrapy.spidermiddlewares.httperror import HttpError
from twisted.internet.error import DNSLookupError
from twisted.internet.error import TimeoutError, TCPTimedOutError

class KnowledgeSpider(scrapy.Spider):
    name = "knowledge_spider"
    allowed_domains = ["toscrape.com"]
    start_urls = ["http://books.toscrape.com/"]

    def __init__(self, graph_manager=None, *args, **kwargs):
        super(KnowledgeSpider, self).__init__(*args, **kwargs)
        self.graph_manager = graph_manager

    def parse(self, response):
        self.logger.info(f"Visiting: {response.url}")
        
        # Extract basic data
        page_item = PageItem()
        page_item['url'] = response.url
        page_item['title'] = response.css('title::text').get()
        
        links = []
        # Extract all links on the page (within the same domain)
        for href in response.css('a::attr(href)').getall():
            full_url = response.urljoin(href)
            links.append(full_url)
            # Yield request for next pages
            yield scrapy.Request(full_url, callback=self.parse, errback=self.errback_httpbin)
        
        page_item['links'] = links
        yield page_item

    def errback_httpbin(self, failure):
        # log all failures
        self.logger.error(repr(failure))

        if failure.check(HttpError):
            response = failure.value.response
            self.logger.error('HttpError on %s', response.url)
        elif failure.check(DNSLookupError):
            request = failure.request
            self.logger.error('DNSLookupError on %s', request.url)
        elif failure.check(TimeoutError, TCPTimedOutError):
            request = failure.request
            self.logger.error('TimeoutError on %s', request.url)
