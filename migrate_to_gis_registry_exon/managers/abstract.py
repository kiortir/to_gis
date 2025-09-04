from abc import ABC

import httpx

import sys
import logging

handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)


class AbstractManager(ABC):

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client
        self.logger = logging.getLogger(self.__class__.__name__ + "_logger")
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(handler)
