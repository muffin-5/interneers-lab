## Week 4 Additions

### ProductCategory
- CRUD APIs for categories with fields: `title`, `description`
- API to fetch products by category:
  - `GET /api/categories/<category_id>/products/`

### Beyond CRUD
- Assign category to product:
  - `POST /api/products/<product_id>/assign-category/`
  - body: `{ "category_id": "<id>" }`
- Remove category from product:
  - `DELETE /api/products/<product_id>/remove-category/`

### Advanced Validation
- `brand` is now mandatory for product create/update.
- Legacy products can be backfilled with:
  - `python manage.py backfill_product_brand`

### Bulk CSV Upload
- Endpoint: `POST /api/products/bulk-upload-csv/`
- multipart key: `file`
- Required CSV headers:
  - `name,description,price,brand,quantity,category`
- Returns created count + failed row details.

### Upskilling Mapping
- Relations: Product ↔ ProductCategory (reference model)
- Advanced API patterns: category nested fetch + filtering/sorting/pagination
- Beyond CRUD: assign/remove category + bulk CSV ingestion
- Validation/error handling: stronger serializer/repository validation and structured errors

### Regression Test Helper
- Run targeted tests for changed files:
  - `python scripts/run_changed_tests.py`
  - `python scripts/run_changed_tests.py inventory/services/product_service.py`
- The helper maps common inventory code paths to the most relevant Django test labels.
- If a change is broad or unknown, it falls back to the full `inventory.tests` suite.

### Parameterized Unit Tests
- Added parameterized serializer unit tests using `subTest()`.
- These tests cover multiple valid and invalid payloads in one test method.