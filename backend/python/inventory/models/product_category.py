from mongoengine import DateTimeField, Document, StringField
from datetime import datetime


class ProductCategory(Document):
    title = StringField(required=True, unique=True, max_length=100)
    description = StringField()

    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collections": "product_categories",
        "indexes": ["title", "-updated_at"],
    }
