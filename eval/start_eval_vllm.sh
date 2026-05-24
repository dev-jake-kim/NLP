#!/bin/bash
# 평가용 vllm 서버 시작 스크립트
# 사용: bash eval/start_eval_vllm.sh [모델명]
# 예: bash eval/start_eval_vllm.sh LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct

MODEL=${1:-"Qwen/Qwen3.5-35B-A3B"}

VLLM_ENV=/home/jinsu/miniconda3/envs/VLLM
CUDA_LIB=$VLLM_ENV/lib/python3.12/site-packages/nvidia/cu13/lib
LOG=/home/jinsu/VscodeProjects/NLP/eval/output/eval_vllm.log

export LD_LIBRARY_PATH=$CUDA_LIB:/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export LIBRARY_PATH=/usr/lib/x86_64-linux-gnu:$LIBRARY_PATH
export CUDA_HOME=$VLLM_ENV
export PATH=$VLLM_ENV/bin:$PATH
export VLLM_MOE_BACKEND=TRITON

> "$LOG"  # 로그 초기화

echo "모델: $MODEL"
echo "로그: $LOG"

trap 'echo "[$(date "+%Y-%m-%d %H:%M:%S")] 평가 vllm 서버 종료됨" | tee -a "$LOG"' EXIT

$VLLM_ENV/bin/vllm serve "$MODEL" \
  --host 0.0.0.0 \
  --port 8000 \
  --dtype auto \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.85 \
  --trust-remote-code \
  --moe-backend triton \
  --max-num-seqs 256 \
  2>&1 | tee "$LOG"
