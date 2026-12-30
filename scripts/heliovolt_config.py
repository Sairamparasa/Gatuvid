from backend.src.app.rag.config import ParserOptions


PARSER_OPTIONS: dict[str, ParserOptions] = {
    "04_products/lumensense_datasheet.csv":
        ParserOptions(csv_group_by="sku"),

    "02_hr/org_chart.json":
        ParserOptions(json_record_key="departments"),

    "05_operations/office_locations.json":
        ParserOptions(json_record_key="offices"),

    "06_finance_sales/pricing_tiers.json":
        ParserOptions(json_record_key="tiers"),
}

DEFERRED_SOURCES = {
    "08_engineering/scanned_maintenance_log.pdf":
        "OCR support not implemented",
}