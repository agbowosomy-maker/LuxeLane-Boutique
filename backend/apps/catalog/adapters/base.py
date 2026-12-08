from abc import ABC, abstractmethod


class BaseCatalogAdapter(ABC):
    """
    Base interface for all catalogue data providers.

    Every adapter must return a list of normalised product dictionaries.
    """

    source_name = None

    @abstractmethod
    def fetch_products(self):
        """
        Retrieve products from the external source.

        Returns:
            list[dict]: Normalised product records.
        """
        raise NotImplementedError