#!/bin/bash
# vllm 서버 시작 스크립트
# 별도 터미널에서 실행: bash start_vllm.sh

VLLM_ENV=/home/jinsu/miniconda3/envs/VLLM
CUDA_LIB=$VLLM_ENV/lib/python3.12/site-packages/nvidia/cu13/lib
LOG=/home/jinsu/VscodeProjects/NLP/vllm.log

export LD_LIBRARY_PATH=$CUDA_LIB:/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LIBRARY_PATH
export CUDA_HOME=$VLLM_ENV
export PATH=$VLLM_ENV/bin:$PATH

> "$LOG"  # 로그 초기화

trap 'echo "[$(date "+%Y-%m-%d %H:%M:%S")] vllm 서버 종료됨" | tee -a "$LOG"' EXIT

$VLLM_ENV/bin/vllm serve LGAI-EXAONE/EXAONE-Deep-32B \
  --host 0.0.0.0 \
  --port 8000 \
  --dtype bfloat16 \
  --max-model-len 8192 \
  --gpu-memory-utilization 0.85 \
  --trust-remote-code \
  2>&1 | tee "$LOG"
