#!/bin/sh
cd "$(dirname "$0")" && swiftc -O evict.swift -o evict && echo "evict ok"
