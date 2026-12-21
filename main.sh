#!/bin/bash

python3 src/main.py --preview &&
    exec python3 -m http.server 8888 --bind 127.0.0.1 --directory .preview-site
