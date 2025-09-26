export CUDA_VISIBLE_DEVICES=4
nohup python ./main/api.py --model_path /mnt/share/.xinference/gemma-3-12b-it-bnb-4bit > api.log 2>&1 &