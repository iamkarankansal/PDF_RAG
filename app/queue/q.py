from redis import Redis
from rq import Queue
from ..config import REDIS_URL

redis_connection = Redis.from_url(REDIS_URL)

q = Queue(connection=redis_connection)
