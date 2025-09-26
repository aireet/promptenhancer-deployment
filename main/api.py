from fastapi import FastAPI, File, UploadFile, Response, HTTPException, Form
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from PIL import Image
import numpy as np
import torch
import requests
import time
import os
import time
import uvicorn
import logging
from logging.handlers import RotatingFileHandler
import argparse
import re
import io
import tempfile
from io import BytesIO
from transformers import AutoModelForCausalLM, AutoTokenizer

# BLAS库检测和优化 - AMD CPU特化
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"OpenMP threads: {torch.get_num_threads()}")

# 检测BLAS后端
try:
    import numpy as np
    # 正确的numpy配置检测方法
    print(f"NumPy version: {np.__version__}")
    # 检查是否有show方法
    if hasattr(np, 'show_config'):
        np.show_config()
    elif hasattr(np, '__config__'):
        print("NumPy BLAS backend detected")
except Exception as e:
    print(f"Could not detect BLAS backend: {e}")

# 优化设置适合AMD CPU
if hasattr(torch.backends, 'mkl'):
    if torch.backends.mkl.is_available():
        # 在AMD上禁用MKL以避免性能降级
        torch.backends.mkl.enabled = False
        print("MKL disabled for AMD CPU performance")
else:
    print("Using OpenBLAS - optimal for AMD")
    
parser = argparse.ArgumentParser(description="FastAPI with dynamic model path")
parser.add_argument('--model_path', type=str, default='/mnt/share/.xinference/HunyuanImage-2.1-reprompt/reprompt', help='Path to the model')
args = parser.parse_args()

model_path = args.model_path
device = "cuda:0" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

torch.set_num_threads(12)

app = FastAPI()


class RawPromptRequest(BaseModel): 
    text: str


def replace_single_quotes(text):
    """
    Replace single quotes within words with double quotes, and convert
    curly single quotes to curly double quotes for consistency.
    """
    pattern = r"\B'([^']*)'\B"
    replaced_text = re.sub(pattern, r'"\1"', text)
    replaced_text = replaced_text.replace("’", "”")
    replaced_text = replaced_text.replace("‘", "“")
    return replaced_text


@app.on_event("startup")
async def startup_event():
    global tokenizer
    global model
    model = AutoModelForCausalLM.from_pretrained(
            model_path, device_map="auto", trust_remote_code=True, torch_dtype=torch.float16,
        )
    tokenizer = AutoTokenizer.from_pretrained(
            model_path, trust_remote_code=True
        )



@app.on_event("startup")
def setup_logging():
    LOG_FMT = '[%(levelname)s] %(asctime)s: %(message)s'
    LOG_DATE_FMT = '%Y-%m-%d %H:%M:%S'
    
    formatter = logging.Formatter(fmt=LOG_FMT, datefmt=LOG_DATE_FMT)
    log_dir = os.path.expanduser('~/fastapi/log')  # 使用用户主目录
    os.makedirs(log_dir, exist_ok=True)
    rotatingHandler = RotatingFileHandler(os.path.join(log_dir, 'active.log'), maxBytes=10000, backupCount=5)
    rotatingHandler.setLevel(logging.INFO)
    rotatingHandler.setFormatter(formatter)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    logging.basicConfig(format=LOG_FMT, datefmt=LOG_DATE_FMT, level=logging.INFO, handlers=[rotatingHandler, console])




@app.post("/hunyuan-promptenhance")
async def gemma3_image(request: RawPromptRequest):
   
    t0 = time.perf_counter()


    # try:
    sys_prompt = "你是一位图像生成提示词撰写专家，请根据用户输入的提示词，改写生成新的提示词，改写后的提示词要求：1 改写后提示词包含的主体/动作/数量/风格/布局/关系/属性/文字等 必须和改写前的意图一致； 2 在宏观上遵循“总-分-总”的结构，确保信息的层次清晰；3 客观中立，避免主观臆断和情感评价；4 由主到次，始终先描述最重要的元素，再描述次要和背景元素；5 逻辑清晰，严格遵循空间逻辑或主次逻辑，使读者能在大脑中重建画面；6 结尾点题，必须用一句话总结图像的整体风格或类型。"

    org_prompt_cot = request.text
    logging.info(f"Original prompt: {org_prompt_cot}")

    temperature=0
    top_p=1.0
    max_new_tokens=512

    # except requests.exceptions.RequestException as e:
    #     raise HTTPException(status_code=400, detail=f"Image URL is not valid: {e}")
    # except IOError:
    #     raise HTTPException(status_code=400, detail="Failed to open the image.")
    
    # 使用传入的prompt，如果没有则使用默认prompt
  

    try:
        messages = [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": org_prompt_cot},
        ]
        tokenized_chat = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
            enable_thinking=False,  # Toggle thinking mode (default: True)
        )
        inputs = tokenized_chat.to(model.device)
        do_sample = temperature is not None and float(temperature) > 0
        outputs = model.generate(
            inputs,
            max_new_tokens=int(max_new_tokens),
            do_sample=do_sample,
            temperature=float(temperature) if do_sample else None,
            top_p=float(top_p) if do_sample else None,
        )

        # Decode only new tokens and skip special tokens
        generated_sequence = outputs[0]
        prompt_length = inputs.shape[-1]
        new_tokens = generated_sequence[prompt_length:]
        output_res = tokenizer.decode(new_tokens, skip_special_tokens=True)

        answer_pattern = r"<answer>(.*?)</answer>"
        answer_matches = re.findall(answer_pattern, output_res, re.DOTALL)
        if answer_matches:
            prompt_cot = answer_matches[0].strip()
        else:
            output_clean = re.sub(r"<think>[\s\S]*?</think>", "", output_res)
            output_clean = output_clean.strip()
            prompt_cot = output_clean if output_clean else org_prompt_cot
        prompt_cot = replace_single_quotes(prompt_cot)
        logging.info("Re-prompting succeeded; using the new prompt")
    except Exception as e:
        prompt_cot = org_prompt_cot
        logging.exception("Re-prompting failed; using the original prompt")

        # 返回一致的 JSON 格式，客户端更易解析
        return JSONResponse(status_code=200, content={"description": prompt_cot})


    logging.info(prompt_cot)
    logging.info("generate wasted %5f"%(time.time()-t0))
    
    return {
        "description": prompt_cot,
    }

    



@app.get("/status")
async def status():
    return Response(status_code=200)


if __name__ == "__main__":
      uvicorn.run('api:app', host='0.0.0.0', port=8080, reload=False, workers=1)
