#!/bin/sh

python /opt/plantagenet/plantagenet.py --create-db

if [ -z "$PLANTAGENET_SECRET_KEY" ]; then
    echo "Error: PLANTAGENET_SECRET_KEY is not set, so session cookies" >&2
    echo "would be signed with the built-in default and be forgeable." >&2
    exit 1
fi

gunicorn -b $PLANTAGENET_HOST:$PLANTAGENET_PORT plantagenet:app
