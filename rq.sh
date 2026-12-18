#!/bin/bash

rq worker --with-scheduler --url "${REDIS_URL:-redis://valkey:6379}"
