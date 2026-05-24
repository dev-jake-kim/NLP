#!/bin/bash
REMOTE="jinsu@infolab:/home/jinsu/PycharmProjects/NLPInference/Ragdata"

ssh jinsu@infolab "mkdir -p /home/jinsu/PycharmProjects/NLPInference/Ragdata"

scp data/knowledge/enriched.jsonl \
    eval/output/questions_raw.jsonl \
    eval/output/questions_evaluated.jsonl \
    "$REMOTE/"
