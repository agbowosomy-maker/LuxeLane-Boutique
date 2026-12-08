
import os

from pathlib import Path

from decouple import config

from django.core.management.base import (
    BaseCommand,
    CommandError,
)

from apps.catalog.adapters.csv_bulk_adapter import CSVBulkAdapter
from apps.catalog.adapters.shopify_adapter import ShopifyAdapter
from apps.catalog.adapters.asos_adapter import ASOSAdapter
from apps.catalog.adapters.beauty_adapter import BeautyAdapter

from apps.catalog.services.currency import get_usd_to_ngn_rate
from apps.catalog.services.importer import import_products


class Command(BaseCommand):

    help = "Import and synchronise LuxeLane product catalogues."

    def add_arguments(self, parser):

        parser.add_argument(
            "--source",
            choices=[
                "csv",
                "shopify",
                "asos",
                "beauty",
                "all",
            ],
            default="csv",
            help="Catalogue source to synchronise."
        )

        parser.add_argument(
            "--file",
            type=str,
            help="Path to a CSV catalogue file."
        )

    def handle(self, *args, **options):

        source = options["source"]
        file_path = options["file"]

        adapters = []

        if source == "csv":

            if not file_path:
                raise CommandError(
                    "Provide a CSV file using --file."
                )

            path = Path(file_path)

            if not path.exists():
                raise CommandError(
                    f"CSV file does not exist: {path}"
                )

            if path.suffix.lower() != ".csv":
                raise CommandError(
                    "Only CSV files are supported."
                )

            if path.stat().st_size > 10 * 1024 * 1024:
                raise CommandError(
                    "CSV file exceeds the 10 MB import limit."
                )

            adapters.append(
                CSVBulkAdapter(path)
            )

        elif source == "shopify":

            domains = config(
                "SHOPIFY_STORE_DOMAINS",
                default=""
            )

            stores = [
                domain.strip()
                for domain in domains.split(",")
                if domain.strip()
            ]

            if not stores:
                raise CommandError(
                    "Configure SHOPIFY_STORE_DOMAINS first."
                )

            for domain in stores:

                if not domain.startswith("https://"):
                    domain = f"https://{domain}"

                adapters.append(
                    ShopifyAdapter(domain)
                )

        elif source == "asos":

            adapters.append(
                ASOSAdapter()
            )

        elif source == "beauty":

            adapters.append(
                BeautyAdapter()
            )

        elif source == "all":

            if file_path:
                path = Path(file_path)

                if not path.exists():
                    raise CommandError(
                        f"CSV file does not exist: {path}"
                    )

                adapters.append(
                    CSVBulkAdapter(path)
                )

            domains = config(
                "SHOPIFY_STORE_DOMAINS",
                default=""
            )

            for domain in [
                value.strip()
                for value in domains.split(",")
                if value.strip()
            ]:

                if not domain.startswith("https://"):
                    domain = f"https://{domain}"

                adapters.append(
                    ShopifyAdapter(domain)
                )

            if config("ASOS_API_ENDPOINT", default=""):
                adapters.append(ASOSAdapter())

            if config("BEAUTY_API_ENDPOINT", default=""):
                adapters.append(BeautyAdapter())

            if not adapters:
                raise CommandError(
                    "No catalogue sources are configured."
                )

        total_created = 0
        total_updated = 0
        total_failed = 0

        for adapter in adapters:

            self.stdout.write(
                self.style.NOTICE(
                    f"Starting {adapter.source_name} import..."
                )
            )

            try:

                records = adapter.fetch_products()

                if not records:
                    self.stdout.write(
                        self.style.WARNING(
                            "No products were returned."
                        )
                    )
                    continue

                needs_usd = any(
                    record.get("currency", "NGN").upper() == "USD"
                    for record in records
                )

                exchange_rate = (
                    get_usd_to_ngn_rate()
                    if needs_usd else None
                )

                results = import_products(
                    records,
                    exchange_rate=exchange_rate
                )

                total_created += results["created"]
                total_updated += results["updated"]
                total_failed += results["failed"]

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created: {results['created']} | "
                        f"Updated: {results['updated']} | "
                        f"Failed: {results['failed']}"
                    )
                )

                for error in results["errors"]:

                    self.stderr.write(
                        self.style.ERROR(
                            f"Row {error['row']}: {error['error']}"
                        )
                    )

            except Exception as exc:

                total_failed += 1

                self.stderr.write(
                    self.style.ERROR(
                        f"{adapter.source_name} import failed: {exc}"
                    )
                )

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS("Catalogue synchronisation finished.")
        )

        self.stdout.write(
            f"Total created: {total_created}"
        )

        self.stdout.write(
            f"Total updated: {total_updated}"
        )

        self.stdout.write(
            f"Total failed: {total_failed}"
        )
