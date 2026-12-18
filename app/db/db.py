from .client import mongo_client
from ..config import MONGO_DB

database = mongo_client[MONGO_DB]
