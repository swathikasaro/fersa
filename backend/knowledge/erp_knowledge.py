import json
import re
from pathlib import Path
from difflib import SequenceMatcher

DATA_DIR = Path(__file__).resolve().parent.parent / "mock_data"

CUSTOMERS = []
PRODUCTS = []
VENDORS = []

_customers_by_id = {}
_customers_by_name = {}
_customers_by_alias = {}
_customer_names = []

_products_by_id = {}
_products_by_name = {}
_products_by_alias = {}
_product_names = []

_vendors_by_id = {}
_vendors_by_name = {}
_vendors_by_alias = {}
_vendor_names = []

CONFIDENCE_THRESHOLD = 0.65
AMBIGUITY_GAP = 0.05


def _normalize_id(text: str) -> str:
    match = re.match(r'([a-zA-Z]+)[^a-zA-Z0-9]*(\d+)', text)
    if match:
        prefix = match.group(1).upper()
        number = match.group(2).zfill(3)
        return f"{prefix}{number}"
    return re.sub(r'[^a-zA-Z0-9]', '', text).upper()


def _build_metadata(entity, collection: str) -> dict:
    if collection == "customers":
        return {
            "erp_id": entity["CustomerAccount"],
            "name": entity["OrganizationName"],
            "aliases": f"|{'|'.join(entity.get('aliases', []))}|",
        }
    elif collection == "products":
        return {
            "erp_id": entity["ItemNumber"],
            "name": entity["SearchName"],
            "price": float(entity.get("SalesPrice", 0.0)),
            "aliases": f"|{'|'.join(entity.get('aliases', []))}|",
        }
    elif collection == "vendors":
        return {
            "erp_id": entity["VendorAccountNumber"],
            "name": entity["VendorName"],
            "aliases": f"|{'|'.join(entity.get('aliases', []))}|",
        }
    return {}


def _get_entity_id(entity, collection: str) -> str:
    if collection == "customers":
        return entity["CustomerAccount"]
    elif collection == "products":
        return entity["ItemNumber"]
    elif collection == "vendors":
        return entity["VendorAccountNumber"]
    return ""


def _build_index(collection: str):
    if collection == "customers":
        return _customers_by_id, _customers_by_name, _customers_by_alias, _customer_names, CUSTOMERS
    elif collection == "products":
        return _products_by_id, _products_by_name, _products_by_alias, _product_names, PRODUCTS
    elif collection == "vendors":
        return _vendors_by_id, _vendors_by_name, _vendors_by_alias, _vendor_names, VENDORS
    return {}, {}, {}, [], []


def _load_data():
    global CUSTOMERS, PRODUCTS, VENDORS
    try:
        with open(DATA_DIR / "customers.json") as f:
            CUSTOMERS = json.load(f)
        with open(DATA_DIR / "products.json") as f:
            PRODUCTS = json.load(f)
        with open(DATA_DIR / "vendors.json") as f:
            VENDORS = json.load(f)
    except Exception as e:
        print(f"WARNING: Could not load mock data: {e}")
        return

    for c in CUSTOMERS:
        cid = c["CustomerAccount"]
        name = c["OrganizationName"]
        _customers_by_id[_normalize_id(cid)] = c
        _customers_by_name[name.lower()] = c
        for alias in c.get("aliases", []):
            _customers_by_alias[alias.lower()] = c
        _customer_names.append(name)

    for p in PRODUCTS:
        pid = p["ItemNumber"]
        name = p["SearchName"]
        _products_by_id[_normalize_id(pid)] = p
        _products_by_name[name.lower()] = p
        for alias in p.get("aliases", []):
            _products_by_alias[alias.lower()] = p
        _product_names.append(name)

    for v in VENDORS:
        vid = v["VendorAccountNumber"]
        name = v["VendorName"]
        _vendors_by_id[_normalize_id(vid)] = v
        _vendors_by_name[name.lower()] = v
        for alias in v.get("aliases", []):
            _vendors_by_alias[alias.lower()] = v
        _vendor_names.append(name)

    print(f"Knowledge base loaded: {len(CUSTOMERS)} customers, {len(PRODUCTS)} products, {len(VENDORS)} vendors")


_load_data()


def _fuzzy_match(query: str, choices: list, cutoff: float = 0.6, limit: int = 3) -> list:
    scored = []
    query_lower = query.lower()
    for choice in choices:
        score = SequenceMatcher(None, query_lower, choice.lower()).ratio()
        if score >= cutoff:
            scored.append((choice, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:limit]


def resolve_entity(collection_name: str, query_text: str) -> dict:
    if not isinstance(query_text, str):
        return {"status": "not_found"}

    by_id, by_name, by_alias, names, raw_list = _build_index(collection_name)

    query = query_text.strip()
    if not query:
        return {"status": "not_found"}

    normalized_query = _normalize_id(query)

    if normalized_query in by_id:
        entity = by_id[normalized_query]
        return {
            "status": "resolved",
            "entity": _build_metadata(entity, collection_name),
            "id": _get_entity_id(entity, collection_name),
            "confidence": 1.0,
        }

    query_lower = query.lower()

    if query_lower in by_name:
        entity = by_name[query_lower]
        return {
            "status": "resolved",
            "entity": _build_metadata(entity, collection_name),
            "id": _get_entity_id(entity, collection_name),
            "confidence": 1.0,
        }

    if query_lower in by_alias:
        entity = by_alias[query_lower]
        return {
            "status": "resolved",
            "entity": _build_metadata(entity, collection_name),
            "id": _get_entity_id(entity, collection_name),
            "confidence": 1.0,
        }

    for name_lower, entity in by_name.items():
        if name_lower.startswith(query_lower):
            return {
                "status": "resolved",
                "entity": _build_metadata(entity, collection_name),
                "id": _get_entity_id(entity, collection_name),
                "confidence": 0.95,
            }

    if query_lower.endswith("s"):
        singular = query_lower[:-1]
        if singular in by_name:
            entity = by_name[singular]
            return {
                "status": "resolved",
                "entity": _build_metadata(entity, collection_name),
                "id": _get_entity_id(entity, collection_name),
                "confidence": 0.9,
            }
        if singular in by_alias:
            entity = by_alias[singular]
            return {
                "status": "resolved",
                "entity": _build_metadata(entity, collection_name),
                "id": _get_entity_id(entity, collection_name),
                "confidence": 0.9,
            }

    matches = _fuzzy_match(query, names, cutoff=0.6, limit=3)
    if matches:
        top_name, top_score = matches[0]
        top_score_normalized = top_score / 100.0

        top_entity = by_name.get(top_name.lower())
        if not top_entity:
            return {"status": "not_found"}

        if top_score_normalized < CONFIDENCE_THRESHOLD:
            return {
                "status": "not_found",
                "best_guess": _build_metadata(top_entity, collection_name),
                "id": _get_entity_id(top_entity, collection_name),
                "confidence": top_score_normalized,
            }

        if len(matches) > 1:
            second_score = matches[1][1] / 100.0
            if (top_score_normalized - second_score) < AMBIGUITY_GAP:
                second_entity = by_name.get(matches[1][0].lower())
                candidates = [_build_metadata(top_entity, collection_name)]
                ids = [_get_entity_id(top_entity, collection_name)]
                scores = [top_score_normalized]
                if second_entity:
                    candidates.append(_build_metadata(second_entity, collection_name))
                    ids.append(_get_entity_id(second_entity, collection_name))
                    scores.append(second_score)
                return {
                    "status": "ambiguous",
                    "candidates": candidates,
                    "ids": ids,
                    "scores": scores,
                }

        return {
            "status": "resolved",
            "entity": _build_metadata(top_entity, collection_name),
            "id": _get_entity_id(top_entity, collection_name),
            "confidence": top_score_normalized,
        }

    return {"status": "not_found"}


def list_all_entity_names(collection_name: str) -> list:
    if collection_name == "customers":
        return list(_customers_by_name.keys())
    elif collection_name == "products":
        return list(_products_by_name.keys())
    elif collection_name == "vendors":
        return list(_vendors_by_name.keys())
    return []


def initialize_knowledge(data_dir: str = None):
    print("Knowledge base is already loaded in memory. ChromaDB removed.")
